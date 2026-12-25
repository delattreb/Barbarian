"""Hero, second look (after Bruno's concept sheet): same rig and moves as step 1, new body tuning, gear, hair, tattoos.
python hero2.py [outdir]  -> guard at game size, close-ups, standing sheet"""
from anim import *
import look,tattoo,blades
IDS+=['grip','iron','wrap','trim','sash','lining']
COL.update(skin=((.60,.255,.110),(.40,.140,.058)),leather=((.070,.030,.016),(.032,.014,.009)),wrap=((.105,.045,.022),(.050,.021,.012)),strap=((.130,.050,.021),(.062,.024,.012)),trim=((.215,.092,.036),(.105,.042,.018)),grip=((.120,.045,.022),(.040,.015,.009)),steel=((.56,.60,.66),(.40,.44,.50)),gem=((.45,.02,.02),)*2,
 iron=((.23,.245,.28),(.105,.112,.135)),bronze=((.56,.36,.13),(.16,.090,.034)),cloth=((.34,.020,.021),(.215,.012,.015)),lining=((.130,.010,.012),(.08,.006,.009)),sash=((.055,.038,.036),(.022,.016,.017)),hair=((.200,.072,.026),(.030,.011,.007)),iris=((.16,.26,.36),)*2)
SC.update(grip=(40,200),iron=(16,95),wrap=(28,130),trim=(30,150),sash=(20,140),lining=(12,140),cloth=(10,120))
BONES='upperarm01 lowerarm01'.split()
T2=dict(TARGETS); T2.update({'torso/torso-vshape-incr':.55,'torso/torso-muscle-dorsi-incr':1.,'torso/torso-muscle-pectoral-incr':1.,'stomach/stomach-tone-incr':1.,
 'head/head-rectangular':.35,'head/head-fat-decr':.7,'chin/chin-prominent-incr':.45,'chin/chin-width-incr':.35,'chin/chin-bones-incr':.5,'eyebrows/eyebrows-trans-down':.30,'eyebrows/eyebrows-angle-down':.45,'nose/nose-greek-incr':.35,'nose/nose-scale-depth-incr':.2,'nose/nose-width1-decr':.3,'mouth/mouth-angles-down':.3,'neck/neck-scale-horiz-incr':.4})
for s in 'lr':
    T2.update({f'cheek/{s}-cheek-bones-incr':.7,f'cheek/{s}-cheek-inner-decr':.4,f'cheek/{s}-cheek-volume-decr':.45,f'eyes/{s}-eye-height2-decr':.10,f'armslegs/{s}-upperarm-muscle-incr':.45,f'armslegs/{s}-upperarm-shoulder-muscle-incr':.85,f'armslegs/{s}-upperleg-muscle-incr':.8,f'armslegs/{s}-lowerarm-muscle-incr':.9})
def clothmat(m):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; cur=b.inputs['Base Color'].links[0].from_socket; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name='tint'; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; r=nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[4].default_value=1.; nt.links.new(a.outputs['Fac'],r.inputs[0]); nt.links.new(r.outputs[0],x.inputs[0]); nt.links.new(cur,x.inputs[6]); x.inputs[7].default_value=(.24,.16,.20,1); nt.links.new(x.outputs[2],b.inputs['Base Color']); return m
def attr(me,n,a):
    a=np.asarray(a,'f'); t='FLOAT' if a.ndim==1 else 'FLOAT_VECTOR'; q=me.attributes.new(n,t,'POINT'); q.data.foreach_set('value' if a.ndim==1 else 'vector',a.ravel())
ART=''; TONE=((.13,.040,.022),(.80,.43,.23),(.30,.090,.065),(.060,.026,.016))   # creases, raised skin, lips, stubble
def skinmat():
    m=mat('skin'); nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; cur=b.inputs['Base Color'].links[0].from_socket
    def at_(n): a=N('ShaderNodeAttribute'); a.attribute_name=n; return a
    def over(fac,col,cur):
        x=N('ShaderNodeMix'); x.data_type='RGBA'; L(fac,x.inputs[0]); L(cur,x.inputs[6]); x.inputs[7].default_value=(*col,1); return x.outputs[2]
    for k in('tR','tL','tC','tT'):
        im=N('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath(ART+k+'.png')); im.image.colorspace_settings.name='Non-Color'; im.extension='CLIP'; L(at_(k+'uv').outputs['Vector'],im.inputs[0]); f=N('ShaderNodeMath'); f.operation='MULTIPLY'; L(im.outputs[0],f.inputs[0]); L(at_(k+'m').outputs['Fac'],f.inputs[1]); g=N('ShaderNodeMath'); g.operation='MULTIPLY'; L(f.outputs[0],g.inputs[0]); g.inputs[1].default_value=.90; cur=over(g.outputs[0],(.050,.030,.028),cur)
    cur=over(at_('cav').outputs['Fac'],TONE[0],cur); cur=over(at_('hi').outputs['Fac'],TONE[1],cur); cur=over(at_('lip').outputs['Fac'],TONE[2],cur); cur=over(at_('stub').outputs['Fac'],TONE[3],cur)
    L(cur,b.inputs['Base Color']); return m
def paint(C):
    me=C.body.data; R=C.co; n=len(R); no=np.array([v.normal[:] for v in me.vertices]); E_=np.array([e.vertices[:] for e in me.edges]); d=R[E_[:,1]]-R[E_[:,0]]; l=np.linalg.norm(d,axis=1); cav=np.zeros(n);k=np.zeros(n)
    for i,s in((0,1),(1,-1)): np.add.at(cav,E_[:,i],s*(d*no[E_[:,i]]).sum(1)/l); np.add.at(k,E_[:,i],1)
    cav/=np.maximum(k,1)
    for _ in range(4):
        s=np.zeros(n); np.add.at(s,E_[:,0],cav[E_[:,1]]); np.add.at(s,E_[:,1],cav[E_[:,0]]); cav=.5*cav+.5*s/np.maximum(k,1)
    head=C.W['head']; hand=sum(v for q,v in C.W.items() if q.startswith(('finger','wrist')))
    attr(me,'cav',sm(cav,.015,.17)*(.72-.25*hand)); attr(me,'hi',sm(-cav,.05,.20)*.40*(1-hand))
    hz=C.J['head____head']; ec=hz+((C.J['eye.L____head']+C.J['eye.R____head'])/2-hz)*C.hscale; q=(R-np.array(ec))/C.hscale; ax=np.abs(q[:,0]); C.ec=ec; C.q=q
    fr=sm(-no[:,1],-.2,.3)*(head>.5); mz=-.0625
    lip=np.exp(-(ax/.022)**4-((q[:,2]-mz)/.0066)**2)*fr; attr(me,'lip',np.clip(lip*1.2,0,1)*.8)
    # short beard: jaw line, chin, moustache, sideburns
    jaw=sm(-q[:,2],.045+.0*ax,.066)*(q[:,2]>-.150); line=sm(-(q[:,2]+.030+.55*np.clip(ax-.030,0,.03)*0-.45*np.clip(q[:,1]-.010,0,.06)),0,.022)
    side=sm(q[:,1],.018,.036)*sm(-q[:,2],-.006,.045)*(ax>.045)*(q[:,1]<.064)
    cheek=sm(-q[:,2]-.040-.30*(.045-np.minimum(ax,.045))*0,0,.018)*(ax>.026)*(q[:,1]<.085)
    chin=sm(-q[:,2],.070,.078)*(ax<=.034); mous=np.exp(-((q[:,2]+.0465+.10*ax)/.0068)**2)*(ax<.034)*(q[:,1]<.0)
    neckcut=sm(q[:,2]-.0*ax,-.128,-.108); beard=np.clip(np.maximum.reduce([side*.85,cheek*.62,chin,mous]),0,1)*neckcut*(head+C.W['neck03']>.5)*(1-np.clip(lip*1.6,0,1)); C.beard=beard
    exl=abs(C.J['eye.L____head'].x); sock=np.exp(-((ax-exl)/.020)**2-((q[:,2]-.006)/.012)**2)*(q[:,1]<.03)
    attr(me,'stub',np.clip(beard*.80+sock*.42,0,1))
    # tattoo coordinates
    W=C.W
    for s,sg,nm in(('.R',1,'tR'),('.L',-1,'tL')):
        A,B=np.array(C.J['upperarm01'+s+'____head']),np.array(C.J['lowerarm01'+s+'____head']); L_=np.linalg.norm(B-A); D=(B-A)/L_; f=np.array([0,-1.,0]); f-=f@D*D; f/=np.linalg.norm(f); u=np.cross(D,f); r=R-A; t=r@D/L_; an=np.arctan2(r@u,r@f); c=(an-sg*math.pi/2+math.pi)%(2*math.pi)/(2*math.pi)
        attr(me,nm+'uv',np.stack([c,1-(t+.28)/1.22,c*0],1)); attr(me,nm+'m',sm(W['upperarm01'+s]+W['lowerarm01'+s]+W['shoulder01'+s]*.8+W['clavicle'+s]*.3,.25,.5)*sm(.5-np.abs(c-.5),.02,.05)*(t<.98))
    X=(R[:,0]-.012)/.155; Zv=(R[:,2]-1.095)/.31; attr(me,'tCuv',np.stack([X,Zv,X*0],1)); attr(me,'tCm',sm(-no[:,1],.0,.25)*(1-W['upperarm01.L'])*(1-head))
    A,B=np.array(C.J['upperleg01.L____head']),np.array(C.J['lowerleg01.L____head']); L_=np.linalg.norm(B-A); D=(B-A)/L_; f=np.array([0,-1.,0]); f-=f@D*D; f/=np.linalg.norm(f); u=np.cross(D,f); r=R-A; t=r@D/L_; an=np.arctan2(r@u,r@f); c=.5+an/2.9*1.0; attr(me,'tTuv',np.stack([c,1-(t-.34)/.62,c*0],1)); attr(me,'tTm',sm(W['upperleg01.L'],.4,.7))
def tubepath(P,r,na=8,closed=False,flat=1.,up=None):
    P=np.asarray(P,float); n=len(P); d=np.roll(P,-1,0)-np.roll(P,1,0) if closed else np.gradient(P,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); up=np.array([0.,0,1]) if up is None else np.asarray(up,float); s=np.cross(d,up); s/=np.maximum(np.linalg.norm(s,axis=1,keepdims=True),1e-6); u=np.cross(s,d); r=np.broadcast_to(r,n)[:,None]
    V=np.concatenate([(P+s*r*math.cos(a)+u*r*flat*math.sin(a))[:,None] for a in np.linspace(0,2*math.pi,na,endpoint=False)],1).reshape(-1,3); m=n if closed else n-1
    F_=[(i*na+j,i*na+(j+1)%na,((i+1)%n)*na+(j+1)%na,((i+1)%n)*na+j) for i in range(m) for j in range(na)]
    if not closed: F_+=[tuple(range(na))[::-1],tuple(range((n-1)*na,n*na))]
    return V,F_
def join(L):
    V=[];F_=[];o=0
    for v,f in L: V.append(np.asarray(v,float)); F_+=[tuple(i+o for i in q) for q in f]; o+=len(v)
    return np.concatenate(V),F_
def const(F,**w):
    a=np.zeros(len(F.names))
    for k,v in w.items(): a[F.names.index(k.replace('_','.'))]=v
    return a
def dome(p,n,r,h=.45,ns=12,nr=5):
    """rivet: half ellipsoid on point p, normal n"""
    n=Vector(n).normalized(); a=n.orthogonal().normalized(); b=n.cross(a); V=[];F_=[]
    for i in range(nr):
        t=i/(nr-1)*math.pi/2
        for j in range(ns): q=2*math.pi*j/ns; V.append(Vector(p)+(a*math.cos(q)+b*math.sin(q))*r*math.cos(t)+n*r*h*math.sin(t))
    for i in range(nr-1):
        for j in range(ns): F_.append((i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j))
    return np.array([v[:] for v in V]),F_
def pauldron(C,F,M,s='.L',sg=1,short=False):
    c=np.array(C.J['upperarm01'+s+'____head'])+np.array([-.022*sg,.0,-.018]); f=np.array([0,-1.,0]); W=const(F,**{('shoulder01'+s).replace('.','_'):.55,('upperarm01'+s).replace('.','_'):.45})
    def dirn(a,b): # a: around the front-back axis, 0 up .. 90 outward ; b: toward the front
        a,b=np.radians(a),np.radians(b); o=np.array([math.sin(a)*sg,0,math.cos(a)]); return o*math.cos(b)+f*math.sin(b)
    na,nb=44,40; A=np.linspace(-62,128,na); B=np.linspace(-78,78,nb); R=np.zeros((na,nb))
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            d=Vector(dirn(a,b)); h=F.bvh.ray_cast(Vector(c)+d*.32,-d); R[i,j]=.32-h[3] if h[0] else .08
    ell=np.array([[1/math.sqrt((math.sin(math.radians(b))/.118)**2+(math.cos(math.radians(b))*math.sin(math.radians(a))/.112)**2+(math.cos(math.radians(b))*math.cos(math.radians(a))/.094)**2) for b in B] for a in A])
    R=np.minimum(R,.140); R=nd.gaussian_filter(np.maximum(R,ell),2.4,mode='nearest'); R=np.maximum(R,ell)
    from scipy.interpolate import RectBivariateSpline; sp=RectBivariateSpline(A,B,R,s=0); surf=lambda a,b,o:c+dirn(a,b)*(float(sp(a,b)[0,0])+o)
    def plate(name,a0,a1,bmax,off,lift,mt,th=.0045,nu=14,nv=40,cut=0.):
        rng=lambda a0,a1,b,t,cut:a0+(a1-a0)*(t+(.42-t)*cut*abs(b)**3.2)
        V=[]; 
        for lay in(0,1):
            for i in range(nu+1):
                t=i/nu
                for j in range(nv+1):
                    b=(2*j/nv-1); lo=rng(a0,a1,b,t,cut); bb=b*bmax; V.append(surf(lo+0*b,bb,off+lift*t-lay*th))
        n1=(nu+1)*(nv+1); g=lambda i,j,l=0:l*n1+i*(nv+1)+j; F_=[]
        for i in range(nu):
            for j in range(nv): F_+=[(g(i,j),g(i,j+1),g(i+1,j+1),g(i+1,j)),(g(i,j,1),g(i+1,j,1),g(i+1,j+1,1),g(i,j+1,1))]
        for i in range(nu): F_+=[(g(i,0),g(i+1,0),g(i+1,0,1),g(i,0,1)),(g(i,nv),g(i,nv,1),g(i+1,nv,1),g(i+1,nv))]
        for j in range(nv): F_+=[(g(0,j),g(0,j,1),g(0,j+1,1),g(0,j+1)),(g(nu,j),g(nu,j+1),g(nu,j+1,1),g(nu,j,1))]
        mesh(C,F,name,V,F_,mt,[W]*len(V))
        # raised rolled edge all round
        pt=lambda t,b:surf(rng(a0,a1,b,t,cut),b*bmax,off+lift*t); e=[pt(1,b) for b in np.linspace(-1,1,40)]+[pt(t,1) for t in np.linspace(1,0,12)[1:]]+[pt(0,b) for b in np.linspace(1,-1,40)[1:]]+[pt(t,-1) for t in np.linspace(0,1,12)[1:-1]]
        v,fc=tubepath(e,.0042,7,True,up=(0,.3,1)); mesh(C,F,name+'rim',v,fc,M['iron'],[W]*len(v))
    plate('plpad',-24 if short else -58,112,76,.004,.004,M['leather'],.004,cut=.35)
    plate('pl3',72,106,62,.012,.010,M['iron']); plate('pl2',46,82,68,.017,.010,M['iron']); plate('pl1',-18 if short else -50,58,78,.024,.012,M['iron'],nu=34,cut=.62)
    if not short: plate('pl0',-56,-30,56,.030,.004,M['iron'],cut=.3)
    # rivets and embossed crescent scroll
    riv=[]
    for a,o in((49,.035),(76,.028),(100,.023),(-32,.034))[:3 if short else 4]:
        for b in((-60,-36,-12,12,36,60) if a!=-32 else (-46,0,46)):
            b=b*(.92 if a!=100 else .85); p=surf(a,b,o-.001); riv.append(dome(p,dirn(a,b),.0062,.6))
    v,fc=join(riv); mesh(C,F,'plriv',v,fc,M['bronze'],[W]*len(v))
    P=[]; lift=lambda a:.024+.010*(a+40)/96+.002
    def scroll(cx,cy,r0,r1,g0,g1,w):
        t=np.linspace(0,1,46); g=np.radians(g0+(g1-g0)*t); r=r0+(r1-r0)*t; pts=[surf(cx+rr*math.sin(x),cy+rr*math.cos(x),lift(cx+rr*math.sin(x))) for rr,x in zip(r,g)]; P.append(tubepath(pts,w*np.sin(np.pi*np.clip(t*.92+.05,0,1))**.6+.0008,7))
    for cy in(16,):
        scroll(10,cy,27,21,-140,110,.0050); scroll(8,cy-3,3,15,0,470,.0042); scroll(24,cy+20,14,5,-150,160,.0034); scroll(-8,cy-24,13,4,30,330,.0034)
    v,fc=join(P); mesh(C,F,'plorn',v,fc,M['iron'],[W]*len(v))
    return surf
def patch(C,F,name,K,N,t0,t1,half,off,mt,bone,nt=16,na=18,th=.006,bulge=.004,shape=None):
    """curved plate on the front of a limb"""
    full=72; P=tube(F,K,N,t0,t1,off,nt,full,smooth_r=5); V=[]; ks=np.linspace(-half,half,na+1); ax=(Vector(N)-Vector(K)).normalized()
    for lay in(0,1):
        for i in range(nt+1):
            c=sum((P[i*full+k] for k in range(0,full,6)),Vector())/12; wd=shape(i/nt) if shape else 1.
            for a in ks:
                q=(a*wd/(2*math.pi)*full)%full; j=int(q); u=q-j; p=P[i*full+j%full]*(1-u)+P[i*full+(j+1)%full]*u; d=(p-c); d=(d-ax*d.dot(ax)).normalized(); V.append(p+d*(bulge*math.cos(a/half*math.pi/2)*1.6-lay*th))
    n1=(nt+1)*(na+1); g=lambda i,j,l=0:l*n1+i*(na+1)+j; F_=[]
    for i in range(nt):
        for j in range(na): F_+=[(g(i,j),g(i,j+1),g(i+1,j+1),g(i+1,j)),(g(i,j,1),g(i+1,j,1),g(i+1,j+1,1),g(i,j+1,1))]
        F_+=[(g(i,0),g(i+1,0),g(i+1,0,1),g(i,0,1)),(g(i,na),g(i,na,1),g(i+1,na,1),g(i+1,na))]
    for j in range(na): F_+=[(g(0,j),g(0,j,1),g(0,j+1,1),g(0,j+1)),(g(nt,j),g(nt,j+1),g(nt,j+1,1),g(nt,j,1))]
    mesh(C,F,name,V,F_,mt,bone); e=[V[g(0,j)] for j in range(na+1)]+[V[g(i,na)] for i in range(1,nt+1)]+[V[g(nt,j)] for j in range(na-1,-1,-1)]+[V[g(i,0)] for i in range(nt-1,0,-1)]
    v,fc=tubepath([x[:] for x in e],.0036,6,True,up=(0,-1,.2)); mesh(C,F,name+'rim',v,fc,mt,bone)
    pts=[]
    for i in(1,nt-1):
        for j in(2,na-2): p=V[g(i,j)]; c=sum((P[i*full+k] for k in range(0,full,6)),Vector())/12; pts.append(dome(p,p-c,.0055,.6))
    v,fc=join(pts); mesh(C,F,name+'riv',v,fc,M_['bronze'],bone); return V
def windings(C,F,name,A,B,bands,mt,na=40,smooth_r=3):
    """leather thongs wound around a limb. bands: (t, width, tilt, phase, offset, thickness)"""
    A,B=Vector(A),Vector(B); L=(B-A).length; T0,T1=-.05,1.05; nt=44; P=tube(F,A,B,T0,T1,0,nt,na,smooth_r=smooth_r); ax=(B-A)/L; P=np.array([p[:] for p in P]).reshape(nt+1,na,3); cen=np.array([(A+(B-A)*(T0+(T1-T0)*i/nt))[:] for i in range(nt+1)])
    O=[]
    for t,w,tilt,ph,off,th in bands:
        V=[]
        for j in range(na):
            tc=t+tilt*math.sin(2*math.pi*j/na+ph)
            for dt,o in((-w/2,off*.4),(-w/2*.86,off+th),(w/2*.86,off+th),(w/2,off*.4)):
                q=np.clip((tc+dt-T0)/(T1-T0),0,1)*nt; i=min(int(q),nt-1); u=q-i; p=P[i,j]*(1-u)+P[i+1,j]*u; c=cen[i]*(1-u)+cen[i+1]*u; d=p-c; V.append(p+d/np.linalg.norm(d)*o)
        O.append((V,[(j*4+k,j*4+(k+1)%4,((j+1)%na)*4+(k+1)%4,((j+1)%na)*4+k) for j in range(na) for k in range(4)]))
    v,fc=join(O); return mesh(C,F,name,v,fc,mt)
def skirt(C,F,name,sh,z0,zbot,arc,mt,seed,flare=.20,out=.012,fold=.012,na=300,nt=26,rag=.05,th=.003,nf=15,legs=.50):
    """torn cloth hanging from the belt; zbot(a) = height of the hem"""
    r=np.random.default_rng(seed); a=2*np.pi*np.arange(na)/na
    H=np.array([[ (lambda q:q[3] if q[0] else .17)(F.bvh.ray_cast(sh(z),Vector((math.sin(x),-math.cos(x),0)),.4)) for z in(1.02,.97,.93)] for x in a[::4]]); H=nd.gaussian_filter1d(H,2.5,axis=0,mode='wrap'); H=np.array([np.interp(a,np.r_[a[::4],2*np.pi],np.r_[H[:,k],H[0,k]]) for k in range(3)]).T
    n1=nd.gaussian_filter1d(r.normal(size=na),1.0,mode='wrap'); n1/=n1.std(); n2=nd.gaussian_filter1d(r.normal(size=na),5,mode='wrap'); n2/=n2.std(); tooth=np.abs(((np.arange(na)*nf*1.7/na+n2*.35)%1)-.5)*2
    zb=zbot((a+np.pi)%(2*np.pi)-np.pi)+rag*(.9*tooth-.35)+rag*.22*n1+rag*.3*n2; ph=nf*a+1.3*np.sin(3*a+seed)+.7*np.sin(5*a); V=[];Ws=[];tc=[]; ix={n:i for i,n in enumerate(F.names)}
    for i in range(nt+1):
        t=i/nt; z=z0+(zb-z0)*t; k=np.clip(float(sm(np.array(t),.0,.9))*(legs+.38*np.abs(np.sin(a))**2),0,.95); amp=fold*min(1,t*1.6+.12)
        rr=np.array([np.interp(-zz,[-1.02,-.97,-.93],H[j]) for j,zz in enumerate(z)])+out+flare*np.maximum(0,.97-z)+amp*(np.sin(ph)+.35*np.sin(2.3*ph+1))
        o=np.array(sh(0))[:2]; V.append(np.stack([np.sin(a)*rr*1.03+o[0],-np.cos(a)*rr+o[1],z],1)); fb=np.cos(a); w=np.zeros((na,len(F.names))); tc.append(np.clip(.50-.42*(np.sin(ph)+.35*np.sin(2.3*ph+1))*min(1,t*2+.2)+.55*max(0,(t-.80)/.2)*(.6+.4*n1/3),0,1)); w[:,ix['kF']]=k*.75*np.maximum(fb,0); w[:,ix['kB']]=k*.75*np.maximum(-fb,0); kk=k*.75*np.abs(fb); S=sm(np.sin(a),-.35,.35); w[:,ix['root']]=1-k-kk; w[:,ix['upperleg01.L']]=k*S; w[:,ix['upperleg01.R']]=k*(1-S); Ws.append(w)
    am=(a+np.pi/na+np.pi)%(2*np.pi)-np.pi; F_=[(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nt) for j in range(na) if arc(am[j])]
    V=np.concatenate(V);Ws=np.concatenate(Ws); o=mesh(C,F,name,V,F_,mt,Ws,col=np.concatenate(tc)); m=o.modifiers.new('so','SOLIDIFY'); m.thickness=th; return V,Ws,na
def hang(C,F,name,V,Ws,na,ang,wid,length,mt,off=.010,tip=True):
    """leather strip lying on the cloth, same weights as the cloth under it"""
    nt=len(V)//na-1; j0=int(round((ang%(2*math.pi))/(2*math.pi)*na))%na; hw=max(1,int(round(wid/2/(2*math.pi)*na))); cols=np.arange(-hw,hw+1); vs=[];ws=[]; zs=V[:,2].reshape(nt+1,na); P=V.reshape(nt+1,na,3); W=Ws.reshape(nt+1,na,-1); cen=P.mean(1); rows=16
    for lay in(0,1):
        for i in range(rows+1):
            t=i/rows; z=zs[0,j0]-length*t; 
            for c in cols:
                j=(j0+c)%na; zz=z+(abs(c)/hw*.35*wid*.2 if tip and i==rows else 0); q=float(np.interp(-zz,-zs[:,j],np.arange(nt+1))); i0=min(int(q),nt-1);u=q-i0; p=P[i0,j]*(1-u)+P[i0+1,j]*u; pm=np.mean([P[min(i0+1,nt),(j0+k)%na] for k in cols],0); d=np.array([math.sin(2*math.pi*j0/na),-math.cos(2*math.pi*j0/na),0]); depth=max(P[i0,(j0+k)%na]@d for k in cols); p=p+d*(depth-p@d)*.85; vs.append(p+d*(off-lay*.005)); ws.append(W[i0,j]*(1-u)+W[i0+1,j]*u)
    nc=len(cols); n1=(rows+1)*nc; g=lambda i,j,l=0:l*n1+i*nc+j; F_=[]
    for i in range(rows):
        for j in range(nc-1): F_+=[(g(i,j),g(i,j+1),g(i+1,j+1),g(i+1,j)),(g(i,j,1),g(i+1,j,1),g(i+1,j+1,1),g(i,j+1,1))]
        F_+=[(g(i,0),g(i+1,0),g(i+1,0,1),g(i,0,1)),(g(i,nc-1),g(i,nc-1,1),g(i+1,nc-1,1),g(i+1,nc-1))]
    for j in range(nc-1): F_.append((g(rows,j),g(rows,j+1),g(rows,j+1,1),g(rows,j,1)))
    mesh(C,F,name,vs,F_,mt,ws); R=[];Rw=[]
    for i in(3,rows-2):
        p=vs[g(i,hw)]; q=dome(p,p-cen[0]*[1,1,0]-[0,0,p[2]],.0062,.6); R.append(q); Rw+=[ws[g(i,hw)]]*len(q[0])
    v,fc=join(R); mesh(C,F,name+'r',v,fc,M_['bronze'],Rw); return np.array(vs[g(rows,hw)]),ws[g(rows,hw)]
def disc(c,n,r,spokes=8,up=(0,0,1)):
    """round cast plate: rim, ring, spokes, boss"""
    n=Vector(n).normalized(); a=(Vector(up)-n*Vector(up).dot(n)).normalized(); b=n.cross(a); c=Vector(c); circ=lambda q,h,N=48:[(c+(a*math.cos(2*math.pi*i/N)+b*math.sin(2*math.pi*i/N))*q+n*h)[:] for i in range(N)]
    L=[]; ring=[circ(r,0),circ(r,.10*r),circ(.1*r,.14*r)]; N=48; V=np.array(sum(ring,[])); L.append((V,[(i*N+j,i*N+(j+1)%N,(i+1)*N+(j+1)%N,(i+1)*N+j) for i in range(2) for j in range(N)]+[tuple(range(2*N,3*N))]))
    return L,[tubepath(circ(r*.95,.13*r),r*.10,8,True,up=n[:]),tubepath(circ(r*.42,.16*r),r*.055,7,True,up=n[:]),dome(c+n*.12*r,n,r*.24,.9,16,6)]+[tubepath([(c+(a*math.cos(g)+b*math.sin(g))*r*q+n*.15*r)[:] for q in np.linspace(.42,.92,6)],r*np.linspace(.075,.045,6),6,up=n[:]) for g in 2*np.pi*np.arange(spokes)/spokes]
def hairdo(C,F,M,HL=(.31,.43),vol=1.,tail=None,low=-.07):
    g=np.random.default_rng(4); R=C.co; no=np.array([v[:] for v in F.no]); q=C.q; ax=np.abs(q[:,0]); H=C.W['head']; ec=np.array(C.ec)
    line=.066-1.0*np.clip(q[:,1]-.002,0,.05)-2.2*np.clip(q[:,1]-.052,0,.04); hl=(H>.6)&(q[:,2]>line)&~((ax>.058)&(q[:,1]<.085)&(q[:,2]<.022)&(q[:,2]>-.06))&(q[:,2]>low)&~((low>-.07)&(ax>.05)&(q[:,1]<.088)&(q[:,2]<.02))
    idx=np.nonzero(hl)[0]; print('scalp',len(idx),flush=True)
    def push(x,off,near=.10):
        for j in range(len(x)):
            h=F.bvh.find_nearest(Vector(x[j]),near)
            if h[0] is None: continue
            w=np.array(h[1]); e=(x[j]-np.array(h[0]))@w
            if -.08<e<off[j]: x[j]=x[j]+w*(off[j]-e)
        return x
    def settle(x,off,k):
        for j in np.nonzero(k>.03)[0]:
            h=F.bvh.find_nearest(Vector(x[j]),.3); w=np.array(h[1]); e=(x[j]-np.array(h[0]))@w; o=off[j]+.010
            if e>o: x[j]=x[j]-w*(e-o)*min(1,k[j]*1.4)
        return x
    def rails(x,s):
        l=x-ec; low=sm(-l[:,2],.05,.14); lim=.128-.022*low; l[:,0]=np.clip(l[:,0],-lim,lim); m=(l[:,2]<.070)&(l[:,2]>-.115); ymin=.044; l[:,1]=np.where(m,np.maximum(l[:,1],ymin-.75*np.maximum(0,.0)),l[:,1]); return l+ec
    def grow(i,L,off,wave,wl,seg=34,ph=None):
        qq=q[i]; s=np.where(qq[:,0]-.006>=0,1.,-1.); front=sm(-qq[:,1],-.07,.02); top=sm(qq[:,2],.05,.115); n=len(i); x=R[i]+no[i]*.002; pts=[x.copy()]
        d=np.stack([s*(.34+.40*top),.60+1.3*front,.05+.22*front],1)+no[i]*(.12+.16*front)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True)
        for k in range(seg):
            t=k/seg; d=d+np.stack([0*L,np.where((np.abs(qq[:,0])>.052)&(x[:,2]<ec[2]-.10),-.9,.05),-1.+0*L],1)*np.clip(.05+.45*t,0,.42)*np.where(front>.15,sm(x[:,1]-ec[1],.015,.065),1.)[:,None]; d/=np.linalg.norm(d,axis=1,keepdims=True); x=pts[-1]+d*(L/seg)[:,None]
            x=push(rails(x,s),off)
            if k<13: x=settle(x,off,front*(1-k/13))
            d=x-pts[-1]; d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-6); pts.append(x)
        Q=np.stack(pts,1); r0=Q[:,:1].copy(); Q=nd.gaussian_filter1d(Q,2.0,axis=1,mode='nearest'); Q=Q+(r0-Q[:,:1])*np.linspace(1,0,seg+1)[None,:,None]**4
        D=np.gradient(Q,axis=1); D/=np.maximum(np.linalg.norm(D,axis=2,keepdims=True),1e-6); cen=np.array([0,ec[1]+.095,0]); out=Q-cen; out[...,2]=0; cr=np.linalg.norm(out,axis=2); out/=np.maximum(cr[...,None],1e-6); cr=sm(cr,.045,.095) if low>-.07 else 1.; sd=np.cross(D,out); t=np.linspace(0,1,seg+1); env=wave[:,None]*np.clip(t*2.6-.35,0,1)*cr; an=2*np.pi*t*(L[:,None]/wl)+ph[:,None]
        Q=Q+sd*(env*np.sin(an))[...,None]+out*(env*.40*(1+np.cos(an)))[...,None]
        if low>-.07:   # nothing may stand up on the crown
            X=Q.reshape(-1,3)
            for j in np.nonzero(X[:,2]>ec[2]-.02)[0]:
                h=F.bvh.find_nearest(Vector(X[j]),.3); v=X[j]-np.array(h[0]); e=np.linalg.norm(v); lim=.012+.010*(j*.618%1)+.85*max(0.,ec[2]+.080-X[j,2])
                if e>lim: X[j]=np.array(h[0])+v*lim/e
            Q=nd.gaussian_filter1d(X.reshape(Q.shape),1.2,axis=1,mode='nearest')
        return Q,sd,out
    def build(name,Q,sd,out,w,tint,flat):
        n,m=Q.shape[:2]; t=np.linspace(0,1,m); prof=np.minimum(1,.6+t*4)*(1-t**2.2)+.015; ww=(w[:,None]*prof)[...,None]; V=np.stack([Q+sd*ww,Q+out*ww*flat,Q-sd*ww,Q-out*ww*flat],2).reshape(-1,3); ba=(np.arange(n)[:,None,None]*m*4+np.arange(m-1)[None,:,None]*4); F_=np.stack([np.stack([ba[...,0]+a,ba[...,0]+(a+1)%4,ba[...,0]+4+(a+1)%4,ba[...,0]+4+a],-1) for a in range(4)],2).reshape(-1,4)
        shade=np.clip(tint[:,None]+.35*np.sin(np.linspace(0,1,m)*9+tint[:,None]*9)*.5,0,1).repeat(4) # light and dark bands along the lock
        o=mesh(C,F,name,V,F_.tolist(),M['hair'],'head',col=shade); vg=o.vertex_groups.new(name='hairb'); hg=o.vertex_groups['head']; k=sm(ec[2]-.005-V[:,2],0,.24)*.90
        for i,x in enumerate(k):
            if x>.002: vg.add([i],float(x),'REPLACE'); hg.add([i],float(1-x),'REPLACE')
    # spread guides evenly over the scalp
    pool=g.permutation(idx); G_=[pool[0]]; dm=np.linalg.norm(R[pool]-R[pool[0]],axis=1)
    while len(G_)<150: j=int(dm.argmax()); G_.append(pool[j]); dm=np.minimum(dm,np.linalg.norm(R[pool]-R[pool[j]],axis=1))
    G_=np.array(G_); n=len(G_); side=(q[G_,0]>0)*2-1.; L=g.uniform(*HL,n)-.05*(q[G_,2]<0); Q,sd,out=grow(G_,L,g.uniform(.004,.016,n)*vol,g.uniform(.008,.016,n)*vol,.140,ph=g.uniform(-.8,.8,n)+q[G_,1]*18); print('guides',flush=True)
    m=Q.shape[1]; t=np.linspace(0,1,m)[None,:,None]; nc=20; A=[];S=[];O=[];w=[];tn=[]
    tg=g.random(n)
    for k in range(nc):
        near=np.array([idx[np.argsort(np.linalg.norm(R[idx]-R[a],axis=1))[int(g.integers(0,26))]] for a in G_]) if k else G_
        dr=(R[near]-R[G_])[:,None]*(1-.55*np.sin(np.pi*np.clip(t*.62,0,1))**1.2); sp=(sd*g.uniform(-1,1,n)[:,None,None]*.013+out*g.uniform(-.2,1,n)[:,None,None]*.007)*np.sin(np.pi*np.clip(t*.97,0,1))*(k>0); fl=g.uniform(.86,1.06,n)
        A.append(Q+dr+sp); S.append(sd);O.append(out); w.append(g.uniform(.0030,.0056,n) if k<11 else g.uniform(.0009,.0021,n)); tn.append(np.clip(tg*.55+g.uniform(0,.5,n)-(.15 if k>=11 else 0),0,1))
    A=np.concatenate(A); sh=A.shape; f=A.reshape(-1,3); f=push(f,np.full(len(f),.004),.05); print('hair pushed',flush=True); build('hair',f.reshape(sh),np.concatenate(S),np.concatenate(O),np.concatenate(w),np.concatenate(tn),.55)
def dress2(C,M):
    global M_; M_=M; F=Fit(C); J=C.J; hd=lambda n:J[n+'____head']; rnd=random.Random(7); me=C.body.data; me.materials.append(M['skin']); attr(me,'rest',C.co); attr(me,'paint',np.zeros(len(C.co))); paint(C)
    x,y,z=C.co.T; me.materials.append(M['sash']); low=(C.W['root']+C.W['upperleg01.L']+C.W['upperleg01.R']+C.W['spine04']>.6)&(z>.845)&(z<1.03)
    for p in me.polygons:
        if all(low[v] for v in p.vertices): p.material_index=1
    C.hide=set()
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); r=random.Random(3+sg)
        shell(C,F,'bracer'+s,A,B,.26,.97,.002,.004,M['leather'],14,36)
        windings(C,F,'bwrap'+s,A,B,[(.33+.066*i,.082,r.uniform(-.022,.022),r.uniform(0,6),.0055+.0015*(i%2),.0035) for i in range(10)],M['wrap'])
        windings(C,F,'bbelt'+s,A,B,[(.34,.040,.012,1,.0125,.003),(.60,.036,-.010,2,.0125,.003),(.90,.040,.006,0,.0125,.003)],M['trim'])
        K,N=hd('lowerleg01'+s),hd('foot'+s); K2=K+(N-K)*.0
        shell(C,F,'boot'+s,K,N,.17,1.0,.004,.006,M['leather'],18,40)
        windings(C,F,'bcuff'+s,K,N,[(.19,.070,.012,1,.013,.006),(.255,.050,-.010,2,.0125,.004)],M['wrap'])
        windings(C,F,'lwrap'+s,K,N,[(.33+.062*i,.066,r.uniform(-.020,.020),r.uniform(0,6),.0105+.0015*(i%2),.0030) for i in range(11)],M['wrap'])
        patch(C,F,'shin'+s,K,N,.27,.80,.80,.020,M['iron'],'lowerleg01'+s,shape=lambda t:1.05-.40*t)
        windings(C,F,'lbelt'+s,K,N,[(.36,.034,.008,0,.0265,.003),(.54,.032,-.010,1,.0265,.003),(.71,.032,.008,2,.0255,.003),(.88,.034,.012,3,.016,.003),(.955,.034,-.012,3,.016,.003)],M['trim'],smooth_r=5)
        # sandal boot: closed heel and instep, open toes, thick sole, straps
        foot=C.W['foot'+s]>.45; fy=C.co[foot][:,1]; toe=fy.min()+.062; idx=[p for p in me.polygons if all(foot[v] and C.co[v,1]>toe for v in p.vertices)]; used=sorted({v for p in idx for v in p.vertices}); re={v:i for i,v in enumerate(used)}
        P0=np.array([(F.v[v]+F.no[v]*.007)[:] for v in used]); P0[:,2]=np.maximum(P0[:,2],.0); mesh(C,F,'shoe'+s,P0,[tuple(re[v] for v in p.vertices) for p in idx],M['leather'],'foot'+s)
        vv=[v for v in range(len(F.v)) if foot[v] and C.co[v,2]<.05]; pts=C.co[vv][:,:2]; from_=pts.mean(0); a=np.linspace(0,2*np.pi,56,endpoint=False); rad=np.array([np.max((pts-from_)@np.array([math.cos(q),math.sin(q)])) for q in a])
        # sole outline from the footprint support function
        hull=[]; 
        for q in a:
            d=np.array([math.cos(q),math.sin(q)]); hull.append(pts[np.argmax((pts-from_)@d)]+d*.007)
        hull=nd.gaussian_filter1d(np.array(hull),1.2,axis=0,mode='wrap'); n=len(a); V=[(*p,zz) for zz in(-.004,.017) for p in hull]; mesh(C,F,'sole'+s,V,[(j,(j+1)%n,n+(j+1)%n,n+j) for j in range(n)]+[tuple(range(n))[::-1],tuple(range(n,2*n))],M['wrap'],'foot'+s)
        fv=C.co[foot]; O=[]
        for y0,sl,w in((toe-.004,.10,.013),(toe+.026,-.12,.011),(toe+.052,.14,.011),(toe+.078,-.10,.011)):
            top=[]
            cx=from_[0]
            for q in np.linspace(-1.75,1.75,26):
                d=Vector((math.sin(q),0,math.cos(q))); o0=Vector((cx,y0,.02)); h=F.bvh.ray_cast(o0+Vector((0,0,.004)),d,.12); yy=y0+sl*math.sin(q)*.10; o0.y=yy; h=F.bvh.ray_cast(o0+Vector((0,0,.004)),d,.12); top.append((h[0]+d*.0095)[:] if h[0] else (o0+d*.04)[:])
            O.append(tubepath(nd.gaussian_filter1d(np.array(top),1,axis=0),w,6,flat=.32,up=(0,0,1)) if False else tubepath(nd.gaussian_filter1d(np.array(top),1,axis=0),w*.6,8,up=(0,1,0)))
        v,fc=join(O); mesh(C,F,'fstr'+s,v,fc,M['trim'],'foot'+s)
    # ---- waist
    sh=lambda zz:Vector((0,(hd('spine04').y)*.6,zz)); front=lambda zz,a=0:(lambda d:(F.bvh.ray_cast(sh(zz),d)[0],d))(Vector((math.sin(a),-math.cos(a),0)))
    shell(C,F,'sash',sh(1.125),sh(1.06),0,1,lambda t,a:.004+.0035*math.sin(t*16+math.sin(a*2)*1.2),.008,M['sash'],16,72)
    shell(C,F,'belt',sh(1.082),sh(1.004),0,1,.012,.009,M['leather'],6,72)
    for zz in(1.082,1.012): shell(C,F,'btrim%.3f'%zz,sh(zz),sh(zz-.008),0,1,.0205,.005,M['trim'],1,72)
    # second belt, slung low and slanted
    pts=[]
    for a in np.linspace(0,2*np.pi,72,endpoint=False): zz=.985-.022*math.sin(a+.6); q=F.bvh.ray_cast(sh(zz),Vector((math.sin(a),-math.cos(a),0)))[0]; pts.append((q+Vector((math.sin(a),-math.cos(a),0))*.022)[:])
    pts=nd.gaussian_filter1d(np.array(pts),2,axis=0,mode='wrap'); v,fc=tubepath(pts,.017,8,True,flat=.32,up=(0,0,1)); 
    d=np.gradient(pts,axis=0); V=[]
    for i,p in enumerate(pts):
        o=np.array([p[0],p[1]-sh(0).y,0]); o/=np.linalg.norm(o)
        for h,k in((-.014,0),(-.012,.007),(.012,.007),(.014,0)): V.append(p+[0,0,h]+o*k)
    n=len(pts); mesh(C,F,'belt2',V,[(i*4+k,i*4+(k+1)%4,((i+1)%n)*4+(k+1)%4,((i+1)%n)*4+k) for i in range(n) for k in range(4)],M['strap'],'root')
    p,d=front(1.045); base,orn=disc(p+d*.036,d,.056); 
    for nm,L in(('buckB',base),('buckO',orn)): v,fc=join(L); mesh(C,F,nm,v,fc,M['bronze'] if nm=='buckO' else M['iron2'],'spine04')
    R=[]
    for a in(-2.7,-2.2,-1.75,-1.3,-.85,.85,1.3,1.75,2.2,2.7):
        p,d=front(1.045,a)
        if p: R.append(dome(p+d*.0205,d,.0085,.6))
    v,fc=join(R); mesh(C,F,'studs',v,fc,M['bronze'],'spine04')
    # ---- torn red cloth, two layers, long tails front and back, thighs free
    g=lambda a,c,w:np.exp(-(((a-c+np.pi)%(2*np.pi)-np.pi)/w)**2)
    V1=skirt(C,F,'under',sh,1.0,lambda a:.78-.10*g(a,2.6,.7)-.10*g(a,-2.6,.7)-.05*g(a,-1.5,.4),lambda a:True,M['lining'],3,flare=.22,out=.012,fold=.008,rag=.07,nf=13)
    V2=skirt(C,F,'cloth',sh,1.015,lambda a:.79-.21*g(a,-.10,.42)-.10*g(a,1.45,.45)-.07*g(a,-1.35,.5)-.17*g(a,np.pi,.65),lambda a:not(.52<a<.98 or -.95<a<-.62),M['cloth'],8,flare=.30,out=.022,fold=.012,rag=.085,nf=17,na=360)
    for i,(a,w,l,m) in enumerate(((.33,.17,.27,'strap'),(-.50,.15,.22,'leather'),(1.12,.16,.20,'strap'),(-1.08,.16,.24,'strap'),(1.75,.15,.17,'leather'),(-1.70,.15,.18,'leather'),(2.45,.15,.17,'strap'),(-2.4,.15,.18,'strap'))): hang(C,F,'hang%d'%i,*V2,a,w,l,M[m])
    for i,a in enumerate((-.78,.76)):
        e,w=hang(C,F,'medh%d'%i,*V1,a,.09,.075,M['trim'],off=.026,tip=False); dd=np.array([math.sin(a),-math.cos(a),0]); base,orn=disc(e+[0,0,-.022]+dd*.004,dd,.027,6)
        for nm,L,mt in(('mB',base,M['iron2']),('mO',orn,M['bronze'])): v,fc=join(L); mesh(C,F,nm+str(i),v,fc,mt,[w]*len(v))
    # ---- shoulder plate and the strap that holds it
    pauldron(C,F,M)
    K=90; o=Vector((.02,hd('spine02').y,1.27)); e1=Vector((-.66,0,-.75)).normalized(); e2=Vector((0,-1,0)); pts=[]
    for i in range(K):
        a=2*math.pi*i/K; dr=e1*math.cos(a)+e2*math.sin(a); q=F.bvh.ray_cast(o+dr*.5,-dr,.6); pts.append(q[0][:])
    pts=nd.gaussian_filter1d(np.array(pts),2.2,axis=0,mode='wrap'); nr=np.array(e1.cross(e2)); o_=np.array(o)
    def band(name,hw,h0,h1,mt):
        V=[]
        for p in pts:
            dr=(p-o_)/np.linalg.norm(p-o_)
            for w,h in((-hw,h0),(-hw*.92,h1),(hw*.92,h1),(hw,h0)):
                b=np.array(F.bvh.find_nearest(Vector(p+nr*w))[0]); V.append(b*.5+(p+nr*w)*.5+dr*h)
        mesh(C,F,name,V,[(i*4+k,((i+1)%K)*4+k,((i+1)%K)*4+(k+1)%4,i*4+(k+1)%4) for i in range(K) for k in range(4)],mt)
    band('baldric',.027,.003,.013,M['leather']); band('baldric2',.0205,.006,.0155,M['strap'])
    # strap buckle on the chest
    i=int(K*.315); p=pts[i]; dr=Vector((p-o_)).normalized(); tg=Vector(pts[(i+2)%K]-pts[i-2]).normalized(); sd=dr.cross(tg).normalized(); c=Vector(p)+dr*.022; sq=[]
    for u,w in((-1,-1),(-1,1),(1,1),(1,-1)): 
        for t in np.linspace(0,.9,8): 
            n_={(-1,-1):(-1,1),(-1,1):(1,1),(1,1):(1,-1),(1,-1):(-1,-1)}[(u,w)]; uu,ww=u+(n_[0]-u)*t,w+(n_[1]-w)*t; k=(abs(uu)**5+abs(ww)**5)**(-.2); sq.append((c+tg*uu*k*.027+sd*ww*k*.036)[:])
    v,fc=join([tubepath(sq,.0052,8,True,up=dr[:]),tubepath([(c-tg*.026+dr*.002)[:],(c+dr*.006)[:],(c+tg*.027+dr*.002)[:]],.0042,8,up=sd[:])]); w=F.near(c); mesh(C,F,'sbuck',v,fc,M['iron'],[w]*len(v))
    # ---- head
    hj=J['head____head']; fac=lambda p:hj+(p-hj)*C.hscale
    for s in('.R','.L'):
        e=fac(hd('eye'+s)); ball(C,F,'eye'+s,e,.0119,M['eye'],'head'); dv=Vector((.0,-1,-.02)).normalized(); ball(C,F,'iris'+s,e+dv*.0082,.0056,M['iris'],'head',(1,.75,1)); ball(C,F,'pup'+s,e+dv*.0110,.0024,M['pupil'],'head',(1,.75,1))
    hz=C.J['head____head']; q=C.q; ax=np.abs(q[:,0]); Hh=C.W['head']>.5
    P=np.nonzero((C.beard>.40))[0]; r=random.Random(2); roots=[]
    for i in r.choices(list(P),k=5200): roots.append((F.v[i],F.no[i],.50+.75*float(sm(np.array(-q[i,2]),.074,.10))*(ax[i]<.05),Vector((F.v[i].x*2.5,-.10,-1.))))
    locks(C,F,'beard',roots,M['hair'],.0125,.00060,(0,0,-.35),.06,weights='head',stiff=.22,seed=13,seg=3)
    bw=np.nonzero(Hh&(q[:,1]<.03)&(ax>.009)&(ax<.047)&(np.abs(q[:,2]-(.0178+.15*np.minimum(ax,.034)-.28*np.maximum(ax-.034,0)))<.0025))[0]; roots=[(F.v[i]-F.no[i]*.0008,F.no[i],1,Vector((np.sign(F.v[i].x)*1.,.15,.10 if ax[i]<.034 else -.35))) for i in r.choices(list(bw),k=900)]
    locks(C,F,'brow',roots,M['hair'],.0095,.00075,(0,0,-.1),weights='head',stiff=.10,seed=14,seg=3)
    for o_n,lo in(('beard',.50),('brow',.75)): at=bpy.data.objects[o_n].data.attributes['tint']; v=np.empty(len(at.data),'f'); at.data.foreach_get('value',v); at.data.foreach_set('value',lo+(1-lo)*v)
    hairdo(C,F,M); C.F=F; return blades.forge(M,0)
def metal(M):
    """steel that mirrors a painted sky: clear edge, worn flats, scratches running with the blade"""
    def make_(k,idn,flat,edge,dark,rough,wear):
        m=bpy.data.materials.new(k); m.use_nodes=True; m.pass_index=IDS.index(idn)+1; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new; a=N('ShaderNodeAttribute'); a.attribute_name='tint'; r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(*dark,1); e[1].color=(*edge,1); q=e.new(.5); q.color=(*flat,1); L(a.outputs['Fac'],r.inputs[0])
        c=N('ShaderNodeAttribute'); c.attribute_name='rest'; mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(150,150,5); L(c.outputs['Vector'],mp.inputs[0]); n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1; n1.inputs['Detail'].default_value=3; L(mp.outputs[0],n1.inputs['Vector']); mq=N('ShaderNodeMapping'); mq.inputs['Scale'].default_value=(9,9,6.5); mq.inputs['Rotation'].default_value=(0,.7,0); L(c.outputs['Vector'],mq.inputs[0]); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=1; n2.inputs['Detail'].default_value=2; L(mq.outputs[0],n2.inputs['Vector']); n3=N('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value=70; n3.inputs['Detail'].default_value=5; L(c.outputs['Vector'],n3.inputs['Vector'])
        w=N('ShaderNodeMapRange'); w.inputs[1].default_value=.52; w.inputs[2].default_value=.70; w.inputs[4].default_value=wear; L(n3.outputs[0],w.inputs[0]); x=N('ShaderNodeMix'); x.data_type='RGBA'; L(w.outputs[0],x.inputs[0]); L(r.outputs[0],x.inputs[6]); x.inputs[7].default_value=(*[v*.35 for v in flat],1); L(x.outputs[2],b.inputs['Base Color']); b.inputs['Metallic'].default_value=.55; b.inputs['Roughness'].default_value=rough
        b1=N('ShaderNodeBump'); b1.inputs['Strength'].default_value=1.; b1.inputs['Distance'].default_value=.011; L(n2.outputs[0],b1.inputs['Height']); b2=N('ShaderNodeBump'); b2.inputs['Strength'].default_value=.35; b2.inputs['Distance'].default_value=.0006; L(n1.outputs[0],b2.inputs['Height']); L(b1.outputs[0],b2.inputs['Normal']); L(b2.outputs[0],b.inputs['Normal']); M[k]=m
    make_('steel','steel',(.40,.44,.50),(.86,.90,.95),(.085,.095,.12),.16,.45); make_('steelD','steel',(.24,.25,.28),(.55,.57,.60),(.05,.05,.06),.26,.8); make_('steelD2','steel',(.27,.29,.34),(.80,.83,.87),(.06,.065,.08),.20,.9)
    for k,v in(('iron',.34),('bronze',.30)): b=M[k].node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value=.45; b.inputs['Roughness'].default_value=v
def sky():
    """bands of light seen only by the metal"""
    w=bpy.context.scene.world; w.use_nodes=True; nt=w.node_tree; N=nt.nodes.new; L=nt.links.new; bg_=nt.nodes['Background']; g=N('ShaderNodeTexCoord'); s=N('ShaderNodeSeparateXYZ'); L(g.outputs['Generated'],s.inputs[0]); a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; L(s.outputs[1],a.inputs[0]); a.inputs[1].default_value=.55; L(s.outputs[2],a.inputs[2]); mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=-1.1; mr.inputs[2].default_value=1.1; L(a.outputs[0],mr.inputs[0]); r=N('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=(.02,.018,.02,1); e[1].color=(.10,.14,.24,1)
    for p,c in((.22,(.05,.035,.03)),(.34,(.42,.22,.10)),(.40,(1.,.72,.42)),(.44,(.10,.09,.11)),(.52,(.12,.15,.22)),(.57,(1.,1.,1.)),(.62,(.85,.93,1.)),(.66,(.16,.21,.31)),(.80,(.30,.40,.56)),(.86,(.95,.98,1.)),(.91,(.12,.16,.26))): q=e.new(p); q.color=(*c,1)
    L(mr.outputs[0],r.inputs[0]); lp=N('ShaderNodeLightPath'); L(r.outputs[0],bg_.inputs[0]); L(lp.outputs['Is Glossy Ray'],bg_.inputs[1])
    try: w.cycles.sampling_method='NONE'
    except Exception as x: print(x)
def reforge(C,k):
    for o in list(C.sw.children)+[C.sw]: bpy.data.objects.remove(o)
    C.sw=blades.forge(C.M,k)
def character2():
    if not os.path.exists('tR.png'): tattoo.draw_all()
    reset(); C=make(.95,1.30,1.0,T2); C.hscale=1.0; M={k:mat(k) for k in IDS if k!='skin'}; M['skin']=skinmat(); clothmat(M['cloth']); clothmat(M['lining'])
    def solid(k,idn,c): m=mat(idn); b=m.node_tree.nodes['Principled BSDF']; [m.node_tree.links.remove(l) for l in list(b.inputs['Base Color'].links)]; b.inputs['Base Color'].default_value=(*c,1); M[k]=m
    solid('pupil','iris',(.006,.006,.008)); metal(M); solid('iron2','bronze',(.085,.065,.045)); C.M=M; C.sw=dress2(C,M); return C
def view(ortho,res,target,yaw=18,elev=.06,samples=int(os.environ.get('SPP',24))):
    """camera on the fighter's right side; yaw toward the front"""
    s=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type in('CAMERA','LIGHT')]; setup(samples); c=s.camera; y=math.radians(yaw); d=Vector((-math.cos(y),-math.sin(y),elev)); t=Vector(target); c.location=t+d*6; c.rotation_euler=(-d).to_track_quat('-Z','Y').to_euler(); c.data.ortho_scale=ortho*max(1,res[0]/res[0]); s.render.resolution_x,s.render.resolution_y=int(res[0]*1.5),int(res[1]*1.5); s.view_layers[0].use_pass_ambient_occlusion=True; s.world.light_settings.distance=.18; s.view_layers[0].use_pass_glossy_indirect=True; sky()
    L=[o for o in bpy.data.objects if o.type=='LIGHT'][0]; r=Vector((-2.2,-2.4,4.2)); L.rotation_euler=(-r).to_track_quat('-Z','Y').to_euler()
STY=dict(
 a=dict(sat=1.14,line=1.25,band=1.0,tex=.9,dark=.0,rim=1.0,sh=(.30,.20,.36),lo=(.60,.47,.50),md=(1.00,.90,.84),hi=(1.42,1.26,1.04)),   # clear-cut colours, strong ink
 b=dict(sat=1.12,line=1.0,band=.55,tex=2.0,dark=.30,rim=1.2,sh=(.17,.12,.17),lo=(.44,.34,.33),md=(.92,.80,.70),hi=(1.52,1.32,1.02)),  # dark painting, heavy shadows, warm edge
 c=dict(sat=1.05,line=.55,band=.0,tex=1.5,dark=.12,rim=.8,sh=(.27,.22,.30),lo=(.55,.47,.48),md=(.94,.87,.82),hi=(1.36,1.24,1.06)))   # fine materials, thin ink
DARK=1.; GLOW=False   # iron reflection; burning eyes (final boss)
def ink(o,scale=1.,R=None,sty='a',ss=1.5):
    """2D finish from the render passes. scale: size of a line, in units of the game sprite"""
    Y=STY[sty]; al=get(o,'Combined')[0][...,3]; dc=get(o,'Diffuse Color')[0][...,:3]; dd=get(o,'Diffuse Direct')[0][...,:3].mean(-1); gl=get(o,'Glossy Direct')[0][...,:3].mean(-1); gi=get(o,'Glossy Indirect')[0][...,:3]; ao=get(o,'Ambient Occlusion')[0][...,:3].mean(-1)
    N=np.stack([get(o,'Normal.'+k)[0] for k in 'XYZ'],-1); Z=get(o,'Depth')[0]; Z=Z[...,0] if Z.ndim==3 else Z; I=get(o,'Material Index')[0]; I=np.rint(I[...,0] if I.ndim==3 else I).astype(int); isin=lambda *k:np.isin(I,[IDS.index(x)+1 for x in k])
    a1=np.maximum(al,1e-3)[...,None]; dc=dc/a1; met=isin('steel','iron','bronze'); hair=isin('hair','fur'); skin=isin('skin'); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1); G=lambda x,s:nd.gaussian_filter(x,(s,s,0) if x.ndim==3 else s)
    dc=np.where(met[...,None],dc*1.35,dc)
    # bring out the grain of each material, inside its own outline
    wt=(al>.5).astype(np.float32); lum=np.log(np.maximum(dc.mean(-1),.004)); d=np.zeros_like(lum)
    for i in np.unique(I[I>0]): m=((I==i)&(al>.5)).astype(np.float32); d+=m*(lum-G(lum*m,5*scale)/np.maximum(G(m,5*scale),.05))
    k=np.where(skin,.55,np.where(hair,.8,np.where(met,.35,.50)))*Y['tex']; dc=dc*np.exp(np.clip(d*k,-.9,.7))[...,None]
    li=G(dd,.8*scale); ao=G(ao,1.5*scale); s=Y['band']; w=lambda a,b:(lambda m,h:(m-h,m+h))((a+b)/2,(b-a)/2*(1.5-1.1*s)); b1=st(li,*w(.06,.26))[...,None]; b2=st(li,*w(.30,.64))[...,None]; b3=st(li,*w(.66,.94))[...,None]; sh,lo,md,hi=(np.array(Y[k]) for k in('sh','lo','md','hi'))
    c=dc*(sh+(lo-sh)*b1+(md-lo)*b2+(hi-md)*b3); oc=st(ao,.10+.12*Y['dark'],.62+.25*Y['dark'])[...,None]; c=c*(np.array([.30,.22,.26])*(1-oc)+oc)
    n=N@R; n=n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-3); rim=st(-n[...,0]*.8+n[...,1]*.45-n[...,2]*.55,.30,.46)*(al>.5)*Y['rim']*st(ao,.42,.72); c=c+rim[...,None]*(dc*.9+.03)*np.array([1.55,.88,.42])
    ref=gi/a1; ref=G(ref,.5*scale); steel=isin('steel'); c=np.where(met[...,None],c*np.where(steel,.58,.92)[...,None]+np.where(steel[...,None],np.maximum(ref,0)**1.35*5.2,ref*.85*np.where(isin('iron'),DARK,1.)[...,None])+(st(gl,.25,.9)*np.where(isin('iron'),DARK**.5,1.))[...,None]*np.array([.75,.70,.60])*.55,c)
    if GLOW: c=np.where(isin('iris')[...,None],np.array([1.,.20,.03]),np.where(isin('eye')[...,None],np.array([.42,.025,.008]),c))
    c=c*(1+.34*(st(gl,.05,.20)*(~met&~hair))[...,None]); c=c+(isin('eye','iris')*st(gl,.3,.8))[...,None]*.6
    g=c.mean(-1,keepdims=True); c=np.maximum(g+(c-g)*np.where(met,1.,Y['sat'])[...,None],0)
    lw=scale*Y['line']; w_=max(1,round(lw)); e=np.zeros(I.shape); zz=np.where(al>.5,Z,99)
    for ax in(0,1):
        J=np.roll(I,1,ax); df=J!=I; both=hair&np.roll(hair,1,ax); jump=np.abs(np.roll(zz,1,ax)-zz); hs=hair^np.roll(hair,1,ax); e=np.maximum(e,(df&~both&(jump>np.where(hs,.009,.0025)))*.9); e=np.maximum(e,((jump>.030)&~both)*1.); e=np.maximum(e,((jump>.012)&~hair&~np.roll(hair,1,ax))*.75); e=np.maximum(e,(both&(jump>.016))*.60)
    e=G(nd.grey_dilation(e,size=(w_+1,w_+1)).astype(np.float32),.50*lw+.15); e=np.clip(e*1.15,0,1)[...,None]*min(.92,.55+.35*Y['line']); INK=np.array([.012,.007,.010])
    c=c*(1-e)+INK*e; k=2*round(1.1*lw)+1; oa=np.clip(G(nd.grey_dilation(al,size=(k,k)),.5*lw+.1),0,1); line=np.clip(oa-al,0,1); rgb=srgb(c)*np.clip(al,0,1)[...,None]+srgb(INK)*line[...,None]; im=np.concatenate([np.clip(rgb,0,1),oa[...,None]],-1)
    H,W=al.shape; im=np.stack([np.asarray(Image.fromarray(im[...,k].astype('f')).resize((round(W/ss),round(H/ss)),Image.LANCZOS)) for k in range(4)],-1); im=np.clip(im,0,1); A=im[...,3:]; rgb=np.where(A>.003,im[...,:3]/np.maximum(A,.003),0); return Image.fromarray((np.clip(np.concatenate([rgb,A],-1),0,1)*255+.5).astype(np.uint8),'RGBA')
STAND=P_(G0,root=(0,0,-.012),pelvis=(0,0,-24),spine=(-3,0,-30),head=(-4,0,-6),grip=(-.45,-.16,.86),blade=(-.10,-.42,-.95),elbow_R=(-1,.6,-.3),elbow_L=(1,.5,-.3),fL=(.17,-.13,0,-2,0),fR=(-.17,.10,0,-52,0))
def bg(im,f,c=(74,72,84)): b=Image.new('RGBA',im.size,(*c,255)); b.alpha_composite(im); b.convert('RGB').save(f)
def finish(out,n,sty): return ink(passes(f'{out}/{n}.exr'),*[(lambda j:(j['scale'],np.array(j['R'])))(json.load(open(f'{out}/{n}.json')))][0],sty)
if __name__=='__main__':
    out=sys.argv[1]; what=sys.argv[2]; sw=[int(x) for x in sys.argv[3]]; os.makedirs(out,exist_ok=True); C=character2(); sp=Springs(C)
    for i in range(90): pose(C,spec(idle(i/60)))
    def shot(n,sc,*a,**k): view(*a,**k); raw(f'{out}/{n}.exr'); json.dump(dict(scale=sc,R=np.array(bpy.context.scene.camera.matrix_world.to_3x3()).tolist()),open(f'{out}/{n}.json','w'))
    hc=C.G['head']@C.ec
    for k in sw:
        reforge(C,k); place_sword(C,C.sw,edge=C.sword[1].cross(Vector((1,0,0)))); bpy.context.view_layer.update()
        if 'g' in what: shot(f'garde{k}',1.,W_PX/PPM,(W_PX,H_PX),(0,CX,CZ))
        if 'f' in what: shot(f'grand{k}',1.7,2.12,(1500,1500),(0,-.12,.99))
        if 'e' in what: [setattr(o,'hide_render',o.parent!=C.sw) for o in bpy.data.objects if o.type=='MESH']; M0=C.sw.matrix_world.copy(); C.sw.matrix_world=Matrix.Rotation(math.radians(90),4,'Y'); bpy.context.view_layer.update(); shot(f'epee{k}',1.5,1.24,(1500,420),(.33,0,0),yaw=90,elev=.10); C.sw.matrix_world=M0; [setattr(o,'hide_render',False) for o in bpy.data.objects if o.type=='MESH']
    if 'p' in what: bpy.context.view_layer.update(); shot('buste',2.0,.74,(1300,1300),(hc.x,hc.y+.02,hc.z-.17),yaw=30)
    if 's' in what:
        C.spring={}; d=spec(STAND); d['hand.L']=((.43,-.10,.80),(.05,-1,-.1)); sp.p={}
        for i in range(90): pose(C,d)
        place_sword(C,C.sw,edge=(0,-1,0)); bpy.context.view_layer.update(); shot('debout',1.7,2.05,(1400,1900),(0,0,.98),yaw=48); hc=C.G['head']@C.ec; shot('visage',2.0,.42,(1100,1100),(hc.x,hc.y,hc.z-.03),yaw=36)
