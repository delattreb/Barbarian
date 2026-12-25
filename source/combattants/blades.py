"""Three swords, same useful length as step 1 (grip centre at the origin, blade along +Z, tip at .915)."""
from gear import *
Z0,ZT=.075,.915
def blade(name,width,thick,fullers,mat,marks,nz=150,nx=44,notch=None,ricasso=0.,bend=None,single=0):
    """width(t) half width; fullers: (centre, half width, t0, t1, depth) in half-width units; marks(u,t)->0..1 engraved"""
    t=np.linspace(0,1,nz+1)**.97; u=np.sin(np.linspace(-1,1,nx+1)*np.pi/2*.92)/math.sin(np.pi/2*.92); T,U=np.meshgrid(t,u,indexing='ij'); W=np.array([width(x) for x in t]); 
    n=np.zeros_like(T)
    if notch: 
        for z,sd,d,w in notch: n+=np.where(U*sd>0,d*np.maximum(0,1-np.abs(T-z)/w),0)*np.abs(U)**6
    X=U*W[:,None]-np.sign(U)*n+(bend(T) if bend else 0); a=np.abs(U); a=np.where(U*single<0,a*.68,a); prof=np.where(a>.70,(1-a)/.30,1.)*.86+.14*(1-np.minimum(a/.70,1)); prof=np.maximum(prof,.02)*thick*np.minimum(1,W[:,None]/.022); eng=np.zeros_like(T)
    for c,hw,t0,t1,dp in fullers: k=np.clip(1-((U-c)/hw)**2,0,1)**.5*sm(T,t0-.02,t0+.02)*(1-sm(T,t1-.05,t1)); prof=prof*(1-dp*k); eng=np.maximum(eng,k*.35)
    mk=marks(U,T,X) if marks else 0*T; prof=prof*(1-.22*mk); V=[];Zv=Z0+T*(ZT-Z0); m=nx+1
    V=np.concatenate([np.stack([X,prof,Zv],-1).reshape(-1,3),np.stack([X,-prof,Zv],-1).reshape(-1,3)]); o=(nz+1)*m; F_=[]
    for i in range(nz):
        for j in range(nx): q=(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j); F_+=[q[::-1],tuple(o+k for k in q)]
        for j in(0,nx): q=(i*m+j,(i+1)*m+j,o+(i+1)*m+j,o+i*m+j); F_.append(q if j==0 else q[::-1])
    edge=sm(a,.70,.74)*(1-0); tint=np.clip(.5+.5*edge-.45*eng-.5*mk,0,1); return part(name,V,F_,mat,True,np.concatenate([tint.ravel()]*2))
PARTS=[]
def part(n,vs,fs,m,smooth=True,tint=None):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(v) for v in vs],[],[tuple(int(i) for i in f) for f in fs]); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); me.materials.append(m)
    for p in me.polygons: p.use_smooth=smooth
    for nm,val in(('tint',.5 if tint is None else tint),): a=me.attributes.new(nm,'FLOAT','POINT'); a.data.foreach_set('value',np.broadcast_to(np.asarray(val,'f'),len(vs)).copy())
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(vs,'f').ravel()); PARTS.append(o); return o
def sweep(P,rx,ry,N=12,up=(0,1,0)):
    """tube with elliptical section: rx in the plane, ry along up"""
    P=np.asarray(P,float); n=len(P); d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); up=np.asarray(up,float); s=np.cross(d,up); s/=np.linalg.norm(s,axis=1,keepdims=True); rx=np.broadcast_to(rx,n);ry=np.broadcast_to(ry,n); V=[]
    for i in range(n):
        for j in range(N): a=2*np.pi*j/N; V.append(P[i]+s[i]*rx[i]*math.cos(a)+up*ry[i]*math.sin(a))
    return V,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(n-1) for j in range(N)]+[tuple(range(N))[::-1],tuple(range((n-1)*N,n*N))]
def lathe(pr,sx=1,sy=1,N=24): return [(r*math.cos(2*math.pi*j/N)*sx,r*math.sin(2*math.pi*j/N)*sy,z) for z,r in pr for j in range(N)],[(i*N+j,i*N+(j+1)%N,i*N+N+(j+1)%N,i*N+N+j) for i in range(len(pr)-1) for j in range(N)]+[tuple(range(N))[::-1],tuple(range((len(pr)-1)*N,len(pr)*N))]
def coin(c,r,th,N=36,ax=1):
    """thick disc facing Y"""
    pr=[(-th,r*.80),(-th*.75,r*.95),(0,r),(th*.75,r*.95),(th,r*.80)]; V=[];
    for y,q in pr:
        for j in range(N): a=2*math.pi*j/N; V.append((c[0]+q*math.cos(a),c[1]+y,c[2]+q*math.sin(a)))
    return V,[(i*N+j,(i+1)*N+j,(i+1)*N+(j+1)%N,i*N+(j+1)%N) for i in range(4) for j in range(N)]+[tuple(range(N)),tuple(range(4*N,5*N))[::-1]]
def grip(M,z0,z1,r=.0150,turns=15,wire=None):
    n=170; z=np.linspace(z0,z1,n); t=(z-z0)/(z1-z0); part('grip',*lathe([(a,(r+.0022*math.sin(math.pi*b))*(1+.075*abs(math.sin(math.pi*turns*b)))) for a,b in zip(z,t)],1,.80),M['grip'])
    if wire:
        a=np.linspace(0,2*np.pi*turns*.5,420); P=np.stack([np.cos(a)*(r+.0030),np.sin(a)*(r+.0030)*.80,np.linspace(z0+.004,z1-.004,420)],1); part('wire',*sweep(P,.0011,.0011,6,(0,0,1)),wire)
    for zz in(z0,z1): part('ferrule',*lathe([(zz-.005,r*1.05),(zz-.004,r*1.28),(zz+.004,r*1.28),(zz+.005,r*1.05)],1,.82),M['bronze'])
def forge(M,kind):
    PARTS.clear(); t=np.linspace(-1,1,41); y=(0,1,0)
    if kind==0:   # knightly: straight taper, one wide fuller, flared cross, wheel pommel
        blade('blade0',lambda q:.0305*(1-.22*q)*(1 if q<.86 else max(0.02,(1-((q-.86)/.14)**1.6))),.0068,[(0,.30,.0,.74,.62)],M['steel'],None)
        part('cross',*sweep(np.stack([t*.118,0*t,.066+.006*t**4],1),.0068+.0058*np.abs(t)**5,.0088+.003*np.abs(t)**5,14),M['steelD']); part('crossc',*sweep([(-.020,0,.066),(0,0,.066),(.020,0,.066)],[.0085,.0125,.0085],[.011,.0135,.011],16),M['bronze'])
        for s in(-1,1): part('knob',*coin((s*.121,0,.0725),.0135,.0085),M['bronze'])
        grip(M,-.180,.050); part('pom',*coin((0,0,-.207),.0275,.0125),M['steelD']); part('pomc',*coin((0,0,-.207),.0150,.0158),M['bronze'])
    if kind==1:   # leaf blade, engraved band, crescent guard, three-lobed pommel
        w=lambda q:float(np.interp(q,[0,.06,.22,.45,.64,.80,.92,1],[.0290,.0265,.0230,.0270,.0345,.0285,.0135,.0004]))
        def knot(U,T,X):
            z=T*.84; a=2*np.pi*z/.052; X0=.0062; k=0
            for ph in(0,np.pi): k=np.maximum(k,1-sm(np.abs(X-X0*np.sin(a+ph)),.0009,.0020))
            return k*(T>.03)*(T<.60)+(1-sm(np.abs(np.abs(X)-.0098),.0005,.0013))*(T>.02)*(T<.62)
        blade('blade1',w,.0074,[],M['steel'],knot,nz=420,nx=90)
        part('cres',*sweep(np.stack([t*.104,0*t,.062+.034*np.abs(t)**2.2],1),.0125*(1-np.abs(t)**2*.72),.0115*(1-np.abs(t)**2*.5),14),M['bronze']); part('cresc',*coin((0,0,.068),.0165,.0135),M['steelD']); part('gem',*coin((0,0,.068),.0085,.0165),M['gem'])
        for s in(-1,1): a=np.linspace(0,1.5*np.pi,26); part('curl',*sweep(np.stack([s*(.108+.0085*np.sin(a)),0*a,.0985-.0085*(1-np.cos(a))+.009],1),.0036,.0052,8),M['bronze'])
        grip(M,-.178,.048,wire=M['bronze']); part('pb',*sweep([(-.024,0,-.190),(0,0,-.187),(.024,0,-.190)],[.006,.0078,.006],.0105,12),M['bronze'])
        for x_,z_,r_ in((-.0205,-.203,.0125),(0,-.210,.0175),(.0205,-.203,.0125)): part('lobe',*lathe([(z_-r_+r_*(1-math.cos(a)),r_*math.sin(a)+.0003) for a in np.linspace(0,math.pi,12)],1,.85),M['bronze']); PARTS[-1].data.transform(Matrix.Translation((x_,0,0)))
    if kind==2:   # brute: broad, battle-worn, lugs above the guard, drooping spiked guard, ring pommel
        w=lambda q:float(np.interp(q,[0,.05,.11,.115,.16,.60,.83,.93,1],[.0225,.0215,.0215,.0245,.0345,.0360,.0355,.0205,.0004]))
        r=random.Random(4); no=[(r.uniform(.22,.86),r.choice((-1,1)),r.uniform(.0016,.0044),r.uniform(.005,.011)) for _ in range(15)]
        blade('blade2',w,.0080,[(-.24,.13,.14,.70,.55),(.24,.13,.14,.70,.55)],M['steelD2'],None,nz=380,notch=no)
        for s in(-1,1): part('lug',*sweep([(s*.018,0,.160),(s*.034,0,.166),(s*.047,0,.180),(s*.052,0,.198)],[.011,.0095,.006,.0008],[.0062,.0055,.0040,.0008],10),M['steelD'])
        part('cross2',*sweep(np.stack([t*.112,0*t,.070-.030*np.abs(t)**2.5],1),.0118*(1-np.abs(t)**3*.86),.0118*(1-np.abs(t)**3*.80),12),M['steelD'],False)
        part('skull',*coin((0,0,.068),.0185,.0140,8),M['steelD'],False); part('sk2',*coin((0,0,.068),.0075,.0175,8),M['bronze'])
        grip(M,-.180,.052,.0158,11); a=np.linspace(0,2*np.pi,49); part('ring',*sweep(np.stack([.0205*np.sin(a),0*a,-.2085+.0205*np.cos(a)],1),.0060,.0068,10),M['steelD'])
    if kind==3:   # bandit: heavy cutlass knife, clipped point, saw teeth on the back, S guard
        w=lambda q:float(np.interp(q,[0,.05,.35,.62,.80,.93,1],[.0225,.0235,.0265,.0320,.0340,.0190,.0004])); teeth=[(z,1,.0055,.010) for z in np.arange(.08,.36,.031)]
        blade('blade3',w,.0076,[(.30,.12,.05,.60,.5)],M['steelD2'],None,nz=300,notch=teeth,bend=lambda T:-.012*np.sin(np.pi*np.clip(T,0,1))+.020*np.clip((T-.72)/.28,0,1)**2*-1,single=-1)
        part('sg',*sweep(np.stack([t*.088,0*t,.066+.024*np.sin(t*np.pi/2)**3],1),.0075+.0015*np.abs(t),.0088,12),M['steelD'])
        for s in(-1,1): part('sk',*coin((s*.090,0,.066+.024*s),.0110,.0085),M['steelD'])
        part('sc',*coin((0,0,.066),.0150,.0130,6),M['bronze']); grip(M,-.180,.052,.0152,10); part('ph',*sweep([(0,0,-.182),(-.004,0,-.198),(-.014,0,-.212),(-.027,0,-.216)],[.014,.0185,.016,.007],[.013,.015,.013,.007],12),M['steelD'])
    if kind==4:   # pirate: curved sabre, brass shell and knuckle bow
        w=lambda q:float(np.interp(q,[0,.10,.60,.78,.93,1],[.0205,.0195,.0225,.0250,.0150,.0004])); bd=lambda T:.030*np.sin(np.pi*np.clip(T,0,1))**1.0-.050*np.clip((T-.55)/.45,0,1)**2
        blade('blade4',w,.0068,[(-.28,.20,.02,.70,.55)],M['steel'],None,nz=260,bend=bd,single=1)
        part('shell',*sweep(np.stack([t*.050,0*t,.064+.010*np.abs(t)**2],1),.0072,.034*np.sqrt(np.maximum(1-(t*.86)**2,.05)),18),M['bronze'])
        part('quil',*sweep([(-.045,0,.070),(-.066,0,.074),(-.082,0,.086)],[.0065,.0065,.0090],[.0075,.0075,.0095],10),M['bronze'])
        a=np.linspace(0,1,26); part('bow',*sweep(np.stack([.048+.020*np.sin(np.pi*a)-.036*a**4,0*a,.066-.272*a],1),.0050,.0085,10),M['bronze'])
        grip(M,-.180,.050,.0148,13,wire=M['bronze']); part('cap',*lathe([(-.216,.003),(-.212,.014),(-.200,.0205),(-.186,.0175),(-.180,.0155)],1,.85),M['bronze'])
    if kind==5:   # northern: broad straight blade, wide fuller, short thick guard, lobed pommel
        blade('blade5',lambda q:.0315*(1-.16*q)*(1 if q<.88 else max(.02,(1-((q-.88)/.12)**1.8))),.0072,[(0,.42,.0,.80,.60)],M['steel'],lambda U,T,X:(np.abs(U)<.36)*(np.abs(((T/.052)%1)-.5+.9*np.abs(U))<.11)*(T>.05)*(T<.42),nz=300,nx=60)
        part('g5',*sweep(np.stack([t*.076,0*t,.066+0*t],1),.0125-.003*np.abs(t)**4,.0150-.004*np.abs(t)**4,14),M['bronze'])
        for x_ in(-.045,0,.045): part('g5r',*sweep([(x_-.004,0,.066),(x_+.004,0,.066)],.0150,.0175,14),M['steelD'])
        grip(M,-.178,.050,.0152,12); part('p5b',*sweep([(-.032,0,-.187),(0,0,-.186),(.032,0,-.187)],[.0065,.0080,.0065],.0135,12),M['bronze'])
        for x_,z_,r_ in((-.0215,-.201,.0125),(0,-.208,.0165),(.0215,-.201,.0125)): part('l5',*lathe([(z_-r_+r_*(1-math.cos(a)),r_*math.sin(a)+.0003) for a in np.linspace(0,math.pi,12)],1,.80),M['steelD']); PARTS[-1].data.transform(Matrix.Translation((x_,0,0)))
    if kind==6:   # berserker: dark forged slab, hooked barbs, claw guard, fang pommel
        w=lambda q:float(np.interp(q,[0,.05,.20,.24,.52,.56,.84,1],[.0235,.0260,.0330,.0285,.0350,.0300,.0325,.0004])); r=random.Random(9); no=[(r.uniform(.25,.85),r.choice((-1,1)),r.uniform(.002,.0055),r.uniform(.006,.013)) for _ in range(20)]
        blade('blade6',w,.0084,[(0,.16,.05,.62,.6)],M['steelD2'],None,nz=380,notch=no)
        for s in(-1,1): part('claw',*sweep([(0,0,.062),(s*.040,0,.060),(s*.072,0,.070),(s*.090,0,.094),(s*.092,0,.122)],[.0125,.0120,.0100,.0065,.0008],[.0135,.0125,.0100,.0065,.0008],12),M['steelD'])
        part('c6',*coin((0,0,.064),.0175,.0155,6),M['bronze']); grip(M,-.180,.050,.0160,9); part('f6',*sweep([(0,0,-.182),(.002,0,-.200),(.010,0,-.220),(.024,0,-.236)],[.0165,.0170,.0115,.0010],[.0140,.0145,.0100,.0010],12),M['steelD'])
    if kind==7:   # warrior priest: long straight blade, gilded cross guard, disc pommel with a cross
        blade('blade7',lambda q:.0290*(1-.30*q)*(1 if q<.90 else max(.02,(1-((q-.90)/.10)**1.7))),.0072,[(0,.20,.0,.55,.62)],M['steel'],None)
        part('g7',*sweep(np.stack([t*.112,0*t,.066+0*t],1),.0070+.0075*np.abs(t)**6,.0085+.003*np.abs(t)**6,14),M['bronze']); part('g7c',*coin((0,0,.066),.0165,.0135,8),M['bronze'])
        grip(M,-.180,.050,.0150,14,wire=M['bronze']); part('p7',*coin((0,0,-.208),.0270,.0120),M['bronze'])
        for e in(((-.017,0,-.208),(.017,0,-.208)),((0,0,-.225),(0,0,-.191))): part('p7x',*sweep(e,.0042,.0150,8,(0,1,0)),M['steelD'])
    if kind==8:   # sicarius: slim dark curved blade, the edge on the outer side of the curve, small round guard, ring pommel
        w=lambda q:float(np.interp(q,[0,.06,.55,.80,.94,1],[.0190,.0180,.0215,.0230,.0125,.0004])); blade('blade8',w,.0066,[(.25,.16,.04,.80,.6)],M['steelD2'],None,nz=260,bend=lambda T:-.030*np.sin(np.pi*np.clip(T,0,1))+.045*np.clip((T-.55)/.45,0,1)**2,single=-1)
        part('g8',*lathe([(.058,.010),(.060,.030),(.064,.035),(.068,.030),(.070,.010)],1,.78),M['steelD']); part('g8b',*lathe([(.070,.0165),(.078,.0175),(.084,.0150)],1,.60),M['bronze'])
        grip(M,-.180,.054,.0142,19); a=np.linspace(0,2*np.pi,49); part('r8',*sweep(np.stack([.0165*np.sin(a),0*a,-.2020+.0165*np.cos(a)],1),.0045,.0055,10),M['steelD'])
    if kind==9:   # gladiator: broad waisted blade, bronze plate guard, ball pommel
        w=lambda q:float(np.interp(q,[0,.08,.40,.72,.86,1],[.0330,.0320,.0265,.0345,.0300,.0004])); blade('blade9',w,.0078,[(0,.10,.0,.80,-.35)],M['steel'],None,nz=260)
        part('g9',*sweep(np.stack([t*.064,0*t,.064+0*t],1),.0120,.0230*np.sqrt(np.maximum(1-(t*.92)**2,.05)),18),M['bronze']); part('g9b',*sweep(np.stack([t*.050,0*t,.076+0*t],1),.0040,.0185*np.sqrt(np.maximum(1-(t*.92)**2,.05)),18),M['steelD'])
        grip(M,-.176,.052,.0155,6); part('p9',*lathe([(-.206-.0245*math.cos(a),.0245*math.sin(a)+.0003) for a in np.linspace(0,math.pi,16)],1,.92),M['bronze']); part('p9b',*lathe([(-.236,.0004),(-.234,.0060),(-.228,.0075)],1,1),M['steelD'])
    if kind==10:   # legionary: long parallel blade, short point, eagle-wing guard
        blade('blade10',lambda q:.0280*(1 if q<.86 else max(.02,1-(q-.86)/.14)),.0074,[(-.30,.11,.0,.78,.55),(.30,.11,.0,.78,.55)],M['steel'],None)
        for s in(-1,1):
            for i,(l,z) in enumerate(((.092,.092),(.078,.076),(.062,.062))): part('wing',*sweep([(s*.008,0,.060),(s*l*.55,0,.060+(z-.060)*.35),(s*l,0,z+.006)],[.0085,.0080,.0020],[.0110-.001*i,.0090,.0030],12),M['bronze'])
        part('g10',*coin((0,0,.064),.0170,.0145),M['steelD']); grip(M,-.178,.050,.0150,7,wire=M['bronze']); part('p10',*lathe([(-.222,.004),(-.218,.015),(-.205,.0225),(-.192,.0200),(-.182,.0130)],1,.85),M['bronze'])
    if kind==11:   # mercenary: worn plain blade, down-curved guard with a side ring, faceted pommel
        r=random.Random(12); no=[(r.uniform(.2,.85),r.choice((-1,1)),r.uniform(.001,.0028),r.uniform(.004,.009)) for _ in range(12)]
        blade('blade11',lambda q:.0300*(1-.26*q)*(1 if q<.88 else max(.02,(1-((q-.88)/.12)**1.6))),.0074,[(0,.24,.0,.42,.6)],M['steelD2'],None,nz=300,notch=no)
        part('g11',*sweep(np.stack([t*.106,0*t,.064+.020*np.abs(t)**2.2],1),.0085+.004*np.abs(t)**6,.0090,12),M['steelD']); a=np.linspace(-.1,np.pi+.1,30); part('g11r',*sweep(np.stack([.026*np.cos(a),.022*np.sin(a)+.004,.066+0*a],1),.0032,.0040,8,(0,0,1)),M['steelD'])
        grip(M,-.182,.050,.0154,13); part('p11',*lathe([(-.228,.006),(-.222,.0165),(-.206,.0215),(-.192,.0165),(-.184,.0125)],1,.9,8),M['steelD'],False)
    if kind==12:   # fallen noble: slender blade, gilded swept hilt, blued fuller
        w=lambda q:float(np.interp(q,[0,.10,.60,.92,1],[.0215,.0205,.0165,.0110,.0004])); blade('blade12',w,.0070,[(0,.26,.0,.50,.6)],M['steel'],lambda U,T,X:(np.abs(np.abs(U)-.55)<.08)*(np.abs(((T/.030)%1)-.5)<.28)*(T<.26),nz=360,nx=60)
        part('g12',*sweep(np.stack([t*.098,0*t,.066+.016*np.sin(t*np.pi)],1),.0055+.004*np.abs(t)**4,.0065+.003*np.abs(t)**4,12),M['bronze'])
        for s in(-1,1): part('k12',*lathe([(z_,r_) for z_,r_ in((-.011,.001),(-.007,.0085),(0,.011),(.007,.0085),(.011,.001))],1,1),M['bronze']); PARTS[-1].data.transform(Matrix.Translation((s*.101,0,.066)))
        a=np.linspace(0,1,34)
        for y0,r_ in((.014,.0036),(-.014,.0036),(0,.0044)): part('bow12',*sweep(np.stack([.014+.050*np.sin(np.pi*a)**.8-.010*a,y0*np.sin(np.pi*a)*1.5,.070-.272*a],1),r_,r_,8),M['bronze'])
        for z_ in(.040,.0): part('arm12',*sweep([(.050,-.026,z_),(.066,0,z_),(.050,.026,z_)],.0032,.0032,8,(0,0,1)),M['bronze'])
        grip(M,-.180,.050,.0140,18,wire=M['bronze']); part('p12',*lathe([(-.232,.001),(-.226,.008),(-.214,.0185),(-.200,.0200),(-.188,.0130),(-.182,.0110)],1,1),M['bronze']); part('gem12',*coin((0,0,-.207),.0085,.0205),M['gem'])
    if kind==13:   # colossus: slab cleaver, hooked back, horned guard, spiked pommel
        w=lambda q:float(np.interp(q,[0,.05,.12,.70,.86,.94,1],[.0330,.0350,.0540,.0660,.0640,.0400,.0004])); r=random.Random(21); no=[(r.uniform(.15,.85),-1,r.uniform(.002,.0055),r.uniform(.005,.011)) for _ in range(12)]+[(z,1,.013,.030) for z in(.24,.36,.48,.60)]
        blade('blade13',w,.0120,[(.10,.20,.14,.78,.55)],M['steelD2'],None,nz=420,nx=64,notch=no)
        for s in(-1,1): part('h13',*sweep([(0,0,.060),(s*.055,0,.054),(s*.100,0,.064),(s*.128,0,.096),(s*.130,0,.140)],[.0190,.0180,.0145,.0090,.0010],[.0200,.0185,.0145,.0090,.0010],14),M['steelD'])
        part('c13',*coin((0,0,.064),.0270,.0220,8),M['bronze']); part('c13g',*coin((0,0,.064),.0125,.0260),M['gem'])
        grip(M,-.200,.044,.0170,10); part('p13',*lathe([(-.262,.0006),(-.240,.0090),(-.232,.0240),(-.216,.0290),(-.204,.0190)],1,.9,8),M['steelD'],False)
    if kind in(4,12): # their edge or knuckle bow was modelled on +X, which is the side of the wielder
        for p in PARTS: p.data.transform(Matrix.Rotation(math.pi,4,'Z'))
    root=bpy.data.objects.new('sword',None); bpy.context.collection.objects.link(root)
    for p in PARTS: p.parent=root
    root['parts']=len(PARTS); return root
