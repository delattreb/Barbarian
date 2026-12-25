"""Opponents of the throne room: Le Mercenaire, Le Noble Dechu. python throne.py mercenaire|noble OUTDIR VIEWS"""
import arena; from arena import *
def hood(C,F,M,mt,rim,seed=0.):
    ec=np.array(C.ec); c=Vector((0,ec[1]+.088,ec[2]-.004)); n,m=50,110; u=np.linspace(0,1,n); T0=u*np.radians(130); vv=np.linspace(0,1,m); op=np.radians(60)*sm(T0,np.radians(34),np.radians(84)); T,V_=np.meshgrid(T0,vv,indexing='ij'); O=op[:,None]; PH=O+(2*np.pi-2*O)*V_; R=np.maximum(nd.gaussian_filter(np.minimum(headmap(C,F,c,T,PH),.15),(2.5,2.5),mode='nearest'),.100); dg=np.minimum(V_,1-V_); edge=np.exp(-(dg/.05)**2)*sm(T,np.radians(30),np.radians(60)); back=np.maximum(-np.cos(PH),0)*np.sin(T); w=np.sin(dg*38*(.6+.4*sm(T,.3,1.6))+2.4*np.sin(T*2.1+seed)+.9*np.sin(PH*3+seed))*np.exp(-dg*2.0)
    R=R+.024+.024*edge+.060*back*np.exp(-((T-1.0)/.55)**2)+.030*sm(T,1.5,2.2)+.0080*w*sm(T,.25,.9)+.022*np.exp(-((T-.85)/.35)**2)*np.maximum(np.cos(PH),0); P=sph(c,T,PH,R); solid_(mesh(C,F,'hood',P.reshape(-1,3),gridf(n,m),mt,'head',col=np.clip(.38-.50*w-.2*edge,0,1).ravel()),.006); i0=int(n*.40); e=np.concatenate([P[:i0-1:-1,0],P[i0:,-1]]); v,f=tubepath(nd.gaussian_filter1d(e,1,axis=0),.0052,7); mesh(C,F,'hrim',v,f,rim,'head')
def hem(C,F,name,V,Ws,na,cols,mt,r,inset=0,off=.004):
    """braid along the hem and the open edges of a skirt; cols: ordered column indices"""
    nt=len(V)//na-1; P=V.reshape(nt+1,na,3); W=Ws.reshape(nt+1,na,-1); i1=nt-inset; a,b=cols[inset*1],cols[-1-inset*1]; ij=[(i,a) for i in range(1,i1)]+[(i1,j) for j in cols[inset:len(cols)-inset]]+[(i,b) for i in range(i1-1,0,-1)]; cen=P.mean(1); X=np.array([P[i,j]+(lambda d:d/np.linalg.norm(d)*off)((P[i,j]-cen[i])*[1,1,0]) for i,j in ij]); X=nd.gaussian_filter1d(X,1.0,axis=0,mode='nearest'); v,f=tubepath(X,r,6); mesh(C,F,name,v,f,mt,np.repeat(np.array([W[i,j] for i,j in ij]),6,0))
# ------------------------------------------------------------------ Le Mercenaire
def mercenaire(C,M):
    F,hd,W,sh,legs=common(C,M,blen=.95,brow=800); co=C.co; head=W['head']+W['neck03']+W['neck02']; arm=armw(W); e2=Vector((0,-1,0))
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.33),lambda P:np.minimum(P[:,2]-.375,1.05-P[:,2]),lambda P,n:.006+((.010+.022*np.exp(-((P[:,2]-.66)/.15)**2)+.016*np.exp(-((P[:,2]-.50)/.05)**2))*sides(P,n))*sm(P[:,2],.42,.485),M['trous'],smooth=9,wr=.008,fr=(11,11,7),seed=8)
    for s in('.R','.L'): A,B=hd('upperarm01'+s),hd('lowerarm01'+s); shell(C,F,'slv'+s,A,B,.05,.80,lambda t,a:.010+.012*t+.004*math.sin(t*17+1.5*math.sin(a)),.004,M['coat'],20,48)
    V=garment(C,F,'vest',(arm<.60)&(head<.5)&(co[:,2]>.98),lambda P:np.minimum.reduce([P[:,2]-1.0,.176-np.abs(P[:,0])+.2*np.maximum(1.36-P[:,2],0),1.475-P[:,2]]),.014,M['vest'],smooth=5,wr=.004,fr=(12,12,9),seed=6); piping(C,F,'vpip',V,.0045,M['trim'])
    # layered leather plates on the belly, crossed straps
    for i,z in enumerate((1.245,1.195,1.145)): shell(C,F,'lam%d'%i,sh(z),sh(z-.062),0,1,lambda t,a:.018+.007*t,.006,M['leather'],5,72,lim=.20); shell(C,F,'lamr%d'%i,sh(z-.054),sh(z-.062),0,1,.030,.0035,M['trim'],1,72,lim=.20)
    ringband(C,F,'bal',(.02,hd('spine02').y,1.27),Vector((-.66,0,-.75)).normalized(),e2,.021,((.022,.034,.042,M['leather']),(.016,.036,.0445,M['strap'])),(.30,.049),M); ringband(C,F,'bal2',(-.02,hd('spine02').y,1.25),Vector((.70,0,-.71)).normalized(),e2,.015,((.016,.030,.038,M['leather']),))
    V1=skirt(C,F,'tails',sh,1.0,lambda a:.66-.08*gs(a,np.pi,1.),lambda a:abs(a)>.45,M['coat'],3,flare=.26,out=.032,fold=.011,rag=.06,nf=12,na=360); V2=skirt(C,F,'tab',sh,1.01,lambda a:.76-.08*gs(a,0,.25),lambda a:abs(a)<1.0,M['vest'],9,flare=.20,out=.042,fold=.007,rag=.03,nf=11,na=360)
    for i,(a,l) in enumerate(((-1.7,.24),(-1.35,.27),(-.95,.24))): hang(C,F,'st%d'%i,*V1,a,.20,l,M['leather'],off=.013)
    shell(C,F,'belt',sh(1.085),sh(1.005),0,1,.032,.010,M['leather'],8,72)
    for zz in(1.088,1.012): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.009),0,1,.041,.005,M['trim'],1,72)
    buckle(C,F,M,sh,1.045,.038,.055,6)
    d=Vector((math.sin(-.75),-math.cos(-.75),0)); q=F.bvh.ray_cast(sh(.965),d)[0]+d*.072; ro=Matrix.Rotation(-.75,3,'Z'); ball(C,F,'pouch',q,.042,M['patch'],'root',(1,.62,1.05),ro); ball(C,F,'flap',q+Vector((0,0,.016)),.044,M['leather'],'root',(1.02,.70,.62),ro); ball(C,F,'pbtn',q+d*.032+Vector((0,0,-.006)),.006,M['bronze'],'root')
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.16,.97,.006,.007,M['leather'],16,40); windings(C,F,'bb'+s,A,B,[(z,.042,.0,0,.014,.005) for z in(.19,.38,.57,.76,.94)],M['trim'])
        leg_gear(C,F,M,s,sg,.10,True,[(z,.036,.012*(-1)**i,i%3,.018,.004) for i,z in enumerate((.44,.60,.76,.92))]); K,N=hd('lowerleg01'+s),hd('foot'+s); patch(C,F,'kn'+s,K,N,-.09,.17,1.0,.044,M['leather'],'lowerleg01'+s,nt=18,na=22,bulge=.008,shape=lambda t:.35+.85*math.sin(math.pi*min(1,.12+t*.80))**.8)
    mantle(C,F,'cape',lambda a:.03+.10*math.sin(a)**2*(abs(a)<1.7)+.90*float(sm(np.array(abs(a)),1.60,2.30)),M['cloth'],0,a0=1.15,rad=(.155,.095),off=.030,flare=.30,keep=.22,n=70,m=150,seed=5,cloth=(.026,5,.09))
    cape_ring(C,F,'cowl2',-.120,.185,M['cloth'],0,.052,.075,fold=.011,nf=2.8,seed=4,z0=.030,cap=-.004); cape_ring(C,F,'cowl',-.050,.128,M['cloth'],1,.058,.045,fold=.010,nf=2.2,seed=1,z0=.040,cap=-.010)
    hood(C,F,M,M['felt'],M['trim2']); finish_body(C); return blades.forge(M,11)
# ------------------------------------------------------------------ Le Noble Dechu
def noble(C,M):
    F=base(C,M); C.M_=M; J=C.J; hd=lambda n:J[n+'____head']; W=C.W; co=C.co; sh=lambda zz:Vector((0,(hd('spine04').y)*.6,zz)); q=C.q; ax=np.abs(q[:,0]); goat=1-sm(ax,.026,.036); C.beard=C.beard*goat; a=C.body.data.attributes['stub']; v=np.empty(len(a.data),'f'); a.data.foreach_get('value',v); keep_=np.where((q[:,2]<-.030)&(W['head']+W['neck03']>.4),.25+.75*goat,1.); a.data.foreach_set('value',(v*keep_).astype('f')); face(C,F,M,blen=1.0,bk=3200,brow=900)
    legs=sum(W[k+s] for k in('upperleg01','lowerleg01') for s in('.L','.R')); head=W['head']+W['neck03']+W['neck02']; arm=armw(W); e2=Vector((0,-1,0))
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.33),lambda P:np.minimum(P[:,2]-.375,1.05-P[:,2]),lambda P,n:.005+.004*sides(P,n)*sm(P[:,2],.42,.485),M['trous'],smooth=4,wr=.006,fr=(12,12,7),seed=8)
    V=garment(C,F,'vest',(arm<.60)&(head<.5)&(co[:,2]>.98),lambda P:np.minimum.reduce([P[:,2]-.995,.170-np.abs(P[:,0])+.2*np.maximum(1.36-P[:,2],0),1.46-P[:,2]]),.009,M['vest'],smooth=5,wr=.003,fr=(12,12,9),seed=6)
    R=[]
    for z in np.arange(1.10,1.40,.043): h=F.bvh.ray_cast(Vector((.0,-.6,z)),Vector((0,1,0))); R.append(dome(h[0]+h[1]*.014,h[1],.0085,.6))
    mesh(C,F,'btn',*join(R),M['bronze'])
    # long embroidered coat: body and sleeves, then the skirts
    def fore(P):
        t=np.zeros(len(P))
        for s,sg in(('.R',-1),('.L',1)): A,B=np.array(hd('lowerarm01'+s)),np.array(hd('wrist'+s)); d=B-A; l=np.linalg.norm(d); t=np.where(np.sign(P[:,0])==sg,(P-A)@d/l/l,t)
        return t
    gc=lambda P:np.where(np.abs(P[:,0])>.19,(.42-fore(P))*.25,np.minimum.reduce([P[:,2]-1.0,np.where(P[:,1]<0,np.abs(P[:,0])-.048-.22*np.maximum(P[:,2]-1.22,0),.05),1.485-P[:,2]]))
    V=garment(C,F,'coatT',(W['wrist.L']+W['wrist.R']<.3)&(head<.5)&(co[:,2]>.90)&((arm>.5)|(co[:,2]>.98)),gc,lambda P,n:np.where(np.abs(P[:,0])>.17,.016+.012*np.clip(fore(P)+.4,0,1),.020),M['coat'],smooth=8,wr=.007,fr=(11,11,8),seed=4); piping(C,F,'cpip',V,.0055,M['bronze'])
    na=420; BU=.20*gs(2*np.pi*np.arange(na)/na,.72,.42); BO=BU*.17; K=skirt(C,F,'coatS',sh,1.03,lambda a:.33-.05*gs(a,np.pi,.8),lambda a:abs(a)>.36,M['coat'],6,flare=.33+BU,out=.052+BO,fold=.014,rag=.030,nf=9,na=na,nt=34,legs=.60); skirt(C,F,'coatI',sh,1.02,lambda a:.35-.05*gs(a,np.pi,.8),lambda a:abs(a)>.38,M['lining'],6,flare=.32+BU,out=.044+BO,fold=.014,rag=.030,nf=9,na=na,legs=.60)
    cols=[j for j in range(na) if .372<(2*np.pi*j/na)<2*np.pi-.372]; hem(C,F,'br0',*K,cols,M['bronze'],.0055); hem(C,F,'br1',*K,cols,M['bronze'],.0030,inset=2); hem(C,F,'br2',*K,cols,M['bronze'],.0030,inset=4)
    # embroidered lozenges between the braids
    Vk,Wk,_=K; nt=len(Vk)//na-1; Pk=Vk.reshape(nt+1,na,3); wk=Wk.reshape(nt+1,na,-1); L=[];Lw=[]
    for j in cols[8:-8:9]:
        p=Pk[nt-5,j]; d=(p-Pk[nt-5].mean(0))*[1,1,0]; d/=np.linalg.norm(d); tg=np.array([-d[1],d[0],0]); z=np.array([0,0,1.]); o=p+d*.004; q_=[o+z*.026,o+tg*.012,o-z*.020,o-tg*.012]; v_,f_=tubepath(np.array([q_[k]*(1-u)+q_[(k+1)%4]*u for k in range(4) for u in(0,.33,.66)]),.0026,5,True,up=d); L.append((v_,f_)); Lw+=[wk[nt-5,j]]*len(v_)
    mesh(C,F,'loz',*join(L),M['bronze'],Lw)
    shell(C,F,'belt',sh(1.075),sh(1.018),0,1,.050,.008,M['leather'],6,72); shell(C,F,'btr',sh(1.050),sh(1.042),0,1,.058,.004,M['bronze'],1,72); buckle(C,F,M,sh,1.046,.032,.066,8)
    pale=dict(M,leather=M['patch'],wrap=M['strap'])
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('upperarm01'+s),hd('lowerarm01'+s)
        for i,(t0,t1,o) in enumerate(((.02,.24,.034),(.18,.38,.030))): shell(C,F,'ep%d'%i+s,A,B,t0,t1,lambda t,a,o=o:o+.006*t,.005,M['coat'],6,48); windings(C,F,'epr%d'%i+s,A,B,[(t1-.01,.030,0,0,o+.011,.004)],M['bronze'])
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'cuff'+s,A,B,.30,.66,lambda t,a:.024+.022*t,.006,M['coat'],8,48); windings(C,F,'cfr'+s,A,B,[(.33,.030,0,0,.030,.004),(.64,.036,0,0,.050,.005),(.54,.018,0,0,.044,.003)],M['bronze']); shell(C,F,'lace'+s,A,B,.62,.90,lambda t,a:.012+.012*t+.005*math.sin(9*a),.003,M['shirt'],8,72); shell(C,F,'glv'+s,A,B,.86,1.0,.004,.004,M['leather'],3,36)
        leg_gear(C,F,pale,s,sg,.04,False,[(z,.036,.012*(-1)**i,i%3,.018,.004) for i,z in enumerate((.60,.90))]); K_,N=hd('lowerleg01'+s),hd('foot'+s); shell(C,F,'bt'+s,K_,N,-.06,.24,lambda t,a:.034-.016*t+.006*math.sin(2*a),.006,M['patch'],10,48); windings(C,F,'btr'+s,K_,N,[(-.045,.028,0,0,.040,.004)],M['bronze'])
    # tall pale collar of ruffled fur
    mantle(C,F,'ruff',lambda a:.02+.16*math.exp(-((abs(a)-.36)/.20)**2),M['fur'],5200,a0=.26,rad=(.105,.030),off=.036,flare=.02,keep=.25,seed=4,sh=.045,L=.062,w=.0052,lift=.85,grav=.05,base=.25)
    hairdo(C,F,M,HL=(.075,.105),vol=.2,low=-.058); finish_body(C); return blades.forge(M,12)
WHO.update(
 mercenaire=dict(f=mercenaire,bulk=.85,cut=1.05,art='me_',T=cast(both({'torso/torso-vshape-incr':.4,'head/head-rectangular':.4,'head/head-age-incr':.4,'head/head-fat-decr':.6,'chin/chin-width-incr':.4,'eyebrows/eyebrows-angle-down':.9,'eyebrows/eyebrows-trans-down':.6,'nose/nose-hump-incr':.4,'nose/nose-scale-depth-incr':.2,'mouth/mouth-angles-down':.6,'cheek/*-cheek-bones-incr':.7,'cheek/*-cheek-inner-decr':.6,**muscle(.4,.5,.45)})),
  col=dict(skin=((.50,.225,.115),(.33,.128,.062)),leather=((.066,.033,.020),(.030,.015,.010)),vest=((.095,.055,.034),(.052,.031,.020)),trous=((.058,.047,.043),(.034,.027,.025)),coat=((.070,.048,.040),(.040,.028,.024)),cloth=((.115,.013,.017),(.066,.009,.012)),felt=((.072,.056,.086),(.042,.032,.052)),patch=((.150,.072,.034),(.080,.036,.018)),hair=((.055,.034,.024),(.016,.010,.008)),iris=((.16,.20,.12),)*2)),
 noble=dict(f=noble,bulk=.60,cut=1.05,art='no_',T=cast(both({'torso/torso-vshape-incr':.35,'head/head-oval':.4,'head/head-fat-decr':.8,'head/head-age-incr':.3,'chin/chin-prominent-incr':.4,'eyebrows/eyebrows-angle-down':.9,'eyebrows/eyebrows-trans-down':.3,'nose/nose-scale-depth-incr':.25,'nose/nose-width1-decr':.4,'nose/nose-hump-incr':.25,'mouth/mouth-angles-down':.6,'cheek/*-cheek-bones-incr':.9,'cheek/*-cheek-inner-decr':.8,**muscle(.3,.35,.35)})),
  col=dict(skin=((.57,.275,.155),(.39,.165,.088)),leather=((.060,.032,.020),(.028,.014,.010)),vest=((.105,.066,.038),(.060,.038,.023)),trous=((.075,.052,.040),(.044,.031,.024)),coat=((.021,.038,.108),(.013,.022,.064)),lining=((.022,.026,.052),(.013,.015,.030)),shirt=((.62,.54,.42),(.46,.39,.29)),patch=((.33,.235,.150),(.20,.140,.088)),fur=((.66,.56,.42),(.20,.145,.095)),hair=((.050,.036,.032),(.010,.008,.008)),iris=((.13,.20,.28),)*2)))
def artH():
    for p in('me_','no_'):
        for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save(p+k+'.png')
foes.artwork=artH
if __name__=='__main__': foes.main()
