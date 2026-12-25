"""FW=2560 TALL=1 python temple.py far|mid SS ; FW=1600 TALL=1 python temple.py front SS ; FW=1600 python temple.py plante SS N | serpent SS L|R a,b"""
from rend import *
import time,geo,rend
what=sys.argv[1]; SS=float(sys.argv[2]); T0=time.time(); OUT='out-temple'; os.makedirs(OUT,exist_ok=True)
geo.MOSS[:]=[(.040,.052,.022),(.125,.140,.045)]; STONE=((.170,.128,.118),(.400,.318,.265))
rend.LIGHT[:]=[(.25,.20,.37),(.60,.45,.52),(1.22,.80,.55),(2.3,1.05,.42)]
def glow(xs,ys): return np.exp(-(((xs-FW/2-10)/520)**2+((ys-440)/210)**2))
def fogc(xs,ys):
    k=glow(xs,ys)[...,None]; t=np.clip((ys+300)/950,0,1)[...,None]; return (np.array([.085,.055,.125])*(1-t)+np.array([.36,.155,.175])*t)*(1-k)+np.array([.93,.46,.20])*k
def fog(k0,kd,mx): return lambda d,xs,ys:(np.clip((1-np.exp(-np.maximum(d-k0,0)/kd))*mx,0,.97),fogc(xs,ys))
# ---- stone
def col_r(th,z,r,seed,flare=1.): return r*(1.02-.018*z+.16*np.exp(-(np.clip(np.abs(z-.13)-.07,0,9)/.05)**2)+.10*np.exp(-(np.clip(np.abs(z-.33)-.02,0,9)/.035)**2))
def stone(p,seed,amt=1.):
    n=fbm(p*5+seed,4); f=fbm(p*22+seed,3); return mix(*STONE,st(n*.65+f*.35,.33,.66)),n,f
def column(x,y,r,h,seed,nu,nv,brk=None,back=True,moss=.7,z0=0.,flutes=10):
    th=np.linspace(0,2*pi,nu,endpoint=False) if back else np.linspace(-pi-.35,.35,nu); TH,Z=np.meshgrid(th,np.linspace(-.1,h,nv)); c,s=np.cos(TH),np.sin(TH)
    if brk is not None: top=brk+.55*(fbm(np.stack([c*1.4+seed,s*1.4,c*0],-1),3)-.5)*2*min(1,r*2.2); q=(Z+.1)/(h+.1); Z=np.where(q<.93,-.1+(top+.1)*q/.93,top-.10*((q-.93)/.07)+.10*(vn(np.stack([c*9*q,s*9*q,Z*0+seed],-1))-.5)); cap=np.clip(1-(q-.93)/.07,0,1)**.8
    else: cap=1.
    R=col_r(TH,Z,r,seed); sh=st(Z,.40,.46); fl=np.abs(np.sin(flutes*TH))**.65; j=(Z-.42)%.98; jn=np.exp(-(np.minimum(j,.98-j)/.014)**2)*sh; p=np.stack([c*r*1.8,s*r*1.8,Z],-1); col,n,f=stone(p,seed)
    chip=st(fbm(p*3.2+seed*2,3)+.13*np.exp(-(np.minimum(j,.98-j)/.09)**2),.63,.70)*sh; cr=st(1-np.abs(2*fbm(p*2.1+31+seed,4)-1)*7,.35,.9)
    R=R-r*(.085*(1-fl)*sh*(1-chip)+.05*jn+.085*chip*(.6+f)+.035*cr+.03*(n-.5)); col=col*(1-.45*(1-fl)**1.5*sh*(1-chip))[...,None]*(1-.70*jn)[...,None]*(1-.75*cr)[...,None]
    m=st(fbm(p*1.9+seed*5,4)+.20*np.exp(-Z/.5)+.12*(1-fl),.60,.68)*moss; col=col*(1-m[...,None])+mix(*geo.MOSS,st(f,.35,.65))*m[...,None]
    R=R*cap; return np.stack([x+c*R,y+s*R,Z+z0],-1).reshape(-1,3),grid(nu,nv,back),col.reshape(-1,3)
def block(cx,cy,cz,w,d,h,seed,a=0.,yaw=0.,n=12,moss=.5):
    """worn ashlar, size w d h, turned by a in the picture plane"""
    nu,nv=128,64; th=np.linspace(0,2*pi,nu,endpoint=False); TH,V=np.meshgrid(th,np.linspace(0,1,nv)); c,s=np.cos(TH),np.sin(TH); sq=1/(np.abs(c)**n+np.abs(s)**n)**(1/n); e=np.minimum(V,1-V)*2; k=np.clip(e*nv/9,0,1)**.45; z=np.clip((V-.07)/.86,0,1)
    p=np.stack([c*sq*w*.5,s*sq*d*.5,(z-.5)*h],-1); col,n1,f=stone(p*1.0+seed,seed); q=p*np.stack([k,k,np.ones_like(k)],-1); wear=1-.10*(fbm(p*2.6+seed,3)-.35)-.05*st(f,.55,.7); q=q*wear[...,None]
    cr=st(1-np.abs(2*fbm(p*2.2+seed*3,4)-1)*7,.4,.9); col=col*(1-.7*cr)[...,None]*(.86+.28*np.random.default_rng(int(seed*10)).random()); m=st(fbm(p*2+seed*7,4)+.22*st(z,.75,1),.60,.68)*moss; col=col*(1-m[...,None])+mix(*geo.MOSS,st(f,.35,.65))*m[...,None]
    x,y,zz=q[...,0]*np.cos(yaw)-q[...,1]*np.sin(yaw),q[...,0]*np.sin(yaw)+q[...,1]*np.cos(yaw),q[...,2]; ca,sa=np.cos(a),np.sin(a); return np.stack([cx+x*ca-zz*sa,cy+y,cz+x*sa+zz*ca],-1).reshape(-1,3),grid(nu,nv,True),col.reshape(-1,3)
def drum(x,y,z,r,l,seed,yaw):
    v,f,c=column(0,0,r,l,seed,200,260,brk=l*.92,moss=.6); v=v-[0,0,l*.46]; v=np.stack([v[:,2],v[:,0],v[:,1]],1); ca,sa=np.cos(yaw),np.sin(yaw); return np.stack([x+v[:,0]*ca-v[:,1]*sa,y+v[:,0]*sa+v[:,1]*ca,z+v[:,2]+r*.86],1),f,c
def arch(cx,cy,z0,half,hp,g,w=.95,d=1.1,miss=(),scale=1.):
    L=[]; n=max(3,int(round(hp/.62)))
    for q in(-1,1):
        for k in range(n): L.append(block(cx+q*half+g.normal()*.02,cy,z0+(k+.5)*hp/n,w*g.uniform(.96,1.05),d,hp/n*1.02,g.uniform(1,90),g.normal()*.008))
        L.append(block(cx+q*half,cy-.05,z0+hp+.10,w*1.28,d*1.2,.26,g.uniform(1,90)))
    m=11; R=half
    for k in range(m):
        if k in miss: continue
        a=pi*(k+.5)/m; rr=R; L.append(block(cx+rr*np.cos(a),cy,z0+hp+.23+rr*np.sin(a),w*1.02,d,pi*R/m*1.03,g.uniform(1,90),a+g.normal()*.012))
    return L
def vines(P0,n,g,l=(.5,1.5),leaf=.10):
    out=[]
    for k in range(n):
        p=np.asarray(P0(g)); h=g.uniform(*l); s=np.linspace(0,1,24); P=p+np.c_[.06*np.sin(s*5+k)*h,s*0-.02,-h*s]; out.append(tube(P,np.linspace(.012,.004,24),5,(.05,.04,.035))); m=int(26*h)+4; i=g.integers(1,24,m); out.append(leaves(IVY,P[i],np.c_[g.normal(size=m)*.8,g.normal(size=m)*.3-.2,-np.ones(m)],np.c_[g.normal(size=(m,1))*.4,-np.ones(m),g.normal(size=m)*.3+.3],leaf*g.uniform(.6,1.2,m),leaf*g.uniform(.6,1.2,m),tint(g,m,(.030,.045,.018),(.13,.14,.040))))
    return out
SKYSEED=5
def sky():
    ys,xs=np.mgrid[0:SH,0:SW]; xs=xs-OX;ys=ys-TOP; c=fogc(xs,ys); u=(xs-FW/2)/900; p=np.stack([u*1.1+ys/2600,ys/150+.35*fbm(np.stack([u*3,ys/200,u*0],-1),3),u*0+SKYSEED],-1); n=fbm(p,5); k=(st(n,.50,.68)*st(-ys,-420,-250)*(.35+.65*st(ys,-460,-100)))[...,None]; lit=np.exp(-((xs-FW/2)/950)**2-((ys-330)/330)**2)[...,None]
    c=c*(1-.75*k)+k*.75*(np.array([.12,.060,.125])*(1-lit)+np.array([.86,.30,.20])*lit); r=np.hypot(xs-FW/2-20,ys-392); s=st(-r,-86,-84)[...,None]; c=c*(1-s)+s*np.array([1.,.80,.46]); h=np.exp(-(np.maximum(r-85,0)/70))[...,None]*.45; c=c+(1-s)*h*np.array([.9,.42,.14])*(1-c); return Image.fromarray((np.clip(c,0,1)*255).astype('uint8')).convert('RGBA')
if what=='far':
    reset(SS,8,sun=(2.8,.6,1.4)); g=np.random.default_rng(6); L=[];F=[]
    # stepped temple on the left, colonnades, a hill line
    for k in range(7): w=9.5-1.25*k; L.append(block(-9.6,38,.6+1.15*k,w,w,1.2,30+k,n=16))
    L+= [block(-9.6-.9,38,9.2,.55,1.6,1.7,51),block(-9.6+.9,38,9.1,.55,1.6,1.5,52),block(-9.6,38,10.1,3.0,2,.5,53)]
    for q in(-1,1):
        for k in range(7):
            y=11+2.6*k; x=q*(3.6+.42*k)+(.3 if q>0 else 0); full=g.random()<.45; h=5.4 if full else g.uniform(1.6,4.8); L.append(column(x,y,.36,h,int(g.integers(1,99)),110,240,brk=None if full else h,moss=.4,z0=.8)); L.append(block(x,y,.65,1.1,1.1,.4,g.uniform(1,90)))
            if full: L.append(block(x,y,.8+h+.12,1.05,1.05,.30,g.uniform(1,90))); L.append(block(x+q*.5*g.uniform(0,1),y,.8+h+.5,g.uniform(1.2,2.2),.9,.5,g.uniform(1,90)))
    X,Y=np.meshgrid(np.linspace(-60,60,700),np.linspace(20,60,200)); Z=(fbm(np.stack([X*.10,Y*.10,X*0],-1),4)-.36)*12*st(Y,20,42)*(.25+.75*st(np.abs(X),4,22))-.5; hills=(np.stack([X,Y,Z],-1).reshape(-1,3),grid(700,200),np.tile([.07,.075,.05],(X.size,1)))
    for k in range(34):
        q=g.choice([-1,1]); y=g.uniform(14,32); x=q*g.uniform(3.2,9)*(y+8)/20; h=g.uniform(2.5,5.5); F.append(clump((x,y,.4+h*.5),(h*.13,h*.13,h*.52),900,g,.22,a=(.022,.030,.020),b=(.095,.10,.045)))
    add('pierre',join(L)); add('cypres',join(F),False); add('col',hills); im=look(raw('tfar.exr'),SS,ink=.8,fog=fog(12,26,.90),leaf=(2,),tone=.75); b=sky(); b.alpha_composite(im); b.convert('RGB').save(OUT+'/far.png')
if what=='mid':
    reset(SS,10,sun=(2.6,-.9,1.9)); g=np.random.default_rng(21); nx,ny=2600,1100; X,Y=np.meshgrid(np.linspace(-15,15,nx),-3.6+19.6*np.linspace(0,1,ny)**1.7); p=np.stack([X,Y,X*0],-1)
    wob=(fbm(p*1.3,2)-.5)*.10; ry=(Y+wob+20)/.82; iy=np.floor(ry); rx=(X+wob+40)/1.28+geo._T[(iy.astype(int)*37)&0xffff]*3; ix=np.floor(rx); idn=((ix*131+iy*977).astype(int))&0xffff; t1=geo._T[idn];t2=geo._T[(idn+7919)&0xffff]; ex=np.minimum(rx-ix,1-rx+ix)*1.28;ey=np.minimum(ry-iy,1-ry+iy)*.82; e=np.minimum(ex,ey)+(fbm(p*9,2)-.5)*.035; slab=st(e,.014,.040); step=np.clip(np.floor((Y-6.0)/.42)+1,0,5); wide=np.abs(X)<7.5; far=st(Y,1.0,3.5)
    gone=((t1>.86)*(.25+.75*far)>.5)|(st(np.abs(X)+fbm(p*.8,3)*3,5.4,6.4)*(Y>1.0)>.5); gone=gone&(step==0); col,n,f=stone(p,3.); cr=st(1-np.abs(2*fbm(p*1.5+40,4)-1)*9,.4,.9)*(t2>.5); col=col*(.72+.42*t2)[...,None]*(1-.72*cr)[...,None]*(.18+.82*slab)[...,None]
    soil=mix((.050,.040,.034),(.135,.105,.075),st(f,.3,.7)); ms=st(fbm(p*1.6+9,4)+.10*(1-slab)+.05*far,.55,.64); soil=mix(soil,(1,1,1),ms*0)*(1-ms[...,None])+mix(*geo.MOSS,st(f,.3,.7))*ms[...,None]; G=gone.astype(float); col=col*(1-G[...,None])+soil*G[...,None]; m2=ms*.65*(1-G); col=col*(1-m2[...,None])+mix(*geo.MOSS,st(f,.3,.7))*m2[...,None]
    Z=(slab*.022+(t1-.5)*.012+((rx-ix-.5)*(t2-.5)+(ry-iy-.5)*(t1-.5))*.035*(.3+far)-cr*.008+(f-.5)*.008)*(1-G)+G*((fbm(p*2,3)-.5)*.12*far-.02)+step*.175; add('dalles',(np.stack([X,Y,Z],-1).reshape(-1,3),grid(nx,ny),col.reshape(-1,3)))
    gz=lambda x,y:Z[int(np.clip(((y+3.6)/19.6)**(1/1.7)*(ny-1),0,ny-1)),int(np.clip((x+15)/30*(nx-1),0,nx-1))]
    L=arch(.1,8.8,.86,2.35,3.0,g,w=.80,d=1.0,miss=(3,4,5)); F=[]
    for sx,y,r,h,sd in((455,3.0,.33,None,31),(700,5.0,.32,2.3,37),(205,4.8,.34,None,38),(2140,3.2,.34,1.7,41),(1905,5.0,.32,None,43),(2390,4.4,.34,3.6,47)):
        x=wx(sx,y); z=gz(x,y); full=h is None; hh=8.2 if full else h; L.append(block(x,y,z+.02,r*3.1,r*3.1,.26,sd)); L.append(column(x,y,r,hh,sd,300,int(150*hh)+150,brk=None if full else hh,z0=z+.12)); F.append(tuple(a for a in ivy(x,y,r,sd,g,3,.10,(1.0,3.2 if full else hh)))) if False else None
        # roots gripping the shaft
        for k in range(4): s=np.linspace(0,1,60); a0=g.uniform(-2.9,-.2); top=min(hh*.9,g.uniform(1.6,4.6)); th=a0+g.uniform(-1.4,1.4)*s+.25*np.sin(s*7+k); zz=top*(1-s)+.02; R=col_r(th,zz,r,0)+.02+.35*st(s,.9,1)*g.random(); L.append(tube(np.c_[x+np.cos(th)*R,y+np.sin(th)*R,z+.12+zz],np.linspace(.018,.045,60)*g.uniform(.7,1.2),8,(.115,.085,.070)))
        if full: F+=vines(lambda g,x=x,y=y,r=r:(x+g.uniform(-1,1)*r,y-r-.05,g.uniform(2.6,4.8)),7,g,(.5,1.7))
        else: F.append(clump((x+.1,y-.12,z+hh+.10),(r*.9,r*.8,.16),260,g,.10,a=(.030,.045,.018),b=(.14,.15,.040)))
    for sx,y,r,l,sd,yw in((905,4.6,.32,1.15,61,.35),(1690,4.2,.33,1.5,67,-.5),(560,2.5,.30,.75,71,.9),(2030,2.2,.30,.8,73,-.9)): x=wx(sx,y); L.append(drum(x,y,gz(x,y)-.05,r,l,sd,yw))
    for k in range(26):
        y=g.uniform(1.9,8); sx=g.uniform(-60,FW+60)
        if abs(sx-FW/2)<330 and y<8: continue
        x=wx(sx,y); s=g.uniform(.14,.42); L.append(block(x,y,gz(x,y)+s*.3,s*g.uniform(1,1.6),s,s*.8,g.uniform(1,90),g.normal()*.25,g.uniform(0,3)))
    F+=vines(lambda g:(.1+g.choice([-1,1])*g.uniform(1.5,2.7),8.2,g.uniform(4.6,5.9)),26,g,(.5,1.9),.13)
    for k in range(80):
        y=g.uniform(1.6,7); sx=g.uniform(-140,FW+140); e=abs(sx-FW/2)/(FW/2)
        if e<.42+.1*g.random(): continue
        x=wx(sx,y); F.append(fern((x,y,gz(x,y)),g,7,g.uniform(.30,.62),a=(.032,.045,.020),b=(.150,.145,.045)))
    for k in range(26): y=g.uniform(4,9); q=g.choice([-1,1]); sx=FW/2+q*g.uniform(900,1350); F.append(clump((wx(sx,y),y,g.uniform(4.0,6.8)),(.75,.5,.34),420,g,.15,a=(.022,.032,.016),b=(.12,.12,.038)))
    n=60000; x=g.uniform(-12,12,n);y=-3.2+10*g.random(n)**1.2; i=np.clip(((y+3.6)/19.6)**(1/1.7)*(ny-1),0,ny-1).astype(int); j=np.clip((x+15)/30*(nx-1),0,nx-1).astype(int); den=(G[i,j]*ms[i,j]*.5+(1-slab[i,j])*(1-G[i,j])*st(fbm(np.c_[x,y,x*0]*1.2,2),.5,.62)*.8)*(step[i,j]==0); k=g.random(n)<den*(.35+.65*st(y,.5,2)); gr=grass(np.c_[x,y,Z[i,j]-.02][k],g,.06+.13*st(y[k],.4,2.4),a=(.050,.052,.022),b=(.24,.20,.075))
    add('pierre',join(L)); add('feuilles',join([f for f in F if f]),False); add('herbe',gr,False)
    look(raw('tmid.exr'),SS,ink=.88,fog=fog(9.4,13,.88),leaf=(3,4),flat=(1,),tone=.62,rimside=0.).save(OUT+'/mid.png')
geo.tree_r=col_r; geo.BEND=0.   # from here the snake and the ivy lie on the columns
TR={'L':(wx(0,-.62)-.06,-.62,.50,11,1),'R':(wx(1600,-.62)+.05,-.62,.52,23,-1)}
if what=='front':
    reset(SS,10,sun=(2.0,-2.0,2.4)); g=np.random.default_rng(3); F=[]
    for n,(x,y,r,sd,s) in TR.items():
        L=[column(x,y,r,4.8,sd,int(1100*SS),int(1900*SS),brk=3.25 if n=='L' else None,back=False,moss=.6)]
        for k in range(9):
            q=np.linspace(0,1,140); a0=(-.1 if s>0 else -pi+.1)-s*g.uniform(0,1.5); top=3.0 if n=='L' else g.uniform(3.2,4.7); th=a0+g.uniform(-.8,.8)*q+.22*np.sin(q*g.uniform(5,11)+k); zz=top*(1-q); R=col_r(th,zz,r,0)+.012+.30*st(q,.94,1)*g.random(); L.append(tube(np.c_[x+np.cos(th)*R,y+np.sin(th)*R,zz],np.linspace(.018,.060,140)*g.uniform(.6,1.15)*(1+.15*np.sin(q*40)),10,(.130,.098,.080)))
        add('c'+n,join(L)); add('s'+n,snake(x,y,r,sd,s,0.)).visible_camera=False; F.append(ivy(x,y,r,sd,g,2,.085,(1.8,3.0)))
        if n=='R': F+=vines(lambda g:(x-r*g.uniform(-.2,1.0),y-r-.03,g.uniform(3.0,4.4)),7,g,(.4,1.2),.09)
        else: F.append(clump((x+.12,y-.1,3.28),(.42,.34,.16),420,g,.10,a=(.030,.045,.018),b=(.14,.15,.040)))
    geo_f=join(F); geo_f=(geo_f[0],geo_f[1],geo_f[2]*np.array([.95,.70,.75])); add('lierre',geo_f,False); look(raw('tfront.exr'),SS,ink=.9,rim=.8,tone=.62,leaf=(5,)).save(OUT+'/front.png')
if what=='plante':
    N=int(sys.argv[3]); reset(SS,10,sun=(2.0,-2.0,2.4)); g=np.random.default_rng(N+60); k=N%2; W=N>1; x=wx((20 if W else 150) if not k else(1580 if W else 1450),-1.2)
    add('f',fern((x,-1.2,-.02),g,12,.50 if W else .62,a=(.032,.045,.020),b=(.165,.150,.045))); add('g',grass(np.c_[x+g.normal(size=130)*.22,-1.2+g.normal(size=130)*.08,np.full(130,-.03)],g,.32,a=(.050,.050,.022),b=(.26,.21,.080)),False); look(raw('tp%d.exr'%N),SS,ink=.85,leaf=(1,2),tone=.68).save(OUT+'/fern%d.png'%N)
if what=='serpent':
    n=sys.argv[3]; a,b=eval(sys.argv[4]); x,y,r,sd,s=TR[n]; X0,X1,YB=((0,560) if n=='L' else(SW-560,SW))+(734,)
    reset(SS,12,sun=(2.0,-2.0,2.4)); add('tr',column(x,y,r,3.7,sd,300,500,back=False)).is_holdout=True; i0=reset.i; q=bpy.context.scene.render; q.use_border=q.use_crop_to_border=True; q.border_min_x=X0/SW;q.border_max_x=X1/SW;q.border_min_y=1-YB/SH;q.border_max_y=1
    for i in range(a,b):
        t=i/48; v,f,c=snake(x,y,r,sd,s,t,max(0,math.sin((t-.55)/.22*pi)) if .55<t<.77 else 0)
        # black scales, ember saddles; ivory belly, eye and tongue unchanged
        body=np.arange(len(c))<2400*88; mx=c.max(1);mn=c.min(1); sat=(mx-mn)/np.maximum(mx,1e-4); red=st(c[:,0]/np.maximum(c[:,1],1e-4),3.2,4.6)*body; pale=(1-st(sat,.60,.72))*body*(mx>.05); l=mx[:,None]
        blk=l*np.array([.24,.21,.30]); emb=l*np.array([2.35,.80,.10]); o=blk*(1-red[:,None])+emb*red[:,None]; o=o*(1-pale[:,None])+c*np.array([.80,.62,.52])*pale[:,None]; c=np.where(body[:,None],o,c)
        ob=add('s',(v,f,c)); look(raw('t%s%d.exr'%(n,i)),SS,ink=.92,rim=.9,tone=1.0,size=(X1-X0,YB)).save(OUT+'/sn%s%02d.png'%(n,i)); m=ob.data; bpy.data.objects.remove(ob); bpy.data.meshes.remove(m); reset.i=i0
print(what,round(time.time()-T0),'s')
