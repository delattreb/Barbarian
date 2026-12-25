"""FW=2560 TALL=1 python neige.py far|mid SS ; FW=1600 TALL=1 python neige.py front SS ; FW=1600 python neige.py plante SS N ; python neige.py serpent"""
from rend import *
import time,geo,rend
what=sys.argv[1]; SS=float(sys.argv[2]) if len(sys.argv)>2 else 1.; T0=time.time(); OUT='out-neige'; os.makedirs(OUT,exist_ok=True)
geo.MOSS[:]=[(.36,.44,.58),(.74,.81,.90)]; geo.BARK[:]=[(.115,.110,.125),(.25,.245,.265)]
rend.LIGHT[:]=[(.24,.31,.50),(.56,.64,.80),(.98,1.04,1.10),(.95,1.15,1.40)]
SNOW=((.36,.44,.58),(.74,.81,.90))
def glow(xs,ys): return np.exp(-(((xs-FW/2-20)/620)**2+((ys-400)/250)**2))
def fogc(xs,ys):
    k=glow(xs,ys)[...,None]; t=np.clip((ys+300)/1000,0,1)[...,None]; return (np.array([.10,.145,.235])*(1-t)+np.array([.29,.37,.48])*t)*(1-k)+np.array([.70,.775,.82])*k
def fog(k0,kd,mx): return lambda d,xs,ys:(np.clip((1-np.exp(-np.maximum(d-k0,0)/kd))*mx,0,.97),fogc(xs,ys))
def pine(x,y,z0,h,g,snow=.6):
    out=[tube(cat([(x,y,z0-.1),(x+.02*h,y,z0+h*.5),(x,y,z0+h)],20),np.linspace(1,.03,20)**1.5*.021*h,8,(.10,.085,.085))]; P=[];D=[];N=[];L=[];C=[]; SP=[];SD=[];SL=[]
    for k in range(17):
        f=k/17; z=z0+h*(.10+.92*f**.92); R=h*.27*(1-f)**.85+.05
        for j in range(11):
            a=2*pi*(j+g.random())/11; r=R*g.uniform(.75,1.12); d=np.array([np.cos(a),np.sin(a),0]); sd=np.array([-d[1],d[0],0]); s=np.linspace(.12,1,9); B=np.array([x,y,z])+d*(s*r)[:,None]+np.array([0,0,1.])*(-.42*r*s**1.5+.10*r*s)[:,None]
            for q in(-1,0,1): P.append(B);D.append(np.tile(d*(.6+.4*(q==0))+sd*q*.9+[0,0,-.35],(9,1)));N.append(np.tile([0,0,1.],(9,1))+g.normal(size=(9,3))*.2);L.append(r*.34*(1.15-.5*s)+.03);C.append(tint(g,9,(.022,.050,.060),(.085,.135,.135)))
            if g.random()<snow: i=np.arange(2,9); SP.append(B[i]-d*.10*r+[0,0,.022*h*.4]);SD.append(np.tile(d+[0,0,-.4],(7,1))+sd*g.normal(size=(7,1))*.5);SL.append(r*g.uniform(.24,.42,7)+.02)
    P,D,N,C=map(np.concatenate,(P,D,N,C));L=np.concatenate(L); out.append(leaves(PINNA,P,D,N,L,L*.9,C)); SP,SD=map(np.concatenate,(SP,SD));SL=np.concatenate(SL); out.append(leaves(OVAL,SP,SD,np.tile([0,0,1.],(len(SP),1))+g.normal(size=(len(SP),3))*.2,SL,SL*1.25,tint(g,len(SP),*SNOW))); return join(out)
def snowtop(o):
    """snow on every upward facing part of a stone"""
    v,f,c=o; e1=v[f[:,1]]-v[f[:,0]];e2=v[f[:,3]]-v[f[:,0]]; n=np.cross(e1,e2); n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); m=np.zeros(len(v)); np.maximum.at(m,f[:,0],n[:,2]); k=st(m+.35*(fbm(v*7,3)-.5),.22,.40); return v,f,c*(1-k[:,None])+mix(*SNOW,st(fbm(v*9,2),.3,.7))*k[:,None]
def dead(p0,a,l,g,depth=0):
    """bare branch with twigs, snow lying on it"""
    out=[]; n=22; s=np.linspace(0,1,n); up=g.uniform(.15,.5); side=np.array([a,g.uniform(-.15,.1),0]); P=np.asarray(p0)+side*(l*s)[:,None]+np.array([0,0,1.])*(l*(up*s-.35*s**2.5))[:,None]+np.cumsum(g.normal(size=(n,3)),0)*.010*l; R=np.linspace(.045,.008,n)*l**.6*(1 if depth==0 else .55)
    out.append(tube(P,R,9,(.12,.115,.13))); out.append(tube(P+np.array([0,-.004,1.])*(R*.55)[:,None],R*.85,8,(.70,.78,.88)))
    if depth<2:
        for k in range(4 if depth==0 else 2): i=g.integers(6,n-2); out+=dead(P[i],a*g.choice([1,1,-.3]),l*g.uniform(.25,.42),g,depth+1)
    for i in range(3,n-1,2):
        if g.random()<.55: h=g.uniform(.05,.20); out.append(tube(P[i]-np.array([0,0,1.])*(R[i]*.6+np.linspace(0,h,6))[:,None]+np.linspace(0,.002,6)[:,None],np.linspace(.013,.001,6),7,(.50,.66,.82)))
    return out
if what=='far':
    reset(SS,8,sun=(2.6,-1.6,2.6)); g=np.random.default_rng(4)
    X,Y=np.meshgrid(np.linspace(-62,62,1700),np.linspace(17,62,620)); p=np.stack([X,Y,X*0],-1); w=(fbm(p*.10+3,3)-.5)*7; q=np.stack([X+w,Y+w,X*0],-1)
    rid=sum(a*(1-np.abs(2*vn(q*f+k*9.1)-1))**1.6 for k,(f,a) in enumerate(((.075,1.),(.16,.48),(.34,.22),(.75,.10),(1.6,.045)))); A=2.2+17*st(np.abs(X-1)/(Y+8)*8/4.7,.10,1.05); Z=rid/1.6*A*st(Y,17,30)*.8-.6
    for px,py,ph,pw in((-11,46,13.5,13),(10.5,52,17,14),(-23,38,14,12),(23,40,15,12),(-1.0,60,9.5,13)): Z=np.maximum(Z,ph*np.maximum(1-np.hypot(X-px+w*.45,(Y-py)*.8+w*.3)/pw,0)**1.05*(.35+1.05*rid/1.6)*1.30-.6)
    gz=np.hypot(*np.gradient(Z,Y[1,0]-Y[0,0],X[0,1]-X[0,0])); k=st(gz+(fbm(p*1.3,3)-.5)*1.5,.95,1.5); c=mix(mix((.46,.54,.67),(.78,.84,.92),st(fbm(p*.8,3),.3,.7)),(.10,.115,.155),k); add('mont',(np.stack([X,Y,Z],-1).reshape(-1,3),grid(1700,620),c.reshape(-1,3)))
    F=[]
    for k in range(64):
        y=g.uniform(9,17); sx=g.uniform(-150,FW+150)
        if abs(sx-FW/2)<420+g.uniform(-60,60): continue
        F.append(pine(wx(sx,y),y,-.3,g.uniform(3.6,6.4),g))
    add('pins',join(F),False); im=look(raw('nfar.exr'),SS,ink=.8,fog=fog(13,42,.86),leaf=(2,)); ys,xs=np.mgrid[0:SH,0:SW]; b=Image.fromarray((fogc(xs-OX,ys-TOP)*255).astype('uint8')).convert('RGBA'); b.alpha_composite(im); b.convert('RGB').save(OUT+'/far.png')   # sky included
if what=='mid':
    reset(SS,10,sun=(2.6,-1.9,2.8)); g=np.random.default_rng(12); nx,ny=2300,900; X,Y=np.meshgrid(np.linspace(-15,15,nx),-3.6+19.6*np.linspace(0,1,ny)**1.8); p=np.stack([X,Y,X*0],-1); far=st(Y,1.2,5)
    path=st(fbm(p*np.array([.8,1.4,1])+2,4)+.17*np.exp(-((Y+.2)/1.1)**2)-.10*st(np.abs(X),3,5),.50,.62); dr=fbm(p*np.array([.9,2.6,1])+6,3); foot=st(vn(p*np.array([5.5,7,1])),.60,.78)*path
    Z=(fbm(p*.6,3)-.5)*.9*far+(dr-.5)*.10*(1-far)*(1-path)-.035*path-.030*foot+(vn(p*26)-.5)*.007; c=mix(*SNOW,st(dr*.6+.4*fbm(p*8,2),.30,.62)); c=mix(c,(.40,.44,.52),path*.62); c=mix(c,(.17,.165,.18),path*st(fbm(p*6+3,4),.57,.66)*.75); c=mix(c,(.30,.35,.45),foot*.55); add('sol',(np.stack([X,Y,Z],-1).reshape(-1,3),grid(nx,ny),c.reshape(-1,3)))
    def gz(x,y): return Z[int(np.clip(((y+3.6)/19.6)**(1/1.8)*(ny-1),0,ny-1)),int(np.clip((x+15)/30*(nx-1),0,nx-1))]
    F=[];R=[];B=[];W=[]
    for sx,y,h in((300,2.8,4.6),(520,4.4,4.2),(130,4.6,5.6),(2240,2.9,4.9),(2060,4.8,4.0),(2440,4.4,5.8),(720,6.2,3.4),(1870,6.4,3.7),(400,6.6,5.2),(2150,6.8,5.0),(880,7.6,3.0),(1700,7.8,3.1)): x=wx(sx,y); F.append(pine(x,y,gz(x,y),h,g))
    for sx,y,w,h,sd in((905,5.2,.34,1.55,3),(1660,5.0,.38,1.75,6),(1790,4.2,.30,.95,9),(640,3.4,.42,.62,14),(1985,3.2,.46,.70,15),(395,2.3,.34,.42,17),(2140,2.2,.36,.45,18),(1010,6.4,.24,1.1,21)): x=wx(sx,y); R.append(snowtop(menhir(x,y,w,h+.1,sd,g.uniform(-.10,.10))))
    # two leaning war banners left by an older battle
    for sx,y,l,s in((1150,4.4,.10,1),(1452,5.0,-.13,-1)):
        x=wx(sx,y); z=gz(x,y); W.append(tube(cat([(x,y,z-.1),(x+l,y,z+1.1),(x+l*2.1,y,z+2.25)],20),np.full(20,.028),8,(.15,.115,.10))); W.append(tube(cat([(x+l*1.9-.30,y-.03,z+2.03),(x+l*1.9+.36,y-.03,z+2.09)],8),np.full(8,.018),8,(.15,.115,.10)))
        u,v=np.meshgrid(np.linspace(0,1,40),np.linspace(0,1,90)); tear=.78+.22*vn(np.stack([u*7,u*0+s,u*0],-1)); vx=x+l*1.9-.25+.56*u+.10*s*v**2+.03*np.sin(v*7+u*3); V=np.stack([vx,y-.05-.05*np.sin(u*9+v*4)*v,z+2.02+.06*u-1.15*v*tear],-1); cc=mix((.17,.115,.070),(.33,.235,.145),st(fbm(V*8,3),.3,.7)); cc=mix(cc,(.055,.035,.03),(np.min([np.abs(u-q-.22*(v-.45)) for q in(.27,.5,.73)],axis=0)<.050*(1-((v-.45)/.30)**2))*.9); W.append((V.reshape(-1,3),grid(40,90),cc.reshape(-1,3)))
    n=5200; x=g.uniform(-11,11,n);y=-3+9.5*g.random(n)**1.2; keep=(st(fbm(np.c_[x*1.1,y*1.1,x*0+8],3),.50,.62)*(.12+.88*st(y,.4,2)))>g.random(n); x,y=x[keep],y[keep]; z=np.array([gz(a,b) for a,b in zip(x,y)]); r=np.repeat(np.arange(len(x)),7); B=grass(np.c_[x[r]+g.normal(size=len(r))*.035,y[r],z[r]-.02],g,.08+.20*st(y[r],.4,2.4),a=(.17,.155,.14),b=(.42,.41,.40),w=.014)
    add('pins',join(F),False); add('roches',join(R)); add('etendards',join(W)); add('herbe',B,False)
    look(raw('nmid.exr'),SS,ink=.85,fog=fog(9.2,11,.90),leaf=(2,5),flat=(1,),tone=.64).save(OUT+'/mid.png')
TR={'L':(wx(0,-.62)-.06,-.62,.50,11,1),'R':(wx(1600,-.62)+.05,-.62,.52,23,-1)}   # same trunks as the forest: its snake frames fit
if what=='front':
    reset(SS,10,sun=(2.2,-2.4,3.2)); g=np.random.default_rng(9)
    for n,(x,y,r,sd,s) in TR.items():
        add('t'+n,trunk(x,y,r,4.8,sd,int(1100*SS),int(1950*SS),back=False,moss=.95)); add('s'+n,snake(x,y,r,sd,s,0.)).visible_camera=False
        B=[]
        for z,l in((2.95,1.05),(3.45,1.3),(3.9,1.0)): B+=dead((x+s*r*.75,y-.15,z),s,l*g.uniform(.85,1.15),g)
        add('b'+n,join(B))
    look(raw('nfront.exr'),SS,ink=.9,rim=.8,tone=.66).save(OUT+'/front.png')
if what=='plante':
    N=int(sys.argv[3]); reset(SS,10,sun=(2.2,-2.4,3.2)); g=np.random.default_rng(N+40); k=N%2; W=N>1; x=wx((20 if W else 150) if not k else(1580 if W else 1450),-1.2); n=230
    add('g',grass(np.c_[x+g.normal(size=n)*.26,-1.2+g.normal(size=n)*.10,np.full(n,-.03)],g,.40 if W else .52,a=(.17,.155,.15),b=(.55,.56,.58),lean=.6,w=.020),False)
    look(raw('np%d.exr'%N),SS,ink=.85,leaf=(1,),tone=.66).save(OUT+'/fern%d.png'%N)
if what=='serpent':
    # the forest snake frames recoloured: pale ice scales, midnight saddles, amber eye kept
    import colorsys
    for n in 'LR':
        for i in range(48):
            im=np.asarray(Image.open(f'out/sn{n}{i:02}.png')).astype('f')/255; c=im[...,:3]; mx=c.max(-1);mn=c.min(-1);s=(mx-mn)/np.maximum(mx,1e-3); hue=np.where(mx>mn,(c[...,1]-c[...,2])/np.maximum(mx-mn,1e-3),0)*60
            red=(np.clip((26-hue)/8,0,1)*np.clip((s-.45)/.2,0,1)*(c[...,0]>=mx-1e-6))[...,None]; eye=(np.clip((hue-41)/4,0,1)*np.clip((s-.80)/.08,0,1)*np.clip((mx-.72)/.1,0,1))[...,None]; l=(mx*.62+c.mean(-1)*.38)[...,None]
            ice=np.clip(l*1.12,0,1)**1.15*np.array([.80,.92,1.0]); mid=np.clip(l*.95,0,1)*np.array([.20,.36,.62]); o=ice*(1-red)+mid*red; o=o*(1-eye)+c*eye; Image.fromarray((np.dstack([np.clip(o,0,1),im[...,3]])*255+.5).astype('uint8'),'RGBA').save(f'{OUT}/sn{n}{i:02}.png')
print(what,round(time.time()-T0),'s')
