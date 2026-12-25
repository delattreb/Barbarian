"""python figures.py 0|1 : the balcony spectators. MakeHuman body, posed by the barbarian's rig, simulated cloak -> figN.npz"""
import sys
from char import *
import geo
from geo import st,mix,fbm,vn
from mathutils.bvhtree import BVHTree
N=int(sys.argv[1]); pi=np.pi; g=np.random.default_rng(7+N)
if N==0:
    T={'macrodetails/caucasian-male-old':1,'macrodetails/universal-male-old-minmuscle-minweight':.8,'macrodetails/universal-male-old-averagemuscle-averageweight':.2,'head/head-fat-decr':1,'head/head-age-incr':.6,'chin/chin-prominent-incr':.5,'chin/chin-triangle':.5,'nose/nose-hump-incr':.7,'nose/nose-point-down':.5,'nose/nose-scale-vert-incr':.3,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-angle-down':.5,'mouth/mouth-angles-down':.7,'mouth/mouth-scale-horiz-decr':.2}
    for s in 'lr': T.update({f'cheek/{s}-cheek-bones-incr':.9,f'cheek/{s}-cheek-volume-decr':1.,f'cheek/{s}-cheek-inner-decr':.7,f'eyes/{s}-eye-bag-incr':.6,f'eyes/{s}-eye-push1-in':.5,f'eyes/{s}-eye-height2-decr':.35})
    POSE=dict(pelvis=(10,0,2),spine=(24,0,6),head=(20,0,16)); H=((-.27,-.45,1.045),(.23,-.47,1.045)); CUT=.35
else:
    T={'macrodetails/caucasian-female-young':1,'macrodetails/universal-female-young-averagemuscle-averageweight':1,'head/head-oval':.4,'cheek/l-cheek-bones-incr':.5,'cheek/r-cheek-bones-incr':.5,'cheek/l-cheek-volume-decr':.5,'cheek/r-cheek-volume-decr':.5,'nose/nose-scale-horiz-decr':.3,'eyebrows/eyebrows-angle-down':.3,'eyes/l-eye-height2-decr':.45,'eyes/r-eye-height2-decr':.45,'mouth/mouth-lowerlip-volume-incr':.3,'chin/chin-jaw-drop-decr':.2}
    POSE=dict(pelvis=(4,0,-3),spine=(9,0,-7),head=(15,0,-16)); H=((-.20,-.40,1.045),(.17,-.42,1.045)); CUT=0.
reset(); C=make(0.,CUT,1.0,T)
z0=C.J['head____head'].z
p=dict(root=(0,0,-.02),sword=((0,-.4,1),(1,0,0)),**{'handR':(H[0],(1,.25,0)),'hand.R':(H[0],(1,.25,0)),'hand.L':(H[1],(-1,.25,0)),'curl.R':.42,'curl.L':.36,'knuck.R':(0,-.55,-.12),'knuck.L':(0,-.55,-.12),'elbow.R':(-1,.35,-.45),'elbow.L':(1,.35,-.45),'foot.R':((-.10,.05,0),0,0),'foot.L':((.10,.05,0),0,0)},**POSE)
pose(C,p); dg=bpy.context.evaluated_depsgraph_get(); ev=C.body.evaluated_get(dg).to_mesh(); n=len(ev.vertices); V=np.empty(n*3); ev.vertices.foreach_get('co',V); V=V.reshape(-1,3); NO=np.empty(n*3); ev.vertex_normals.foreach_get('vector',NO); NO=NO.reshape(-1,3)
F=np.array([list(q.vertices) if len(q.vertices)==4 else list(q.vertices)+[q.vertices[2]] for q in ev.polygons]); R=C.co; W=C.W; G=C.G
at=lambda bone,v:np.array(G[bone]@Vector(v)); J=C.J; eR,eL=np.array(J['eye.R____head']),np.array(J['eye.L____head']); ec=(eR+eL)/2
bvh=lambda V,F:BVHTree.FromPolygons([tuple(v) for v in V],[tuple(dict.fromkeys(f)) for f in F.tolist()])
head=W['head']+W['neck03']; hands=sum(v for k,v in W.items() if k.startswith(('wrist','finger')))
# ---- skin colour, measured on the rest face
q=R-ec; ax=np.abs(q[:,0]); front=st(-C.body.data.vertices[0].co.y*0-(R[:,1]-ec[1]),-.09,-.03)
me=C.body.data; adj=np.zeros(n);cnt=np.zeros(n); E_=np.array([e.vertices[:] for e in ev.edges]); d=(V[E_[:,1]]-V[E_[:,0]]); c0=(d*NO[E_[:,0]]).sum(1)/np.linalg.norm(d,axis=1); c1=-(d*NO[E_[:,1]]).sum(1)/np.linalg.norm(d,axis=1); np.add.at(adj,E_[:,0],c0);np.add.at(cnt,E_[:,0],1);np.add.at(adj,E_[:,1],c1);np.add.at(cnt,E_[:,1],1); cav=adj/np.maximum(cnt,1)
for _ in range(2): s=np.zeros(n);k=np.zeros(n); np.add.at(s,E_[:,0],cav[E_[:,1]]);np.add.at(s,E_[:,1],cav[E_[:,0]]);np.add.at(k,E_[:,0],1);np.add.at(k,E_[:,1],1); cav=.5*cav+.5*s/np.maximum(k,1)
SK=((.21,.165,.145),(.37,.30,.255)) if N==0 else ((.40,.225,.155),(.60,.375,.275))
skin=mix(*SK,st(fbm(R*26,3),.3,.7)); skin=skin*(1-.62*st(cav,.04,.26))[...,None]*(1+.18*st(-cav,.05,.25))[...,None]
gs=lambda x,z,sx,sz:np.exp(-((ax-x)/sx)**2-((q[:,2]-z)/sz)**2)*front
ex=abs(eL[0]-ec[0]); sock=gs(ex,.002,.024,.017); skin=skin*(1-(.62 if N==0 else .42)*sock)[...,None]
np.savez('dbg.npz',V=V,F=F,R=R,q=q)
parts=[]   # verts, faces, colour, follows the head (0..1)
zn=at('neck02',J['neck02____head'])[2]; zc=at('head',J['head____head'])[2]
follow=lambda P:st(P[:,2],zn-.03,zc+.045)
def part(v,f,c,fo=None): v=np.asarray(v,float); parts.append((v,np.asarray(f),np.broadcast_to(c,v.shape).copy(),follow(v) if fo is None else np.full(len(v),float(fo))))
def sub(mask,off=0.,col=None,fo=None):
    fm=mask[F].all(1); u=np.unique(F[fm]); re=-np.ones(n,int);re[u]=np.arange(len(u)); return V[u]+NO[u]*(off[u][:,None] if np.ndim(off) else off),re[F[fm]],u
mz=-.0625; lips=np.exp(-(ax/.021)**4-((q[:,2]-mz)/.0068)**2)*front   # tuned on the close-up
lip=(.25,.12,.10) if N==0 else (.40,.085,.075); skin=skin*(1-.75*np.clip(lips*1.3,0,1))[...,None]+np.array(lip)*.75*np.clip(lips*1.3,0,1)[...,None]
v,f,u=sub((head>.02)|(W['spine01']+W['shoulder01.L']+W['shoulder01.R']+W['clavicle.L']+W['clavicle.R']>.05)|(hands>.02)); part(v,f,skin[u],None); parts[-1]=parts[-1][:3]+(follow(v)*(hands[u]<.01),)
for e in(eR,eL):
    c=at('head',e); a=np.linspace(0,pi,20);b=np.linspace(0,2*pi,28,endpoint=False);B,A=np.meshgrid(b,a); s=np.stack([np.sin(A)*np.cos(B),np.sin(A)*np.sin(B),np.cos(A)],-1).reshape(-1,3); H3=np.array(G['head'].to_3x3()); look=H3@np.array([.10 if N==0 else -.10,-1,-.26]); look/=np.linalg.norm(look); k=s@look
    co=np.where(k[:,None]>.965,(.008,.006,.006),np.where(k[:,None]>.86,(.95,.50,.08) if N==0 else (.10,.20,.13),(.50,.46,.42))); part(c+s*.0122,geo.grid(28,20,True),co)
# ---- under garment, close to the body
tors=np.clip(1-head-hands-W['neck01']*.7-W['neck02'],0,1)*(R[:,2]>.75); low=R[:,2]<(J['neck01____head'].z-(.012 if N==0 else .055))
DR=((.030,.022,.036),(.070,.050,.080)) if N==0 else ((.070,.018,.022),(.165,.045,.045))
v,f,u=sub((tors>.55)&low&(hands<.25),.007+.005*fbm(R*18,3)); arm=sum(W[k+s] for k in('upperarm01','lowerarm01') for s in('.L','.R'))[u]
part(v+NO[u]*(arm*.003)[:,None],f,mix(*DR,st(fbm(R[u]*np.array([60,60,14]),3),.3,.7)),0)
# ---- cloak, dropped on the shoulders by the cloth solver
nk=(at('neck01',J['neck01____head'])+at('neck02',J['neck02____head']))/2; nr,nt=30,110; gap=.10 if N==0 else .34
th=np.linspace(-pi/2+gap,1.5*pi-gap,nt); rho=np.linspace(.082,.66 if N==0 else .60,nr); TH,RH=np.meshgrid(th,rho); hem=1+.05*np.sin(TH*3); P=np.stack([nk[0]+np.cos(TH)*RH*1.05*hem,nk[1]+.012+np.sin(TH)*RH*.95*hem,nk[2]+.030-.10*(RH-.08)+.004*np.sin(TH*17)*st(RH,.1,.3)],-1).reshape(-1,3); CF=geo.grid(nt,nr)
solid=bpy.data.meshes.new('solid'); solid.from_pydata(V.tolist(),[],[list(dict.fromkeys(f)) for f in F.tolist()]); so=bpy.data.objects.new('solid',solid); bpy.context.collection.objects.link(so); m=so.modifiers.new('c','COLLISION'); so.collision.thickness_outer=.012; so.collision.cloth_friction=25
wv=[(-1.,-.72,1.012),(1,-.72,1.012),(1,-.17,1.012),(-1,-.17,1.012)]; wm=bpy.data.meshes.new('w'); wm.from_pydata(wv,[],[(0,1,2,3)]); wo=bpy.data.objects.new('w',wm); bpy.context.collection.objects.link(wo); wo.modifiers.new('c','COLLISION'); wo.collision.thickness_outer=.006
cm=bpy.data.meshes.new('cloak'); cm.from_pydata(P.tolist(),[],CF.tolist()); cl=bpy.data.objects.new('cloak',cm); bpy.context.collection.objects.link(cl); vg=cl.vertex_groups.new(name='pin'); vg.add(list(range(nt*3)),1.,'REPLACE')
k=cl.modifiers.new('cloth','CLOTH'); S=k.settings; S.quality=5; S.mass=.35; S.tension_stiffness=S.compression_stiffness=25; S.shear_stiffness=8; S.bending_stiffness=.9; S.air_damping=2; S.vertex_group_mass='pin'; k.collision_settings.use_self_collision=False; k.collision_settings.self_distance_min=.006; k.collision_settings.distance_min=.006; k.collision_settings.collision_quality=2; k.point_cache.frame_end=36
sc=bpy.context.scene; C.body.hide_viewport=True
import os,time; t0=time.time(); CA='cloak%d.npy'%N
if not os.path.exists(CA):
    for fr in range(1,37): sc.frame_set(fr); print(fr,round(time.time()-t0,1),flush=True)
    ce=cl.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); K=np.empty(len(ce.vertices)*3); ce.vertices.foreach_get('co',K); np.save(CA,K.reshape(-1,3))
from scipy.ndimage import zoom
K=np.load(CA).reshape(nr,nt,3); up=lambda a:zoom(a,(118/nr,440/nt)+(1,)*(a.ndim-2),order=3 if a.ndim==3 else 1,grid_mode=False)
K=up(K).reshape(-1,3); TH=up(TH);RH=up(RH); rho=RH[:,0]; th=TH[0]; nr,nt=118,440
bv=bvh(V,F)
for _ in range(2):
    for j in range(len(K)):
        h=bv.find_nearest(Vector(K[j]),.09)
        if h[0] is not None:
            w=np.array(h[1]); s=(K[j]-np.array(h[0]))@w
            if -.07<s<.022: K[j]+=w*(.022-s)
CF=geo.grid(nt,nr); print('cloak z',K[:,2].min(),K[:,2].max())
CL=((.020,.010,.036),(.080,.038,.120)) if N==0 else ((.012,.036,.030),(.045,.110,.088))
cc=mix(*CL,.25+.30*st(fbm(np.stack([TH*14,RH*9,TH*0],-1),3),.3,.7)+.25*st(np.sin(TH*150)*np.sin(RH*420),-.2,.8)).reshape(-1,3); r=RH.reshape(-1); edge=(r>rho[-6])|((np.abs(TH.reshape(-1)-th[0])<.035)|(np.abs(TH.reshape(-1)-th[-1])<.035)); cc=np.where(edge[:,None],np.array((.15,.095,.034))*(.6+.6*(np.sin(TH.reshape(-1)*90)>0))[:,None],cc)
KN=np.zeros_like(K); fnv=np.cross(K[CF[:,1]]-K[CF[:,0]],K[CF[:,3]]-K[CF[:,0]]); [np.add.at(KN,CF[:,i],fnv) for i in range(4)]; KN/=np.maximum(np.linalg.norm(KN,axis=1,keepdims=True),1e-9); KN*=np.sign((KN*(K-nk-[0,0,-.25])).sum(1,keepdims=True)); part(K,CF,cc,0); part(K-KN*.006,CF,cc*.35,0)
solid_all=bvh(np.vstack([V,K]),np.vstack([F,CF+n]))
# ---- hair: every strand falls and slides on what it meets
def strands(roots,nor,first,length,off,cols,wd,grav=.30,seg=44,turb=.05,lens=None,stick=0.,part_face=False):
    pts=[roots+nor*.002]; d=first/np.linalg.norm(first,axis=1,keepdims=True); L=np.full(len(roots),length) if lens is None else lens; jit=g.normal(size=roots.shape)*turb
    hp=at('head',(0,0,0)); ec_l=ec; roots_l=(roots-hp)@H3-ec
    for i in range(seg):
        d=d+np.array([0,0,-1.])*grav+jit*np.sin(i*.35+roots[:,:1]*90); d/=np.linalg.norm(d,axis=1,keepdims=True); x=pts[-1]+d*(L/seg)[:,None]
        for j in range(len(x)):
            h=solid_all.find_nearest(Vector(x[j]),.05)
            if h[0] is not None:
                w=np.array(h[1]); s=(x[j]-np.array(h[0]))@w
                if -.045<s<off[j]: x[j]=x[j]+w*(off[j]-s)
                elif off[j]<s<.05 and stick and i<16: x[j]=x[j]-w*(s-off[j])*stick
        if part_face:
            l=(x-hp)@H3-ec_l; sg=np.where(roots_l[:,0]>=0,1.,-1.); m=(l[:,2]<.090)&(l[:,2]>-.20)&(l[:,1]<.055)&(np.abs(l[:,0])<.14); lim=.060*st(-l[:,2],-.092,-.030)+.052*st(-l[:,2],.015,.115); xx=np.where(m,np.maximum(l[:,0]*sg,lim+off*.6),l[:,0]*sg); l[:,0]=xx*sg; x=(l+ec_l)@H3.T+hp
        d=x-pts[-1]; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); pts.append(x)
    Q=np.stack(pts,1); return [geo.tube(Q[j],wd*np.r_[np.linspace(.8,1,6),np.ones(seg-13),np.linspace(1,.12,8)],5,cols[j]) for j in range(len(Q))]
H3=np.array(G['head'].to_3x3()); pick=lambda m,k:g.choice(np.nonzero(m)[0],k); tn=lambda v:v@H3.T
if N==1:
    hl=(head>.6)&((q[:,2]>.062-.55*np.maximum(ax-.030,0)-1.0*np.maximum(q[:,1]-.02,0))&(q[:,2]>.055*(1-st(q[:,1],-.03,.03))-.035-.05*st(q[:,1],.05,.12)))&~((ax>.062)&(q[:,1]<.105)&(q[:,2]<.02)&(q[:,2]>-.06))
    i=pick(hl,1500); sd=np.where(q[i,0]>=0,1.,-1.); first=tn(np.stack([sd*(.9+0*sd),.75+.5*st(q[i,2],.05,.12),.10*np.ones(len(i))],1)); first=first-NO[i]*(first*NO[i]).sum(1,keepdims=True)+NO[i]*.03
    base=mix((.055,.016,.010),(.215,.066,.028),g.random(len(i))); part(*geo.join(strands(V[i],NO[i],first,.60,g.uniform(.004,.017,len(i)),base,.0036,.34,lens=g.uniform(.38,.60,len(i)),turb=.03,stick=.6,part_face=True)))
    a=np.linspace(-.05*pi,1.05*pi,120); P=np.stack([np.cos(a)*.088,-.062+.105*np.sin(a)*0-np.cos(a*0)*0+.0*a,.078+.0*a],1)
    # thin circlet, laid on the head
    b=np.linspace(0,2*pi,160,endpoint=False); ring=[]
    B2=bvh(R,F)
    for t in b:
        dr=Vector((math.sin(t),-math.cos(t),0)); c=Vector(ec)+Vector((0,.085,.062+.012*math.cos(t))); h=B2.ray_cast(c+dr*.3,-dr); ring.append(np.array(h[0])+np.array(dr)*.017)
    ring=np.array(ring); ring=np.array([at('head',x) for x in ring]); ring=np.vstack([ring,ring[:2]]); part(*geo.tube(ring,np.full(len(ring),.0045),8,(.40,.255,.085))); part(ring[:1]*0+geo.leaves(geo.OVAL,ring[:1]+tn(np.array([[0,-.004,.016]])),tn(np.array([[0,0,-1.]])),tn(np.array([[0,-1.,0]])),.034,.030,np.array([[.04,.20,.13]]))[0],geo.OVAL[1],(.05,.24,.16))
    # fur along the collar of the cloak
    fx=at('head',ec); i=g.choice(np.nonzero((r<rho[26])&~((np.abs(K[:,0]-fx[0])<.075)&(K[:,1]<fx[1]+.10)))[0],2400); nn=KN[i]; dd=nn*.8+np.c_[np.cos(TH.reshape(-1)[i]),np.sin(TH.reshape(-1)[i]),-.5*np.ones(len(i))]; co=mix((.060,.045,.036),(.300,.235,.180),g.random(len(i))); Lf=g.uniform(.030,.058,len(i)); part(*geo.leaves(geo.BLADE,K[i],dd+g.normal(size=dd.shape)*.18,nn+g.normal(size=dd.shape)*.3,Lf,Lf*.16,co),0)
    bi=pick((head>.6)&(np.exp(-((ax-ex-.002)/.017)**2-((q[:,2]-.0245-.004*st(ax,.02,.04))/.0035)**2)*front>.35),420)
else:
    bi=pick((head>.6)&(np.exp(-((ax-ex-.002)/.018)**2-((q[:,2]-.0215)/.0045)**2)*front>.35),420)
    # deep hood, open on the face
    a=np.linspace(-.62,pi+.62,150); s=np.linspace(0,1,90); A,S1=np.meshgrid(a,s); hw=np.interp(S1,[0,.12,.5,.8,1],[.090,.108,.122,.092,.02]); tp=np.interp(S1,[0,.10,.45,.75,1],[.088,.122,.146,.100,-.02]); yy=np.interp(S1,[0,.5,.8,1],[-.128,.09,.195,.235]); dn=np.maximum(-np.sin(A),0)
    x=np.cos(A)*hw*(1+.55*dn+.25*dn*S1); z=np.where(np.sin(A)>=0,np.sin(A)*tp,np.sin(A)*.30); fold=.010*np.sin(A*9+S1*7+3*fbm(np.stack([A*1.5,S1*3,A*0],-1),2))*st(S1,.05,.3)+.016*(fbm(np.stack([A*2.4,S1*4,A*0+5],-1),3)-.5); y=yy+.055*np.maximum(np.sin(A),0)*0-.030*np.sin(np.clip(A,0,pi))*(1-S1)+.05*dn; x=x*(1+fold*2.5);z=z+fold*.45
    Hd=np.stack([x,y,z],-1).reshape(-1,3)+ec; Hd=np.array([at('head',v) for v in Hd]); hc=mix(*CL,.25+.35*st(fbm(np.stack([A*9,S1*6,A*0],-1),3),.3,.7)); band=(S1>.012)&(S1<.075); hc=np.where(band[...,None],np.array((.16,.100,.036))*(.45+.75*((np.sin(A*70)*np.sin(S1*170))>-.1))[...,None],hc); hf=geo.grid(150,90); part(Hd,hf,hc.reshape(-1,3)); c=at('head',ec+[0,.06,.02]); part(c+(Hd-c)*.955,hf,hc.reshape(-1,3)*.16)
    # heavy chain and medallion over the cloak
    t=np.linspace(0,1,46); X=(t-.5)*.24; ch=[]
    for k,(xx,tt) in enumerate(zip(X,t)):
        zz=nk[2]-.02-.20*(1-(2*tt-1)**2)**.8; h=solid_all.ray_cast(Vector((nk[0]+xx,-1.2,zz)),Vector((0,1,0))); pp=np.array(h[0]) if h[0] is not None else None
        if pp is not None: ch.append(pp+[0,-.010,0])
    if len(ch)>10:
        ch=np.array(ch); ch=geo.cat(ch,240); part(*geo.tube(ch,.0052*(1+.45*np.sin(np.arange(240)*1.3)),8,(.33,.225,.085)),0); k=ch[120]; b=np.linspace(0,2*pi,40); part(*geo.tube(np.c_[k[0]+np.cos(b)*.030,np.full(40,k[1]-.004),k[2]-.032+np.sin(b)*.030],np.full(40,.0065),8,(.38,.26,.09)),0); part(*geo.leaves(geo.OVAL,np.array([k+[0,-.010,-.008]]),np.array([[0,0,-1.]]),np.array([[0,-1.,0]]),.050,.055,np.array([[.30,.02,.02]])),0)
sd=np.where(q[bi,0]>=0,1.,-1.); fd=tn(np.stack([sd,-.25*np.ones(len(bi)),.25-.9*st(ax[bi],ex,ex+.02)],1)); part(*geo.leaves(geo.BLADE,V[bi]+NO[bi]*.001,fd+NO[bi]*.25,NO[bi],.013 if N==0 else .009,.0024 if N==0 else .0017,np.tile((.075,.070,.072) if N==0 else (.050,.020,.014),(len(bi),1))*g.uniform(.5,1.6,(len(bi),1))))
VV=[];FF=[];CC=[];W_=[];ID=[];o=0
for i,(v,f,c,w) in enumerate(parts): VV.append(v);FF.append(f+o);CC.append(c);W_.append(w);ID.append(np.full(len(f),i));o+=len(v)
np.savez('fig%d.npz'%N,V=np.concatenate(VV),F=np.concatenate(FF),C=np.concatenate(CC),W=np.concatenate(W_),ID=np.concatenate(ID),pivot=(nk+at('head',ec))/2,sizes=[len(p[0]) for p in parts]); print('ok',o)
