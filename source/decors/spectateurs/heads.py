"""python heads.py N : a severed head, 0 to 5. MakeHuman face, slack jaw, hair falling on it -> headN.npz (origin at the cut, facing -y)"""
import sys
from char import *
import geo
from geo import st,mix,fbm
from mathutils.bvhtree import BVHTree
N=int(sys.argv[1]); pi=np.pi; g=np.random.default_rng(40+N); M='macrodetails/'
lr=lambda **k:{f'{a.split("__")[0]}/{s}-{a.split("__")[1].replace("_","-")}':v for a,v in k.items() for s in 'lr'}
# morphs, jaw angle, lid closing, skin tones, hair (colour a,b, strands, length), beard (strands, length)
S=[({M+'caucasian-male-old':1,M+'universal-male-old-averagemuscle-minweight':1,'head/head-age-incr':.8,'nose/nose-hump-incr':.6,'chin/chin-triangle':.3,**lr(cheek__cheek_bones_incr=.7,cheek__cheek_volume_decr=.9,eyes__eye_bag_incr=.8)},15,1.35,((.20,.17,.15),(.42,.36,.31)),((.16,.155,.15),(.46,.45,.43)),520,.30,1100,.21),
 ({M+'caucasian-male-young':1,M+'universal-male-young-averagemuscle-averageweight':1,'head/head-oval':.6,**lr(cheek__cheek_bones_incr=.5,cheek__cheek_volume_decr=.6)},11,1.45,((.22,.175,.155),(.47,.385,.335)),((.018,.013,.012),(.085,.055,.040)),1150,.42,0,0),
 ({M+'caucasian-male-young':.6,M+'caucasian-male-old':.4,M+'universal-male-young-maxmuscle-maxweight':1,'head/head-square':.8,'nose/nose-scale-horiz-incr':.6,'chin/chin-width-incr':.6,**lr(cheek__cheek_bones_incr=.3)},8,1.2,((.23,.165,.14),(.49,.37,.31)),((.16,.095,.035),(.46,.31,.13)),420,.30,1300,.24),
 ({M+'caucasian-male-young':1,M+'universal-male-young-maxmuscle-averageweight':1,'head/head-rectangular':.6,'nose/nose-hump-incr':.5,'forehead/forehead-scale-vert-incr':.3,'eyebrows/eyebrows-angle-down':.8,**lr(cheek__cheek_bones_incr=.8)},17,.9,((.20,.15,.13),(.43,.33,.28)),((.014,.012,.014),(.07,.060,.062)),520,.13,800,.055),
 ({M+'caucasian-male-old':.8,M+'caucasian-male-young':.2,M+'universal-male-old-minmuscle-minweight':1,'head/head-fat-decr':1,'nose/nose-point-down':.6,**lr(cheek__cheek_bones_incr=1.,cheek__cheek_volume_decr=1.3,cheek__cheek_inner_decr=1.,eyes__eye_push1_in=.8)},13,.7,((.135,.150,.110),(.33,.345,.255)),((.045,.040,.034),(.17,.15,.12)),330,.40,0,0),
 ({M+'caucasian-male-young':.4,M+'caucasian-male-old':.6,M+'universal-male-old-averagemuscle-maxweight':1,'head/head-round':.6,'nose/nose-scale-horiz-incr':.4,**lr(eyes__eye_bag_incr=.6)},12,1.5,((.24,.165,.14),(.50,.36,.30)),((.075,.022,.012),(.26,.085,.035)),950,.22,1500,.20)][N]
T,JAW,LID,SK,HC,nh,lh,nb,lb=S; T={**T,'eyes/l-eye-height2-decr':LID,'eyes/r-eye-height2-decr':LID*(1 if N!=3 else 1.5),'mouth/mouth-angles-down':.7}
# the lips are found by moving them: the vertices that a lip target shifts belong to that lip
def moved(t): reset(); return make(0.,.35,1.,{**T,t:1.}).co.copy()
reset(); C0=make(0.,.35,1.,T).co.copy(); LO=np.linalg.norm(moved('mouth/mouth-lowerlip-middle-down')-C0,axis=1); UP=np.linalg.norm(moved('mouth/mouth-upperlip-middle-up')-C0,axis=1)
reset(); C=make(0.,.35,1.,T); R=C.co.copy(); W=C.W; me=C.body.data; J=C.J; ec=(np.array(J['eye.R____head'])+np.array(J['eye.L____head']))/2; ex=abs(J['eye.L____head'].x)
q=R-ec; ax=np.abs(q[:,0]); jp=np.array(J['jaw____head']); n=len(R)
F=np.array([list(p.vertices) if len(p.vertices)==4 else list(p.vertices)+[p.vertices[2]] for p in me.polygons]); E_=np.array([e.vertices[:] for e in me.edges]); NO=np.empty(n*3); me.vertex_normals.foreach_get('vector',NO); NO=NO.reshape(-1,3)
front=st(-q[:,1],-.055,-.015); d=R[E_[:,1]]-R[E_[:,0]]; L=np.maximum(np.linalg.norm(d,axis=1),1e-9); c0=(d*NO[E_[:,0]]).sum(1)/L; c1=-(d*NO[E_[:,1]]).sum(1)/L; cav=np.zeros(n);cnt=np.zeros(n)
for a,c in((0,c0),(1,c1)): np.add.at(cav,E_[:,a],c);np.add.at(cnt,E_[:,a],1)
cav/=np.maximum(cnt,1)
for _ in range(2): s=np.zeros(n);np.add.at(s,E_[:,0],cav[E_[:,1]]);np.add.at(s,E_[:,1],cav[E_[:,0]]);cav=.5*cav+.5*s/np.maximum(cnt,1)
# lip line: the front-most crease below the nose
b0=BVHTree.FromPolygons([tuple(v) for v in R],[tuple(dict.fromkeys(f)) for f in F.tolist()])
hid=np.zeros(n,bool)
for j in np.nonzero((ax<.036)&(q[:,2]>-.115)&(q[:,2]<-.048)&(q[:,1]<.04)&(W['head']>.3))[0]:
    h=b0.ray_cast(Vector((R[j,0],R[j,1]-.3,R[j,2])),Vector((0,1,0))); hid[j]=h[0] is not None and h[0].y<R[j,1]-.0025
lo=(LO>UP)&(LO>2e-4); up=(UP>=LO)&(UP>2e-4); mz=float(q[lo&(ax<.004)&~hid,2].max()+q[up&(ax<.004)&~hid,2].min())/2; print(lo.sum(),up.sum(),q[lo][:,2].min(),q[lo][:,2].max(),q[up][:,2].min(),q[up][:,2].max()); print('lips',mz)
H_=W['head']>.3; skin=mix(*[np.array(k)*.55+np.mean(k)*np.array([.43,.45,.47]) for k in SK],st(fbm(R*24+N,3),.3,.7)); skin=skin*(1-.62*st(cav,.04,.26))[...,None]*(1+.18*st(-cav,.05,.25))[...,None]
gs=lambda x,z,sx,sz:np.exp(-((ax-x)/sx)**2-((q[:,2]-z)/sz)**2)*front
skin=skin*(1-.68*gs(ex,.002,.024,.018))[...,None]; lp=np.exp(-(ax/.022)**4-((q[:,2]-mz)/.0068)**2)*front; skin=skin*(1-.7*lp)[...,None]+np.array([.13,.075,.085])*.7*lp[...,None]
bruise=st(fbm(R*9+N*3,3),.56,.70); skin=skin*(1-.38*bruise[...,None]*np.array([.6,1,.7])); scalp=0
blood=st(fbm(np.c_[R[:,0]*60,R[:,1]*60,R[:,2]*7+N],3)+.42*st(-q[:,2],.085,.15)-.10,.52,.60)*st(-q[:,2],.03,.10); 
run=np.exp(-((ax-.006-.004*np.sin(q[:,2]*90))/.004)**2)*st(-q[:,2],mz*-1+.003,-mz+.012)*front; blood=np.maximum(blood,run); skin=skin*(1-blood[...,None])+np.array([.20,.010,.012])*blood[...,None]
if N==3: pt=np.maximum(st(.011-np.abs(q[:,2]-.004),0,.004)*(ax<.075),np.exp(-((ax-ex)/.006)**2)*st(-q[:,2],.0,.01)*st(q[:,2],-.055,-.045))*front; skin=skin*(1-.85*pt[...,None])+np.array([.05,.07,.20])*.85*pt[...,None]
if N in(1,5): sc=np.exp(-((q[:,0]*(1 if N==1 else -1)-.030-(q[:,2]+.02)*.25)/.0022)**2)*st(q[:,2],-.05,-.04)*st(-q[:,2],-.05,-.04)*front; skin=skin*(1-.8*sc[...,None])+np.array([.25,.03,.03])*.8*sc[...,None]
# the lining of the mouth, hidden behind the lips at rest, is black once the jaw drops
skin[hid&(np.abs(q[:,2]-mz)<.034)]=(.030,.008,.010)
# slack jaw, turned about its joint; lips part along the crease
ln=(R[:,2]-(ec[2]+mz))-(jp[2]-ec[2]-mz)*np.clip((R[:,1]-(ec[1]-.030))/(jp[1]-ec[1]+.030),0,1); soft=.0012+.030*st(np.hypot(ax/1.0,0),.020,.050); w=st(-ln/soft,-.15 if 0 else 0,1)*st(-(R[:,1]-jp[1]),-.030,.015)*(1-st(-q[:,2],.115,.165)); w=np.where(up,0,np.where(lo,1,w)) ; a=np.radians(JAW)*w; Y=R[:,1]-jp[1];Z=R[:,2]-jp[2]; V=R.copy(); V[:,1]=jp[1]+Y*np.cos(a)-Z*np.sin(a)*1; V[:,2]=jp[2]+Y*np.sin(a)+Z*np.cos(a)
if V[np.argmax(w*(ax<.01)),2]>R[np.argmax(w*(ax<.01)),2]: V[:,1]=jp[1]+Y*np.cos(-a)-Z*np.sin(-a); V[:,2]=jp[2]+Y*np.sin(-a)+Z*np.cos(-a)
# ragged cut through the neck
cz=J['neck02____head'].z+.012; top=(R[:,2]>cz+.014*(fbm(np.c_[R[:,0]*30,R[:,1]*30,R[:,2]*0+N],2)-.5)*2)&(W['head']+W['neck03']+W['neck02']+W['neck01']>.3)&(np.hypot(R[:,0],R[:,1]-J['neck02____head'].y)<.16)
el=lambda X:np.stack([np.linalg.norm(X[F[:,k]]-X[F[:,(k+1)%4]],axis=1) for k in range(4)],1)
e0,e1=el(R),el(V); torn=((e1>1.8*e0)&(e1>e0+.0025)).any(1)&(ax[F].max(1)<.040)&(np.abs(q[F][:,:,2]-mz).max(1)<.045)   # faces stretched across the open mouth
fm=top[F].all(1)&~torn; print('torn',torn.sum()); u=np.unique(F[fm]); re=-np.ones(n,int);re[u]=np.arange(len(u)); parts=[(V[u],re[F[fm]],skin[u])]; SV,SF=V[u],re[F[fm]]
c=np.array([0,J['neck02____head'].y,cz]); t=np.linspace(0,2*pi,60,endpoint=False); rr=np.linspace(0,1,14); TT,RR=np.meshgrid(t,rr); P=np.stack([c[0]+np.cos(TT)*RR*.056,c[1]+.004+np.sin(TT)*RR*.060,c[2]+.010-.020*(1-RR**2)+.010*(fbm(np.stack([TT*3,RR*6,TT*0],-1),3)-.5)],-1); parts.append((P.reshape(-1,3),geo.grid(60,14,True),mix((.10,.006,.008),(.34,.030,.028),fbm(np.stack([TT*4,RR*8,TT*0],-1),3)).reshape(-1,3)))
for k in range(9): a=g.uniform(0,2*pi); l=g.uniform(.03,.10); p=c+np.array([np.cos(a)*.050,np.sin(a)*.052,.004]); s=np.linspace(0,1,12)[:,None]; parts.append(geo.tube(p+np.array([np.cos(a)*.006,np.sin(a)*.006,-l])*s,np.interp(s[:,0],[0,.6,.9,1],[.007,.0035,.006,.001]),7,(.21,.010,.012)))
for s_ in('eye.R____head','eye.L____head'):
    e=np.array(J[s_]); a=np.linspace(0,pi,20);b=np.linspace(0,2*pi,28,endpoint=False);B,A=np.meshgrid(b,a); s=np.stack([np.sin(A)*np.cos(B),np.sin(A)*np.sin(B),np.cos(A)],-1).reshape(-1,3); look=np.array([.12*(-1)**N,-1,.42]);look/=np.linalg.norm(look); k=s@look; parts.append((e+s*.0121,geo.grid(28,20,True),np.where(k[:,None]>.90,(.20,.22,.24),(.42,.40,.37))))
PH,TH=np.meshgrid(np.linspace(0,2*pi,30,endpoint=False),np.linspace(0,pi,20)); op=np.sin(np.radians(JAW))*.085; parts.append((ec+np.array([0,.030,mz-op*.5])+np.stack([np.sin(TH)*np.cos(PH)*.043,np.sin(TH)*np.sin(PH)*.024,np.cos(TH)*(op*.5+.016)],-1).reshape(-1,3),geo.grid(30,20,True),(.022,.006,.008)))
# teeth
for sg,zt,yy in((1,mz+.004,-.022),(-1,mz-.010,-.018)):
    for k in range(-4,5):
        if (N,k,sg) in((0,2,1),(2,-1,1),(4,1,1),(4,-3,-1),(5,0,-1)): continue
        a=k*.17; p=ec+np.array([np.sin(a)*.030,yy+.030*(1-np.cos(a))+.006,zt]); 
        if sg<0: th=np.radians(-JAW); y,z=p[1]-jp[1],p[2]-jp[2]; y2,z2=(y*np.cos(th)-z*np.sin(th),y*np.sin(th)+z*np.cos(th)); p2=(y*np.cos(-th)-z*np.sin(-th),y*np.sin(-th)+z*np.cos(-th)); y2,z2=(y2,z2) if z2<p2[1] else p2; p=np.array([p[0],jp[1]+y2,jp[2]+z2])
        B,A=np.meshgrid(np.linspace(0,2*pi,14,endpoint=False),np.linspace(0,pi,10)); parts.append((p+np.stack([np.sin(A)*np.cos(B)*.0030,np.sin(A)*np.sin(B)*.0028,np.cos(A)*.0052],-1).reshape(-1,3),geo.grid(14,10,True),np.array((.46,.40,.27))))
bv=BVHTree.FromPolygons([tuple(v) for v in SV],[tuple(dict.fromkeys(f)) for f in SF.tolist()])
def strands(i,first,lens,off,cols,wd,grav,stick,turb=.04,face=False,seg=34):
    roots=V[i]; x=roots+NO[i]*.002; d=first/np.linalg.norm(first,axis=1,keepdims=True); jit=g.normal(size=roots.shape)*turb; pts=[x]; sg=np.where(roots[:,0]>=0,1.,-1.)
    for k in range(seg):
        d=d+np.array([0,0,-1.])*grav+jit*np.sin(k*.4+roots[:,:1]*90); d/=np.linalg.norm(d,axis=1,keepdims=True); x=pts[-1]+d*(lens/seg)[:,None]
        for j in range(len(x)):
            h=bv.find_nearest(Vector(x[j]),.05)
            if h[0] is not None:
                w=np.array(h[1]); s=(x[j]-np.array(h[0]))@w
                if -.045<s<off[j]: x[j]+=w*(off[j]-s)
                elif off[j]<s and stick and k<18: x[j]-=w*(s-off[j])*stick
        if face: l=x-ec; m=(l[:,2]<.09)&(l[:,1]<.055)&(np.abs(l[:,0])<.12); lim=.060*st(-l[:,2],-.092,-.030)*face; x[:,0]=ec[0]+np.where(m,np.maximum(l[:,0]*sg,lim+off*.6),l[:,0]*sg)*sg
        d=x-pts[-1]; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); pts.append(x)
    Q=np.stack(pts,1); return geo.join([geo.tube(Q[j],wd*np.r_[np.linspace(.8,1,6),np.ones(seg-13),np.linspace(1,.12,8)],5,cols[j]) for j in range(len(Q))])
H=W['head']>.6; pick=lambda m,k:g.choice(np.nonzero(m&H)[0],k); col=lambda k:mix(*HC,g.random(k))
hl=(q[:,2]>.062-.55*np.maximum(ax-.030,0)-1.0*np.maximum(q[:,1]-.02,0))&(q[:,2]>.055*(1-st(q[:,1],-.03,.03))-.035-.05*st(q[:,1],.05,.12))&~((ax>.062)&(q[:,1]<.105)&(q[:,2]<.02)&(q[:,2]>-.06))
if N==0: hl&=(q[:,2]<.060)
if N==3: hl&=(ax<.022)
if N==2: hl&=(q[:,2]<.045)
i=pick(hl,nh); sd=np.where(q[i,0]>=0,1.,-1.); f=np.stack([sd*.9,.5+.5*st(q[i,2],.05,.12),.10*np.ones(nh)],1)
if N==3: f=np.stack([sd*.05,.35*np.ones(nh),1.*np.ones(nh)],1); parts.append(strands(i,f,np.full(nh,lh)*g.uniform(.6,1.,nh),np.full(nh,.002),col(nh),.0034,.05,0.,.05))
else: f=f-NO[i]*(f*NO[i]).sum(1,keepdims=True); parts.append(strands(i,f,lh*g.uniform(.6,1.1,nh),g.uniform(.003,.015,nh),col(nh),.0034,.34,.6,face=.35 if N==4 else 1.))
if nb:
    jm=(front>.3)&(ax<.075)&(q[:,2]<mz+.016-.0*ax)&(q[:,2]>-.135)&~((ax<.027)&(np.abs(q[:,2]-mz)<.0075))&(q[:,2]<mz+.018+.5*np.maximum(ax-.03,0)); i=pick(jm,nb); f=np.stack([q[i,0]*3,-.35*np.ones(nb),-1.*np.ones(nb)],1); parts.append(strands(i,f,lb*g.uniform(.45,1.,nb)*(1-ax[i]/.13)*np.where(q[i,2]>mz,.35,1.),g.uniform(.002,.014,nb),col(nb),.0030,.45,.0,.03))
bi=pick(np.exp(-((ax-ex-.002)/.018)**2-((q[:,2]-.0225)/.0042)**2)*front>.35,420); s=np.where(q[bi,0]>=0,1.,-1.); f=np.stack([s,-.25*np.ones(420),.25-.9*st(ax[bi],ex,ex+.02)],1); parts.append(geo.leaves(geo.BLADE,V[bi]+NO[bi]*.001,f+NO[bi]*.25,NO[bi],.013,.0024,np.array(HC[0])*g.uniform(.6,1.8,(420,1))))
if N==2:
    # iron helm: dome, brow band with rivets, nose guard, two broken horns
    a=np.linspace(0,2*pi,140,endpoint=False); e=np.linspace(0,1,50); A,Ee=np.meshgrid(a,e); el=Ee*pi/2; rx,ry,rz=.098,.122,.112; dent=.010*np.exp(-((A-4.1)/.35)**2-((Ee-.45)/.2)**2); P=np.stack([np.cos(A)*np.cos(el)*(rx-dent),.075+np.sin(A)*np.cos(el)*(ry-dent),.040+np.sin(el)*rz],-1).reshape(-1,3)+ec; no=fbm(P*40,3); IR=((.045,.045,.052),(.24,.235,.235)); cc=mix(*IR,st(no,.3,.7)); ru=st(fbm(P*14+3,3),.55,.68)[:,None]; cc=cc*(1-ru)+np.array([.16,.070,.030])*ru; parts.append((P,geo.grid(140,50,True),cc))
    for z0,rad in((.040,.0065),(.056,.005)): t=np.linspace(0,2*pi,90); parts.append(geo.tube(np.c_[np.cos(t)*(rx+.002),.075+np.sin(t)*(ry+.002),np.full(90,z0)]+ec,np.full(90,rad),8,(.27,.19,.075)))
    t=np.linspace(0,1,20); parts.append(geo.tube(np.c_[t*0,-.049+.002*np.sin(t*3)-.012*t,.050-.108*t]+ec,np.interp(t,[0,.7,.9,1],[.0080,.0125,.0125,.004]),8,(.25,.18,.075))); t=np.linspace(0,1,40); parts.append(geo.tube(np.c_[t*0,.075+np.cos(pi*t)*-(ry+.001),.040+np.sin(pi*t)*(rz+.001)]+ec,np.full(40,.007),8,(.27,.19,.075)))
    for s,l in((1,1.),(-1,.45)): t=np.linspace(0,l,40); parts.append(geo.tube(np.c_[s*(.090+.085*np.sin(t*1.5)),.075-.02*t,.085+.15*t**1.6]+ec,.026*(1-t*.88)*(1+.05*np.sin(t*60)),14,mix((.30,.25,.18),(.08,.065,.055),t).repeat(14,0) if 0 else (.26,.215,.15)))
if N==5:
    for s in(1,-1):
        for k in range(3): t=np.linspace(0,1,90); parts.append(geo.tube(np.c_[s*.078+.007*np.cos(t*26+k*2.09),.012+.006*np.sin(t*26+k*2.09),-.03-.24*t]+ec,.0085*np.interp(t,[0,.9,1],[1,.8,.3]),8,np.array(HC[1])*(.75+.15*k)))
v,f,c_=geo.join(parts); np.savez(f'head{N}.npz',V=v-np.array([0,c[1],c[2]]),F=f,C=c_); print('ok',len(v),v[:,2].min()-c[2],v[:,2].max()-c[2])
