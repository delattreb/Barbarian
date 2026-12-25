"""The small troll who takes the corpse away. python troll.py OUTDIR VIEWS (g game size, f large, p face)"""
import colossus; from colossus import *
hero2.DARK=1.; hero2.GLOW=False; K=.80   # on-screen size against the hero
hero2.TONE=((.040,.034,.016),(.28,.25,.14),(.17,.095,.065),(.050,.044,.026))
STANCE=dict(X=Matrix.Identity(4),root=(0,.02,-.17),pelvis=(20,0,-14),spine=(58,0,-8),head=(8,0,-16),sword=((0,-.5,.9),(0,-.3,1)),
 **{'hand.R':((-.34,-.40,.50),(.15,-1,.25)),'hand.L':((.20,-.66,.86),(-.35,-.25,1)),'elbow.R':(-1,.7,.1),'elbow.L':(1,.4,-.5),'knuck.R':(.1,-.25,-.2),'knuck.L':(-.1,-.2,.5),'curl.R':.55,'curl.L':.42,
 'foot.L':((.15,-.20,0),12,0),'foot.R':((-.16,.16,0),-34,0),'knee.R':(-.55,-1,.1),'knee.L':(.55,-1,.1)})
def troll(C,M):
    F=base(C,M); C.M_=M; J=C.J; hd=lambda n:J[n+'____head']; W=C.W; co=C.co; sh=lambda zz:Vector((0,hd('spine04').y*.6,zz)); face(C,F,M,beard=False,brow=420)
    hj=np.array(hd('head')); q=C.q; g=np.random.default_rng(3); no=np.array([v[:] for v in F.no]); hs=C.hscale
    for s in('.R','.L'):   # eyes follow the size of the head
        for n in('eye','iris','pup'):
            o=bpy.data.objects[n+s]; e=hj+(np.array(J['eye'+s+'____head'])-hj)*hs; o.data.transform(Matrix.Translation(Vector(e*(1-hs*1.12)))@Matrix.Diagonal((hs*1.12,hs*1.12,hs*1.12,1)))
    legs=sum(W[k+s] for k in('upperleg01','lowerleg01') for s in('.L','.R')); arm=armw(W); head=W['head']+W['neck03']+W['neck02']; zc=hd('spine04').z; zr=hd('root').z; zk=hd('lowerleg01.R').z; H=zr-zk
    # torn hide jerkin on one shoulder, loincloth of rags, rope belt
    zt=hd('spine01').z; garment(C,F,'vest',(arm<.60)&(head<.5)&(co[:,2]>zc-.12),lambda P:np.minimum.reduce([P[:,2]-zc+.06-.030*np.sin(P[:,0]*47)-.02*np.sin(P[:,1]*61),.150-np.abs(P[:,0])+.2*np.maximum(zt-.12-P[:,2],0),zt+.02+.55*(P[:,0]+.02)-P[:,2]]),.013,M['vest'],smooth=5,wr=.007,fr=(12,12,9),seed=6)
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55),lambda P:np.minimum(P[:,2]-zr+.13,zc+.01-P[:,2]),.007,M['trous'],smooth=6,wr=.006,seed=8)
    V1=skirt(C,F,'rag1',sh,zc+.005,lambda a:zk+.02+.06*np.sin(a*2),lambda a:True,M['coat'],5,flare=.30,out=.014,fold=.012,rag=.13,nf=12,na=360); V2=skirt(C,F,'rag2',sh,zc+.012,lambda a:zk+.10-.08*gs(a,0,.4),lambda a:abs(a)<1.5,M['patch'],11,flare=.24,out=.026,fold=.010,rag=.10,nf=11,na=360)
    for i,(o,r) in enumerate(((.031,.011),(.030,.010))):
        P=tube(F,sh(zc+.03),sh(zc-.03),.25+.35*i,.26+.35*i,o,1,120); X=np.array([p[:] for p in P[:120]]); X[:,2]+=.006*np.sin(np.linspace(0,2*np.pi*3,120)+i); X=nd.gaussian_filter1d(X,2,axis=0,mode='wrap'); u=np.arange(960)/960*120; Y=np.stack([np.interp(u,np.arange(121),np.r_[X[:,k],X[0,k]]) for k in range(3)],1)
        for ph in(0,2*np.pi/3,4*np.pi/3): t=np.arange(960)/960*2*np.pi*34+ph; c=Y.mean(0); rd=(Y-c)*[1,1,0]; rd/=np.linalg.norm(rd,axis=1,keepdims=True); v,f=tubepath(Y+rd*(np.cos(t)*r*.5)[:,None]+np.array([0,0,1.])*(np.sin(t)*r*.5)[:,None],r*.55,6,True); mesh(C,F,'rope%d%.1f'%(i,ph),v,f,M['strap'])
    # loot taken from the dead: pouch, coins, a ring of keys
    for a,k in((-1.05,1.),(.55,.8)):
        d=Vector((math.sin(a),-math.cos(a),0)); p=F.bvh.ray_cast(sh(zc-.045),d)[0]+d*.075; ro=Matrix.Rotation(a,3,'Z'); ball(C,F,'pouch%.1f'%a,p,.052*k,M['leather'],'root',(1,.75,1.1),ro); ball(C,F,'pneck%.1f'%a,p+Vector((0,0,.050*k)),.024*k,M['leather'],'root',(1.1,.8,.8),ro); v,f=tubepath([p+Vector((0,0,.042*k))+ro@Vector((math.cos(t)*.024*k,math.sin(t)*.019*k,0)) for t in np.linspace(0,2*np.pi,20,endpoint=False)],.0045,6,True); mesh(C,F,'pstr%.1f'%a,v,f,M['trim'],'root')
    # bone necklace
    N0=np.array(hd('neck01')); t=np.linspace(0,2*np.pi,120,endpoint=False); L=[]
    for a in t: d=Vector((math.sin(a),-math.cos(a),0)); c=Vector(N0)+Vector((0,-.01,-.012-.050*max(math.cos(a),0))); h=F.bvh.ray_cast(c+d*.35,-d); L.append(np.array(h[0][:])+np.array(d)*.010)
    L=nd.gaussian_filter1d(np.array(L),2,axis=0,mode='wrap'); v,f=tubepath(L,.0045,6,True); w=[F.near(Vector(p)) for p in np.repeat(L,6,0)]; mesh(C,F,'cord',v,f,M['strap'],w)
    R=[];RW=[]
    for j in list(range(96,120,5))+list(range(1,26,5)): p=L[j]; d=np.array([math.sin(t[j]),-math.cos(t[j]),0]); l=g.uniform(.045,.075); v,f=tubepath([p+d*.004+np.array([0,0,-u*l])+d*.012*math.sin(u*2.6) for u in np.linspace(0,1,8)],.0085*(1-np.linspace(0,1,8)**2)+.001,8); R.append((v,f)); RW+=[F.near(Vector(p))]*len(v)
    mesh(C,F,'fangs',*join(R),M['bone'],RW)
    # wrist rags and one stolen bracelet
    for s in('.R','.L'): A,B=hd('lowerarm01'+s),hd('wrist'+s); windings(C,F,'wr'+s,A,B,[(z,.045,.03*(-1)**i,i%2,.006,.005) for i,z in enumerate((.70,.80,.90))] if s=='.R' else [(.90,.040,0,0,.010,.006)],M['wrap'] if s=='.R' else M['bronze'])
    # lower tusks
    e=np.array(C.ec); R=[]
    for sg in(-1,1):
        h=F.bvh.ray_cast(Vector(e+np.array([sg*.019,-.5,-.068])*[hs,1,hs]),Vector((0,1,0)))
        if h[0]: p=np.array(h[0][:]); u=np.linspace(0,1,10)[:,None]; R.append(tubepath(p+[0,.006,-.004]+u*[sg*.006,-.012,.022]+u**2*[0,.006,.006],.0072*(1-u[:,0]**1.8)+.0006,10))
    mesh(C,F,'tusk',*join(R),M['bone'],'head')
    # warts on the face, the shoulders and the arms; one shin wrapped in rags
    i=np.concatenate([g.choice(np.nonzero(m)[0],k) for m,k in(((W['head']>.6)&(q[:,1]<.05)&(np.abs(q[:,2])>.03)&(np.abs(q[:,2]+.062)>.012),11),((arm>.5)&(no[:,1]>-.2),16),((W['foot.R']+W['foot.L']+legs>.6),9))]); v,f=join([dome(co[j]-no[j]*.001,no[j],g.uniform(.0035,.0075)*(1.3 if W['head'][j]>.5 else 1),.75) for j in i]); mesh(C,F,'wart',v,f,M['skin'])
    windings(C,F,'sh',hd('lowerleg01.R'),hd('foot.R'),[(z,.075,.05*(-1)**i,i%2,.007,.005) for i,z in enumerate((.42,.56,.70,.84))],M['wrap'])
    # coarse, thin hair: crown, nape, ear tips, shoulders
    ax=np.abs(q[:,0]); d0=np.tile([0,1.,-.35],(len(co),1)); crown=np.nonzero((W['head']>.6)&(q[:,2]>.030)&(q[:,1]>.095)&(ax<.070))[0]; nape=np.nonzero((W['neck03']+W['neck01']+W['spine01']>.5)&(no[:,1]>.35)&(co[:,2]>zt-.10))[0]
    for n,idx,k,l,li in(('crownh',crown,520,.115,.55),('napeh',nape,420,.075,.45)): i=g.choice(idx,k); fur(C,F,n,co[i],no[i],d0[i],np.array([F.near(F.v[j]) for j in i]),M['hair'],L=l,w=.0028,lift=li,grav=.75,jit=.28,seed=5)
    finish_body(C); return None
WHO.update(troll=dict(f=troll,bulk=.15,cut=.9,hs=1.42,art='tr_',T={k:v for k,v in both({'macrodetails/caucasian-male-old':1,'macrodetails/universal-male-old-averagemuscle-averageweight':1,'stomach/stomach-pregnant-incr':.75,'torso/torso-scale-vert-decr':.6,
  'armslegs/*-upperarm-scale-vert-incr':1.1,'armslegs/*-lowerarm-scale-vert-incr':1.3,'armslegs/*-lowerarm-muscle-incr':.8,'armslegs/*-hand-scale-incr':1.8,'armslegs/*-upperleg-scale-vert-decr':1.5,'armslegs/*-lowerleg-scale-vert-decr':1.3,'armslegs/*-foot-scale-incr':1.8,
  'ears/*-ear-scale-incr':3.2,'ears/*-ear-shape-pointed':4.2,'ears/*-ear-wing-incr':3.0,'ears/*-ear-scale-vert-incr':2.4,'ears/*-ear-rot-backward':1.2,'eyes/*-eye-scale-incr':1.2,'eyes/*-eye-height2-incr':.7,'nose/nose-scale-depth-incr':2.2,'nose/nose-scale-vert-incr':1.4,'nose/nose-hump-incr':1.4,'nose/nose-point-down':1.6,'nose/nose-width3-incr':1.4,'nose/nose-volume-incr':1.2,
  'mouth/mouth-scale-horiz-incr':1.4,'mouth/mouth-lowerlip-volume-incr':1.,'chin/chin-prognathism-incr':1.2,'chin/chin-prominent-incr':.8,'eyebrows/eyebrows-angle-down':1.2,'eyebrows/eyebrows-trans-down':.6,'forehead/forehead-trans-backward':1.,'cheek/*-cheek-bones-incr':1.3,'cheek/*-cheek-inner-decr':1.,'eyes/*-eye-bag-incr':1.2,'head/head-age-incr':1.}).items()},
 col=dict(skin=((.175,.165,.088),(.082,.080,.046)),leather=((.085,.042,.022),(.040,.019,.011)),vest=((.135,.080,.044),(.070,.041,.024)),trous=((.060,.042,.030),(.034,.024,.018)),coat=((.095,.050,.036),(.052,.028,.021)),patch=((.150,.088,.046),(.080,.046,.025)),strap=((.300,.205,.105),(.150,.100,.050)),hair=((.20,.18,.15),(.045,.040,.034)),iris=((.80,.50,.05),)*2)))
def artR():
    for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save('tr_'+k+'.png')
foes.artwork=artR
_m3=foes.metal
def metal3(M):
    _m3(M); m=foes.mat('patch'); b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(.60,.50,.33,1); M['bone']=m
foes.metal=metal3
if __name__=='__main__':
    out,what=sys.argv[1:3]; os.makedirs(out,exist_ok=True); C=foes.build('troll'); sp=Springs(C)
    for i in range(60): pose(C,STANCE)
    hc=C.G['head']@C.ec
    def shot(n,sc,*a,**k): view(*a,**k); raw(f'{out}/{n}.exr'); json.dump(dict(scale=sc,R=np.array(bpy.context.scene.camera.matrix_world.to_3x3()).tolist()),open(f'{out}/{n}.json','w')); im=finish(out,n,'a'); im.save(f'{out}/{n}_a.png'); bg(im,f'{out}/{n}_a_bg.png')
    if 'g' in what: shot('garde_troll',1.,960/(PPM*K),(960,800),(0,CX,.9))
    if 'f' in what: shot('grand_troll',1.7,1.75,(1500,1500),(0,-.18,.68))
    if 'p' in what: shot('buste_troll',2.0,.80,(1300,1300),(hc.x,hc.y+.04,hc.z-.06),yaw=34)
