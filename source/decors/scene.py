"""python scene.py far|mid|front|snake [ss]"""
from rend import *
import time
what=sys.argv[1]; SS=float(sys.argv[2]) if len(sys.argv)>2 else 1.; T0=time.time(); OUT='out'; os.makedirs(OUT,exist_ok=True)
TR={'L':(wx(0,-.62)-.06,-.62,.50,11,1),'R':(wx(1600,-.62)+.05,-.62,.52,23,-1)}   # x,y,radius,seed,side
def glow(xs,ys): return np.exp(-(((xs-FW/2-60)/(560 if FW<2000 else 800))**2+((ys-330)/330)**2))
def fogc(xs,ys):
    k=glow(xs,ys)[...,None]; t=np.clip(ys/800,0,1)[...,None]; base=np.array([.30,.43,.42])*(1-t)+np.array([.50,.60,.50])*t; return base*(1-k)+np.array([.985,.915,.700])*k
def fog(k0,kd,mx):
    def f(d,xs,ys): a=(1-np.exp(-np.maximum(d-k0,0)/kd))*mx; return np.clip(a*(.78+.34*glow(xs,ys)),0,.97),fogc(xs,ys)
    return f
def front(shadow=True):
    for n,(x,y,r,sd,s) in TR.items():
        add('t'+n,trunk(x,y,r,4.8,sd,int(1100*SS),int(1950*SS),back=False))
if what=='far':
    # three curtains of trunks, each only told apart by the mist
    reset(SS,6); g=np.random.default_rng(5); L=[];F=[];B=[]
    for y0,y1,n,r in((7,10,17,(.20,.42)),(12,17,25,(.22,.45)),(20,30,40,(.3,.55))):
        for k in range(n):
            y=g.uniform(y0,y1); X=wx(-150+(FW+300)*(k+g.uniform(.1,.9))/n,y); sx=scr(X,0*y+y,1)[0]
            if y<18 and FW/2-400<sx<FW/2+400 and (y<11 or g.random()<.6): continue
            L.append(trunk(X,y,g.uniform(*r),18.5,int(g.integers(1,999)),90,420,moss=.8,bend=g.uniform(-.5,.5)))
            for q in range(5):
                z=g.uniform(3,14);a=g.choice([-1,1]);l=g.uniform(1,2.6);P=cat([(X,y,z),(X+a*l*.4,y-.2,z+.3),(X+a*l,y-.4,z+g.uniform(.2,1.2))],14); L.append(tube(P,np.linspace(.09,.02,14),7,(.13,.09,.06)))
                F.append(clump(P[-1],(1.0,.7,.55),260,g,.20))
    for k in range(190):
        y=g.uniform(6,20); sx=g.uniform(-150,FW+150); X=wx(sx,y); top=1.3+(418+TOP)/PPM*(D+y)/D; h=(.05+.40*abs(sx-FW/2-40)/(FW/2))*(top-1.3); F.append(clump((X,y,top+.2-h*g.uniform(0,1)),(1.2,.7,.6),420,g,.20))
    for k in range(72):
        y=g.uniform(6,14); sx=g.uniform(-150,FW+150)
        if FW/2-260<sx<FW/2+260 and y<10: continue
        B.append(clump((wx(sx,y),y,g.uniform(.1,.4)),(g.uniform(.5,1),.5,g.uniform(.35,.8)),420,g,.15))
    add('trunks',join(L)); add('leaves',join(F),False); add('bush',join(B),False)
    look(raw('far.exr'),SS,ink=.8,fog=fog(12.5,8.5,1.),leaf=(2,3)).save(OUT+'/far.png')
if what=='mid':
    reset(SS,10); g=np.random.default_rng(8); G,dirt,z=ground(-15,15,-3.6,16,2300,900,g); add('ground',G); gv=G[0]; flat=dirt.ravel()
    def gz(X,Y): 
        i=np.clip((np.sqrt(np.sqrt(1))*np.clip((np.asarray(Y)+3.6)/19.6,0,1)**(1/1.8)*899).astype(int),0,899); j=np.clip(((np.asarray(X)+15)/30*2299).astype(int),0,2299); return z[i,j],dirt[i,j]
    L=[];F=[];B=[];R=[]
    for sx,y,r,sd in((265,2.6,.34,31),(470,4.4,.30,37),(2270,3.0,.38,41),(2060,5.0,.27,43),(110,4.2,.3,47),(2470,4.6,.33,53),(700,5.8,.25,59),(1840,6.2,.24,61),(590,7.0,.2,67),(1960,7.2,.2,71)):
        X=wx(sx,y); L.append(trunk(X,y,r,8.8,sd,360,1200,bend=.25)); F.append(ivy(X,y,r,sd,g,3,.10,(1.2,3.5)))
        for q in range(8):
            zz=g.uniform(2.3,3.6) if q<4 else g.uniform(3.6,6.4);a=(1 if sx<FW/2 else -1)*(1 if q else -1);l=g.uniform(.9,1.9);P=cat([(X,y,zz),(X+a*l*.4,y-.3,zz+.16),(X+a*l,y-.6,zz+g.uniform(-.1,.5))],16);L.append(tube(P,np.linspace(.075,.016,16),8,(.15,.105,.07)))
            for m in(8,12,15): F.append(clump(P[m]+[0,0,-.05],(.42,.32,.22),230,g,.13))
    for sx,y,w,h,sd in((860,5.0,.36,1.75,3),(1640,5.4,.33,1.45,6),(1790,4.0,.30,1.0,9)): R.append(menhir(wx(sx,y),y,w,h,sd,g.uniform(-.09,.09)))
    # hanging foliage under the top edge, thicker at the sides
    for k in range(230):
        y=g.uniform(1.6,5); sx=g.uniform(-140,FW+140); e=abs(sx-FW/2)/(FW/2); top=1.3+(418+TOP)/PPM*(D+y)/D
        if g.random()>.35+e: continue
        F.append(clump((wx(sx,y),y,top+.12-g.uniform(0,1)*(.55+1.9*e**1.3)),(.50,.35,.26),330,g,.13))
    for k in range(210):
        y=g.uniform(1.5,7); sx=g.uniform(-140,FW+140); e=abs(sx-FW/2)/(FW/2)
        if y<2.0+2.6*(1-e)+ .4: continue
        X=wx(sx,y); q=float(gz(X,y)[0])
        if g.random()<.62: B.append(fern((X,y,q),g,8,g.uniform(.45,.85)))
        else: B.append(clump((X,y,q+.12),(.42,.35,.32),380,g,.11))
    n=95000; X=g.uniform(-12,12,n);Y=-3.2+10.6*g.random(n)**1.3; q,di=gz(X,Y); den=st(fbm(np.c_[X*1.3,Y*1.3,X*0+3],3),.40,.60)*(1-di)*(.25+.75*st(Y,.3,1.6)); k=g.random(n)<den; B.append(grass(np.c_[X,Y,q-.01][k],g,.05+.17*st(Y[k],.4,2.6),w=.017))
    n=2500; X=g.uniform(-9,9,n);Y=g.uniform(-3.2,5,n); q,_=gz(X,Y); t=g.random(n)*2*pi; lv=leaves(OVAL,np.c_[X,Y,q+.012],np.c_[np.cos(t),np.sin(t),t*0+.08],np.c_[g.normal(size=(n,2))*.25,np.ones(n)],.075*g.uniform(.6,1.2,n),.075*g.uniform(.6,1.2,n),tint(g,n,(.30,.10,.025),(.50,.30,.06)))
    add('trunks',join(L)); add('leaves',join(F),False); add('under',join(B),False); add('stones',join(R)); add('fallen',lv,False)
    look(raw('mid.exr'),SS,ink=.85,fog=fog(8.7,6.8,.93),leaf=(3,4,6),flat=(1,)).save(OUT+'/mid.png')
if what=='front':
    reset(SS,10); front(); g=np.random.default_rng(14); F=[]
    for n,(x,y,r,sd,s) in TR.items():
        F.append(ivy(x,y,r,sd,g,4,.088,(1.0,3.6))); add('s'+n,snake(x,y,r,sd,s,0.)).visible_camera=False
    add('ivy',join(F),False)
    im=look(raw('front.exr'),SS,ink=.9,leaf=(5,),rim=.8,tone=.80); im.save(OUT+'/front.png')
if what=='ferns':
    reset(SS,10); g=np.random.default_rng(int(sys.argv[3])); k=int(sys.argv[3])%2
    W=int(sys.argv[3])>1; x=wx((20 if W else 150) if not k else(1580 if W else 1450),-1.2); add('f',fern((x,-1.2,-.02),g,13,.52 if W else .66,up=1.)); add('g',grass(np.c_[x+g.normal(size=130)*.20,-1.2+g.normal(size=130)*.08,np.full(130,-.03)],g,.30),False)
    im=look(raw('f%s.exr'%sys.argv[3]),SS,ink=.85,leaf=(1,2),tone=.85); print(im.getbbox()); im.save(OUT+'/fern%s.png'%sys.argv[3])
if what=='snake':
    n=sys.argv[3]; a,b=eval(sys.argv[4]); NF=48; x,y,r,sd,s=TR[n]; X0,X1,YB=((0,560) if n=='L' else(SW-560,SW))+(734,)
    reset(SS,12); add('tr',trunk(x,y,r,3.7,sd,500,800,back=False)).is_holdout=True; i0=reset.i
    q=bpy.context.scene.render; q.use_border=q.use_crop_to_border=True; q.border_min_x=X0/SW;q.border_max_x=X1/SW;q.border_min_y=1-YB/SH;q.border_max_y=1
    for i in range(a,b):
        t=i/NF; o=add('s',snake(x,y,r,sd,s,t,max(0,math.sin((t-.55)/.22*pi)) if .55<t<.77 else 0))
        look(raw('s%s%d.exr'%(n,i)),SS,ink=.92,rim=.7,tone=1.12,size=(X1-X0,YB)).save(OUT+'/sn%s%02d.png'%(n,i)); m=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(m); reset.i=i0
print(what,round(time.time()-T0),'s')
