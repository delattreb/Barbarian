"""FW=2560 TALL=1 python arene.py mid SS ; FW=2560 TALL=1 python arene.py public SS N ; FW=1600 TALL=1 python arene.py front SS ; FW=1600 python arene.py plante SS N ; python arene.py serpent"""
from rend import *
import time,geo,rend,json
what=sys.argv[1]; SS=float(sys.argv[2]) if len(sys.argv)>2 else 1.; T0=time.time(); OUT='out-arene'; os.makedirs(OUT,exist_ok=True)
rend.LIGHT[:]=[(.20,.24,.46),(.46,.56,.86),(.86,1.02,1.32),(.55,.75,1.35)]; rend.TORCH=(2.5,1.12,.38)
STONE=((.085,.095,.140),(.265,.300,.390)); BRICK=((.200,.085,.050),(.440,.205,.105)); SUN=(-1.3,-2.0,3.6)
def fogc(xs,ys): t=np.clip((ys+300)/1000,0,1)[...,None]; return np.array([.030,.028,.070])*(1-t)+np.array([.075,.080,.150])*t
fog=lambda d,xs,ys:(np.clip((1-np.exp(-np.maximum(d-10,0)/13))*.62+.45*st(-ys,-60,330)+.42*st(np.abs(xs-FW/2),560,1080),0,.90),fogc(xs,ys))
def col_r(th,z,r,seed,flare=1.): return r*(1.02-.018*z+.16*np.exp(-(np.clip(np.abs(z-.13)-.07,0,9)/.05)**2)+.10*np.exp(-(np.clip(np.abs(z-.33)-.02,0,9)/.035)**2))   # as in temple.py: its snake frames fit
def masonry(u,v,seed,bw,bh,pal,jt=.022):
    """colour and relief of a wall, u and v in metres"""
    p=np.stack([u,v,u*0+seed],-1); w=(fbm(p*1.7,2)-.5)*bh*.16; row=np.floor((v+w)/bh); T=geo._T; h=lambda a,b:T[((a*131+b*977+seed*31).astype(np.int64))&0xffff]
    wd=bw*(.78+.55*h(row,row*0+5)); ru=(u+w)/wd+h(row,row*0)*7; cu=np.floor(ru); e=np.minimum(np.minimum(ru-cu,1-ru+cu)*wd,(lambda f:np.minimum(f,1-f)*bh)((v+w)/bh-row))+(fbm(p*9/max(bh,.3)*.6,2)-.5)*bh*.09
    body=st(e,jt*.35,jt*1.5); t=h(cu,row); n=fbm(p*4,4); f=fbm(p*19,3); cr=st(1-np.abs(2*fbm(p*1.9+40,4)-1)*9,.4,.9)*(h(cu+3,row)>.6)*(bh>.3)
    c=mix(*pal,st(n*.6+f*.4,.33,.66))*(.70+.50*t)[...,None]*(.14+.86*body)[...,None]*(1-.7*cr)[...,None]; return c,body*bh*.10+np.minimum(e,bh*.3)*.10+(t-.5)*bh*.10+(f-.5)*bh*.035-cr*.02
def wall(P0,U,V,N,lu,lv,nu,nv,seed,bw,bh,pal=STONE,hole=None):
    u,v=np.meshgrid(np.linspace(0,lu,nu),np.linspace(0,lv,nv)); c,h=masonry(u,v,seed,bw,bh,pal)
    if hole: k=hole(u,v); h=np.where(k>0,-1.6,h); c=np.where((k>0)[...,None],c*.10,c)
    P0,U,V,N=map(np.asarray,(P0,U,V,N)); return (P0+u[...,None]*U+v[...,None]*V+h[...,None]*N).reshape(-1,3),grid(nu,nv),c.reshape(-1,3)
def rev(x,y,z,r,nu,seed,bw,bh,pal=STONE,half=False,nv=None):
    """turned stone, radius r[k] at height z[k]"""
    th=np.linspace(-pi-.35,.35,nu) if half else np.linspace(0,2*pi,nu,endpoint=False); TH,Z=np.meshgrid(th,z); R=np.asarray(r)[:,None]*np.ones(nu); s=np.r_[0,np.cumsum(np.hypot(np.diff(z),np.diff(r)))][:,None]*np.ones(nu); c,h=masonry(TH*np.maximum(np.max(r)*.6,.2),s,seed,bw,bh,pal); R=R+h*.6
    return np.stack([x+np.cos(TH)*R,y+np.sin(TH)*R,Z],-1).reshape(-1,3),grid(nu,len(z),not half),c.reshape(-1,3)
def stoneblock(c,s,seed,a=0.,yaw=0.,pal=STONE):
    nu,nv=96,48; TH,V=np.meshgrid(np.linspace(0,2*pi,nu,endpoint=False),np.linspace(0,1,nv)); co,si=np.cos(TH),np.sin(TH); q=1/(co**12+si**12)**(1/12); k=np.clip(np.minimum(V,1-V)*nv/4.5,0,1)**.45; p=np.stack([co*q*s[0]/2*k,si*q*s[1]/2*k,(np.clip((V-.07)/.86,0,1)-.5)*s[2]],-1); n=fbm(p*5+seed,4);f=fbm(p*20+seed,3); p=p*(1.03-.12*(n-.35))[...,None]
    x,y=p[...,0]*np.cos(yaw)-p[...,1]*np.sin(yaw),p[...,0]*np.sin(yaw)+p[...,1]*np.cos(yaw); z=p[...,2]; ca,sa=np.cos(a),np.sin(a); return np.stack([c[0]+x*ca-z*sa,c[1]+y,c[2]+x*sa+z*ca],-1).reshape(-1,3),grid(nu,nv,True),mix(*pal,st(n*.6+f*.4,.33,.66)).reshape(-1,3)
def turn(p,yaw,tilt,roll=0.):
    x,y,z=p[...,0],p[...,1],p[...,2]; y,z=y*np.cos(tilt)-z*np.sin(tilt),y*np.sin(tilt)+z*np.cos(tilt); x,z=x*np.cos(roll)-z*np.sin(roll),x*np.sin(roll)+z*np.cos(roll); return np.stack([x*np.cos(yaw)-y*np.sin(yaw),x*np.sin(yaw)+y*np.cos(yaw),z],-1)
def skull(c,R,yaw=0.,tilt=0.,roll=0.,seed=0,pal=((.150,.155,.180),(.400,.405,.430))):
    PH,EL=np.meshgrid(np.linspace(-pi,pi,220,endpoint=False),np.linspace(-1.5,1.5,170)); g=lambda a,e,sa,se:np.exp(-((np.abs(PH)-a)/sa)**2-((EL-e)/se)**2)
    r=1.-.10*st(np.abs(PH),0,.5)*0; low=st(-EL,.15,.75); front=np.exp(-(PH/.95)**2); r=r*(1-.26*low*(1-front)-.05*low)+.10*g(.42,.16,.34,.10)+.13*g(.80,-.32,.20,.13)+.10*front*st(-EL,.5,.9)
    so=np.clip(g(.40,-.12,.235,.200)*1.5,0,1); no=np.clip(g(0,-.50,.085+.10*np.clip(-EL-.42,0,1),.13)*1.6,0,1); te=st(-EL,.74,.77)*st(EL,-1.05,-1.02)*st(-np.abs(PH),-.74,-.66); gap=te*np.maximum(st(np.abs(np.sin(PH*15)),.80,.94)*0+st(np.abs(np.cos(PH*15)),.90,.98),np.exp(-((EL+.895)/.022)**2)); r=r-.34*so-.20*no-.07*gap; tm=.09*g(1.25,.0,.26,.3); r=r-tm
    d=np.stack([np.sin(PH)*np.cos(EL)*.80,-np.cos(PH)*np.cos(EL)*(1.02+.10*(np.abs(PH)>1.6)),np.sin(EL)*.93],-1)*r[...,None]*R; n=fbm(d*9/R*.35+seed,4); col=mix(*pal,st(n,.33,.67)); dk=np.clip(np.maximum.reduce([so*1.25,no*1.2,gap*.95]),0,1); cr=st(1-np.abs(2*fbm(d/R*1.3+seed*3,3)-1)*14,.4,.9)*(EL>.15); col=col*(1-.93*dk)[...,None]*(1-.6*cr)[...,None]
    return (np.asarray(c)+turn(d,yaw,tilt,roll)).reshape(-1,3),grid(220,170,True),col.reshape(-1,3)
def ell(c,r,col,sh=0.):
    PH,TH=np.meshgrid(np.linspace(0,2*pi,48,endpoint=False),np.linspace(0,pi,32)); n=np.stack([np.sin(TH)*np.cos(PH),np.sin(TH)*np.sin(PH),np.cos(TH)],-1); return (np.asarray(c)+n*np.asarray(r)).reshape(-1,3),grid(48,32,True),np.tile(col,(48*32,1))
def loft(z,rx,ry,cx,cy,col,folds=0.,k=14,trim=None):
    n=90; Z=np.linspace(z[0],z[-1],n); f=lambda a:np.interp(Z,z,a)[:,None]; th=np.linspace(0,2*pi,160,endpoint=False)[None]; w=1+folds*(np.sin(th*k+np.sin(Z[:,None]*6)*.8)*(1-.6*(Z-z[0])/(z[-1]-z[0]))[:,None]); P=np.stack([f(cx)+f(rx)*np.cos(th)*w,f(cy)+f(ry)*np.sin(th)*w,Z[:,None]*np.ones_like(th)],-1); c=np.tile(np.array(col),(n,160,1))*(.8+.25*w[...,None]*0+.25*(np.sin(th*k)*.5+.5)[...,None]*bool(folds)+.2*(not folds))
    if trim is not None: m=np.abs(np.angle(np.exp(1j*(th+pi/2))))<trim[0]; c=np.where((m*np.ones((n,1))>0)[...,None],np.array(trim[1]),c)
    return P.reshape(-1,3),grid(160,n,True),c.reshape(-1,3)
WX,WY,PZ=4.45,7.6,2.55; COLS=(-2.95,0.,2.95); TZ=4.62   # half width, back wall, parapet height, columns, torch height
def room(only=False):
    parap=[wall((-WX,WY,0),(1,0,0),(0,0,1),(0,-1,0),2*WX,PZ,2200,640,3,1.15,.50)]+[stoneblock((-WX+.55+k*1.12,WY+.10,PZ+.05),(1.10,.62,.20),k+3) for k in range(9)]
    if only: return parap
    ar=lambda c,w,h:lambda u,v:np.where(v<h,w-np.abs(u-c),w-np.hypot(u-c,v-h))
    L=parap
    for s in(-1,1): # side walls, one dark gateway each; u runs from the front
        L.append(wall((s*WX,-1.,0),(0,1,0),(0,0,1),(-s,0,0),WY+3.8,7.6,1900,1300,11+s,1.10,.50,hole=ar(5.05,.80,1.45)))
        for k in range(9): a=pi*(k+.5)/9; L.append(stoneblock((s*(WX-.03),4.05+.98*np.cos(a),1.45+.98*np.sin(a)),(.42,.34,.37),40+k+s)) if False else L.append((lambda b:(np.stack([s*(WX-.02)+(b[0][:,1]),4.05+b[0][:,0],b[0][:,2]],1),b[1],b[2]*1.25))(stoneblock((.98*np.cos(a),0,1.45+.98*np.sin(a)),(.36,.36,.345),40+k+s,a)))
        for k in range(3): L.append((lambda b:(np.stack([s*(WX-.02)+b[0][:,1],4.05+b[0][:,0],b[0][:,2]],1),b[1],b[2]*1.25))(stoneblock((0,0,0),(.36,.36,.47),60+k)) if False else stoneblock((s*(WX-.02),4.05-.98,.24+.48*k),(.34,.36,.47),60+k)); L.append(stoneblock((s*(WX-.02),4.05+.98,.24+.48*k),(.34,.36,.47),70+k))
    L.append(wall((-WX,WY+2.6,1.5),(1,0,0),(0,0,1),(0,-1,0),2*WX,5.2,1300,800,17,1.1,.52,hole=lambda u,v:np.maximum(ar(WX-1.47,.62,1.9)(u,v),ar(WX+1.47,.62,1.9)(u,v))))
    # brick vaults: a face with four arched bays, springing from the columns
    u,v=np.meshgrid(np.linspace(-WX,WX,2200),np.linspace(0,1,700)); cx=np.array([-4.42,-1.475,1.475,4.42]); d=np.min(np.abs(u[...,None]-cx),-1); low=4.05+1.02*np.sqrt(np.clip(1-(d/1.20)**2,0,1))**.9; Z=low+(7.6-low)*v; c,h=masonry(u,Z,23,.44,.175,BRICK); L.append((np.stack([u,WY+.05-h*1.3+.35*np.exp(-v*30),Z],-1).reshape(-1,3),grid(2200,700),c.reshape(-1,3)))
    for k,x in enumerate(COLS):
        z=np.linspace(PZ+.1,4.10,300); L.append(rev(x,WY+.12,z,.25+.09*np.exp(-((z-PZ-.2)/.07)**2)+.09*np.exp(-((z-4.05)/.06)**2),260,31+k,1.2,.55)); z=4.10+1.35*np.linspace(0,1,360); q=(z-4.10)/1.35; L.append(rev(x,WY+.12,z,.27+1.22*q**1.7,520,37+k,.42,.175,BRICK))
        y=WY-.42-.15; L.append(tube(cat([(x,WY-.15,TZ-.52),(x,y+.1,TZ-.50),(x,y,TZ-.36),(x,y,TZ-.1)],20),np.full(20,.030),10,(.075,.075,.10))); z=np.linspace(TZ-.22,TZ+.02,30); th=np.linspace(0,2*pi,40,endpoint=False); TH,ZZ=np.meshgrid(th,z); R=.055+.10*((ZZ-TZ+.22)/.24)**.7+.012*(np.abs(ZZ-TZ)<.02); L.append((np.stack([x+R*np.cos(TH),y+R*np.sin(TH),ZZ],-1).reshape(-1,3),grid(40,30,True),np.tile((.11,.11,.15),(1200,1))))
    return L
def floor(g):
    nx,ny=2300,900; X,Y=np.meshgrid(np.linspace(-WX-.2,WX+.2,nx),-3.6+(WY+3.7)*np.linspace(0,1,ny)**1.4); c,h=masonry(X+20,Y+20,29,1.35,.86,((.105,.108,.130),(.270,.272,.305))); p=np.stack([X,Y,X*0],-1); sd=st(fbm(p*np.array([.9,1.5,1])+7,4)+.05,.52,.64); c=c*(1-.75*sd[...,None])+mix((.155,.125,.100),(.330,.275,.220),st(fbm(p*14,3),.3,.7))*.75*sd[...,None]
    for x,y,r in((-1.4,.5,.42),(1.7,-1.0,.5),(.5,2.2,.5),(-2.6,-1.6,.35)): b=st(-np.hypot(X-x,(Y-y)*1.2)/r-(fbm(p*4+x,3)-.5)*2.4,-1.,-.75)*.62; c=c*(1-b[...,None])+np.array([.085,.018,.018])*b[...,None]
    return np.stack([X,Y,h*.25*(1-.7*sd)],-1).reshape(-1,3),grid(nx,ny),c.reshape(-1,3)
if what in('mid','public'):
    reset(SS,36 if what=='mid' else 24,sun=SUN); g=np.random.default_rng(5)
    for x in COLS: torch((x,WY-.85,TZ+.42),95)
    if what=='mid':
        add('sol',floor(g)); add('murs',join(room())); R=[]
        for sx,y,r in((560,3.2,.15),(610,3.0,.12),(2010,3.4,.15)): x=wx(sx,y); R.append(skull((x,y,r*.8),r,g.uniform(-.8,.8),.25,g.uniform(-.4,.4),int(sx),((.24,.22,.19),(.56,.51,.43))))
        for k in range(16): y=g.uniform(1.6,6.8); q=g.choice([-1,1]); s=g.uniform(.08,.26); R.append(stoneblock((q*g.uniform(3.2,4.2),y,s*.3),(s*1.3,s,s*.8),k+80,g.normal()*.3,g.uniform(0,3)))
        add('debris',join(R)); look(raw('amid.exr'),SS,ink=.9,fog=fog,flat=(1,),tone=.47).save(OUT+'/mid.png')
    else:
        # spectators from figures.py; the head and hood turn over 25 frames, the hands stay on the stone
        N=int(sys.argv[3]); d=np.load('fig%d.npz'%N); V,F,C,W,ID=[d[k] for k in('V','F','C','W','ID')]; X=(-1.475,1.475)[N]; Q=1.46; ZT=2*N-1
        torch((X-ZT*.55,WY-.75,PZ+.02),9); o=add('mur',join(room(True))); o.is_holdout=True; objs=[]; i0=0
        for k,n in enumerate(d['sizes']): objs.append((add('p%d'%k,(V[i0:i0+n],F[ID==k]-i0,C[i0:i0+n])),i0,i0+n)); i0+=n
        x0,y0,w,h=int(scr(X,WY+.42,0)[0])-180,-20,360,290; r=bpy.context.scene.render; r.use_border=r.use_crop_to_border=True; r.border_min_x=(x0+OX)/SW; r.border_max_x=(x0+OX+w)/SW; r.border_max_y=1-(y0+TOP)/SH; r.border_min_y=1-(y0+TOP+h)/SH
        for f in range(*map(int,sys.argv[4].split(','))):
            t=f/12-1; a=np.radians(15*t)*W; p=np.radians(3*(1-t*t))*W; q=V-d['pivot']; c,s_=np.cos(a),np.sin(a); q=np.stack([c*q[:,0]-s_*q[:,1],s_*q[:,0]+c*q[:,1],q[:,2]],-1); c,s_=np.cos(p),np.sin(p); q=np.stack([q[:,0],c*q[:,1]-s_*q[:,2],s_*q[:,1]+c*q[:,2]],-1)
            P=(q+d['pivot'])*Q+np.array([X,WY+.42,PZ+.15+.035*N-1.045*Q])
            for o,i,j in objs: o.data.vertices.foreach_set('co',P[i:j].astype('f').ravel()); o.data.update()
            im=look(raw('apub%d-%d.exr'%(N,f)),SS,ink=.85,fog=lambda d,xs,ys:(d*0+.08,np.broadcast_to(np.array([.05,.05,.11]),d.shape+(3,))),tone=.50,size=(w,h)); im.save(OUT+'/pub%d_%02d.png'%(N,f)); json.dump([x0,y0],open(OUT+'/pub%d.json'%N,'w'))
            if f==12: k=Image.new('RGBA',(SW,SH)); k.paste(im,(x0+OX,y0+TOP)); k.save(OUT+'/public%d.png'%N); print(im.getbbox())
    json.dump([[round(v,1) for v in scr(x,WY-.57,TZ+.02)] for x in COLS],open(OUT+'/feux.json','w'))
geo.tree_r=col_r; geo.BEND=0.
TR={'L':(wx(0,-.62)-.06,-.62,.50,11,1),'R':(wx(1600,-.62)+.05,-.62,.52,23,-1)}
if what=='front':
    reset(SS,28,sun=(-.4,-2.2,3.2)); g=np.random.default_rng(3)
    for n,(x,y,r,sd,s) in TR.items():
        torch((x+s*2.6,1.2,3.4),60); z=np.linspace(-.1,3.02,int(1300*SS)); L=[rev(x,y,z,col_r(0,z,r,0)+.09*np.exp(-((z-2.96)/.05)**2),int(1000*SS),sd,1.35,.62,((.105,.110,.140),(.290,.300,.345)),half=True)]; q=[]
        for k,(a,b,c,R) in enumerate(((.02,-.50,3.17,.235),(.44,-.36,3.19,.225),(-.40,-.44,3.16,.22),(.70,-.12,3.30,.20),(.24,-.40,3.53,.225),(-.18,-.42,3.55,.215),(.56,-.18,3.62,.20),(.05,-.34,3.88,.215),(.36,-.20,3.95,.195),(-.42,-.3,3.9,.2),(.80,-.10,3.60,.165))): q.append(skull((x+s*a,y+b,c),R,s*(.25+.55*a)+g.normal()*.16,g.uniform(-.05,.25),g.normal()*.16,k+sd))
        add('c'+n,join(L)); add('k'+n,join(q)); add('s'+n,snake(x,y,r,sd,s,0.)).visible_camera=False
    look(raw('afront.exr'),SS,ink=.9,rim=.8,tone=.46).save(OUT+'/front.png')
if what=='plante':
    N=int(sys.argv[3]); reset(SS,28,sun=(-.4,-2.2,3.2)); g=np.random.default_rng(N+80); k=N%2; W=N>1; x=wx((20 if W else 150) if not k else(1580 if W else 1450),-1.2); q=1 if not k else -1; torch((x+q*2.6,.8,3.),60); BONE=((.25,.225,.19),(.60,.54,.45)); L=[]
    for j in range(3 if not W else 2): r=g.uniform(.125,.165); L.append(skull((x+q*(-.18+.27*j)+g.normal()*.03,-1.2-.10*(j%2),r*.82),r,q*.4+g.normal()*.35,g.uniform(0,.35),g.normal()*.35,N*9+j,BONE))
    if not W: L.append(skull((x-q*.05,-1.12,.33),.135,q*.5,.1,-.2*q,N+50,BONE))
    for j in range(7):
        a=g.uniform(-.5,.5)+(pi if g.random()<.5 else 0); l=g.uniform(.22,.42); c=np.array([x+g.normal()*.22,-1.33-g.random()*.15,.035+.02*j*.5]); s=np.linspace(-.5,.5,24); L.append(tube(c+np.c_[s*l*np.cos(a),s*l*np.sin(a)*.5,.02*np.sin(s*3+j)],.014+.016*np.abs(s*2)**5,12,np.array(BONE[1])*g.uniform(.5,.95)))
    for j in range(5): s=g.uniform(.10,.22); L.append(stoneblock((x+g.normal()*.30,-1.15+g.random()*.1,s*.3),(s*1.4,s,s*.8),j+N*7,g.normal()*.3,g.uniform(0,3)))
    add('os',join(L)); look(raw('ap%d.exr'%N),SS,ink=.9,tone=.48).save(OUT+'/fern%d.png'%N)
if what=='serpent':
    # temple snake frames recoloured: deep blue scales, violet saddles, pale belly, eye kept
    for n in 'LR':
        for i in range(48):
            im=np.asarray(Image.open(f'out-temple/sn{n}{i:02}.png')).astype('f')/255; c=im[...,:3]; mx=c.max(-1);mn=c.min(-1);s=(mx-mn)/np.maximum(mx,1e-3); warm=c[...,0]>=mx-1e-6; hue=np.where(warm&(mx>mn),(c[...,1]-c[...,2])/np.maximum(mx-mn,1e-3),0)*60
            eye=(warm*st(hue,30,33)*st(s,.62,.74)*st(mx,.58,.68))[...,None]; red=(warm*st(s,.62,.76)*st(mx,.30,.42))[...,None]*(1-eye); bel=(warm*st(hue,18,26)*st(s,.18,.28)*st(mx,.30,.45))[...,None]*(1-red)*(1-eye); tg=(warm*(c[...,1]<.32*c[...,0])*st(s,.7,.8))[...,None]*(1-eye); l=(mx*.6+c.mean(-1)*.4)[...,None]
            o=np.clip(l*2.05,0,1)**1.12*np.array([.16,.40,1.0]); o=o*(1-red)+np.clip(l*1.18,0,1)*np.array([.66,.30,1.0])*red; o=o*(1-bel)+l*1.15*np.array([.62,.80,1.0])*bel; k=np.maximum(eye,tg); o=o*(1-k)+c*k; Image.fromarray((np.dstack([np.clip(o,0,1),im[...,3]])*255+.5).astype('uint8'),'RGBA').save(f'{OUT}/sn{n}{i:02}.png')
print(what,round(time.time()-T0),'s')
