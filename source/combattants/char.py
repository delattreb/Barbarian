"""Barbarian: sculpted body, simplified rig, IK poser."""
from body import *
import re as _re
FACE=('jaw','levator','special','temporalis','tongue','oris','oculi','risorius','eye','orbicularis')
def merged(n):
    s=n[-2:] if n[-2:] in('.L','.R') else ''; b=n[:-2] if s else n
    if b.startswith(FACE): return 'head'
    if b=='pelvis' or n=='spine05': return 'root'
    if b=='breast': return 'spine02'
    if b.startswith('metacarpal'): return 'wrist'+s
    if b.startswith('toe'): return 'foot'+s
    return {'upperleg02':'upperleg01','lowerleg02':'lowerleg01','upperarm02':'upperarm01','lowerarm02':'lowerarm01'}.get(b,b)+s
def seg(P,a,b):
    a=np.array(a);b=np.array(b);d=b-a;t=np.clip(((P-a)@d)/max(d@d,1e-12),0,1); return np.linalg.norm(P-(a+t[:,None]*d),axis=1)
def poly(P,pts): return np.min([seg(P,p,q) for p,q in zip(pts[:-1],pts[1:])],axis=0)
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def sculpt(co,no,W,J,bulk=1.,cut=1.):
    """co,no: rest verts/normals. W: dict bone->weights."""
    disp=np.zeros(len(co)); x,y,z=co.T; ax=np.abs(x)
    F2=np.stack([ax,z],1); front=sm(-no[:,1],.05,.5); back=sm(no[:,1],.05,.5)
    arm=sum(W[b+s] for b in('upperarm01','lowerarm01','wrist') for s in('.L','.R'))+sum(v for k,v in W.items() if k.startswith('finger'))
    leg=sum(W['upperleg01'+s]+W['lowerleg01'+s] for s in('.L','.R'))
    torso=np.clip(1-arm-W['head'],0,1)
    def g(pts,depth,w,face,mask=1):
        nonlocal disp; d=poly(F2,pts); disp=disp-cut*depth*np.exp(-(d/w)**2)*face*mask
    def b(c,r,h,face,mask=1):
        nonlocal disp; q=((F2-np.array(c))/np.array(r)); disp=disp+cut*h*np.exp(-(q**2).sum(1))*face*mask
    T=torso
    g([(0,1.42),(0,1.24)],.007,.010,front,T); g([(0,1.24),(0,1.0)],.007,.008,front,T)
    g([(.0,1.243),(.06,1.228),(.12,1.24),(.165,1.285)],.010,.012,front,T)
    b((.085,1.30),(.075,.05),.012,front,T)
    for zc,xw in((1.19,.066),(1.135,.068),(1.08,.066)): g([(.0,zc),(xw*.6,zc-.004),(xw,zc+.006)],.006,.007,front,T)
    for zc in(1.215,1.163,1.108,1.045): b((.034,zc),(.026,.022),.006,front,T)
    g([(.08,1.225),(.078,1.14),(.074,1.06),(.05,.97)],.008,.010,front,T)
    g([(.150,1.065),(.105,.985),(.05,.90)],.009,.011,front,T)
    side=sm(no[:,0]*np.sign(x),.05,.4)
    for k in range(4): g([(.092,1.215-.036*k),(.125,1.237-.036*k)],.006,.007,np.maximum(front,side),T); b((.112,1.208-.036*k),(.018,.012),.006,np.maximum(front,side),T)
    g([(.10,1.43),(.155,1.375),(.185,1.31)],.008,.011,front)
    g([(.02,1.445),(.09,1.455),(.17,1.465)],.004,.010,front,T)
    # back
    g([(0,1.45),(0,1.0)],.010,.014,back,T); b((.045,1.06),(.028,.11),.008,back,T)
    g([(.03,1.20),(.10,1.27),(.17,1.30)],.007,.013,back,T); b((.11,1.22),(.05,.08),.010,back,T); b((.07,1.40),(.06,.05),.010,back,T)
    # legs
    L=leg
    b((.155,.72),(.035,.12),.008,front,L); g([(.13,.86),(.085,.74),(.075,.62)],.006,.012,front,L); b((.105,.585),(.022,.045),.009,front,L); b((.175,.59),(.022,.05),.007,front,L)
    # arms: local frame along bones
    for s in('.L','.R'):
        for a0,a1,bn in(('upperarm01','lowerarm01','upperarm01'),('lowerarm01','wrist','lowerarm01')):
            A,B=J[a0+s+'____head'],J[a1+s+'____head']; d=B-A;l=np.linalg.norm(d);d=d/l
            t=(co-A)@d/l; rad=co-A-np.outer((co-A)@d,d); f=np.array([0,-1,0.]);f-=f@d*d;f/=np.linalg.norm(f);u=np.cross(d,f)*(1 if s=='.L' else -1)
            ang=np.arctan2(rad@u,rad@f); m=W[bn+s]
            if bn=='upperarm01':
                disp+=m*cut*(.012*np.exp(-((t-.62)/.2)**2)*np.exp(-(ang/.8)**2)+.010*np.exp(-((t-.55)/.25)**2)*np.exp(-((np.abs(ang)-2.7)/.7)**2))
                disp-=m*cut*.008*np.exp(-((t-.6)/.28)**2)*np.exp(-((np.abs(ang)-1.45)/.2)**2)
                disp+=m*bulk*.007*np.exp(-((t-.45)/.4)**2)
            else: disp+=m*bulk*.007*np.exp(-((t-.25)/.25)**2); disp-=m*cut*.004*np.exp(-((t-.35)/.3)**2)*np.exp(-((np.abs(ang)-1.2)/.2)**2)
        disp+=bulk*.008*W['shoulder01'+s]
    disp+=bulk*.010*sum(W[n] for n in('neck01','neck02','neck03'))
    return co+no*disp[:,None]
def make(bulk=1.,cut=1.,headscale=.95,targets=TARGETS):
    ob,rig,V,f,J=build(targets)
    # merge weights
    names=[g.name for g in ob.vertex_groups]; tgt={n:merged(n) for n in names}
    ob.modifiers.clear(); bpy.context.view_layer.objects.active=ob; ob.select_set(True)
    m=ob.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; bpy.ops.object.modifier_apply(modifier='s')
    me=ob.data; n=len(me.vertices); co=np.empty(n*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    no=np.empty(n*3);me.vertex_normals.foreach_get('vector',no);no=no.reshape(-1,3)
    W={t:np.zeros(n) for t in set(tgt.values())}
    for v in me.vertices:
        for g in v.groups: W[tgt[names[g.group]]][v.index]+=g.weight
    tot=sum(W.values()); W={k:w/np.maximum(tot,1e-6) for k,w in W.items()}
    co=sculpt(co,no,W,J,bulk,cut)
    hj=J['head____head']; hw=W['head']+.5*W['neck03']; co=co+(co-hj)*((headscale-1)*hw)[:,None]
    me.vertices.foreach_set('co',co.ravel()); me.update()
    ob.vertex_groups.clear()
    for k,w in W.items():
        vg=ob.vertex_groups.new(name=k)
        for i in np.nonzero(w>1e-3)[0]: vg.add([int(i)],float(w[i]),'REPLACE')
    # rebuild rig with merged bones
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones
    par={}
    for b in eb:
        if merged(b.name)!=b.name: continue
        p=b.parent
        while p and merged(p.name)==b.name: p=p.parent
        par[b.name]=merged(p.name) if p else None
    for b in list(eb):
        if b.name in par: b.parent=eb[par[b.name]] if par[b.name] else None; b.use_connect=False
    for b in list(eb):
        if b.name not in par: eb.remove(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    C=type('C',(),{})(); C.body,C.rig,C.J,C.W,C.V=ob,rig,{k:Vector(v) for k,v in J.items()},W,V; C.co=co; C.f=f
    skin(ob,rig); order=[]
    def rec(b): order.append(b.name); [rec(c) for c in b.children]
    [rec(b) for b in rig.data.bones if not b.parent]; C.order=order; C.par=par
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT'); eb=rig.data.edit_bones; ey=C.J['eye.L____head']; rz=C.J['root____head']
    SP={'hairb':('head',Vector((0,ey.y+.10,ey.z+.03)),Vector((0,.03,-.24))),'kF':('root',Vector((0,rz.y-.13,1.0)),Vector((0,-.03,-.26))),'kB':('root',Vector((0,rz.y+.12,1.0)),Vector((0,.04,-.24)))}
    for n,(p,h,d) in SP.items(): e=eb.new(n); e.head=h; e.tail=h+d; e.parent=eb[p]; C.par[n]=p; C.order.append(n); W[n]=np.zeros(len(co))
    bpy.ops.object.mode_set(mode='OBJECT'); C.SP=SP; C.spring={}
    C.rest={b.name:b.matrix_local.copy() for b in rig.data.bones}
    return C
def skin(ob,rig):
    m=ob.modifiers.new('arm','ARMATURE'); m.object=rig; m.use_deform_preserve_volume=True; ob.parent=rig
def E(x=0,y=0,z=0): # degrees; x=pitch fwd(+), y=lean to char left(+), z=turn left(+)
    r=math.radians; return Matrix.Rotation(r(z),3,'Z')@Matrix.Rotation(r(y),3,'Y')@Matrix.Rotation(r(x),3,'X')
def frame(d,u): # columns: d, u orthogonalised, d x u
    d=Vector(d).normalized();u=Vector(u);u=(u-d*u.dot(d)).normalized();w=d.cross(u); return Matrix((d,u,w)).transposed()
def ik(a,t,l1,l2,pole):
    d=t-a; L=d.length; lim=(l1+l2)*.999
    if L>lim: t=a+d*(lim/L); d=t-a; L=lim
    d.normalize(); x=(l1*l1-l2*l2+L*L)/(2*L); h=math.sqrt(max(l1*l1-x*x,0)); p=Vector(pole);p=(p-d*p.dot(d)).normalized(); return a+d*x+p*h,t
def ground(C,G):
    if not hasattr(C,'gs'): i=np.arange(0,len(C.co),7); C.gs=(np.c_[C.co[i],np.ones(len(i))],{n:w[i] for n,w in C.W.items() if w[i].max()>0})
    P,W=C.gs; z=np.zeros(len(P))
    for n,w in W.items():
        k=n
        while k not in G: k=C.par[k]
        z+=w*(P@np.array(G[k])[2])
    return float(z.min())
CURL=(62,78,45)
def pose(C,p,frame_no=None):
    """p: root(offset),pelvis,spine,chest,head (E tuples, spine and chest cumulative over pelvis),
    sword:(grip pos, blade dir), handL: 'grip' or pos ; footR/footL:(pos, yaw,pitch), elbows/knees poles."""
    J,R=C.J,C.rest; hd=lambda n:J[n+'____head']
    G={}  # bone -> 4x4 deformation (rest->pose), armature space
    def rot(n,M3,piv_rest,piv_pose): G[n]=Matrix.Translation(piv_pose)@M3.to_4x4()@Matrix.Translation(-piv_rest)
    ap=lambda n,v:G[n]@v
    pel=E(*p.get('pelvis',(0,0,0))); r0=hd('root'); rot('root',pel,r0,r0+Vector(p.get('root',(0,0,0))))
    sp=p.get('spine',(0,0,0)); hdrot=p.get('head',(0,0,0)); prev='root'; ch=['spine04','spine03','spine02','spine01']
    for i,n in enumerate(ch):
        k=(i+1)/len(ch); q=pel.to_quaternion().slerp(E(*sp).to_quaternion(),k); rot(n,q.to_matrix(),hd(n),ap(prev,hd(n))); prev=n
    qs=E(*sp).to_quaternion()
    for i,n in enumerate(['neck01','neck02','neck03','head']):
        q=qs.slerp(E(*hdrot).to_quaternion(),(i+1)/4); rot(n,q.to_matrix(),hd(n),ap(prev,hd(n))); prev=n
    # sword / hands
    grip=Vector(p['sword'][0]); B=Vector(p['sword'][1]).normalized(); C.sword=(grip,B)
    for s,sg in(('.R',-1),('.L',1)):
        # hand rest frame
        w=hd('wrist'+s); k3=hd('finger3-1'+s); d=(k3-w).normalized(); a=hd('finger2-1'+s)-hd('finger5-1'+s)
        a=(a-d*a.dot(d)).normalized(); nrm=d.cross(a)*(-1 if s=='.R' else 1)
        palm=w+(k3-w)*.88+nrm*.033
        cl=E(*p.get('clav'+s,(0,0,0))); par=G['spine01'].to_3x3(); rot('clavicle'+s,par@cl,hd('clavicle'+s),ap('spine01',hd('clavicle'+s)))
        rot('shoulder01'+s,par@cl,hd('shoulder01'+s),ap('clavicle'+s,hd('shoulder01'+s)))
        sh=ap('shoulder01'+s,hd('upperarm01'+s)); el0,sh0=hd('lowerarm01'+s),hd('upperarm01'+s); l1,l2=(el0-sh0).length,(w-el0).length
        tgt=p.get('hand'+s,'grip'); pole=p.get('elbow'+s,(sg*.6,.5,-1)); off=p.get('off'+s,0. if s=='.R' else -.115)
        if tgt=='grip': gp=grip+B*off; bl=B
        else: gp=Vector(tgt[0]); bl=Vector(tgt[1]).normalized()
        wr=gp.copy(); H=None
        for _ in range(12):
            el,wr2=ik(sh,wr,l1,l2,pole); fd=(wr2-el).normalized()
            fd=(fd+Vector(p.get('knuck'+s,(0,0,0)))).normalized()
            H=frame(bl,fd)@frame(a,d).transposed(); wr=gp-H@(palm-w)
        el,wr=ik(sh,wr,l1,l2,pole)
        if s=='.R' and tgt=='grip': # arm too short: the sword stays in the hand instead of floating ahead of it
            miss=wr+H@(palm-w)-gp
            if miss.length>.004: C.miss=max(getattr(C,'miss',0),miss.length); grip=grip+miss; C.sword=(grip,B)
        up=(el-sh).normalized(); lo=(wr-el).normalized(); up0=(el0-sh0).normalized(); lo0=(w-el0).normalized()
        hinge=up.cross(lo); hinge0=up0.cross(lo0)
        if hinge.length<1e-3: hinge=up.cross(Vector(pole))
        U=frame(up,hinge)@frame(up0,hinge0).transposed(); Lh=frame(lo,hinge)@frame(lo0,hinge0).transposed()
        # share half the wrist twist with the forearm
        dl=Lh.to_quaternion().rotation_difference(H.to_quaternion()) if False else (H.to_quaternion()@Lh.to_quaternion().inverted())
        tw=2*math.atan2(Vector((dl.x,dl.y,dl.z)).dot(lo),dl.w); tw=(tw+math.pi)%(2*math.pi)-math.pi; C.tw=getattr(C,'tw',{});C.tw[s]=math.degrees(tw)
        Lh=Matrix.Rotation(tw*.6,3,lo)@Lh
        rot('upperarm01'+s,U,sh0,sh); rot('lowerarm01'+s,Lh,el0,el); rot('wrist'+s,H,w,wr)
        ax=a*(-1 if s=='.R' else 1); C.dbg=(ax,nrm)
        curl=p.get('curl'+s,1.)
        for fi in range(1,6):
            pn='wrist'+s; acc=Matrix.Identity(3)
            for j in range(1,4):
                n='finger%d-%d%s'%(fi,j,s)
                if fi==1:
                    axis=(d*.9+a*.35).normalized(); ang=math.radians((22,28,38)[j-1])*curl*(1 if nrm.dot(axis.cross(a))>0 else -1)
                else: axis=a; ang=math.radians(CURL[j-1])*curl*(1 if nrm.dot(axis.cross(d))>0 else -1)
                acc=acc@Matrix.Rotation(ang,3,axis); rot(n,H@acc,hd(n),ap(pn,hd(n))); pn=n
    for s,sg in(('.R',-1),('.L',1)):
        pos,yaw,pit=p['foot'+s]; an=hd('foot'+s); hp0,kn0=hd('upperleg01'+s),hd('lowerleg01'+s); hp=ap('root',hp0); l1,l2=(kn0-hp0).length,(an-kn0).length
        FM=E(pit,0,yaw)@E(0,0,-sg*8); t=Vector(pos)+Vector((0,0,an.z))
        pole=p.get('knee'+s,tuple(E(0,0,yaw)@Vector((0,-1,.1)))); kn,t=ik(hp,t,l1,l2,pole)
        up=(kn-hp).normalized();lo=(t-kn).normalized();up0=(kn0-hp0).normalized();lo0=(an-kn0).normalized(); fw=Vector(pole)
        rot('upperleg01'+s,frame(up,fw)@frame(up0,(0,-1,0)).transposed(),hp0,hp); rot('lowerleg01'+s,frame(lo,fw)@frame(lo0,(0,-1,0)).transposed(),kn0,kn); rot('foot'+s,FM,an,t)
    C.G=G
    if p.get('X') is not None:  # rigid turn of the whole body, then set on the ground
        X=p['X']; low=ground(C,{n:X@m for n,m in G.items()}); X=Matrix.Translation((0,0,-low*p.get('stick',1.)))@X
        for n in G: G[n]=X@G[n]
        g,b=C.sword; C.sword=(X@g,(X.to_3x3()@b).normalized())
    if p.get('spin') is not None: C.sword=(C.sword[0] if p.get('held') else Vector(p['spin'][0]),Vector(p['spin'][1]).normalized())  # sword out of the hands, world space
    C.lying=p['lying'] if p.get('lying') is not None else p.get('X') is not None
    if getattr(C,'presolve',None): C.presolve(G)
    for n in C.order:
        pb=C.rig.pose.bones[n]; pr=C.par[n]; D=G.get(n) or G[pr]
        if n in C.spring:
            pv=C.SP[n][1]; D=Matrix.Translation(G[pr]@pv)@C.spring[n].to_matrix().to_4x4()@G[pr].to_3x3().to_4x4()@Matrix.Translation(-pv)
        G[n]=D
        M=D@R[n]; base=(G[pr]@R[pr])@(R[pr].inverted()@R[n]) if pr else R[n]
        pb.rotation_mode='QUATERNION'; pb.matrix_basis=base.inverted()@M
        if frame_no is not None:
            for pth in('location','rotation_quaternion'): pb.keyframe_insert(pth,frame=frame_no)
    bpy.context.view_layer.update()
GUARD=dict(root=(0,0,-.10),pelvis=(4,0,-38),spine=(10,0,-46),head=(4,0,-6),
  sword=((-.05,-.40,1.08),(.05,-.42,.90)),**{'elbow.R':(-.9,.5,-.8),'elbow.L':(.5,-.2,-1),
  'foot.L':((.10,-.34,0),-8,0),'foot.R':((-.10,.36,0),-62,0)})
