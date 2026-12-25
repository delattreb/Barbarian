"""Procedural barbarian gear, fitted on the rest-pose body."""
from char import *
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
import random
class Fit:
    def __init__(s,C):
        s.C=C; me=C.body.data; s.v=[Vector(c) for c in C.co]
        s.bvh=BVHTree.FromPolygons(s.v,[tuple(p.vertices) for p in me.polygons]); s.kd=KDTree(len(s.v))
        for i,c in enumerate(s.v): s.kd.insert(c,i)
        s.kd.balance(); s.names=list(C.W); s.WM=np.stack([C.W[n] for n in s.names],1); s.no=[v.normal.copy() for v in me.vertices]
    def near(s,p,k=4):
        w=np.zeros(len(s.names)); 
        for _,i,d in s.kd.find_n(p,k): w+=s.WM[i]/(d+.004)
        return w/w.sum()
def mesh(C,F,name,vs,fs,mat,weights=None,smooth=True,sub=0,col=None):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(v) for v in vs],[],fs); ob=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=smooth
    if weights is None: weights=[F.near(Vector(v)) for v in vs]
    if isinstance(weights,str): ob.vertex_groups.new(name=weights).add(range(len(vs)),1.,'REPLACE')
    else:
        W=np.asarray(weights); 
        for j,n in enumerate(F.names):
            nz=np.nonzero(W[:,j]>.004)[0]
            if len(nz):
                g=ob.vertex_groups.new(name=n)
                for i in nz: g.add([int(i)],float(W[i,j]),'REPLACE')
    if col is not None:
        a=me.attributes.new('tint','FLOAT','POINT'); a.data.foreach_set('value',np.asarray(col,'f'))
    a=me.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.array([tuple(v) for v in vs],'f').ravel())
    if sub: m=ob.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=sub
    skin(ob,C.rig); ob.data.materials.append(mat); return ob
def tube(F,A,B,t0,t1,off,nt=10,na=36,far=.35,smooth_r=2,lim=None):
    """Grid of points around axis A->B hugging the body, offset outward."""
    A,B=Vector(A),Vector(B); d=(B-A); L=d.length; d/=L; f=Vector((0,-1,0)); f=(f-d*f.dot(d)).normalized(); u=d.cross(f); R=np.zeros((nt+1,na))
    for i in range(nt+1):
        c=A+d*L*(t0+(t1-t0)*i/nt)
        for j in range(na):
            a=2*math.pi*j/na; r=f*math.cos(a)+u*math.sin(a); h=F.bvh.ray_cast(c,r,far); R[i,j]=h[3] if h[0] else np.nan
    for i in range(nt+1): R[i]=np.where(np.isnan(R[i]),np.nanmedian(R[i]),R[i]); 
    if lim: R=np.minimum(R,lim)
    for _ in range(smooth_r): R=(R+np.roll(R,1,1)+np.roll(R,-1,1))/3
    P=[]
    for i in range(nt+1):
        c=A+d*L*(t0+(t1-t0)*i/nt)
        for j in range(na):
            a=2*math.pi*j/na; o=off(i/nt,a) if callable(off) else off; P.append(c+(f*math.cos(a)+u*math.sin(a))*(R[i,j]+o))
    return P
def grid(nt,na): return [(i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j) for i in range(nt) for j in range(na)]
def shell(C,F,name,A,B,t0,t1,off,th,mat,nt=8,na=36,**k):
    o=lambda t,a:(off(t,a) if callable(off) else off)
    out=tube(F,A,B,t0,t1,lambda t,a:o(t,a)+th,nt,na,**k); inn=tube(F,A,B,t0,t1,lambda t,a:o(t,a)-.004,nt,na,**k); n=len(out)
    fs=grid(nt,na)+[tuple(n+i for i in reversed(q)) for q in grid(nt,na)]
    for j in range(na): jj=(j+1)%na; fs+=[(jj,j,n+j,n+jj),(nt*na+j,nt*na+jj,n+nt*na+jj,n+nt*na+j)]
    return mesh(C,F,name,out+inn,fs,mat)
def locks(C,F,name,roots,mat,length,width,fall,curl=.0,seg=5,seed=1,weights=None,avoid=None,flat=.45,stiff=.5):
    """Tapered hair/fur strands. roots: list of (pos,normal,len factor,direction)."""
    rnd=random.Random(seed); vs=[];fs=[];ws=[];tc=[]
    for pos,nor,lf,dr in roots:
        l=length*lf*rnd.uniform(.75,1.2); p=Vector(pos); d=(Vector(nor)*stiff+Vector(dr)).normalized(); w0=width*rnd.uniform(.7,1.3)
        ph=rnd.uniform(0,6.28); tint=rnd.random(); jit=Vector([rnd.uniform(-1,1) for _ in range(3)])*.25; d=(d+jit).normalized(); base=len(vs)
        W=weights if isinstance(weights,str) else F.near(p)
        for i in range(seg+1):
            t=i/seg; w=w0*(1-t**1.8)*(0.65+.7*t if t<.5 else 1.)+.0004
            sd=d.cross(Vector(nor)); sd=sd.normalized() if sd.length>1e-3 else Vector((1,0,0)); up=sd.cross(d).normalized()
            for a in range(4):
                an=a*math.pi/2; vs.append(p+sd*math.cos(an)*w+up*math.sin(an)*w*flat); ws.append(W); tc.append(tint)
            if i<seg:
                for a in range(4): b=(a+1)%4; fs.append((base+i*4+a,base+i*4+b,base+i*4+4+b,base+i*4+4+a))
            d=(d+Vector(fall)*(1/seg)+sd*math.sin(ph+t*5)*curl).normalized(); p=p+d*(l/seg)
            if avoid:
                for c,r in avoid:
                    q=p-c; 
                    if q.length<r: p=c+q.normalized()*r
    return mesh(C,F,name,vs,fs,mat,weights if isinstance(weights,str) else ws,col=tc)
def surf_roots(P,nt,na,rows,n,rnd,down,lf=1.):
    """random roots over a tube grid (rows = (r0,r1) fraction)"""
    out=[]
    for _ in range(n):
        i=min(nt-1,int(rnd.uniform(*rows)*nt)); j=rnd.randrange(na); a,b,c=P[i*na+j],P[i*na+(j+1)%na],P[(i+1)*na+j]; u,v=rnd.random(),rnd.random()
        p=a+(b-a)*u+(c-a)*v; nn=(b-a).cross(c-a); cen=sum((P[i*na+k] for k in range(0,na,4)),Vector())/len(range(0,na,4))
        if nn.dot(p-cen)<0: nn=-nn
        out.append((p,nn.normalized(),lf,down))
    return out
def ball(C,F,name,c,r,mat,bone,scale=(1,1,1),rot=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=1); t=bpy.context.object
    vs=[Vector(c)+(rot or Matrix.Identity(3))@Vector([v.co[i]*r*scale[i] for i in range(3)]) for v in t.data.vertices]; fs=[tuple(p.vertices) for p in t.data.polygons]; bpy.data.objects.remove(t)
    return mesh(C,F,name,vs,fs,mat,bone)
def sword(mats):
    """Local: grip centre at origin (right hand), blade along +Z, edge along X."""
    parts=[]
    def add(n,vs,fs,m,sm=False):
        me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); o=bpy.data.objects.new(n,me); bpy.context.collection.objects.link(o); me.materials.append(m); parts.append(o)
        for p in me.polygons:p.use_smooth=sm
    z0=.075; prof=[(0,.030),(.05,.031),(.35,.029),(.62,.031),(.74,.025),(.80,.013),(.84,.0008)]; vs=[];fs=[]
    for z,w in prof:
        k=min(1,w/.025); fl=.0022 if z<.55 else .0055
        vs+=[(w,0,z0+z),(w*.72,.0045*k,z0+z),(w*.28,.0060*k,z0+z),(0,fl*k,z0+z),(-w*.28,.0060*k,z0+z),(-w*.72,.0045*k,z0+z),(-w,0,z0+z),(-w*.72,-.0045*k,z0+z),(-w*.28,-.0060*k,z0+z),(0,-fl*k,z0+z),(w*.28,-.0060*k,z0+z),(w*.72,-.0045*k,z0+z)]
    for i in range(len(prof)-1):
        for j in range(12): fs.append((i*12+j,i*12+(j+1)%12,i*12+12+(j+1)%12,i*12+12+j))
    add('blade',vs,fs,mats['steel'])
    def lathe(n,pr,m,sx=1,sy=1,N=16): 
        v=[(r*math.cos(2*math.pi*j/N)*sx,r*math.sin(2*math.pi*j/N)*sy,z) for z,r in pr for j in range(N)]
        f=[(i*N+j,i*N+(j+1)%N,i*N+N+(j+1)%N,i*N+N+j) for i in range(len(pr)-1) for j in range(N)]+[tuple(range(N))[::-1],tuple(range((len(pr)-1)*N,len(pr)*N))]; add(n,v,f,m,True)
    lathe('grip',[(-.185+.01*i,.0155+.0018*(i%2)) for i in range(25)],mats['leather'],1,.8)
    lathe('pommel',[(-.235,.004),(-.230,.018),(-.215,.027),(-.200,.026),(-.188,.015)],mats['bronze'],1,.75)
    vs=[];fs=[];N=8;K=14
    for i in range(K+1):
        t=-1+2*i/K; r=.012+.007*abs(t)**3; z=.066+.022*t*t
        for j in range(N): a=2*math.pi*j/N; vs.append((t*.125,r*math.cos(a),z+r*.9*math.sin(a)))
    for i in range(K):
        for j in range(N): fs.append((i*N+j,i*N+(j+1)%N,i*N+N+(j+1)%N,i*N+N+j))
    fs+=[tuple(range(N)),tuple(range(K*N,K*N+N))[::-1]]; add('guard',vs,fs,mats['bronze'],True)
    root=bpy.data.objects.new('sword',None); bpy.context.collection.objects.link(root)
    for p in parts: p.parent=root
    return root
def place_sword(C,sw,edge=(0,-1,0),frame_no=None):
    g,B=C.sword; e=Vector(edge); 
    if abs(e.normalized().dot(B))>.95: e=Vector((0,0,1))
    e=(e-B*e.dot(B)).normalized(); M=Matrix((e,B.cross(e),B)).transposed(); sw.matrix_world=Matrix.Translation(g)@M.to_4x4()
    if frame_no is not None: sw.rotation_mode='QUATERNION'; sw.keyframe_insert('location',frame=frame_no); sw.keyframe_insert('rotation_quaternion',frame=frame_no)
def dress(C,M):
    F=Fit(C); J=C.J; hd=lambda n:J[n+'____head']; rnd=random.Random(7); C.body.data.materials.append(M['skin'])
    a=C.body.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',C.co.astype('f').ravel())
    x,y,z=C.co.T; hz=C.J['head____head'].z+(C.J['eye.L____head'].z-C.J['head____head'].z)*C.hscale
    ua,ub=np.array(C.J['upperarm01.R____head']),np.array(C.J['lowerarm01.R____head']); tt=(C.co-ua)@(ub-ua)/((ub-ua)@(ub-ua))
    pt=np.maximum.reduce([C.W['head']*np.exp(-((z-hz+.004)/.013)**4)*(y<C.co[C.W['head']>.6][:,1].mean()), C.W['upperarm01.R']*np.maximum(np.exp(-((tt-.70)/.035)**4),np.exp(-((tt-.82)/.022)**4))])
    a=C.body.data.attributes.new('paint','FLOAT','POINT'); a.data.foreach_set('value',pt.astype('f'))
    # loincloth under the kilt, seen when he rolls
    C.body.data.materials.append(M['leather']); low=(C.W['root']+C.W['upperleg01.L']+C.W['upperleg01.R']+C.W['spine04']>.6)&(z>.845)&(z<1.03)
    for p in C.body.data.polygons:
        if all(low[v] for v in p.vertices): p.material_index=1
    D=Vector((0,0,-1))
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s)
        shell(C,F,'bracer'+s,A,B,.30,.93,.003,.005,M['leather'],10,32)
        for t in(.30,.88): shell(C,F,'bband%s%.1f'%(s,t),A,B,t,t+.05,.007,.005,M['bronze'],2,32)
        for t in(.45,.60,.75): shell(C,F,'bstrap%s%.2f'%(s,t),A,B,t,t+.035,.007,.003,M['strap'],2,32)
        K,N=hd('lowerleg01'+s),hd('foot'+s)
        shell(C,F,'boot'+s,K,N,.28,1.0,.004,.006,M['leather'],14,32)
        for t in(.42,.56,.70,.84): shell(C,F,'wrap%s%.2f'%(s,t),K,N,t,t+.05,lambda q,a,t=t:.010+.002*math.sin(a*2+t*9),.004,M['strap'],2,32)
        P=tube(F,K,N,.24,.40,.008,3,28); locks(C,F,'bootfur'+s,surf_roots(P,3,28,(0,1),420,rnd,D),M['fur'],.075,.0045,(0,0,-.5),.05,stiff=.7,seed=3)
        # foot shoe: body faces of the foot pushed outward
        foot=C.W['foot'+s]>.45; idx=[p for p in C.body.data.polygons if all(foot[v] for v in p.vertices)]; used=sorted({v for p in idx for v in p.vertices}); re={v:i for i,v in enumerate(used)}
        z=lambda v:F.v[v]+F.no[v]*.007
        P0=np.array([tuple(F.v[v]+F.no[v]*.013) for v in used]); ed=np.array([(re[e.vertices[0]],re[e.vertices[1]]) for e in C.body.data.edges if e.vertices[0] in re and e.vertices[1] in re])
        for _ in range(22):
            acc=np.zeros_like(P0); cn=np.zeros(len(P0)); np.add.at(acc,ed[:,0],P0[ed[:,1]]); np.add.at(acc,ed[:,1],P0[ed[:,0]]); np.add.at(cn,ed.ravel(),1); P0=P0*.4+.6*acc/np.maximum(cn,1)[:,None]
        P0[:,2]=np.maximum(P0[:,2],0)
        mesh(C,F,'shoe'+s,P0,[tuple(re[v] for v in p.vertices) for p in idx],M['leather'],'foot'+s)
        C.hide=getattr(C,'hide',set())|{v for v in used if C.W['foot'+s][v]>.7}
    A,B=hd('upperarm01.R'),hd('lowerarm01.R'); shell(C,F,'armband',A,B,.50,.57,.002,.006,M['bronze'],3,32)
    # belt and kilt
    c=Vector((0,-.01,0)); top,bot=1.075,1.0
    sh=lambda z:Vector((0,(hd('spine04').y)*.6,z))
    shell(C,F,'belt',sh(top),sh(bot),0,1,.006,.009,M['leather'],5,48)
    for z in(top+.004,bot+.008): shell(C,F,'beltrim%.2f'%z,sh(z),sh(z-.012),0,1,.010,.009,M['strap'],1,48)
    h=F.bvh.ray_cast(sh(1.037),Vector((0,-1,0)))[0]; ball(C,F,'buckle',h+Vector((0,-.017,0)),.040,M['bronze'],'spine04',(1,.28,1)); ball(C,F,'gem',h+Vector((0,-.027,0)),.016,M['gem'],'spine04',(1,.5,1))
    for a in(-2.3,-1.9,-1.4,-.9,.9,1.4,1.9,2.3):
        dr=Vector((math.sin(a),-math.cos(a),0)); q=F.bvh.ray_cast(sh(1.037),dr)[0]
        if q: ball(C,F,'stud',q+dr*.016,.010,M['bronze'],'spine04')
    def kilt(name,z0,z1,flare,mat,th,rag,seed,arc=None,na=72,nt=10):
        r=random.Random(seed); ragg=[r.uniform(0,rag) for _ in range(na)]; hip=[]
        for j in range(na):
            a=2*math.pi*j/na; dr=Vector((math.sin(a),-math.cos(a),0)); q=[F.bvh.ray_cast(sh(z),dr,.4) for z in(1.02,.97,.93)]; hip.append([(x[3] if x[0] else .17) for x in q])
        H=np.array(hip); 
        for _ in range(4): H=(H+np.roll(H,1,0)+np.roll(H,-1,0))/3
        vs=[];ws=[];fs=[]
        for i in range(nt+1):
            t=i/nt
            for j in range(na):
                a=2*math.pi*j/na; z=z0+(z1+ragg[j]-z0)*t; rr=np.interp(-z,[-1.02,-.97,-.93],H[j])+.012+flare*max(0,(.97-z))+.010*math.sin(a*13+seed)*t
                vs.append(sh(z)+Vector((math.sin(a)*rr*1.03,-math.cos(a)*rr,0))); w=np.zeros(len(F.names)); k=sm(np.array(t),.05,1.)*.50; side=math.sin(a); fb=math.cos(a); w[F.names.index('kF')]=k*.75*max(fb,0); w[F.names.index('kB')]=k*.75*max(-fb,0); kk=k*.75*abs(fb)
                L=float(sm(np.array(side),-.35,.35)); w[F.names.index('root')]=1-k-kk; w[F.names.index('upperleg01.L')]=k*L; w[F.names.index('upperleg01.R')]=k*(1-L); ws.append(w)
        for i in range(nt):
            for j in range(na):
                a=2*math.pi*(j+.5)/na
                if arc and not arc(a): continue
                fs.append((i*na+j,i*na+(j+1)%na,(i+1)*na+(j+1)%na,(i+1)*na+j))
        o=mesh(C,F,name,vs,fs,mat,ws); m=o.modifiers.new('so','SOLIDIFY'); m.thickness=th; return vs,ws
    kilt('cloth',1.02,.70,.22,M['cloth'],.005,.05,5)
    vs,ws=kilt('pelt',1.03,.80,.30,M['hide'],.006,.03,2,arc=lambda a:abs((a+math.pi)%(2*math.pi)-math.pi)>.42)
    # fur on the pelt with the pelt's own weights
    R=[];na=72
    for _ in range(2600):
        i=rnd.randrange(10); j=rnd.randrange(na); a=2*math.pi*(j+.5)/na
        if abs((a+math.pi)%(2*math.pi)-math.pi)<=.42: continue
        R.append((i,j,rnd.random(),rnd.random()))
    lk=[(vs[i*na+j]+(vs[i*na+(j+1)%na]-vs[i*na+j])*u+(vs[(i+1)*na+j]-vs[i*na+j])*v,Vector((math.sin(2*math.pi*j/na),-math.cos(2*math.pi*j/na),0)),1.,D*.8) for i,j,u,v in R]
    N0=F.near; it=iter([ws[i*na+j] for i,j,_,_ in R]); F.near=lambda p,k=4:next(it); W2=[]
    # locks() asks F.near once per root, then mesh receives explicit weights
    locks(C,F,'peltfur',lk,M['fur'],.08,.006,(0,0,-.15),.05,stiff=.75,seed=5); F.near=N0
    # diagonal chest strap, from left shoulder to right hip
    pts=[];K=60; o=Vector((0,hd('spine02').y,0))
    for i in range(K):
        a=2*math.pi*i/K; cen=Vector((.03,o.y,1.25)); e1=Vector((-.62,0,-.78)).normalized(); e2=Vector((0,-1,0)); dr=e1*math.cos(a)+e2*math.sin(a); q=F.bvh.ray_cast(cen,dr,.6)
        pts.append(q[0] if q[0] else cen+dr*.2)
    pts=[Vector(p) for p in pts]
    for _ in range(3): pts=[(pts[i-1]+pts[i]*2+pts[(i+1)%K])/4 for i in range(K)]
    nrm=Vector((-.62,0,-.78)).normalized().cross(Vector((0,-1,0))).normalized(); vs=[];fs=[]
    for i in range(K):
        dr=(pts[i]-Vector((.03,o.y,1.25))).normalized()
        for w,h in((-.021,.004),(-.021,.013),(.021,.013),(.021,.004)):
            q=F.bvh.find_nearest(pts[i]+nrm*w); base=q[0]; n=(pts[i]-Vector((.03,o.y,1.25))).normalized(); vs.append(pts[i]*.35+base*.65+nrm*w*.35+n*h)
        for k in range(4): fs.append((i*4+k,((i+1)%K)*4+k,((i+1)%K)*4+(k+1)%4,i*4+(k+1)%4))
    mesh(C,F,'baldric',vs,fs,M['strap'])
    # fur mantle on the left shoulder and nape
    roots=[]
    cand=[i for i,v in enumerate(F.v) if (C.W['shoulder01.L'][i]+C.W['upperarm01.L'][i]*(1 if v.z>1.40 else 0)+C.W['clavicle.L'][i]>.45 and F.no[i].z>-.1 and v.z>1.37)]
    for i in rnd.choices(cand,k=1100): v=F.v[i]; roots.append((v+F.no[i]*.006,F.no[i],1.,Vector((v.x*2.2,(v.y-.02)*2,-.9))))
    locks(C,F,'mantle',roots,M['fur'],.105,.0062,(.1,0,-.8),.05,stiff=.55,seed=9)
    # head
    hs=[]; hj=J['head____head']; fac=lambda p:hj+(p-hj)*C.hscale
    eyes=[fac(hd('eye'+s)) for s in('.R','.L')]; ez=eyes[0].z; ey=eyes[0].y
    for e,s in zip(eyes,'RL'):
        ball(C,F,'eye'+s,e,.0118,M['eye'],'head'); ball(C,F,'iris'+s,e+Vector((0,-.0085,0)),.0052,M['iris'],'head',(1,.8,1))
    hv=[i for i in range(len(F.v)) if C.W['head'][i]>.6]; zt=max(F.v[i].z for i in hv); yb=max(F.v[i].y for i in hv); yf=min(F.v[i].y for i in hv); cy=(yb+yf)/2; cc=Vector((0,cy+.012,ez+.035)); C.headc=cc
    scalp=[i for i in hv if (F.v[i].z>ez+.062 and F.v[i].y>yf+.02) or (F.v[i].y>cy+.012 and F.v[i].z>ez-.045)]
    neck=Vector((0,hd('neck02').y+.005,hd('neck02').z)); av=[(cc,.098),(neck+Vector((0,0,-.02)),.080),(neck+Vector((0,.01,-.09)),.10)]
    roots=[]
    for i in rnd.choices(scalp,k=900):
        v=F.v[i]; q=v-cc; fr=q.y<-.02; back=Vector((np.sign(q.x)*(.9 if fr else .4)+q.x*3,(1.5 if fr else .5),-.35)); roots.append((v+F.no[i]*.002,F.no[i],.70+.45*(q.z>0),back))
    locks(C,F,'hair',roots,M['hair'],.24,.0105,(0,.05,-3.2),.10,seg=9,weights='head',avoid=av,stiff=.30,seed=11)
    ho=bpy.data.objects['hair']; vg=ho.vertex_groups.new(name='hairb'); hg=ho.vertex_groups['head']
    for v in ho.data.vertices:
        q=float(sm(np.array(cc.z+.03-v.co.z),0,.20))*.95; vg.add([v.index],q,'REPLACE'); hg.add([v.index],1-q,'REPLACE')
    mouth=ez-.075; roots=[]
    bv=[i for i in hv if F.v[i].z<ez-.045 and F.v[i].y<cy+.005 and F.v[i].z>ez-.135 and not(abs(F.v[i].x)<.024 and abs(F.v[i].z-(mouth+.002))<.0085) and not(F.v[i].z>mouth+.004 and abs(F.v[i].x)>.028 and F.v[i].y<cy-.045) and not (abs(F.v[i].x)<.02 and F.v[i].z>mouth+.018)]
    for i in rnd.choices(bv,k=900): v=F.v[i]; roots.append((v,F.no[i],.6+1.1*float(sm(np.array(ez-v.z),.07,.12)),Vector((v.x*1.5,-.15,-1))))
    locks(C,F,'beard',roots,M['hair'],.036,.0030,(0,0,-.4),.05,weights='head',stiff=.45,seed=13)
    roots=[]
    bw=[i for i in hv if ez+.014<F.v[i].z<ez+.026 and .010<abs(F.v[i].x)<.046 and F.v[i].y<cy-.03]
    for i in rnd.choices(bw,k=160): v=F.v[i]; roots.append((v,F.no[i],1,Vector((np.sign(v.x)*1.,.1,.12))))
    locks(C,F,'brow',roots,M['hair'],.013,.0017,(0,0,-.2),weights='head',stiff=.2,seed=14,seg=3)
    import bmesh
    bm=bmesh.new(); bm.from_mesh(C.body.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[i] for i in C.hide],context='VERTS'); bm.to_mesh(C.body.data); bm.free()
    return sword(M)
