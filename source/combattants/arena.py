"""Opponents of the underground arena: Le Gladiateur, Le Legionnaire. python arena.py gladiateur|legionnaire OUTDIR VIEWS"""
import snow,temple; from temple import *
def redfur(c1,c2):
    save=COL['fur']; COL['fur']=(c1,c2); m=snow._mat('fur'); COL['fur']=save; return m
def helmet(C,F,M,keep,mt,off=.013,crest=(-58,118,.085,.020),fin=.012,brow=78,nk=(98,120,.045)):
    """keep(T,PH) in degrees, PH=0 in front; crest: from, to, height, extra height at the back"""
    ec=np.array(C.ec); c=Vector((0,ec[1]+.088,ec[2])); n,m=112,216; T0=np.radians(np.linspace(0,146,n)); a=np.linspace(-np.pi,np.pi,m,endpoint=False); T,A=np.meshgrid(T0,a,indexing='ij'); R=np.minimum(headmap(C,F,c,T,A),.142); R=np.concatenate([R[:,-30:],R,R[:,:30]],1); R=nd.gaussian_filter(nd.grey_dilation(R,size=(9,17),mode='nearest'),(5,7),mode='nearest')[:,30:-30]+off
    Td,Ad=np.degrees(T),np.abs(np.degrees(A)); back=sm(Ad,88,112); R=np.where(Td>nk[0],np.minimum(R,.128*back+9*(1-back)),R)+back*nk[2]*np.clip((Td-nk[0])/(nk[1]-nk[0]),0,1)**1.4; P=sph(c,T,A,R); k=keep(Td,Ad); kf=k&np.roll(k,-1,1); kf=kf[:-1]&kf[1:]
    lab,cnt=nd.label(kf); used=np.unique([v for i,j in zip(*np.nonzero(kf)) for v in(i*m+j,i*m+(j+1)%m,(i+1)*m+j,(i+1)*m+(j+1)%m)]); re=-np.ones(n*m,int); re[used]=range(len(used)); fs=[tuple(int(re[v]) for v in(i*m+j,i*m+(j+1)%m,(i+1)*m+(j+1)%m,(i+1)*m+j)) for i,j in zip(*np.nonzero(kf))]; X=P.reshape(-1,3)[used]
    cn={}
    for f in fs:
        for u,v in zip(f,f[1:]+f[:1]): q=(min(u,v),max(u,v)); cn[q]=cn.get(q,0)+1
    loop={}
    for (u,v),w in cn.items():
        if w==1: loop.setdefault(u,[]).append(v); loop.setdefault(v,[]).append(u)
    bd=[u for u in loop if len(loop[u])==2]   # soften the stair steps of the cut
    for _ in range(6): Y=X.copy(); Y[bd]=X[bd]*.4+.3*np.array([X[loop[u][0]]+X[loop[u][1]] for u in bd]); X=Y
    N=X-np.array(c); N/=np.linalg.norm(N,axis=1,keepdims=True); solid_(mesh(C,F,'helm',X,fs,mt,'head',col=np.full(len(X),.5)),.006); W=np.tile(const(F,head=1.),(len(X),1)); piping(C,F,'hpip',dict(P=X,n=N,W=W,loop=loop),.0042,M['bronze'],.000)
    ring=lambda t,lo,hi,o:[tuple(np.array(c)+(P[int(t/146*(n-1)),int((x+180)/360*m)%m]-np.array(c))*(1+o)) for x in np.linspace(lo,hi,70)]
    v,f=tubepath(ring(brow-6,-112,112,.045),.0075*np.sin(np.linspace(.35,np.pi-.35,70))**.5,9); mesh(C,F,'brow_',v,f,M['bronze'],'head')
    # riveted ear bosses
    q=[]
    for x in(-88,88): p=np.array(ring(88,x,x+1,.03)[0]); q.append(dome(p,p-np.array(c),.013,.55,16,6))
    v,f=join(q); mesh(C,F,'boss',v,f,M['bronze'],'head')
    # crest: metal ridge, then a fan of bristles
    th=np.radians(np.linspace(crest[0],crest[1],90)); sR=lambda t:float(np.interp(abs(t),T0,R[:,m//2] if t<0 else R[:,0])); dr=lambda t:np.array([0,math.sin(t),math.cos(t)]); rid=[np.array(c)+dr(t)*(sR(t)+fin) for t in th]; v,f=tubepath(rid,.0135,10,flat=.8,up=(1,0,0)); mesh(C,F,'fin',v,f,M['bronze'],'head')
    for s in(-1,1): v,f=tubepath([p+np.array([s*.013,0,0]) for p in rid],.0045,7,up=(1,0,0)); mesh(C,F,'fin%d'%s,v,f,M['iron2'],'head')
    g=np.random.default_rng(5); k=3400; t=np.radians(g.uniform(crest[0]+3,crest[1]-3,k)); sx=g.uniform(-1,1,k); u=(np.degrees(t)-crest[0])/(crest[1]-crest[0]); p=np.stack([np.array(c)+dr(q)*(sR(q)+fin+.004) for q in t]); p[:,0]+=sx*.010; d=np.stack([dr(q) for q in t]); d[:,0]+=sx*.10
    prof=(crest[2]+crest[3]*u)*np.minimum(1,.55+u*5)*np.minimum(1,.6+(1-u)*4); B=np.array([0,16]); 
    for b0,b1 in((0,.25),(.25,.5),(.5,.75),(.75,1.01)):
        i=(u>=b0)&(u<b1); fur(C,F,'crest%.2f'%b0,p[i],np.stack([np.sign(sx[i])+.01,0*sx[i],0*sx[i]],1),d[i],np.tile(const(F,head=1.),(i.sum(),1)),M['crest'],L=float(prof[i].mean())*1.08,w=.0040,lift=.03,grav=.06,jit=.045,seed=int(b0*100)+3,base=.45)
def greaves(C,F,M,hd,s,sg):
    K,N=hd('lowerleg01'+s),hd('foot'+s); leg_gear(C,F,M,s,sg,.14,False,[(z,.030,.0,0,.022,.004) for z in(.24,.80)])
    patch(C,F,'gr'+s,K,N,.13,.93,1.75,.020,M['iron'],'lowerleg01'+s,nt=26,na=30,bulge=.007,shape=lambda t:1.-.22*math.sin(math.pi*t)); patch(C,F,'grr'+s,K,N,.20,.88,.16,.031,M['bronze'],'lowerleg01'+s,nt=20,na=6,shape=lambda t:.5+.6*(1-t)); patch(C,F,'kn'+s,K,N,-.10,.17,1.05,.030,M['iron'],'lowerleg01'+s,nt=18,na=22,bulge=.010,shape=lambda t:.30+.95*math.sin(math.pi*min(1,.12+t*.80))**.8)
def vambrace(C,F,M,hd,s,a=.24):
    A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,a,.97,lambda t,x:.007+.006*(1-t)**2,.005,M['iron'],18,44); windings(C,F,'bb'+s,A,B,[(a+.01,.045,0,0,.014,.005),(.58,.030,0,0,.010,.004),(.95,.045,0,0,.009,.005)],M['bronze']); windings(C,F,'bs'+s,A,B,[(z,.050,.0,0,.0095,.0035) for z in(.42,.76)],M['strap'])
# ------------------------------------------------------------------ Le Gladiateur
def gladiateur(C,M):
    M['crest']=redfur((.50,.030,.028),(.13,.008,.012)); F,hd,W,sh,legs=common(C,M,blen=.6,bk=3500,brow=700); shorts(C,F,M,W,legs,.80,M['trous']); e2=Vector((0,-1,0))
    V1=skirt(C,F,'back',sh,1.0,lambda a:.72-.26*gs(a,np.pi,.75),lambda a:a<-.78 or a>1.75,M['cloth'],3,flare=.30,out=.026,fold=.014,rag=.09,nf=12,na=360)
    V2=skirt(C,F,'front',sh,1.01,lambda a:.52+.20*sm(np.abs(a),.35,1.0),lambda a:-.88<a<.52,M['cloth'],8,flare=.20,out=.040,fold=.012,rag=.08,nf=13,na=360)
    for i,(a,l) in enumerate(((-1.45,.20),(-1.08,.23),(-.70,.20))): hang(C,F,'st%d'%i,*(V2 if abs(a)<.8 else V1),a,.21,l,M['leather'],off=.013)
    shell(C,F,'belt',sh(1.100),sh(.998),0,1,lambda t,a:.024+.006*math.cos(a)**2,.010,M['leather'],8,72)
    for zz in(1.103,1.006): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.011),0,1,.037,.005,M['bronze'],1,72)
    v,f=join([dome(h[0]+h[1]*.036,h[1],.0085,.6) for h in (F.bvh.ray_cast(sh(1.05)+Vector((math.sin(a),-math.cos(a),0))*.4,-Vector((math.sin(a),-math.cos(a),0))) for a in np.arange(.45,2*np.pi-.4,.27)) if h[0]]); mesh(C,F,'stud',v,f,M['bronze'],'spine04')
    buckle(C,F,M,sh,1.050,.046,.052,6)
    ringband(C,F,'bal',(.0,hd('spine02').y,1.28),Vector((.68,0,-.73)).normalized(),e2,.022,((.023,.013,.022,M['leather']),(.017,.015,.0245,M['strap'])))
    pauldron(C,F,M,'.R',-1); pauldron2(C,F,M)
    for s,sg in(('.R',-1),('.L',1)):
        vambrace(C,F,M,hd,s); greaves(C,F,M,hd,s,sg); A,B=hd('upperarm01'+s),hd('lowerarm01'+s); windings(C,F,'ab'+s,A,B,[(.70,.12,.0,0,.004,.005)],M['strap']); windings(C,F,'ab2'+s,A,B,[(z,.022,.0,0,.006,.005) for z in(.64,.76)],M['trim'])
    def keep(T,A):   # closed face: eye slit, nose guard, mouth slot
        low=np.interp(A,[0,10,45,80,100,180],[131,134,136,118,116,118]); eye=(T>79)&(T<100-.10*A)&(A<56)&(A>4.5+np.maximum(0,(92-T))*.25*0); slot=(A<np.interp(T,[100,112,113,140],[0,0,7,11]))&(T>108); ear=(A>82)&(A<97)&(T>97)&(T<200); return (T<=low)&~eye&~slot&~ear
    helmet(C,F,M,keep,M['iron'],off=.016,crest=(-52,112,.080,.030)); finish_body(C); return blades.forge(M,9)
def pauldron2(C,F,M):
    """small leather and bronze cap on the far shoulder"""
    A,B=C.J['upperarm01.L____head'],C.J['lowerarm01.L____head']; shell(C,F,'cap2',A,B,.02,.34,lambda t,a:.012+.010*t,.006,M['leather'],10,40); windings(C,F,'cap2r',A,B,[(.33,.05,0,0,.024,.005)],M['bronze'])
# ------------------------------------------------------------------ Le Legionnaire
def legionnaire(C,M):
    M['crest']=redfur((.50,.030,.028),(.13,.008,.012)); F,hd,W,sh,legs=common(C,M,beard=False,brow=700); co=C.co; head=W['head']+W['neck03']+W['neck02']; arm=armw(W); e2=Vector((0,-1,0)); shorts(C,F,M,W,legs,.80,M['trous'])
    # muscled cuirass, red sleeves under it
    for s in('.R','.L'):
        A,B=hd('upperarm01'+s),hd('lowerarm01'+s); shell(C,F,'slv'+s,A,B,.10,.62,lambda t,a:.010+.016*t+.004*math.sin(5*a+t*3),.004,M['cloth'],12,48)
    V=garment(C,F,'cuir',(arm<.60)&(head<.5)&(co[:,2]>.98),lambda P:np.minimum.reduce([P[:,2]-1.045,.168-np.abs(P[:,0])+.25*np.maximum(1.36-P[:,2],0),1.425-P[:,2]]),.016,M['iron'],smooth=2,wr=.0,seed=5,th=.005); piping(C,F,'cpip',V,.0055,M['bronze'],.002)
    V1=skirt(C,F,'tun',sh,1.0,lambda a:.70+0*a,lambda a:True,M['cloth'],3,flare=.30,out=.026,fold=.012,rag=.014,nf=13,na=360)
    for i,a in enumerate(np.arange(-2.7,2.75,.30)): hang(C,F,'pt%d'%i,*V1,a,.235,.235,M['iron'],off=.026)
    shell(C,F,'belt',sh(1.092),sh(1.008),0,1,.032,.009,M['leather'],8,72)
    for zz in(1.095,1.016): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.010),0,1,.041,.005,M['bronze'],1,72)
    buckle(C,F,M,sh,1.050,.042,.055,8)
    ringband(C,F,'bal',(.02,hd('spine02').y,1.27),Vector((-.66,0,-.75)).normalized(),e2,.021,((.022,.023,.031,M['leather']),(.016,.025,.0335,M['strap'])))
    for s,sg in(('.R',-1),('.L',1)): pauldron(C,F,M,s,sg,True); vambrace(C,F,M,hd,s); greaves(C,F,M,hd,s,sg)
    mantle(C,F,'cape',lambda a:.02+.86*float(sm(np.array(abs(a)),1.6,2.35)),M['cloth'],0,a0=.95,rad=(.150,.075),off=.050,flare=.30,keep=.10,n=70,m=150,seed=2,cloth=(.022,9,.07))
    cape_ring(C,F,'cowl',-.085,.160,M['cloth'],0,.052,.060,fold=.013,nf=3,seed=2,z0=.034,cap=-.006)
    def keep(T,A):   # open face, hinged cheek guards, flared neck guard
        front=np.interp(T,[78,88,100,112,124,136],[62,52,40,44,33,27]); cheek=(A>front)&(A<82)&(T<np.interp(A,[25,45,82],[139,137,112])); back=(A>=94)&(T<120); return (T<=78)|cheek|back|((A>=80)&(T<94))
    helmet(C,F,M,keep,M['iron'],off=.014,crest=(-60,128,.092,.040),fin=.022); finish_body(C); return blades.forge(M,10)
WHO.update(
 gladiateur=dict(f=gladiateur,bulk=.98,cut=1.35,art='gl_',T=cast(both({'torso/torso-vshape-incr':.55,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':1.,'stomach/stomach-tone-incr':1.,'head/head-square':.4,'chin/chin-width-incr':.4,'eyebrows/eyebrows-angle-down':.8,'eyebrows/eyebrows-trans-down':.4,'mouth/mouth-angles-down':.5,'neck/neck-scale-horiz-incr':.5,**muscle(.6,.9,.85)})),
  col=dict(skin=((.55,.235,.105),(.37,.132,.056)),leather=((.062,.030,.018),(.027,.013,.009)),trous=((.070,.040,.026),(.040,.023,.016)),iron=((.135,.140,.155),(.055,.058,.070)),cloth=((.30,.017,.020),(.18,.010,.014)),hair=((.050,.030,.020),(.015,.009,.007)),iris=((.20,.14,.07),)*2)),
 legionnaire=dict(f=legionnaire,bulk=.85,cut=1.15,art='le_',T=cast(both({'torso/torso-vshape-incr':.4,'torso/torso-muscle-pectoral-incr':.9,'stomach/stomach-tone-incr':1.,'head/head-rectangular':.4,'head/head-fat-decr':.6,'chin/chin-width-incr':.5,'chin/chin-prominent-incr':.4,'eyebrows/eyebrows-angle-down':.8,'eyebrows/eyebrows-trans-down':.5,'nose/nose-greek-incr':.5,'nose/nose-scale-depth-incr':.25,'mouth/mouth-angles-down':.5,'cheek/*-cheek-bones-incr':.6,**muscle(.45,.6,.6)})),
  col=dict(skin=((.57,.250,.120),(.39,.142,.064)),leather=((.062,.030,.018),(.027,.013,.009)),trous=((.070,.040,.026),(.040,.023,.016)),iron=((.135,.140,.155),(.055,.058,.070)),cloth=((.29,.016,.020),(.17,.010,.014)),hair=((.060,.034,.020),(.018,.010,.007)),iris=((.12,.17,.20),)*2)))
def artA():
    for p in('gl_','le_'):
        for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save(p+k+'.png')
foes.artwork=artA
if __name__=='__main__': foes.main()
