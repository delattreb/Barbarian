"""Opponents of the snowy pass: Le Barbare, Le Berserker. Same rig and moves as the hero.
python snow.py barbare|berserker OUTDIR VIEWS   (g game size, f large, p bust, e sword)"""
import foes; from foes import *
def fur(C,F,name,p,n,d,W,mt,L=.06,w=.0055,lift=.45,grav=.25,seg=5,seed=1,base=.55,jit=.20):
    """pointed tufts: roots p, normals n, flow d, one row of skin weights W per tuft"""
    g=np.random.default_rng(seed); k=len(p); un=lambda v:v/np.maximum(np.linalg.norm(v,axis=1,keepdims=True),1e-9)
    l=(L*g.uniform(.6,1.25,k))[:,None]; ww=w*g.uniform(.6,1.35,k); d=un(un(d)+n*lift*g.uniform(.4,1.5,k)[:,None]+g.normal(size=(k,3))*jit); x=p-n*.003; tn=g.random(k); V=[];T=[]
    for i in range(seg+1):
        t=i/seg; sd=un(np.cross(d,n)); up=np.cross(sd,d); r=(ww*((1-t**1.7)*(.75+.5*min(t*2,1))+.02))[:,None]
        V.append(np.stack([x+sd*r,x+up*r*.45,x-sd*r,x-up*r*.45],1)); T.append(np.repeat(np.clip(base*(1-t)+.55*tn-.05,0,1)[:,None],4,1)); d=un(d+np.array([0,0,-1.])*grav/seg*(1+t)); x=x+d*l/seg
    V=np.stack(V,1).reshape(-1,3); T=np.stack(T,1).ravel(); m=(seg+1)*4; b=(np.arange(k)[:,None]*m+np.arange(seg)[None]*4)[...,None]; F_=np.concatenate([np.concatenate([b+a,b+(a+1)%4,b+4+(a+1)%4,b+4+a],2) for a in range(4)],1).reshape(-1,4)
    return mesh(C,F,name,V,F_.tolist(),mt,np.repeat(np.asarray(W),m,0),col=T)
def coat(C,F,name,P,W,mt,k,closed=False,dens=None,seed=1,**kw):
    """pelt over a grid P(rows down the flow, columns): dark backing plus tufts"""
    n,m,_=P.shape; solid_(mesh(C,F,name+'b',P.reshape(-1,3),gridf(n,m,closed),C.M_['leather'],W,col=np.full(n*m,.95)),.004); g=np.random.default_rng(seed); ds=np.gradient(P,axis=0); da=(np.roll(P,-1,1)-np.roll(P,1,1))/2 if closed else np.gradient(P,axis=1); N=np.cross(da,ds); ar=np.linalg.norm(N,axis=2); N/=np.maximum(ar,1e-9)[...,None]
    c=P.reshape(-1,3).mean(0); N*=np.sign(((P-c)*N).sum()); pr=((ar+ar.mean()*.25)*(1+2.2*np.exp(-np.arange(n)/4.))[:,None] if not closed else ar).ravel(); i=g.choice(n*m,k,p=pr/pr.sum()); j=lambda a:a.reshape(-1,3)[i]; u=g.uniform(-.5,.5,(k,2)); fur(C,F,name,j(P)+j(ds)*u[:,:1]+j(da)*u[:,1:],j(N),j(ds),np.asarray(W)[i],mt,seed=seed,**kw)
def mantle(C,F,name,drop,mt,k,a0=0.,rad=(.165,.085),off=.022,flare=.05,keep=.35,n=44,m=120,seed=1,sh=.075,cloth=None,**kw):
    """pelt around the neck, over the shoulders, then hanging by drop(A); A=0 front, pi back; open by a0 on each side of the front"""
    nk=np.array(C.J['neck01____head']); a=np.linspace(a0,2*np.pi-a0,m); A,S=np.meshgrid(a,np.linspace(0,1,n)); D=np.array([drop(x if x<=np.pi else x-2*np.pi) for x in a])[None]; tot=.14+D; q=S*tot; q1=np.minimum(q/.14,1); q2=np.maximum(q-.14,0); R=rad[0]+rad[1]*np.sin(A)**2; r=.070+(R-.070)*np.sin(q1*np.pi/2)+flare*q2; Z=nk[2]+.050-sh*q1**1.6-q2; P=np.stack([nk[0]+np.sin(A)*r,nk[1]+.012-np.cos(A)*r,Z],-1)
    for _ in range(4):
        X=P.reshape(-1,3)
        for j in range(len(X)):
            h=F.bvh.find_nearest(Vector(X[j]),.16)
            if h[0] is None: continue
            w=np.array(h[1]); e=(X[j]-np.array(h[0]))@w
            if e<off: X[j]+=w*(off-e)
        P=nd.gaussian_filter(X.reshape(n,m,3),(1.4,1.4,0),mode='nearest')
    if cloth:   # plain cape: (fold depth, number of folds, tear)
        fd,nf,tear=cloth; w=np.sin(nf*A+1.2*np.sin(2*A+seed)+.8*S)+.35*np.sin(2.3*nf*A); nr=np.stack([np.sin(A),-np.cos(A),0*A],-1); P=P+nr*(fd*w*np.clip(q2/.25,0,1))[...,None]; P[...,2]+=tear*np.clip(D*3-.2,0,1)*(np.abs((A*nf*1.9/np.pi+.3*np.sin(5*A))%1-.5)*2-.4)*np.clip((S-.86)/.14,0,1); return solid_(mesh(C,F,name,P.reshape(-1,3),gridf(n,m),mt,still(F,P.reshape(-1,3),keep),col=np.clip(.42-.42*w*np.clip(q2/.12,.15,1),0,1).ravel()),.004)
    coat(C,F,name,P,still(F,P.reshape(-1,3),keep),mt,k,seed=seed,**kw); return P
def furcuff(C,F,name,A,B,t0,t1,off,mt,k,seed=1,**kw):
    N=48; P=np.array([tuple(p) for p in tube(F,A,B,t0,t1,off,10,N)]).reshape(11,N,3); coat(C,F,name,P,[F.near(Vector(p)) for p in P.reshape(-1,3)],mt,k,True,seed=seed,**kw)
def common(C,M,**kw):
    C.M_=M; F=base(C,M); J=C.J; hd=lambda n:J[n+'____head']; W=C.W; sh=lambda zz:Vector((0,(hd('spine04').y)*.6,zz)); face(C,F,M,**kw)
    legs=sum(W[k+s] for k in('upperleg01','lowerleg01') for s in('.L','.R')); return F,hd,W,sh,legs
def shorts(C,F,M,W,legs,hem,mt): garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(C.co[:,2]>hem-.05),lambda P:np.minimum(P[:,2]-hem-.018*np.abs(((np.arctan2(P[:,1],np.abs(P[:,0])-.12)*2.6)%1)-.5)*2,1.045-P[:,2]),lambda P,n:.007+.014*sides(P,n)*sm(1.0-P[:,2],0,.12),mt,smooth=8,wr=.007,fr=(13,13,8),seed=3)
def buckle(C,F,M,sh,z,r,out,spokes=8): e2=Vector((0,-1,0)); p=F.bvh.ray_cast(sh(z),e2)[0]; b,o=disc(p+e2*out,e2,r,spokes); [mesh(C,F,nm,*join(L),mt,'spine04') for nm,L,mt in(('bA',b,M['iron2']),('bB',o,M['bronze']))]
gs=lambda a,c,w:np.exp(-(((a-c+np.pi)%(2*np.pi)-np.pi)/w)**2)
# ------------------------------------------------------------------ Le Barbare
def barbare(C,M):
    F,hd,W,sh,legs=common(C,M,blen=1.15,brow=700); shorts(C,F,M,W,legs,.725,M['trous'])
    # layered hides, wide belt
    V1=skirt(C,F,'hide1',sh,1.0,lambda a:.735-.10*gs(a,np.pi,.8)-.05*gs(a,-1.5,.4),lambda a:True,M['coat'],3,flare=.26,out=.026,fold=.012,rag=.10,nf=12,na=360)
    V2=skirt(C,F,'hide2',sh,1.01,lambda a:.70-.13*gs(a,.05,.30)+.09*gs(a,1.2,.4)+.08*gs(a,-1.3,.4),lambda a:abs(a)<1.9,M['vest'],8,flare=.20,out=.040,fold=.010,rag=.075,nf=10,na=360)
    hang(C,F,'st0',*V2,-.55,.13,.24,M['strap'],off=.010); hang(C,F,'st1',*V2,.60,.12,.20,M['leather'],off=.010)
    shell(C,F,'belt',sh(1.090),sh(.995),0,1,.024,.010,M['leather'],8,72)
    for zz in(1.092,1.002): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.010),0,1,.0335,.005,M['trim'],1,72)
    buckle(C,F,M,sh,1.043,.044,.046)
    ringband(C,F,'bal',(-.01,hd('spine02').y,1.27),Vector((.66,0,-.75)).normalized(),Vector((0,-1,0)),.024,((.025,.013,.023,M['leather']),(.018,.015,.0255,M['strap'])))
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.26,.97,.004,.006,M['leather'],14,36); windings(C,F,'bb'+s,A,B,[(z,.055,.01*(-1)**i,i%2,.010,.0055) for i,z in enumerate((.29,.51,.73,.93))],M['trim'])
        leg_gear(C,F,M,s,sg,.20,False,[(z,.032,.018*(-1)**i,i%3,.017,.004) for i,z in enumerate((.36,.50,.64,.78,.93))]); K,N=hd('lowerleg01'+s),hd('foot'+s); furcuff(C,F,'fc'+s,K,N,.09,.27,.020,M['fur'],900,seed=7+sg,L=.075,w=.0060,lift=.35,grav=.35)
    # the great pelt: over the shoulders, down the back
    mantle(C,F,'pelt',lambda a:.045+.065*abs(math.sin(a))**2*(abs(a)>.6)+.50*float(sm(np.array(abs(a)),1.75,2.5)),M['fur'],11500,a0=.55,rad=(.150,.100),off=.030,flare=.12,keep=.42,seed=2,L=.100,w=.0056,lift=.36,grav=.30)
    hairdo(C,F,M,HL=(.24,.36),vol=.95,low=-.058); finish_body(C); return blades.forge(M,5)
# ------------------------------------------------------------------ Le Berserker
def berserker(C,M):
    F,hd,W,sh,legs=common(C,M,blen=2.3,bk=6200,brow=900); q=C.q; ax=np.abs(q[:,0]); H=W['head']>.5
    # war paint: black band over the eyes, claw marks down the cheeks
    a=C.body.data.attributes['stub']; v=np.empty(len(a.data),'f'); a.data.foreach_get('value',v); band=np.exp(-((q[:,2]-.003)/.018)**6)*(q[:,1]<.045)*(ax<.075); claw=sum(np.exp(-((ax-(.026+.012*i)-.10*(-q[:,2]-.03))/.0028)**2) for i in range(3))*sm(-q[:,2],.012,.02)*(1-sm(-q[:,2],.050,.062))*(q[:,1]<.06); v=np.maximum(v,np.clip(band+claw,0,1)*.93*H); a.data.foreach_set('value',v.astype('f'))
    shorts(C,F,M,W,legs,.70,M['trous'])
    skirt(C,F,'rag1',sh,1.0,lambda a:.66-.12*gs(a,np.pi,1.)-.06*gs(a,-1.4,.4),lambda a:True,M['coat'],5,flare=.30,out=.026,fold=.014,rag=.15,nf=14,na=360); V2=skirt(C,F,'rag2',sh,1.01,lambda a:.80-.12*gs(a,.0,.35),lambda a:abs(a)<2.2,M['vest'],11,flare=.24,out=.040,fold=.010,rag=.11,nf=13,na=360); hang(C,F,'st0',*V2,-.45,.13,.26,M['leather'],off=.010)
    shell(C,F,'sash0',sh(1.155),sh(1.075),0,1,lambda t,a:.014+.008*math.sin(math.pi*t)+.004*math.sin(t*17+1.7*math.sin(a+.6)),.006,M['cloth'],16,80); shell(C,F,'belt',sh(1.075),sh(1.005),0,1,.026,.010,M['leather'],6,72); shell(C,F,'btr',sh(1.046),sh(1.034),0,1,.036,.005,M['trim'],1,72); buckle(C,F,M,sh,1.040,.036,.048,6)
    ringband(C,F,'bal',(.02,hd('spine02').y,1.25),Vector((-.66,0,-.75)).normalized(),Vector((0,-1,0)),.018,((.019,.013,.022,M['leather']),))
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.40,.97,.004,.006,M['leather'],14,36); windings(C,F,'bb'+s,A,B,[(z,.060,.02*(-1)**i,i%2,.010,.005) for i,z in enumerate((.56,.72,.92))],M['wrap']); furcuff(C,F,'fa'+s,A,B,.20,.46,.012,M['fur2'],700,seed=3+sg,L=.060,w=.0055,lift=.45,grav=.1)
        leg_gear(C,F,M,s,sg,.18,False,[(z,.040,.03*(-1)**i,i%3,.019,.0045) for i,z in enumerate((.38,.54,.70,.90))]); K,N=hd('lowerleg01'+s),hd('foot'+s); furcuff(C,F,'fc'+s,K,N,.06,.32,.022,M['fur2'],1200,seed=9+sg,L=.080,w=.0060,lift=.45,grav=.35)
    # grey collar with two lapels
    mantle(C,F,'collar',lambda a:.03+.07*abs(math.sin(a))**2+.05*float(sm(np.array(abs(a)),2.,2.8))+.15*math.exp(-((abs(a)-.42)/.22)**2),M['fur'],8000,a0=.30,rad=(.140,.085),off=.024,flare=.02,keep=.35,seed=4,L=.080,w=.0050,lift=.46,grav=.26)
    hairdo(C,F,M,HL=(.24,.40),vol=1.25,low=-.058); finish_body(C); return blades.forge(M,6)
LEAN={}
WHO.update(
 barbare=dict(f=barbare,bulk=1.05,cut=1.1,art='ba_',T=cast(both({'torso/torso-vshape-incr':.55,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':1.,'stomach/stomach-tone-incr':1.,'head/head-square':.45,'head/head-fat-decr':.5,'chin/chin-width-incr':.7,'chin/chin-prominent-incr':.5,'chin/chin-bones-incr':.6,'eyebrows/eyebrows-trans-down':.5,'eyebrows/eyebrows-angle-down':.7,'nose/nose-scale-depth-incr':.2,'nose/nose-width1-incr':.2,'mouth/mouth-angles-down':.5,'neck/neck-scale-horiz-incr':.6,'cheek/*-cheek-bones-incr':.7,'eyes/*-eye-height2-decr':.35,'armslegs/*-upperarm-muscle-incr':.7,'armslegs/*-upperarm-shoulder-muscle-incr':.9,'armslegs/*-upperleg-muscle-incr':.9,'armslegs/*-lowerarm-muscle-incr':.9})),
  col=dict(skin=((.60,.270,.135),(.41,.155,.072)),leather=((.066,.032,.018),(.030,.014,.009)),vest=((.260,.150,.070),(.150,.080,.036)),trous=((.120,.066,.036),(.066,.035,.020)),coat=((.150,.086,.044),(.085,.046,.024)),fur=((.46,.385,.300),(.090,.062,.046)),hair=((.62,.360,.110),(.165,.080,.024)),iris=((.14,.28,.40),)*2)),
 berserker=dict(f=berserker,bulk=.92,cut=1.25,art='be_',T=cast(both({'torso/torso-vshape-incr':.45,'torso/torso-muscle-dorsi-incr':.9,'torso/torso-muscle-pectoral-incr':.8,'stomach/stomach-tone-incr':1.,'head/head-rectangular':.5,'head/head-age-incr':.35,'head/head-fat-decr':.8,'chin/chin-prominent-incr':.3,'eyebrows/eyebrows-trans-down':.7,'eyebrows/eyebrows-angle-down':1.,'nose/nose-hump-incr':.4,'nose/nose-width1-incr':.4,'mouth/mouth-angles-down':.7,'cheek/*-cheek-bones-incr':.8,'cheek/*-cheek-inner-decr':.7,'armslegs/*-upperarm-muscle-incr':.55,'armslegs/*-upperarm-shoulder-muscle-incr':.7,'armslegs/*-upperleg-muscle-incr':.6,'armslegs/*-lowerarm-muscle-incr':.9})),
  col=dict(skin=((.50,.215,.105),(.33,.120,.055)),leather=((.052,.028,.020),(.024,.013,.010)),vest=((.060,.038,.028),(.034,.022,.017)),trous=((.070,.048,.036),(.040,.027,.021)),coat=((.066,.044,.032),(.036,.024,.018)),cloth=((.062,.080,.110),(.036,.046,.066)),fur=((.40,.40,.41),(.060,.058,.066)),hair=((.050,.040,.040),(.010,.008,.009)),iris=((.42,.34,.16),)*2)))
def art():
    for p in('ba_','be_'):
        for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save(p+k+'.png')
    A=tattoo.Art(1.0)   # barbarian: ring of blades on the shoulder, plaited band
    for k in range(6): a=math.radians(k*60+15); A.curve([(.5+.05*math.cos(a),.66+.05*math.sin(a)),(.5+.14*math.cos(a+.5),.66+.14*math.sin(a+.5)),(.5+.21*math.cos(a+.1),.66+.21*math.sin(a+.1))],.050)
    u=np.linspace(.02,.98,160)
    for ph in(0,math.pi): A.stroke(np.stack([u,.28+.032*np.sin(u*42+ph)],1),.020,(0,0))
    A.stroke([(.02,.225),(.98,.225)],.016,(0,0)); A.stroke([(.02,.335),(.98,.335)],.016,(0,0)); A.save('ba_tR.png'); A.save('ba_tL.png')
    A=tattoo.Art(1.0)   # berserker: jagged claws around the arm
    for i in range(5): x=.12+i*.19; A.curve([(x-.06,.92),(x+.10,.76),(x-.02,.62),(x+.06,.42)],.060); A.curve([(x+.03,.82),(x+.12,.70),(x+.07,.58)],.032)
    for i in range(10): x=.05+i*.1; A.stroke([(x-.05,.24),(x,.33),(x+.05,.24)],.026,(0,0))
    A.save('be_tR.png'); A.save('be_tL.png'); A=tattoo.Art(1.9)
    for i in range(3): A.curve([(.98,1.62-.26*i),(.66,1.52-.26*i),(.42,1.26-.25*i),(.16,1.22-.25*i)],.105)
    A.save('be_tC.png')
def artwork2(): art()
foes.artwork=artwork2
IDS_=IDS
if 'fur2' not in IDS: IDS.append('fur2')
COL['fur2']=((.24,.155,.095),(.045,.028,.020))
_mat=foes.mat
def mat2(k):
    if k!='fur2': return _mat(k)
    save=COL['fur']; COL['fur']=COL['fur2']; m=_mat('fur'); COL['fur']=save; return m
foes.mat=mat2
if __name__=='__main__': foes.main()
