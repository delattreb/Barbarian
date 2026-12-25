"""Opponents, same rig, guard and moves as the hero. python foes.py bandit|pirate OUTDIR VIEWS (g game size, f large, p bust, e sword)"""
import hero2
from hero2 import *
from mathutils import noise
IDS+=['vest','shirt','trous','coat','red','felt','patch']
SC.update(vest=(26,130),shirt=(18,170),trous=(20,150),coat=(18,140),red=(14,150),felt=(22,160),patch=(30,150))
COL.update({k:((.2,.1,.05),(.1,.05,.03)) for k in('vest','shirt','trous','coat','red','felt','patch')})
CLOTHS=('vest','shirt','trous','coat','red','felt','cloth','lining')
def fb(P,s,seed=0,o=3): return np.array([noise.fractal(Vector((p[0]*s[0]+seed*7.3,p[1]*s[1]+seed,p[2]*s[2])),1.,2.,o) for p in P])
def adj(me): return np.array([e.vertices[:] for e in me.edges])
def lap(P,ed,k,n):
    for _ in range(n):
        a=np.zeros_like(P);c=np.zeros(len(P)); np.add.at(a,ed[:,0],P[ed[:,1]]);np.add.at(a,ed[:,1],P[ed[:,0]]);np.add.at(c,ed.ravel(),1); P=P*(1-k)+k*a/np.maximum(c,1)[:,None]
    return P
def garment(C,F,name,mask,g,off,mt,smooth=8,wr=.004,fr=(16,16,8),seed=1,mino=.005,th=.004,tint=None):
    """cloth cut out of the body surface. mask: verts allowed; g(P): signed field, kept where > 0, its zero line is the hem"""
    co=C.co; no=np.array([v[:] for v in F.no]); val=np.where(mask,g(co),-1.); idx=[p.vertices[:] for p in C.body.data.polygons if all(mask[v] for v in p.vertices) and val[list(p.vertices)].mean()>0]; used=np.array(sorted({v for f in idx for v in f})); re={v:i for i,v in enumerate(used)}; fs=[tuple(re[v] for v in f) for f in idx]
    cnt={}
    for f in fs:
        for a,b in zip(f,f[1:]+f[:1]): k=(min(a,b),max(a,b)); cnt[k]=cnt.get(k,0)+1
    ed=np.array(list(cnt)); bd=np.unique([v for k,c in cnt.items() if c==1 for v in k]); P=co[used].copy(); n=no[used]
    # hem vertices slide onto the zero line
    for _ in range(3):
        q=P[bd]; v=g(q); G=np.stack([(g(q+e)-g(q-e))/.004 for e in np.eye(3)*.002],1); st=(v[:,None]*G/np.maximum((G*G).sum(1),.05)[:,None]); l=np.linalg.norm(st,axis=1,keepdims=True); P[bd]=q-st*np.minimum(1,.018/np.maximum(l,1e-9))
    o=off(co[used],n) if callable(off) else np.full(len(used),off); base=P.copy(); Q=P+n*o[:,None]; Q=lap(Q,ed,.5,smooth); crease=np.maximum(np.exp(-(fb(co[used],fr,seed,2)/.075)**2),.8*np.exp(-(fb(co[used],np.array(fr)*1.7,seed+3,2)/.07)**2)); Q=Q+n*(wr*(.45-1.25*crease)*np.minimum(1,o/.012+.3))[:,None]; d=((Q-base)*n).sum(1); Q=Q+n*np.maximum(mino-d,0)[:,None]
    W=np.array([F.WM[i] for i in used]); t=.10+.85*crease; me=mesh(C,F,name,Q,fs,mt,W,col=t if tint is None else tint(co[used],t)); m=me.modifiers.new('so','SOLIDIFY'); m.thickness=th; m.offset=-1
    loop={}
    for k,c in cnt.items():
        if c==1: loop.setdefault(k[0],[]).append(k[1]); loop.setdefault(k[1],[]).append(k[0])
    return dict(P=Q,n=n,W=W,loop=loop,ob=me)
def piping(C,F,name,G,r,mt,out=.001):
    """rolled hem along every border of a garment"""
    L=G['loop']; seen=set(); parts=[];Wt=[]
    for s in L:
        if s in seen: continue
        path=[s]; seen.add(s); cur=s
        while True:
            nx=[v for v in L[cur] if v not in seen]
            if not nx: break
            cur=nx[0]; seen.add(cur); path.append(cur)
        if len(path)<8: continue
        p=G['P'][path]+G['n'][path]*out; closed=path[0] in L[path[-1]]; p=nd.gaussian_filter1d(p,1.6,axis=0,mode='wrap' if closed else 'nearest'); parts.append(tubepath(p,r,7,closed)); Wt+=[np.repeat(G['W'][path],7,0)]
    v,f=join(parts); return mesh(C,F,name,v,f,mt,np.concatenate(Wt))
def shoes(C,F,M,s,mt,sole):
    me=C.body.data; foot=C.W['foot'+s]>.45; idx=[p for p in me.polygons if all(foot[v] for v in p.vertices)]; used=sorted({v for p in idx for v in p.vertices}); re={v:i for i,v in enumerate(used)}; P=np.array([(F.v[v]+F.no[v]*.014)[:] for v in used]); ed=np.array([(re[a],re[b]) for a,b in adj(me) if a in re and b in re]); P=lap(P,ed,.6,24); P[:,2]=np.maximum(P[:,2],.004); w=fb(P,(20,34,34),3); P[:,2]+=.002*(1-np.abs(w)*2)*(P[:,2]>.03)
    mesh(C,F,'shoe'+s,P,[tuple(re[v] for v in p.vertices) for p in idx],mt,'foot'+s); C.hide|={v for v in used if C.W['foot'+s][v]>.7}
    pts=P[P[:,2]<.05][:,:2]; c=pts.mean(0); a=np.linspace(0,2*np.pi,56,endpoint=False); hull=nd.gaussian_filter1d(np.array([pts[np.argmax((pts-c)@np.array([math.cos(q),math.sin(q)]))]+np.array([math.cos(q),math.sin(q)])*.004 for q in a]),1.2,axis=0,mode='wrap'); n=56
    mesh(C,F,'sole'+s,[(*p,z) for z in(-.004,.014) for p in hull],[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],sole,'foot'+s)
def finish_body(C):
    import bmesh
    bm=bmesh.new(); bm.from_mesh(C.body.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in C.hide],context='VERTS'); bm.to_mesh(C.body.data); bm.free()
def face(C,F,M,beard=True,brow=600,blen=1.,bk=5200):
    J=C.J; hj=J['head____head']; q=C.q; ax=np.abs(q[:,0]); H=C.W['head']>.5; r=random.Random(2)
    for s in('.R','.L'):
        e=hj+(J['eye'+s+'____head']-hj)*C.hscale; dv=Vector((0,-1,-.02)).normalized(); ball(C,F,'eye'+s,e,.0119,M['eye'],'head'); ball(C,F,'iris'+s,e+dv*.0082,.0056,M['iris'],'head',(1,.75,1)); ball(C,F,'pup'+s,e+dv*.0110,.0024,M['pupil'],'head',(1,.75,1))
    if beard:
        P=np.nonzero(C.beard>.40)[0]; roots=[(F.v[i],F.no[i],.55+1.1*float(sm(np.array(-q[i,2]),.074,.10))*(ax[i]<.035),Vector((F.v[i].x*2.5,-.10,-1.))) for i in r.choices(list(P),k=bk)]; locks(C,F,'beard',roots,M['hair'],.0135*blen,.00062,(0,0,-.35),.06,weights='head',stiff=.22,seed=13,seg=3)
    bw=np.nonzero(H&(q[:,1]<.03)&(ax>.011)&(ax<.044)&(np.abs(q[:,2]-(.0140+.13*np.minimum(ax,.036)-.10*np.maximum(ax-.036,0)))<.0021))[0]; roots=[(F.v[i]-F.no[i]*.0008,F.no[i],1,Vector((np.sign(F.v[i].x)*1.,.15,.10 if ax[i]<.034 else -.35))) for i in r.choices(list(bw),k=brow)]; locks(C,F,'brow',roots,M['hair'],.0085,.00048,(0,0,-.1),weights='head',stiff=.07,seed=14,seg=3)
    for n,lo in(('beard',.50),('brow',.75)):
        if n in bpy.data.objects: a=bpy.data.objects[n].data.attributes['tint']; v=np.empty(len(a.data),'f'); a.data.foreach_get('value',v); a.data.foreach_set('value',lo+(1-lo)*v)
def headmap(C,F,c,T,PH,far=.4):
    """distance from c to the head surface, seen from outside, for polar T (0 = up) and azimuth PH (0 = front)"""
    R=np.zeros(T.shape)
    for i in np.ndindex(T.shape):
        d=Vector((math.sin(T[i])*math.sin(PH[i]),-math.sin(T[i])*math.cos(PH[i]),math.cos(T[i]))); h=F.bvh.ray_cast(c+d*far,-d); R[i]=far-h[3] if h[0] and h[3]<far else .06
    return R
def sph(c,T,PH,R): return np.stack([c[0]+R*np.sin(T)*np.sin(PH),c[1]-R*np.sin(T)*np.cos(PH),c[2]+R*np.cos(T)],-1)
def gridf(n,m,closed=False): return [(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j) for i in range(n-1) for j in range(m if closed else m-1)]
def solid_(o,t): m=o.modifiers.new('so','SOLIDIFY'); m.thickness=t; m.offset=-1; return o
def leg_gear(C,F,M,s,sg,top,cuff,wraps):
    hd=lambda n:C.J[n+'____head']; K,N=hd('lowerleg01'+s),hd('foot'+s); r=random.Random(5+sg)
    shell(C,F,'boot'+s,K,N,top,1.02,lambda t,a:.012-.005*float(sm(np.array(t),.3,.6))+.0035*math.sin(t*26+2*math.sin(a+t*5))*sm(np.array(t),.35,.9),.006,M['leather'],34,44)
    if cuff: shell(C,F,'cuff'+s,K,N,top-.05,top+.17,lambda t,a:.017+.020*(1-t)+.004*math.sin(3*a+sg),.006,M['wrap'],8,48); shell(C,F,'cuffr'+s,K,N,top+.155,top+.175,.021,.006,M['trim'],1,48)
    windings(C,F,'lbelt'+s,K,N,wraps,M['trim'],smooth_r=5); shoes(C,F,M,s,M['leather'],M['wrap'])
def base(C,M):
    hero2.M_=M; F=Fit(C); me=C.body.data; me.materials.append(M['skin']); attr(me,'rest',C.co); attr(me,'paint',np.zeros(len(C.co))); paint(C); C.hide=set(); C.F=F; return F
def limb(C,s,part):
    A,B=(('upperarm01','lowerarm01') if part=='arm' else ('upperleg01','lowerleg01')); return np.array(C.J[A+s+'____head']),np.array(C.J[B+s+'____head'])
def sides(P,no): return 1-.75*sm(-no[:,0]*np.sign(P[:,0]),.15,.7)
def ringband(C,F,name,o,e1,e2,hw,layers,buckle=None,M=None):
    """strap around the torso in the plane (e1,e2) through o"""
    K=90; o_=np.array(o); pts=[]
    for i in range(K): a=2*math.pi*i/K; dr=Vector(e1)*math.cos(a)+Vector(e2)*math.sin(a); pts.append(F.bvh.ray_cast(Vector(o)+dr*.5,-dr,.6)[0][:])
    pts=nd.gaussian_filter1d(np.array(pts),2.2,axis=0,mode='wrap'); nr=np.array(Vector(e1).cross(Vector(e2)))
    for k,(w0,h0,h1,mt) in enumerate(layers):
        V=[]
        for p in pts:
            dr=(p-o_)/np.linalg.norm(p-o_)
            for w,h in((-w0,h0),(-w0*.92,h1),(w0*.92,h1),(w0,h0)): b=np.array(F.bvh.find_nearest(Vector(p+nr*w))[0]); V.append(b*.5+(p+nr*w)*.5+dr*h)
        mesh(C,F,name+str(k),V,[(i*4+k,((i+1)%K)*4+k,((i+1)%K)*4+(k+1)%4,i*4+(k+1)%4) for i in range(K) for k in range(4)],mt)
    if buckle:
        i=int(K*buckle[0]); p=pts[i]; dr=Vector(p-o_).normalized(); tg=Vector(pts[(i+2)%K]-pts[i-2]).normalized(); sd=dr.cross(tg).normalized(); c=Vector(p)+dr*buckle[1]; a=np.linspace(0,2*np.pi,40,endpoint=False); k=(np.abs(np.cos(a))**5+np.abs(np.sin(a))**5)**(-.2); sq=[(c+tg*math.cos(x)*q*.022+sd*math.sin(x)*q*(hwb:=layers[0][0]*1.3))[:] for x,q in zip(a,k)]
        v,fc=join([tubepath(sq,.0045,8,True,up=dr[:]),tubepath([(c-tg*.021+dr*.002)[:],(c+dr*.005)[:],(c+tg*.022+dr*.002)[:]],.0036,8,up=sd[:])]); w=F.near(c); mesh(C,F,name+'b',v,fc,M['bronze'],[w]*len(v))
def still(F,P,keep=.12):
    """skin weights without the arms, so that loose cloth does not follow a raised arm"""
    W=np.array([F.near(Vector(p),12) for p in P]); k=np.array([keep if n.startswith(('upperarm','lowerarm','wrist','finger')) else .35 if n.startswith('shoulder') else 1. for n in F.names]); W=W*k; W[:,F.names.index('spine01')]+=1-W.sum(1); return W
def cape_ring(C,F,name,z,rad,mt,lay,off,droop,fold=.010,nf=5,seed=1,n=30,m=140,z0=.035,cap=None):
    """loose cloth wound around the neck and resting on the shoulders"""
    nk=np.array(C.J['neck01____head']); a=np.linspace(0,2*np.pi,m,endpoint=False); s=np.linspace(0,1,n); A,S=np.meshgrid(a,s); f=np.cos(A); r=.080+(rad-.080)*S*(1+.10*np.sin(A)**2)+.012*np.maximum(f,0); Z=nk[2]+z0+z*S**1.25-droop*np.maximum(f,0)**1.5*S-.02*np.maximum(-f,0)*S
    P=np.stack([nk[0]+np.sin(A)*r*1.12,nk[1]+.004-np.cos(A)*r,Z],-1).reshape(-1,3)
    for _ in range(3):
        for j in range(len(P)):
            h=F.bvh.find_nearest(Vector(P[j]),.14); 
            if h[0] is None: continue
            w=np.array(h[1]); e=(P[j]-np.array(h[0]))@w
            if e<off: P[j]+=w*(off-e)
        P=nd.gaussian_filter(P.reshape(n,m,3),(1.,1.,0),mode=('nearest','wrap','nearest')).reshape(-1,3)
    if cap is not None: P[:,2]=np.minimum(P[:,2],nk[2]+z0+cap); P=nd.gaussian_filter(P.reshape(n,m,3),(1.2,2.,0),mode=('nearest','wrap','nearest')).reshape(-1,3)
    ph=S*nf*2*np.pi+.9*np.sin(A+seed)+.6*np.sin(2*A+seed*2)+.35*np.sin(5*A); amp=fold*np.minimum(1,S*4+.4); c=P.reshape(n,m,3).mean(1)[n//2]; d=P-c; d[:,2]=d[:,2]*.6+.05; d/=np.linalg.norm(d,axis=1,keepdims=True); P=P+d*(amp*(.6+np.sin(ph))).reshape(-1,1)
    return solid_(mesh(C,F,name,P,gridf(n,m,True),mt,still(F,P),col=np.clip(.45-.5*np.sin(ph).ravel()+.25*fb(P,(30,30,30),seed),0,1)),.005),P.reshape(n,m,3)
# ------------------------------------------------------------------ bandit
def bandit(C,M):
    F=base(C,M); J=C.J; hd=lambda n:J[n+'____head']; W=C.W; co=C.co; ec=np.array(C.ec); r=random.Random(3); sh=lambda zz:Vector((0,(hd('spine04').y)*.6,zz)); face(C,F,M,beard=False,brow=700)
    arm=sum(W[k+s] for k in('upperarm01','lowerarm01','wrist') for s in('.L','.R')); legs=sum(W[k+s] for k in('upperleg01','lowerleg01') for s in('.L','.R')); head=W['head']+W['neck03']+W['neck02']
    # trousers, right one torn above the knee
    def gt(P):
        a=np.arctan2(P[:,1]+.01,np.abs(P[:,0])-.13); torn=.012*np.abs(((a*3.2)%1)-.5)*2; hem=np.where(P[:,0]<0,.585+torn*1.6,.385); return np.minimum(P[:,2]-hem,1.045-P[:,2])
    def ot(P,n): z=P[:,2]; k=.014+.028*np.exp(-((z-.72)/.13)**2)+.018*np.exp(-((z-.52)/.06)**2)*(P[:,0]>0); return .006+(k*sides(P,n)-.006)*np.where(P[:,0]>0,sm(z,.43,.50),1.)
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.34),gt,ot,M['trous'],smooth=10,wr=.009,fr=(13,13,7),seed=2)
    # sleeveless jerkin
    def gv(P):
        x=np.abs(P[:,0]); return np.minimum.reduce([P[:,2]-1.0,.182-.30*np.maximum(1.42-P[:,2],0)*0-x+.05*np.maximum(1.36-P[:,2],0)*4,1.475-P[:,2]-.0*x])
    V=garment(C,F,'vest',(arm<.62)&(head<.5)&(co[:,2]>.98),gv,.011,M['vest'],smooth=7,wr=.007,fr=(12,12,9),seed=5); piping(C,F,'vpip',V,.0040,M['trim'])
    # crossed straps, wound belts
    e2=Vector((0,-1,0)); ringband(C,F,'bal',(.02,hd('spine02').y,1.27),Vector((-.66,0,-.75)).normalized(),e2,.021,((.021,.016,.026,M['leather']),(.0155,.018,.0285,M['strap'])),(.30,.033),M)
    ringband(C,F,'bal2',(-.01,hd('spine03').y,1.155),Vector((.97,0,-.24)).normalized(),e2,.015,((.016,.016,.024,M['leather']),)); ringband(C,F,'bal3',(.0,hd('spine03').y,1.13),Vector((-.985,0,-.17)).normalized(),e2,.015,((.014,.018,.026,M['strap']),))
    shell(C,F,'belt',sh(1.075),sh(1.005),0,1,.019,.009,M['leather'],6,72)
    for zz in(1.075,1.012): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.007),0,1,.0275,.004,M['trim'],1,72)
    shell(C,F,'belt2',sh(1.105),sh(1.072),0,1,lambda t,a:.021+.003*math.sin(2*a),.007,M['strap'],4,72)
    p=F.bvh.ray_cast(sh(1.04),e2)[0]; c=p+e2*.036; a=np.linspace(0,2*np.pi,48,endpoint=False); k=(np.abs(np.cos(a))**6+np.abs(np.sin(a))**6)**(-1/6); v,f=join([tubepath(np.stack([c.x+np.cos(a)*k*.036,0*a+c.y,c.z+np.sin(a)*k*.034],1),.0062,8,True,up=(0,-1,0)),tubepath([(c.x-.034,c.y-.002,c.z),(c.x,c.y-.007,c.z),(c.x+.036,c.y-.003,c.z)],.0048,8,up=(0,-1,0))]); mesh(C,F,'buck',v,f,M['bronze'],'spine04')
    # torn coat tails and front strips
    g=lambda a,c,w:np.exp(-(((a-c+np.pi)%(2*np.pi)-np.pi)/w)**2)
    V1=skirt(C,F,'tails',sh,1.0,lambda a:.80-.34*g(a,np.pi,1.05)-.16*g(a,-1.35,.45)-.06*g(a,1.3,.5),lambda a:abs(a)>.80,M['coat'],3,flare=.30,out=.036,fold=.013,rag=.11,nf=13,na=360)
    V2=skirt(C,F,'tab',sh,1.01,lambda a:.83-.10*g(a,.55,.2)-.08*g(a,-.75,.25),lambda a:.25<abs(a)<1.25,M['vest'],9,flare=.20,out=.034,fold=.007,rag=.06,nf=11)
    hang(C,F,'st0',*V2,.05,.16,.30,M['strap'],off=.010); hang(C,F,'st1',*V2,-.22,.12,.22,M['leather'],off=.012); hang(C,F,'st2',*V1,-1.62,.15,.20,M['strap'],off=.008)
    # pouch and throwing knives on the right hip
    d=Vector((math.sin(-1.05),-math.cos(-1.05),0)); q=F.bvh.ray_cast(sh(.965),d)[0]+d*.055; ro=Matrix.Rotation(-1.05,3,'Z'); ball(C,F,'pouch',q,.040,M['patch'],'root',(1,.62,1.05),ro); ball(C,F,'flap',q+Vector((0,0,.016)),.042,M['leather'],'root',(1.02,.70,.62),ro); ball(C,F,'pbtn',q+d*.030+Vector((0,0,-.006)),.006,M['bronze'],'root')
    # arms: ink bands come from the skin; long bracers with a blade guard
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.24,.97,.003,.005,M['leather'],14,36); windings(C,F,'bw'+s,A,B,[(.42+.10*i,.050,.03*(-1)**i,0,.007,.003) for i in range(5)],M['wrap']); windings(C,F,'bb'+s,A,B,[(.27,.055,.01,1,.009,.005),(.92,.060,-.008,0,.009,.005)],M['trim'])
        leg_gear(C,F,M,s,sg,.22 if sg<0 else .16,False,[(.27,.050,.012,0,.016,.004),(.42,.036,-.015,1,.016,.0035),(.58,.036,.018,2,.016,.0035),(.74,.034,-.015,3,.016,.0035),(.93,.040,.010,3,.017,.004)])
    K,N=hd('lowerleg01.R'),hd('foot.R'); patch(C,F,'knee',K,N,.02,.36,.75,.022,M['leather'],'lowerleg01.R',shape=lambda t:.55+.9*math.sin(math.pi*min(1,t*.8+.2)))
    # ---- head: veil over the nose, hood, neck scarf
    c=Vector((0,ec[1]+.088,ec[2]-.004)); n,m=44,120
    nb=np.linspace(0,1,n); a=np.linspace(-np.pi,np.pi,m,endpoint=False); S,A=np.meshgrid(nb,a,indexing='ij'); top=np.radians(97)+.10*(np.abs(A)/np.pi); T=top+(np.radians(150)-top)*S; R=np.minimum(headmap(C,F,c,T,A),.114+.050*np.sqrt(np.maximum(np.cos(A),0))); R=nd.gaussian_filter(R,(1.2,1.6),mode=('nearest','wrap')); w=np.sin(S*13+1.5*np.cos(A)+.8*np.sin(2*A)); front=np.maximum(np.cos(A),0); P=sph(c,T,A,R+.0065+.0032*(1+w)*np.minimum(1,S*4)); solid_(mesh(C,F,'veil',P.reshape(-1,3),gridf(n,m,True),M['red'],'head',col=np.clip(.45-.42*w,0,1).ravel()),.003)
    n,m=50,110; u=np.linspace(0,1,n); T0=u*np.radians(128); vv=np.linspace(0,1,m); op=np.radians(66)*sm(T0,np.radians(40),np.radians(88)); T,V_=np.meshgrid(T0,vv,indexing='ij'); O=op[:,None]; PH=O+(2*np.pi-2*O)*V_; R=headmap(C,F,c,T,PH); R=np.maximum(nd.gaussian_filter(R,(2.5,2.5),mode='nearest'),.098); edge=np.exp(-(np.minimum(V_,1-V_)/.05)**2)*sm(T,np.radians(35),np.radians(60)); back=np.maximum(-np.cos(PH),0)*np.sin(T); dg=np.minimum(V_,1-V_); w=np.sin(dg*44*(.6+.4*sm(T,.3,1.6))+2.2*np.sin(T*2.3)+.8*np.sin(PH*3))*np.exp(-dg*2.2); R=R+.022+.018*edge+.045*back*np.exp(-((T-1.15)/.55)**2)+.030*sm(T,1.5,2.2)+.0075*w*sm(T,.25,.9)+.010*np.exp(-((T-.95)/.35)**2)*np.maximum(np.cos(PH),0)
    P=sph(c,T,PH,R); solid_(mesh(C,F,'hood',P.reshape(-1,3),gridf(n,m),M['cloth'],'head',col=np.clip(.38-.50*w-.2*edge,0,1).ravel()),.006); i0=int(n*.41); rim=np.concatenate([P[:i0-1:-1,0],P[i0:,-1]]); v,f=tubepath(nd.gaussian_filter1d(rim,1,axis=0),.0052,7); mesh(C,F,'hrim',v,f,M['trim2'],'head')
    cape_ring(C,F,'cowl2',-.125,.190,M['cloth'],0,.020,.075,fold=.008,nf=3,seed=4,z0=.030); cape_ring(C,F,'cowl',-.070,.150,M['red'],1,.036,.055,fold=.011,nf=3.4,seed=1,z0=.055)
    # loose end of the scarf thrown over the shoulder, falls down the back
    k=26; t=np.linspace(0,1,k); L=[]
    for wd,x0,ln in((.050,-.085,.40),(.036,-.045,.33)):
        P=[]
        for tt in t:
            z=1.475-ln*tt; q=F.bvh.ray_cast(Vector((x0-.02*tt,.5,z)),Vector((0,-1,0)))[0]; y=(q.y if q else .12)+.040+.030*tt; hw=wd*(1-.15*tt)
            for j in range(9): xx=(j/8-.5)*2; P.append((x0-.03*tt+xx*hw+.006*math.sin(9*tt),y+.010*math.sin(xx*6+5*tt),z-(.030*abs(((j*1.7)%1)-.5)*2 if tt==1 else 0)))
        L.append((P,gridf(k,9)))
    v,f=join(L); solid_(mesh(C,F,'ends',v,f,M['red'],still(F,v,0.),col=np.clip(.45+.4*np.sin(np.arange(len(v))%9*1.6),0,1)),.004)
    finish_body(C); return blades.forge(M,3)
# ------------------------------------------------------------------ pirate
def pirate(C,M):
    F=base(C,M); J=C.J; hd=lambda n:J[n+'____head']; W=C.W; co=C.co; ec=np.array(C.ec); sh=lambda zz:Vector((0,(hd('spine04').y)*.6,zz)); face(C,F,M)
    arm=sum(W[k+s] for k in('lowerarm01','wrist') for s in('.L','.R')); up=W['upperarm01.L']+W['upperarm01.R']; legs=sum(W[k+s] for k in('upperleg01','lowerleg01') for s in('.L','.R')); head=W['head']+W['neck03']+W['neck02']
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.33),lambda P:np.minimum(P[:,2]-.375,1.05-P[:,2]),lambda P,n:.006+((.010+.032*np.exp(-((P[:,2]-.66)/.15)**2)+.020*np.exp(-((P[:,2]-.50)/.05)**2))*sides(P,n))*sm(P[:,2],.42,.485),M['trous'],smooth=11,wr=.011,fr=(11,11,7),seed=8)
    opening=lambda P,a,b:np.where(P[:,1]<.0,np.abs(P[:,0])-np.maximum(a*(P[:,2]-b),0),.05)
    # shirt: open collar, wide sleeves down to the elbow
    def tsl(P):
        s=np.where(P[:,0]<0,-1,1); t=np.zeros(len(P))
        for S,sg in(('.R',-1),('.L',1)): A,B=limb(C,S,'arm'); d=(B-A); l=np.linalg.norm(d); t=np.where(s==sg,(P-A)@d/l/l,t)
        return t
    gs=lambda P:np.minimum.reduce([P[:,2]-1.02,opening(P,.36,1.225),np.where(np.abs(P[:,0])>.17,(.93-tsl(P))*.28,.05),1.505-P[:,2]])
    def os_(P,n): t=tsl(P); o=np.abs(P[:,0])>.15; return np.where(o,.012+.030*np.exp(-((t-.68)/.26)**2),.007)
    S=garment(C,F,'shirt',(arm<.55)&(head<.7)&(co[:,2]>1.0),gs,os_,M['shirt'],smooth=8,wr=.008,fr=(14,14,10),seed=4)
    for s in('.R','.L'):
        A,B=limb(C,s,'arm'); P=tube(F,A,B,.80,1.0,lambda t,a:.024+.013*math.sin(math.pi*t)+.003*math.sin(5*a+t*4),8,48); o=mesh(C,F,'roll'+s,P,grid(8,48),M['shirt'],col=[.35+.35*abs((i//48)/8-.5)*2 for i in range(len(P))]); solid_(o,.006)
    # waistcoat
    gv=lambda P:np.minimum.reduce([P[:,2]-.985,opening(P,.24,1.13)-.012,.166+.55*np.maximum(1.33-P[:,2],0)-np.abs(P[:,0]),1.468-P[:,2]])
    V=garment(C,F,'vest',(arm+up<.62)&(head<.5)&(co[:,2]>.97),gv,.017,M['vest'],smooth=6,wr=.005,fr=(10,10,7),seed=6,mino=.013); piping(C,F,'vpip',V,.0042,M['trim'])
    # brass buttons
    R=[]
    for sg in(-1,1):
        for z in(1.075,1.12,1.165,1.21): x=sg*(.030+.24*max(z-1.13,0)); h=F.bvh.ray_cast(Vector((x,-.6,z)),Vector((0,1,0))); R.append(dome(h[0]+h[1]*.021,h[1],.0075,.6))
    v,f=join(R); mesh(C,F,'btn',v,f,M['bronze'])
    # shirt collar, two pointed flaps
    for sg in(-1,1):
        P=[];n,m=10,16
        for i in range(n):
            t=i/(n-1)
            for j in range(m):
                u=j/(m-1); a=2.5-2.15*u; base_=Vector((sg*math.sin(a)*(.074+.006*u),hd('neck01').y+.004-math.cos(a)*.078,1.505-.050*u**2.2)); d=Vector((sg*math.sin(a)*(1+.8*u),-math.cos(a)*.75,.55-1.45*t-.75*u)).normalized(); P.append(base_+d*(.050+.040*u**3)*t)
        for q in range(len(P)):
            h=F.bvh.find_nearest(P[q],.1)
            if h[0]: e=(P[q]-h[0]).dot(h[1]); P[q]=P[q]+h[1]*max(.027*((q//m)/(n-1))+.006-e,0)
        solid_(mesh(C,F,'col%d'%sg,P,gridf(n,m),M['shirt'],col=[.15+.3*(1-(q//m)/(n-1)) for q in range(len(P))]),.004)
    e2=Vector((0,-1,0)); ringband(C,F,'bal',(.02,hd('spine02').y,1.27),Vector((-.66,0,-.75)).normalized(),e2,.024,((.025,.023,.033,M['leather']),(.019,.025,.0355,M['strap'])),(.30,.041),M)
    # sash with hanging ends, belt over it
    N=88; nt=26; P=tube(F,sh(1.125),sh(.985),0,1,lambda t,a:.021+.010*math.sin(math.pi*t)+.0055*math.sin(t*22+1.6*math.sin(a+.6)+.7*math.sin(3*a)),nt,N); solid_(mesh(C,F,'sash_',P,grid(nt,N),M['red'],col=[float(np.clip(.45-.5*math.sin((i//N)/nt*22+1.6*math.sin(2*math.pi*(i%N)/N+.6)+.7*math.sin(6*math.pi*(i%N)/N)),0,1)) for i in range(len(P))]),.006)
    shell(C,F,'belt',sh(1.062),sh(1.022),0,1,.036,.008,M['leather'],4,72); p,d=F.bvh.ray_cast(sh(1.042),e2)[0],e2; base_,orn=disc(p+d*.052,d,.034,6)
    for nm,L,mt in(('bA',base_,M['iron2']),('bB',orn,M['bronze'])): v,f=join(L); mesh(C,F,nm,v,f,mt,'spine04')
    g=lambda a,c,w:np.exp(-(((a-c+np.pi)%(2*np.pi)-np.pi)/w)**2)
    # long coat skirts, red lining, open in front
    fl=lambda a:.62-.20*g(a,np.pi,.9)-.10*g(a,-1.5,.5)-.06*g(a,1.5,.5)
    skirt(C,F,'coatin',sh,1.0,lambda a:fl(a)+.015,lambda a:abs(a)>.98,M['lining'],6,flare=.36,out=.030,fold=.014,rag=.035,nf=9,na=360); K=skirt(C,F,'coat',sh,1.02,fl,lambda a:abs(a)>1.02,M['coat'],6,flare=.38,out=.038,fold=.014,rag=.035,nf=9,na=360)
    V2=skirt(C,F,'sashend',sh,1.0,lambda a:.70-.10*g(a,-.95,.1),lambda a:-1.12<a<-.72,M['red'],4,flare=.26,out=.070,fold=.008,rag=.07,nf=22,na=360,legs=.45); skirt(C,F,'sashend2',sh,1.0,lambda a:.80+0*a,lambda a:-.80<a<-.52,M['red'],5,flare=.24,out=.078,fold=.008,rag=.06,nf=22,na=360,legs=.45)
    dd=Vector((math.sin(-.85),-math.cos(-.85),0)); q=F.bvh.ray_cast(sh(1.03),dd)[0]+dd*.050; ro=Matrix.Rotation(-.85,3,'Z'); L=[]
    for sx,tw in((1,.5),(-1,-.5)):
        a=np.linspace(0,1,22); P=[(q+ro@Vector((sx*(.030-.064*t)+.006*math.sin(t*6),-.020-.018*math.sin(math.pi*t)*(1 if sx>0 else .5),.026*math.cos(math.pi*t)+tw*.008)))[:] for t in a]; L.append(tubepath(P,.0165*(.62+.38*np.sin(np.pi*a)),12))
    v,f=join(L); mesh(C,F,'knot',v,f,M['red'],'spine04',col=np.clip(.35+.5*np.sin(np.arange(len(v))%12*2.1),0,1))
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.36,.97,.003,.005,M['leather'],14,36); windings(C,F,'bb'+s,A,B,[(.38,.060,.012,1,.008,.005),(.92,.060,-.008,0,.008,.005)],M['trim']); windings(C,F,'bl'+s,A,B,[(.50+.085*i,.022,.05*(-1)**i,0,.009,.0028) for i in range(5)],M['strap'])
        leg_gear(C,F,M,s,sg,.24,True,[(.70,.034,.010,0,.016,.004),(.93,.044,.012,3,.017,.004)])
        N0=hd('foot'+s); 
    # ---- hair, earring, scar, three-cornered hat
    hairdo(C,F,M,HL=(.21,.31),vol=.8)
    q=C.q; el=np.nonzero((W['head']>.5)&(q[:,0]<-.066)&(q[:,1]>.055)&(q[:,1]<.095)&(q[:,2]<-.012)&(q[:,2]>-.040))[0]
    if len(el): p=co[el[np.argmin(co[el,2])]]; a=np.linspace(0,2*np.pi,28,endpoint=False); v,f=tubepath(np.stack([0*a+p[0]-.004,p[1]+.0095*np.sin(a),p[2]-.008+.0105*np.cos(a)],1),.0019,7,True,up=(1,0,0)); mesh(C,F,'ear',v,f,M['bronze'],'head')
    c=Vector((0,ec[1]+.088,ec[2]+.030)); n,m=26,96; T0=np.linspace(0,np.radians(83),n); a=np.linspace(-np.pi,np.pi,m,endpoint=False); T,A=np.meshgrid(T0,a,indexing='ij'); R=headmap(C,F,c,T,A); R=nd.gaussian_filter(R,(3,3),mode=('nearest','wrap'))+.026; P=sph(c,T,A,R); P[...,2]=c.z+(P[...,2]-c.z)*1.02+.006*np.sin(3*A)*np.sin(T); tilt=lambda P:(lambda q:q@np.array(Matrix.Rotation(math.radians(-7),3,'X')).T+np.array(c))(P-np.array(c))
    mesh(C,F,'crown',tilt(P.reshape(-1,3)),gridf(n,m,True),M['felt'],'head',col=np.full(n*m,.35)); rim0=P[-1]; k=20; s_=np.linspace(0,1,k)[:,None]; ang=a[None]; side=.5-.5*np.cos(3*ang); B=np.sqrt(((rim0[:,:2]-np.array(c)[:2])**2).sum(1))[None]-.004  # side: 0 at the three corners, 1 between them
    ext=.108-.030*side; lift=.018+.092*side**.8; rr=B+ext*(np.sin(s_*np.pi/2*(1-.42*side))/np.sin(np.pi/2*(1-.42*side))*(1-.55*side)+.55*side*s_*(1-s_)*1.2); zz=lift*s_**(1.5)+.0*s_-.006*np.sin(np.pi*s_)
    HB=np.stack([c[0]+rr*np.sin(ang),c[1]-rr*np.cos(ang),rim0[:,2][None]+zz+.004],-1); wn=.004*np.sin(ang*11+3*np.sin(ang*2))*s_; HB[...,2]+=wn; HB=tilt(HB.reshape(-1,3)).reshape(k,m,3); solid_(mesh(C,F,'brim',HB.reshape(-1,3),gridf(k,m,True),M['felt'],'head',col=np.clip(.30+.3*np.sin(ang*11+3*np.sin(ang*2))*s_,0,1).ravel()),.006)
    v,f=tubepath(HB[-1],.0052,8,True); mesh(C,F,'htrim',v,f,M['bronze'],'head'); hb=tilt(np.stack([P[-3][:,0]*1.03,(P[-3][:,1]-c.y)*1.03+c.y,P[-3][:,2]],1)); v,f=tubepath(hb,.0085,8,True,flat=.5); mesh(C,F,'hband',v,f,M['red'],'head')
    # scar across the right cheek
    pts=[]
    for t in np.linspace(0,1,14): h=F.bvh.ray_cast(Vector((ec[0]-.026-.030*t,ec[1]-.3,ec[2]-.010-.036*t)),Vector((0,1,0))); pts.append((h[0]+h[1]*.0002)[:])
    v,f=tubepath(pts,.0013*np.sin(np.pi*np.linspace(.06,.94,14)),6); mesh(C,F,'scar',v,f,M['scar'],'head')
    finish_body(C); return blades.forge(M,4)
# ------------------------------------------------------------------ casting
FACE_KEYS=[k for k in T2 if k.split('/')[0] in('head','chin','eyebrows','nose','mouth','cheek','eyes','neck')]
def cast(base_,drop=True,**kw): t={k:v for k,v in T2.items() if not(drop and k in FACE_KEYS)}; t.update(base_); return t
def both(d): return {k.replace('*',s):v for k,v in d.items() for s in('l','r')}
WHO=dict(
 bandit=dict(f=bandit,bulk=.55,cut=1.15,art='bd_',T=cast(both({'torso/torso-vshape-incr':.35,'head/head-oval':.4,'eyebrows/eyebrows-angle-down':.9,'eyebrows/eyebrows-trans-down':.6,'nose/nose-scale-depth-incr':.1,'eyes/*-eye-height2-decr':.55,'cheek/*-cheek-bones-incr':.6,'armslegs/*-upperarm-muscle-incr':.35,'armslegs/*-upperleg-muscle-incr':.3})),
  col=dict(skin=((.50,.215,.100),(.33,.120,.052)),leather=((.060,.030,.019),(.026,.013,.009)),vest=((.150,.088,.046),(.085,.048,.026)),trous=((.105,.066,.040),(.060,.037,.024)),coat=((.060,.044,.036),(.032,.023,.020)),red=((.25,.013,.018),(.15,.008,.013)),cloth=((.105,.034,.026),(.062,.020,.017)),patch=((.155,.075,.034),(.080,.036,.018)),hair=((.045,.022,.014),(.015,.008,.006)),iris=((.30,.17,.05),)*2)),
 pirate=dict(f=pirate,bulk=.60,cut=1.05,art='pi_',T=cast(both({'torso/torso-vshape-incr':.25,'head/head-rectangular':.6,'head/head-age-incr':.55,'head/head-fat-decr':.4,'chin/chin-width-incr':.5,'chin/chin-prominent-incr':.3,'eyebrows/eyebrows-trans-down':.35,'eyebrows/eyebrows-angle-down':.7,'nose/nose-hump-incr':.75,'nose/nose-scale-depth-incr':.35,'nose/nose-width1-incr':.25,'mouth/mouth-angles-down':.6,'cheek/*-cheek-bones-incr':.6,'cheek/*-cheek-inner-decr':.6,'eyes/*-eye-bag-incr':.4,'armslegs/*-upperarm-muscle-incr':.30,'armslegs/*-upperleg-muscle-incr':.3})),
  col=dict(skin=((.52,.235,.115),(.34,.135,.062)),leather=((.075,.034,.018),(.032,.015,.010)),vest=((.050,.052,.066),(.028,.029,.038)),shirt=((.62,.53,.38),(.47,.385,.265)),trous=((.062,.054,.054),(.036,.031,.032)),coat=((.060,.034,.036),(.032,.018,.021)),lining=((.240,.014,.018),(.140,.008,.012)),red=((.27,.015,.020),(.16,.009,.014)),felt=((.044,.036,.036),(.022,.018,.019)),hair=((.055,.038,.032),(.014,.010,.010)),iris=((.10,.16,.12),)*2)))
def artwork():
    def blank(f): Image.new('L',(64,64)).save(f)
    for p in('bd_','pi_'):
        for k in('tR','tL','tC','tT'): blank(p+k+'.png')
    A=tattoo.Art(1.0); X=.5   # bandit: thorned flames on the shoulder, notched band
    for sg in(-1,1):
        A.curve([(X+sg*.02,.50),(X+sg*.22,.60),(X+sg*.13,.80),(X+sg*.02,.93)],.050); A.curve([(X+sg*.07,.47),(X+sg*.34,.55),(X+sg*.26,.74),(X+sg*.22,.88)],.040); A.curve([(X+sg*.13,.62),(X+sg*.20,.70),(X+sg*.10,.76)],.030)
    A.curve([(X,.42),(X+.05,.58),(X-.05,.68),(X,.80)],.055)
    for i in range(12): u=.04+i*.084; A.stroke([(u,.255),(u+.042,.32),(u+.030,.355)],.034,(0,1))
    A.stroke([(.01,.245),(.99,.245)],.030,(0,0)); A.stroke([(.01,.195),(.99,.195)],.012,(0,0)); A.save('bd_tR.png'); A.save('bd_tL.png')
def build(who):
    w=WHO[who]; artwork(); COL.update(w['col']); hero2.ART=w['art']; reset(); hs=w.get('hs',1.0); C=make(w['bulk'],w['cut'],hs,w['T']); C.hscale=hs; M={k:mat(k) for k in IDS if k!='skin'}; M['skin']=skinmat(); [clothmat(M[k]) for k in CLOTHS]
    def solid(k,idn,c): m=mat(idn); b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*c,1); M[k]=m
    solid('pupil','iris',(.006,.006,.008)); metal(M); solid('iron2','bronze',(.085,.065,.045)); solid('trim2','trim',(.13,.030,.016)); solid('scar','skin',(.62,.30,.20)); C.M=M; C.sw=w['f'](C,M); return C
def main():
    who,out,what=sys.argv[1:4]; os.makedirs(out,exist_ok=True); C=build(who); sp=Springs(C)
    for i in range(90): pose(C,spec(idle(i/60)))
    place_sword(C,C.sw,edge=C.sword[1].cross(Vector((1,0,0)))); bpy.context.view_layer.update(); hc=C.G['head']@C.ec; w3=who
    def shot(n,sc,*a,**k): view(*a,**k); raw(f'{out}/{n}.exr'); json.dump(dict(scale=sc,R=np.array(bpy.context.scene.camera.matrix_world.to_3x3()).tolist()),open(f'{out}/{n}.json','w')); im=finish(out,n,'a'); im.save(f'{out}/{n}_a.png'); bg(im,f'{out}/{n}_a_bg.png')
    if 'g' in what: shot('garde_'+who,1.,W_PX/PPM,(W_PX,H_PX),(0,CX,CZ))
    if 'f' in what: shot('grand_'+who,1.7,WHO[who].get('grand',2.12),(1500,1500),(0,-.12,WHO[who].get('gz',.99)))
    if 'p' in what: shot('buste_'+who,2.0,WHO[who].get('buste',.74),(1300,1300),(hc.x,hc.y+.02,hc.z-.15),yaw=30)
    if 'e' in what: [setattr(o,'hide_render',o.parent!=C.sw) for o in bpy.data.objects if o.type=='MESH']; C.sw.matrix_world=Matrix.Rotation(math.radians(90),4,'Y'); bpy.context.view_layer.update(); shot('epee_'+who,1.5,1.24,(1500,420),(.33,0,0),yaw=90,elev=.10)

if __name__=='__main__': main()
