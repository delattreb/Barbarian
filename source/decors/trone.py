"""FW=2560 TALL=1 python trone.py mid SS ; FW=1600 TALL=1 python trone.py front SS ; FW=1600 python trone.py plante SS N ; python trone.py serpent
The boss's throne room. Shapes shared with arene.py; heads come from spectateurs/heads.py (headN.npz)."""
src=open('arene.py').read(); exec(src[:src.index("if what in('mid'")])
OUT='out-trone'; os.makedirs(OUT,exist_ok=True)
rend.LIGHT[:]=[(.17,.17,.30),(.40,.42,.62),(.80,.84,1.10),(.95,.30,.30)]; rend.TORCH=(2.7,1.0,.30)
BLK=((.050,.050,.066),(.185,.182,.215)); IRON=((.030,.030,.038),(.150,.145,.160)); BONE=((.19,.165,.135),(.50,.44,.35)); RED=((.10,.008,.014),(.34,.030,.034))
def fogc(xs,ys): t=np.clip((ys+300)/1000,0,1)[...,None]; k=np.exp(-((xs-FW/2)/620)**2)[...,None]; return (np.array([.020,.016,.030])*(1-t)+np.array([.040,.034,.056])*t)+np.array([.085,.012,.022])*k*np.exp(-((ys-60)/330)**2)[...,None]
fog=lambda d,xs,ys:(np.clip((1-np.exp(-np.maximum(d-11,0)/9))*.80+.35*st(np.abs(xs-FW/2),620,1100),0,.92),fogc(xs,ys))
def ribbed(x,y,r,z0,z1,seed,nz=700):
    """clustered pier: eight shafts around a core, moulded base and capital"""
    th=np.linspace(0,2*pi,360,endpoint=False); z=np.linspace(z0,z1,nz); TH,Z=np.meshgrid(th,z); e=lambda a,w,k:k*np.exp(-((Z-a)/w)**2)
    R=r*(.80+.26*np.abs(np.cos(TH*4))**.6)+e(z0+.12,.10,r*.45)+e(z0+.42,.05,r*.22)+e(z1-.10,.09,r*.40)+e(z1-.42,.05,r*.18); c,h=masonry(TH*r,Z,seed,1.6,.62,BLK); R=R+h*.4; c=c*(.55+.55*np.abs(np.cos(TH*4))**.8)[...,None]
    return np.stack([x+np.cos(TH)*R,y+np.sin(TH)*R,Z],-1).reshape(-1,3),grid(360,nz,True),c.reshape(-1,3)
def arch(x0,x1,y,z0,h,r,seed,n=160,axis=0):
    """pointed arch: two arcs meeting at the top"""
    w=abs(x1-x0)/2; t=np.linspace(0,1,n); L=[]
    for s in(-1,1):
        u=-s*w*(1-t**1.0)*0+s*w*np.cos(t*pi/2)**.75; z=z0+h*np.sin(t*pi/2)**.95; m=(x0+x1)/2; P=np.stack([m+u,np.full(n,y),z],1) if axis==0 else np.stack([np.full(n,y),m+u,z],1); L.append(tube(P,r*(1+.10*(np.abs(((t*22)%1)-.5)<.42)),14,(.105,.102,.125))); L.append(tube(P*[1,1,1]+(np.array([0,-r*.8,-r*.7])),np.full(n,r*.45),10,(.13,.125,.15)))
    return join(L)
def horn(P,r,col=(.30,.26,.20),n=90): P=cat(P,n); t=np.linspace(0,1,n); v,f,_=tube(P,r*(1-t)**.75*(1+.05*np.sin(t*70))+.004,18); c=mix(np.array(col),np.array(col)*.22,t)*(.75+.35*(np.sin(t*70)>-.2))[:,None]; return v,f,np.repeat(c,18,0)
def sword(at,ang,L=1.05,yaw=0.,col=(.30,.30,.34)):
    """blade up from `at`, leaning by ang in the picture plane"""
    s=np.linspace(0,1,40); w=.030*np.interp(s,[0,.85,1],[1,.8,.05]); V=np.concatenate([np.c_[q*w,k*np.full(40,.007)*(abs(q)<.5),s*L] for q,k in((-1,0),(0,-1),(1,0),(0,1))]); F=np.concatenate([np.c_[np.arange(39)+a*40,np.arange(39)+b*40,np.arange(39)+1+b*40,np.arange(39)+1+a*40] for a,b in((0,1),(1,2),(2,3),(3,0))]); C=np.tile(col,(160,1))*(.55+.7*fbm(V*30+at[0]*9,3))[:,None]; ru=st(fbm(V*14+at[0]*5,3),.52,.66)[:,None]; C=C*(1-ru)+np.array([.13,.050,.025])*ru
    H=[(V,F,C),tube([(-.13,0,-.01),(-.05,0,.0),(.05,0,.0),(.13,0,-.01)],[.014,.017,.017,.014],10,(.20,.145,.06)),tube([(0,0,0),(0,0,-.09),(0,0,-.19)],[.016,.018,.015],10,(.10,.055,.035)),ell((0,0,-.215),(.030,.024,.030),(.21,.15,.06))]; v,f,c=join(H); c_,s_=np.cos(yaw),np.sin(yaw); v=np.c_[v[:,0]*c_-v[:,1]*s_,v[:,0]*s_+v[:,1]*c_,v[:,2]]; c_,s_=np.cos(ang),np.sin(ang); return np.c_[v[:,0]*c_+v[:,2]*s_,v[:,1],-v[:,0]*s_+v[:,2]*c_]+np.asarray(at),f,c
DY=7.4; DZ=.22; NS=6; DT=DZ*NS   # first step, riser, count, height of the platform
def dais():
    L=[]
    for k in range(NS):
        w=3.55-.30*k; y=DY+.36*k; u=np.linspace(-w,w,1100); L.append(wall((-w,y,k*DZ),(1,0,0),(0,0,1),(0,-1,0),2*w,DZ,1100,40,60+k,1.2,DZ*1.02,BLK)); X,Y=np.meshgrid(u,np.linspace(y-.03,y+(.40 if k<NS-1 else 3.4),40)); c,h=masonry(X+k,Y,70+k,1.2,.9,BLK); L.append((np.stack([X,Y,(k+1)*DZ+h*.1],-1).reshape(-1,3),grid(1100,40),(c*1.25).reshape(-1,3)))
    return L
def carpet():
    # worn strip, down the steps and onto the floor, torn at its end
    S=[(DY+2.2,DT+.02)]
    for k in reversed(range(NS)): S+=[(DY+.36*k-.045,(k+1)*DZ+.025),(DY+.36*k-.055,k*DZ+.06)]
    S+=[(DY-.4,.025),(DY-3.1,.025)]; S=np.array(S); l=np.r_[0,np.cumsum(np.hypot(*np.diff(S,axis=0).T))]; t=np.linspace(0,l[-1],700); y=np.interp(t,l,S[:,0]);z=np.interp(t,l,S[:,1]); u=np.linspace(-1,1,260); U,T=np.meshgrid(u,t); w=.62+.05*fbm(np.stack([np.sign(U)*3,T*3,U*0],-1),3); end=st(T-l[-1]+1.1*fbm(np.stack([U*6,T*.6,U*0],-1),3)+.12,-.02,.02); p=np.stack([U*w*9,T*9,U*0],-1); c=mix(*RED,st(fbm(p,3),.3,.7))*(.55+.5*fbm(p*.35,3))[...,None]; b=(np.abs(np.abs(U)-.86)<.045)[...,None]; c=np.where(b,np.array([.20,.135,.045])*(.5+.6*fbm(p*2,2))[...,None],c); st_=st(fbm(p*np.array([.22,.16,1])+8,3),.56,.64)[...,None]; c=c*(1-.7*st_)
    Z=np.interp(T,t,z)+.012*fbm(p*.6,2)-.3*end; return np.stack([U*w,np.interp(T,t,y),Z],-1).reshape(-1,3),grid(260,700),c.reshape(-1,3)
def throne():
    y=DY+3.0; b=DT; L=[]; B=lambda c,s,k,a=0.,yaw=0.: L.append(stoneblock(c,s,k,a,yaw,BLK))
    B((0,y-.1,b+.16),(2.70,1.7,.34),1); B((0,y-.05,b+.62),(1.90,1.35,.62),2); B((0,y-.72,b+.92),(1.98,.16,.10),3)
    for s in(-1,1): B((s*1.10,y-.10,b+.86),(.40,1.40,1.12),5+s); B((s*1.10,y-.22,b+1.50),(.50,1.45,.20),8+s); B((s*1.02,y+.52,b+2.0),(.44,.50,3.4),11+s); L.append(skull((s*1.10,y-.98,b+1.50),.23,s*-.12,.12,0,31+s,IRON))
    # back slab with a pointed head, carved with a sunken panel
    u,v=np.meshgrid(np.linspace(-1,1,500),np.linspace(0,1,800)); z=b+.9+v*3.75; w=1.02*np.interp(v,[0,.62,.80,.93,1],[1,1,.70,.28,.03]); X=u*w; c,h=masonry(X+5,z,91,3.0,1.6,BLK); e=np.minimum((1-np.abs(u))*w,(1-v)*2.2); pn=st(e,.16,.20)-st(e,.24,.27)+0; rel=.10*st(e,0,.05)-.10*pn-.05*st(e,.27,.30); rune=st(np.abs(np.sin(X*19+3*np.sin(z*3))*np.sin(z*11)),.86,.95)*st(e,.34,.40); c=c*(1-.6*pn)[...,None]*(1-.7*rune)[...,None]; L.append((np.stack([X,y+.62-.18-rel-h*.4+.02*rune,z],-1).reshape(-1,3),grid(500,800),c.reshape(-1,3)))
    # great horned skull over the seat, horns and ribs of iron spreading from the back
    L.append(skull((0,y+.10,b+3.42),.44,0,.28,0,77,BONE))
    for s in(-1,1):
        L.append(horn([(s*.30,y+.10,b+3.58),(s*.78,y+.02,b+3.70),(s*1.22,y-.05,b+4.10),(s*1.36,y-.02,b+4.72),(s*1.18,y+.05,b+5.25)],.135,(.34,.29,.22)))
        for k,(a,l) in enumerate(((.95,1.35),(.62,1.75),(.34,2.05))): p=np.array([s*(1.02-.16*k),y+.46,b+3.0+.42*k]); d=np.array([s*np.sin(a),0,np.cos(a)]); L.append(horn([p,p+d*l*.5+[s*.05,0,0],p+d*l*.8+[0,0,.06],p+d*l+[-s*.05,0,.16]],.075,(.10,.095,.11)))
    return L
def fur():
    g=np.random.default_rng(4); n=5200; u=g.random(n); y=DY+3.0; x=g.uniform(-.74,.74,n); s=g.random(n); Y=np.where(s<.5,y-.60+s*1.7,y-.80); Z=np.where(s<.5,DT+.96,DT+.96-(s-.5)*1.1*(1+.25*np.sin(x*9))); D=np.c_[g.normal(size=n)*.3,np.full(n,-.7),np.full(n,-.8)]; N=np.c_[g.normal(size=n)*.3,np.full(n,-.8),np.full(n,.8)]; l=g.uniform(.07,.13,n); return leaves(BLADE,np.c_[x,Y,Z],D,N,l,l*.2,mix((.035,.028,.026),(.17,.135,.11),g.random(n)))
def back():
    """apse: three lancets of blood-red glass behind the throne"""
    Y=13.2; ar=lambda c,w,h:lambda u,v:np.where(v<h,w-np.abs(u-c),w-np.where(v<h,0,np.hypot(np.abs(u-c)+w*.6,(v-h)*.75)-w*.6)); H=[ar(c,w,h) for c,w,h in((8-2.35,.52,6.2),(8.,.72,7.6),(8+2.35,.52,6.2))]; hole=lambda u,v:np.where(v>3.0,np.maximum.reduce([k(u,v) for k in H]),-1)
    L=[wall((-8,Y,0),(1,0,0),(0,0,1),(0,-1,0),16,12,1900,1400,44,1.3,.60,BLK,hole=hole)]; G=[]; X,Z=np.meshgrid(np.linspace(-3.4,3.4,900),np.linspace(2.9,9.6,900)); p=np.stack([X,Z,X*0],-1); cell=fbm(p*1.6,3); lead=np.minimum(np.abs(np.sin(X*7+Z*3.2)),np.abs(np.sin(X*7-Z*3.2)))<.10; c=mix((.55,.02,.03),(1.55,.24,.12),st(fbm(p*2.3+4,2)+.10*np.sin(Z*2),.3,.7)); c=c*(.45+.75*np.exp(-(X/2.2)**2-((Z-6.2)/2.6)**2))[...,None]; c=np.where(lead[...,None],c*.10,c); return L,[(np.stack([X,np.full_like(X,Y+.5),Z],-1).reshape(-1,3),grid(900,900),c.reshape(-1,3))]
def nave():
    L=[]
    for y in(2.6,5.6,8.8,12.2):
        for s in(-1,1): L.append(ribbed(s*4.75,y,.40,0,5.0,int(y*10)+s)); L.append(ribbed(s*4.75,y,.30,5.0,9.,int(y*10)+s+3,300))
        if y>8: L.append(arch(-4.75,4.75,y,5.0,3.4,.20,int(y)))
    for y0,y1 in((2.6,5.6),(5.6,8.8),(8.8,12.2)):
        for s in(-1,1): L.append(arch(y0,y1,s*4.75,4.9,1.5,.17,3,axis=1))
    for s in(-1,1): L.append(wall((s*7.2,-1,0),(0,1,0),(0,0,1),(-s,0,0),15,10,1000,700,50+s,1.3,.6,BLK))
    return L
def cloth(x,y,z,w,h,seed):
    u,v=np.meshgrid(np.linspace(-1,1,220),np.linspace(0,1,420)); p=np.stack([u*3,v*4,u*0+seed],-1); f=np.sin(u*7+seed+1.2*np.sin(v*3+seed))*.07*(.4+v); tear=v-(.80+.22*fbm(np.stack([u*5,u*0,u*0+seed],-1),3)); c=mix(*RED,st(fbm(p*3,3),.3,.7))*(.50+.5*fbm(p,3)+f*2.5)[...,None]; d=np.minimum.reduce([np.abs(u-.20*k+.25*(v-.45))+.9*np.maximum(np.abs(v-.45)-.17+.03*abs(k),0) for k in(-1.6,0,1.6)]); c=np.where((d<.035)[...,None],np.array([.030,.012,.016]),c); c=np.where((np.abs(np.abs(u)-.90)<.03)[...,None],np.array([.15,.10,.035]),c)
    V=np.stack([x+u*w*(1-.06*v),y+f,z-v*h],-1).reshape(-1,3); F=grid(220,420); return V,F[(tear.reshape(-1)[F]<0).all(1)],c.reshape(-1,3)
# stakes: x, y, height, head, turn, lean ; the empty one waits nearest the throne
STAKES=[(-1.98,5.6,2.50,3,.30,.04),(-2.85,5.0,2.62,0,.42,-.05),(-3.62,4.2,2.36,1,.60,.05),(-2.55,6.6,3.12,'s',.2,-.03),(1.62,5.0,2.95,None,0,.0),(2.88,5.0,2.55,2,-.40,.04),(3.62,4.2,2.40,4,-.62,-.05),(2.22,6.4,2.98,5,-.25,.03)]
HS=1.72
def stakes():
    L=[];Q=[]
    for i,(x,y,z,k,yaw,lean) in enumerate(STAKES):
        n=120; t=np.linspace(0,1,n); top=z+(.30 if k is None else .10); P=np.c_[x+lean*t*z*.3+.02*np.sin(t*7+i),y+t*0,t*top]; th=np.linspace(0,2*pi,24,endpoint=False); v,f,_=tube(P,.050*np.interp(t,[0,.90,1],[1.15,.85,.04]),24); T=np.repeat(t,24); A=np.tile(th,n); p=np.stack([np.cos(A)*2,np.sin(A)*2,T*3+i],-1); c=mix((.055,.038,.028),(.22,.155,.105),st(fbm(p*np.array([3,3,1.2]),3),.3,.7)); c=np.where((T>.93)[:,None],c*1.9 if k is None else c,c)
        if k is not None: bl=st(fbm(np.stack([np.cos(A)*2.2,np.sin(A)*2.2,T*1.1+i],-1),2)+.9*(T-.80),.50,.58)[:,None]; c=c*(1-bl)+np.array([.150,.010,.012])*bl
        L.append((v,f,c)); u=np.linspace(0,2*pi,70); 
        for j in range(3): L.append(tube(np.c_[x+np.cos(u)*.060,y+np.sin(u)*.060,.55+.035*j+.012*np.sin(u+j)],np.full(70,.014),8,(.12,.085,.05)))
        a=g.uniform(0,6,9); 
        for j in range(9): s=g.uniform(.08,.17); L.append(stoneblock((x+np.cos(a[j])*.17,y+np.sin(a[j])*.14,s*.3),(s*1.3,s,s*.9),200+i*9+j,g.normal()*.4,a[j],BLK))
        q=np.array([x+lean*z*.3,y,z])
        if k=='s':
            v,f,c=skull(q+[0,0,.13],.20,yaw,.05,.16,9,BONE); L.append((v,f,c))
        elif k is not None:
            d=np.load('head%d.npz'%k); v=d['V']*HS; r=.10*(-1)**i; v=np.c_[v[:,0]*np.cos(r)+v[:,2]*np.sin(r),v[:,1],-v[:,0]*np.sin(r)+v[:,2]*np.cos(r)]; a=yaw; tl=-.10; v=np.c_[v[:,0],v[:,1]*np.cos(tl)-v[:,2]*np.sin(tl),v[:,1]*np.sin(tl)+v[:,2]*np.cos(tl)]; Q.append((np.c_[v[:,0]*np.cos(a)-v[:,1]*np.sin(a),v[:,0]*np.sin(a)+v[:,1]*np.cos(a),v[:,2]]+q-[0,0,.10],d['F'],d['C']))
    return L,Q
FIRES=[(-1.72,DY+1.55,DT,1.25,1.),(1.72,DY+1.55,DT,1.25,1.),(-4.02,2.9,0,1.55,1.),(4.02,2.9,0,1.55,1.)]   # braziers: x, y, floor, height, flame
def brazier(x,y,z0,h):
    z=np.linspace(0,1,60); th=np.linspace(0,2*pi,60,endpoint=False); TH,Z=np.meshgrid(th,z); R=.10+.20*Z**.55+.02*(Z>.93); L=[(np.stack([x+R*np.cos(TH),y+R*np.sin(TH),z0+h-.26+.26*Z],-1).reshape(-1,3),grid(60,60,True),np.tile((.085,.080,.092),(3600,1)))]
    for k in range(3): a=k*2.094+.5; L.append(tube(cat([(x+np.cos(a)*.30,y+np.sin(a)*.24,z0+.02),(x+np.cos(a)*.10,y+np.sin(a)*.09,z0+h*.45),(x+np.cos(a)*.20,y+np.sin(a)*.18,z0+h-.12),(x+np.cos(a)*.33,y+np.sin(a)*.28,z0+h+.06)],40),np.full(40,.024),9,(.075,.070,.082)))
    return L
if what=='mid':
    reset(SS,40,sun=(-1.0,-2.2,3.4)); g=np.random.default_rng(6); V,G=back()
    for x,y,z0,h,f in FIRES: torch((x*.985,y-.35,z0+h+.42),80 if z0 else 62)
    torch((0,DY-1.0,3.4),26)
    v,f,c=floor(g); add('sol',(v*np.array([1.7,1.75,1])+[0,2.6,0],f,c*np.array([.62,.60,.66]))); add('nef',join(nave()+V)); add('vitrail',join(G)); add('marches',join(dais())); add('tapis',carpet()); add('trone',join(throne())); add('fourrure',fur())
    add('braseros',join(sum([brazier(x,y,z,h) for x,y,z,h,_ in FIRES],[]))); add('draps',join([cloth(s*3.35,11.6,7.9,.62,3.5,k+3) for k,s in enumerate((-1,1))]))
    L=[]
    for x,y,z0,z1 in((-1.75,10.6,4.3,9),(1.95,10.2,4.9,9),(-3.95,7.2,3.9,9),(3.85,6.6,4.4,9)):   # hanging chains
        for k in range(int((z1-z0)/.13)): u=np.linspace(0,2*pi,20); a=k%2*pi/2; L.append(tube(np.c_[x+np.cos(u)*.045*np.cos(a),y+np.cos(u)*.045*np.sin(a),z0+k*.13+np.sin(u)*.085],np.full(20,.015),6,(.09,.085,.10)))
        L.append(horn([(x,y,z0),(x+.02,y,z0-.18),(x+.13,y,z0-.25),(x+.20,y,z0-.10)],.026,(.10,.095,.11),40))
    add('chaines',join(L)); S,Q=stakes(); add('pieux',join(S)); add('tetes',join(Q))
    look(raw('tmid.exr'),SS,ink=.9,fog=fog,flat=(1,),leaf=(7,),tone=.50).save(OUT+'/mid.png')
    json.dump([[round(v,1) for v in scr(x,y-.1,z+h+.02)]+[round(f*8/(8+y)*1.75,2)] for x,y,z,h,f in FIRES],open(OUT+'/feux.json','w'))
geo.tree_r=col_r; geo.BEND=0.
TR={'L':(wx(0,-.62)-.06,-.62,.50,11,1),'R':(wx(1600,-.62)+.05,-.62,.52,23,-1)}
if what=='front':
    reset(SS,28,sun=(-.4,-2.2,3.2)); g=np.random.default_rng(3)
    for n,(x,y,r,sd,s) in TR.items():
        torch((x+s*2.6,1.2,2.9),58); nu=int(1000*SS); z=np.linspace(-.1,3.02,int(1300*SS)); th=np.linspace(-pi-.35,.35,nu); TH,Z=np.meshgrid(th,z); R=col_r(TH,Z,r,0)+.09*np.exp(-((Z-2.96)/.05)**2); tw=np.sin(TH*7+Z*4.2*s); sh=st(Z,.44,.50)*(1-st(Z,2.74,2.80)); p=np.stack([np.cos(TH)*2,np.sin(TH)*2,Z*2+sd],-1); no=fbm(p*3,4); cr=st(1-np.abs(2*fbm(p*.8+4,3)-1)*12,.4,.9); R=R-.055*st(-tw,.15,.95)*sh-.02*cr+.014*(no-.5); c=mix(*BLK,st(no,.32,.68))*1.35; c=c*(1-.62*st(-tw,.1,.8)*sh)[...,None]*(1-.7*cr)[...,None]
        runes=st(np.abs(np.sin(TH*16)*np.sin(Z*70+TH*8)),.72,.86)*(np.abs(Z-2.87)<.035); c=c*(1-.7*runes)[...,None]
        # carved mask: a horned head of black stone, looking at the fight
        q=[skull((x+s*.34,y-.36,3.30),.36,s*.62,.16,0,sd,((.050,.050,.066),(.21,.205,.24)))]
        for k in(-1,1): q.append(horn([(x+s*.34+k*.28,y-.22,3.52),(x+s*.34+k*.56,y-.26,3.56),(x+s*.34+k*.72,y-.40,3.78),(x+s*.34+k*.66,y-.50,4.12)],.115,(.13,.125,.15)))
        for k in range(5): q.append(horn([(x+s*(-.45+.26*k),y-.30,3.0),(x+s*(-.47+.27*k),y-.50,3.02),(x+s*(-.47+.27*k),y-.62,2.90)],.045,(.12,.115,.135),40))
        q.append(rev(x,y,np.linspace(3.0,4.4,300),col_r(0,np.linspace(3.,4.4,300),r*.86,0),500,sd+5,1.3,.6,BLK,half=True))
        add('c'+n,join([(np.stack([x+np.cos(TH)*R,y+np.sin(TH)*R,Z],-1).reshape(-1,3),grid(nu,len(z)),c.reshape(-1,3))])); add('k'+n,join(q)); add('s'+n,snake(x,y,r,sd,s,0.)).visible_camera=False
    look(raw('tfront.exr'),SS,ink=.9,rim=.8,tone=.50).save(OUT+'/front.png')
if what=='plante':
    # arms of the defeated, heaped at the foot of the pillars
    N=int(sys.argv[3]); reset(SS,28,sun=(-.4,-2.2,3.2)); g=np.random.default_rng(N+90); k=N%2; W=N>1; x=wx((20 if W else 150) if not k else(1580 if W else 1450),-1.2); q=1 if not k else -1; torch((x+q*2.6,.8,2.8),58); L=[]
    for j,(dx,a,l) in enumerate(((-.05,.20,.62),(.17,-.16,.50)) if not W else ((.0,-.12,.80),(.22,.24,.66))): L.append((lambda v:(np.c_[v[0][:,0],v[0][:,1],-v[0][:,2]]+[x+dx*q,-1.15-.05*j,l],v[1],v[2]))(sword((0,0,0),a*q,l+.12,.4)))
    # round shield, dented, leaning on the heap
    T,Rr=np.meshgrid(np.linspace(0,2*pi,160,endpoint=False),np.linspace(0,1,70)); R0=.27 if not W else .22; p=np.stack([Rr*np.cos(T)*3,Rr*np.sin(T)*3,T*0+N],-1); seg=(np.floor(T/(pi/4))%2)[...,None]; c=np.where(seg>0,np.array([.21,.030,.028]),np.array([.12,.095,.075]))*(.5+.8*fbm(p*2.5,3))[...,None]; c=np.where(((Rr>.90)|(Rr<.22))[...,None],np.array([.17,.165,.175])*(.5+.8*fbm(p*4,3))[...,None],c); h=.07*np.sqrt(np.clip(1-Rr**2,0,1))+.045*np.exp(-(Rr/.16)**2)-.03*np.exp(-((Rr*np.cos(T)-.45)**2+(Rr*np.sin(T)-.3)**2)/.03); v=np.stack([Rr*R0*np.cos(T),-h,Rr*R0*np.sin(T)],-1).reshape(-1,3); a=-.42; v=np.c_[v[:,0],v[:,1]*np.cos(a)-v[:,2]*np.sin(a),v[:,1]*np.sin(a)+v[:,2]*np.cos(a)]; L.append((v+[x-q*(.16 if not W else .05),-1.36,R0*.9],grid(160,70,True),c.reshape(-1,3)))
    for j in range(2): r=g.uniform(.10,.125); L.append(skull((x+q*(.20+.20*j),-1.40-.05*j,r*.82),r,q*.5+g.normal()*.3,g.uniform(0,.3),g.normal()*.4,N*9+j,BONE))
    for j in range(8): s=g.uniform(.07,.20); L.append(stoneblock((x+g.normal()*.30,-1.12+g.random()*.1,s*.3),(s*1.4,s,s*.8),j+N*7,g.normal()*.3,g.uniform(0,3),BLK))
    add('armes',join(L)); look(raw('tp%d.exr'%N),SS,ink=.9,tone=.52).save(OUT+'/fern%d.png'%N)
if what=='serpent':
    # temple snake frames recoloured: crimson scales, black saddles, ash belly, eye kept
    for n in 'LR':
        for i in range(48):
            im=np.asarray(Image.open(f'out-temple/sn{n}{i:02}.png')).astype('f')/255; c=im[...,:3]; mx=c.max(-1);mn=c.min(-1);s=(mx-mn)/np.maximum(mx,1e-3); warm=c[...,0]>=mx-1e-6; hue=np.where(warm&(mx>mn),(c[...,1]-c[...,2])/np.maximum(mx-mn,1e-3),0)*60
            eye=(warm*st(hue,30,33)*st(s,.62,.74)*st(mx,.58,.68))[...,None]; red=(warm*st(s,.62,.76)*st(mx,.30,.42))[...,None]*(1-eye); bel=(warm*st(hue,18,26)*st(s,.18,.28)*st(mx,.30,.45))[...,None]*(1-red)*(1-eye); tg=(warm*(c[...,1]<.32*c[...,0])*st(s,.7,.8))[...,None]*(1-eye); l=(mx*.6+c.mean(-1)*.4)[...,None]
            o=np.clip(l*1.95,0,1)**1.12*np.array([.92,.085,.075]); o=o*(1-red)+np.clip(l*.42,0,1)*np.array([.62,.55,.66])*red; o=o*(1-bel)+l*.95*np.array([.86,.74,.66])*bel; k=np.maximum(eye,tg); o=o*(1-k)+c*k; Image.fromarray((np.dstack([np.clip(o,0,1),im[...,3]])*255+.5).astype('uint8'),'RGBA').save(f'{OUT}/sn{n}{i:02}.png')
print(what,round(time.time()-T0),'s')
