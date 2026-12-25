"""Final boss: Le Colosse, 1.42 times the hero's size. python colossus.py colosse OUTDIR VIEWS"""
import throne; from throne import *
K=1.42   # on-screen size against the hero; the model itself stays at the rig's size
hero2.DARK=.20; hero2.GLOW=True; foes.PPM=PPM*K; foes.W_PX,foes.H_PX=1360,1136
def grown(fn,c,k):
    """run fn, then enlarge what it made around c"""
    old=set(bpy.data.objects); fn(); c=np.array(c)
    for o in set(bpy.data.objects)-old:
        if o.type=='MESH': o.data.transform(Matrix.Translation(Vector(c*(1-np.array(k))))@Matrix.Diagonal((*k,1)))
def horn(C,F,name,P,r0,mt,bone='head',ridges=16):
    from scipy.interpolate import CubicSpline
    n=120; P=np.array(P,float); u=np.linspace(0,1,n); X=CubicSpline(np.linspace(0,1,len(P)),P)(u); r=r0*(1-u**1.5)**.8*(1+.045*np.abs(np.sin(np.pi*ridges*u))*(1-u))+.0006; v,f=tubepath(X,r,18); return mesh(C,F,name,v,f,mt,bone if isinstance(bone,str) else [bone]*len(v),col=np.repeat(np.clip(.15+.75*u,0,1),18))
def spike(C,F,name,L,mt,W):
    q=[]
    for p,d,l,r in L: d=np.array(d,float); d/=np.linalg.norm(d); u=np.linspace(0,1,9); q.append(tubepath(np.array(p)[None]+d[None]*(u*l)[:,None],r*(1-u)**.85+.0005,10))
    v,f=join(q); mesh(C,F,name,v,f,mt,[W]*len(v))
def colosse(C,M):
    M['crest']=redfur((.05,.05,.05),(.01,.01,.01)); F,hd,W,sh,legs=common(C,M,beard=False,brow=300); co=C.co; head=W['head']+W['neck03']+W['neck02']; arm=armw(W); e2=Vector((0,-1,0)); X=lambda v:np.array(v[:])
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.33),lambda P:np.minimum(P[:,2]-.375,1.05-P[:,2]),lambda P,n:.010+.008*sides(P,n),M['trous'],smooth=6,wr=.006,fr=(12,12,7),seed=8)
    # cuirass over a mail sleeve, ribbed belly plates
    for s in('.R','.L'): A,B=hd('upperarm01'+s),hd('lowerarm01'+s); shell(C,F,'slv'+s,A,B,.05,1.0,lambda t,a:.012+.003*math.sin(t*40),.004,M['trous'],24,44)
    V=garment(C,F,'cuir',(arm<.60)&(head<.5)&(co[:,2]>1.05),lambda P:np.minimum.reduce([P[:,2]-1.19-.05*np.abs(P[:,0])*8*0,.176-np.abs(P[:,0])+.25*np.maximum(1.36-P[:,2],0),1.455-P[:,2]]),.034,M['iron'],smooth=5,wr=.0,seed=5,th=.007); piping(C,F,'cpip',V,.0085,M['bronze'],.002)
    for i,z in enumerate((1.225,1.170,1.115)): shell(C,F,'lam%d'%i,sh(z),sh(z-.070),0,1,lambda t,a:.024+.013*t,.007,M['iron'],6,80,lim=.24); shell(C,F,'lamr%d'%i,sh(z-.061),sh(z-.070),0,1,.038,.004,M['bronze'],1,80,lim=.24)
    # war skirt: blood-red cloth, long torn tabard, two rows of iron plates
    V0=skirt(C,F,'mail',sh,1.0,lambda a:.64+0*a,lambda a:True,M['coat'],3,flare=.29,out=.034,fold=.012,rag=.05,nf=13,na=360)
    V1=skirt(C,F,'tab',sh,1.01,lambda a:.40+.05*gs(a,0,.2),lambda a:abs(a)<.66,M['cloth'],9,flare=.42,out=.072,fold=.012,rag=.10,nf=11,na=360)
    for i,a in enumerate(np.arange(.72,2*np.pi-.70,.40)): a_=(a+np.pi)%(2*np.pi)-np.pi; hang(C,F,'pt%d'%i,*V0,a_,.34,.33,M['iron'],off=.030)
    for i,a in enumerate(np.arange(.90,2*np.pi-.80,.40)): a_=(a+np.pi)%(2*np.pi)-np.pi; hang(C,F,'pu%d'%i,*V0,a_,.36,.19,M['iron'],off=.050)
    shell(C,F,'belt',sh(1.075),sh(.975),0,1,.052,.012,M['leather'],8,80)
    for zz in(1.080,.985): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.013),0,1,.062,.006,M['bronze'],1,80)
    buckle(C,F,M,sh,1.028,.066,.082,8)
    # gorget: raised iron collar
    N0,N1=hd('neck01'),hd('head'); nk=X(N0)
    for i,(z0,z1,r0,r1) in enumerate(((-.045,.020,.165,.128),(.000,.072,.128,.112))):
        n,m=8,72; P=np.array([[nk+np.array([math.sin(a)*(r0+(r1-r0)*t),.010-math.cos(a)*(r0+(r1-r0)*t)*1.02,z0+(z1-z0)*t-.030*max(math.cos(a),0)*(1-t)]) for a in np.linspace(0,2*np.pi,m,endpoint=False)] for t in np.linspace(0,1,n)]); w=const(F,spine01=1.); solid_(mesh(C,F,'gorg%d'%i,P.reshape(-1,3),gridf(n,m,True),M['iron'],[w]*(n*m)),.006); v,f=tubepath(P[-1],.0055,7,True); mesh(C,F,'gorr%d'%i,v,f,M['bronze'],[w]*len(v))
    # huge pauldrons with iron spikes
    for s,sg in(('.R',-1),('.L',1)):
        c=X(hd('upperarm01'+s)); w=const(F,**{'shoulder01'+s.replace('.','_'):.55,'upperarm01'+s.replace('.','_'):.45}); grown(lambda:pauldron(C,F,M,s,sg,False),c+[0,0,-.03],(1.30,1.30,1.26))
        spike(C,F,'spk'+s,[(c+np.array([sg*x,y,z]),(sg*dx,dy,dz),l,.022) for x,y,z,dx,dy,dz,l in((.085,-.085,.105,.45,-.45,1.,.13),(.100,.010,.115,.55,.0,1.,.17),(.085,.105,.100,.45,.50,1.,.13))],M['iron'],w)
        A,B=hd('upperarm01'+s),hd('lowerarm01'+s); shell(C,F,'rere'+s,A,B,.50,.86,lambda t,a:.022+.006*math.sin(math.pi*t),.006,M['iron'],10,44); windings(C,F,'rer'+s,A,B,[(z,.035,0,0,.024,.006) for z in(.52,.84)],M['bronze'])
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.04,.97,lambda t,a:.016+.016*(1-t)**2,.007,M['iron'],18,48); windings(C,F,'bb'+s,A,B,[(.06,.055,0,0,.033,.006),(.52,.045,0,0,.022,.006),(.94,.055,0,0,.018,.006)],M['bronze'])
        shell(C,F,'cou'+s,hd('upperarm01'+s)*.12+B*0+A*.88,A*.86+B*.14,0,1,lambda t,a:.034+.010*math.sin(math.pi*t),.007,M['iron'],8,40)
        U,Kn,N=hd('upperleg01'+s),hd('lowerleg01'+s),hd('foot'+s); patch(C,F,'cui'+s,U,Kn,.42,.93,1.9,.026,M['iron'],'upperleg01'+s,nt=20,na=30,bulge=.008); leg_gear(C,F,M,s,sg,.10,False,[(z,.040,.0,0,.024,.005) for z in(.22,.86)])
        patch(C,F,'gr'+s,Kn,N,.10,.95,2.2,.030,M['iron'],'lowerleg01'+s,nt=28,na=36,bulge=.010,shape=lambda t:1.-.18*math.sin(math.pi*t)); patch(C,F,'grr'+s,Kn,N,.18,.90,.17,.045,M['bronze'],'lowerleg01'+s,nt=20,na=6,shape=lambda t:.5+.6*(1-t)); patch(C,F,'kn'+s,Kn,N,-.13,.17,1.25,.046,M['iron'],'lowerleg01'+s,nt=18,na=24,bulge=.014,shape=lambda t:.30+.95*math.sin(math.pi*min(1,.12+t*.80))**.8)
        h=F.bvh.ray_cast(Vector(X(Kn))+Vector((0,-.4,.0)),Vector((0,1,0)))[0]; spike(C,F,'ksp'+s,[(X(h)+[0,-.045,0],(0,-1,.25),.085,.020)],M['iron'],const(F,**{'lowerleg01'+s.replace('.','_'):1.}))
    # heavy torn cape and black pelt collar
    mantle(C,F,'cape',lambda a:.03+1.10*float(sm(np.array(abs(a)),1.65,2.35)),M['cloth'],0,a0=1.15,rad=(.170,.100),off=.050,flare=.32,keep=.18,n=74,m=150,seed=5,cloth=(.030,6,.13))
    mantle(C,F,'pelt',lambda a:.02+.05*abs(math.sin(a))**2+.12*float(sm(np.array(abs(a)),1.8,2.6)),M['fur'],7500,a0=.75,rad=(.135,.060),off=.052,flare=.04,keep=.25,seed=4,sh=.040,L=.095,w=.0062,lift=.50,grav=.22)
    # closed helm: narrow eye slit, breathing slots, bull horns
    def keep(T,A):
        low=np.interp(A,[0,14,45,80,100,180],[137,138,137,122,122,122]); eye=(T>82+.10*A)&(T<95+.02*A)&(A<50)&(A>4); br=(T>112)&(T<130)&(((A-13)%11)<4.2)&(A>12)&(A<46); return (T<=low)&~eye&~br
    helmet(C,F,M,keep,M['iron'],off=.020,crest=(-60,100,.05,.0),fin=.014,brow=80)
    for o in list(bpy.data.objects):
        if o.name.startswith('crest'): bpy.data.objects.remove(o)
    c=np.array([0,C.ec[1]+.088,C.ec[2]])
    for sg in(-1,1):
        horn(C,F,'horn%d'%sg,[c+np.array([sg*x,y,z]) for x,y,z in((.085,.010,.045),(.165,.020,.050),(.235,-.030,.085),(.262,-.125,.165),(.235,-.190,.290))],.042,M['horn']); u=np.array([sg*.100,.012,.046]); v,f=tubepath([c+u+np.array([sg*d,0,0]) for d in(-.010,0,.012,.024)],[.046,.053,.053,.047],24); mesh(C,F,'hbase%d'%sg,v,f,M['bronze'],'head')
    for s in('.R','.L'):   # ember eyes, readable at game size
        bpy.data.objects.remove(bpy.data.objects['pup'+s]); o=bpy.data.objects['iris'+s]; c=np.array([v.co[:] for v in o.data.vertices]).mean(0); o.data.transform(Matrix.Translation(Vector(c*-.7))@Matrix.Diagonal((1.7,1.7,1.7,1)))
    finish_body(C); return blades.forge(M,13)
WHO.update(colosse=dict(f=colosse,bulk=1.9,cut=1.0,art='co_',grand=2.60,gz=1.08,buste=1.05,T=cast(both({'torso/torso-scale-horiz-incr':.75,'torso/torso-scale-depth-incr':.6,'torso/torso-vshape-incr':.6,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':1.,'neck/neck-scale-horiz-incr':1.,'armslegs/*-upperarm-muscle-incr':1.,'armslegs/*-upperarm-shoulder-muscle-incr':1.,'armslegs/*-lowerarm-muscle-incr':1.,'armslegs/*-upperarm-scale-horiz-incr':.5,'armslegs/*-lowerarm-scale-horiz-incr':.5,'armslegs/*-lowerarm-scale-depth-incr':.4,'armslegs/*-upperleg-muscle-incr':1.,'armslegs/*-upperleg-scale-horiz-incr':.5,'armslegs/*-lowerleg-scale-horiz-incr':.5,'armslegs/*-lowerleg-scale-depth-incr':.4,'eyebrows/eyebrows-angle-down':1.})),
 col=dict(skin=((.050,.034,.030),(.026,.018,.017)),leather=((.040,.024,.019),(.018,.011,.009)),trous=((.045,.044,.050),(.022,.021,.026)),coat=((.060,.040,.040),(.032,.021,.022)),iron=((.036,.038,.050),(.012,.012,.018)),bronze=((.42,.24,.085),(.17,.085,.030)),cloth=((.21,.010,.014),(.11,.006,.010)),patch=((.34,.25,.16),(.075,.048,.032)),fur=((.105,.092,.098),(.022,.019,.024)),hair=((.04,.03,.03),(.01,.008,.008)),iris=((.95,.16,.03),)*2)))
def artC():
    for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save('co_'+k+'.png')
foes.artwork=artC
_solid=foes.metal
def metal2(M):
    _solid(M); m=M['hornbase'] if 'hornbase' in M else foes.mat('patch'); nt=m.node_tree; b=nt.nodes['Principled BSDF']; [nt.links.remove(l) for l in list(b.inputs['Base Color'].links)]; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='tint'; r=nt.nodes.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.030,.022,.020,1); e[1].color=(.27,.20,.135,1); nt.links.new(a.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],b.inputs['Base Color']); M['horn']=m; b=M['iron'].node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=.30; b.inputs['Roughness'].default_value=.36; b.inputs['Specular IOR Level'].default_value=.30
    b=M['iris'].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1.,.10,.02,1); b.inputs['Emission Strength'].default_value=2.5
foes.metal=metal2
if __name__=='__main__': foes.main()
