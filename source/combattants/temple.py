"""Opponents of the temple: Le Pretre Guerrier, Le Sicaire. python temple.py pretre|sicaire OUTDIR VIEWS"""
import snow; from snow import *
def over(m,attr_,col,k=1.):
    """extra paint layer on a material, driven by a vertex attribute"""
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; cur=b.inputs['Base Color'].links[0].from_socket; a=nt.nodes.new('ShaderNodeAttribute'); a.attribute_name=attr_; x=nt.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; nt.links.new(a.outputs['Fac'],x.inputs[0]); nt.links.new(cur,x.inputs[6]); x.inputs[7].default_value=(*col,1); nt.links.new(x.outputs[2],b.inputs['Base Color'])
def crossed(m):
    """red cross dyed on the front of the cloth, from the rest position (x -.35..35, z .2..1.6)"""
    nt=m.node_tree; N=nt.nodes.new; L=nt.links.new; b=nt.nodes['Principled BSDF']; cur=b.inputs['Base Color'].links[0].from_socket; a=N('ShaderNodeAttribute'); a.attribute_name='rest'; s=N('ShaderNodeSeparateXYZ'); L(a.outputs['Vector'],s.inputs[0]); c=N('ShaderNodeCombineXYZ')
    for i,(o,k,d) in enumerate((('X',1/.7,.5),('Z',1/1.4,-.2/1.4))): q=N('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; L(s.outputs[o],q.inputs[0]); q.inputs[1].default_value=k; q.inputs[2].default_value=d; L(q.outputs[0],c.inputs[i])
    im=N('ShaderNodeTexImage'); im.image=bpy.data.images.load(os.path.abspath('cross.png')); im.image.colorspace_settings.name='Non-Color'; im.extension='CLIP'; L(c.outputs[0],im.inputs[0]); f=N('ShaderNodeMath'); f.operation='LESS_THAN'; L(s.outputs['Y'],f.inputs[0]); f.inputs[1].default_value=-.01; g=N('ShaderNodeMath'); g.operation='MULTIPLY'; L(f.outputs[0],g.inputs[0]); L(im.outputs[0],g.inputs[1])
    x=N('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; L(g.outputs[0],x.inputs[0]); L(cur,x.inputs[6]); x.inputs[7].default_value=(.52,.035,.040,1); L(x.outputs[2],b.inputs['Base Color'])
def cross_png():
    A=tattoo.Art(2.0); u=lambda x:(x+.35)/.7; v=lambda z:(z-.2)/.7; f=lambda P,w0,w1:A.d.polygon([A.P(q) for q in P],fill=255)
    zc=1.235; a,w0,w1=.100,.016,.036
    f([(u(-a),v(zc-w1)),(u(0),v(zc-w0)),(u(a),v(zc-w1)),(u(a),v(zc+w1)),(u(0),v(zc+w0)),(u(-a),v(zc+w1))],0,0); f([(u(-w1),v(zc+a)),(u(-w0),v(zc)),(u(-w1),v(zc-a*1.25)),(u(w1),v(zc-a*1.25)),(u(w0),v(zc)),(u(w1),v(zc+a))],0,0)
    f([(u(-.034),v(.98)),(u(.034),v(.98)),(u(.046),v(.2)),(u(-.046),v(.2))],0,0)   # stripe on the robe
    g=np.random.default_rng(3); n=nd.zoom(g.random((280,140)),(10,10),order=1)[:2800,:1400]; I=np.asarray(A.im,float); I=I*np.clip((n-.06)*9,.55,1); Image.fromarray(I.astype('uint8')).filter(ImageFilter_(1.5)).save('cross.png')
from PIL import ImageFilter
ImageFilter_=ImageFilter.GaussianBlur
def scarf_ends(C,F,M,mt,specs,off=.040,seed=0):
    """loose ends falling down the back: (half width, x, length)"""
    k=26; t=np.linspace(0,1,k); L=[]
    for wd,x0,ln in specs:
        P=[]
        for tt in t:
            z=1.475-ln*tt; q=F.bvh.ray_cast(Vector((x0-.02*tt,.5,z)),Vector((0,-1,0)))[0]; y=(q.y if q else .12)+off+.10*tt**2; hw=wd*(1-.15*tt)
            for j in range(9): xx=(j/8-.5)*2; P.append((x0-.03*tt+xx*hw+.006*math.sin(9*tt),y+.010*math.sin(xx*6+5*tt),z-(.045*abs(((j*1.7)%1)-.5)*2 if tt==1 else 0)))
        L.append((P,gridf(k,9)))
    v,f=join(L); solid_(mesh(C,F,'ends',v,f,mt,still(F,v,0.),col=np.clip(.45+.4*np.sin(np.arange(len(v))%9*1.6),0,1)),.004)
def beads(C,F,name,P,r,mt,bone): v,f=join([(lambda q:q)(dome2(p,r)) for p in P]); mesh(C,F,name,v,f,mt,bone)
def dome2(p,r,ns=10,nr=7): V=[(p[0]+r*math.sin(a)*math.cos(b),p[1]+r*math.sin(a)*math.sin(b),p[2]+r*math.cos(a)) for a in np.linspace(.02,math.pi-.02,nr) for b in np.linspace(0,2*np.pi,ns,endpoint=False)]; return np.array(V),[(i*ns+j,(i+1)*ns+j,(i+1)*ns+(j+1)%ns,i*ns+(j+1)%ns) for i in range(nr-1) for j in range(ns)]
def armw(W): return sum(W[k+s] for k in('upperarm01','lowerarm01','wrist') for s in('.L','.R'))
# ------------------------------------------------------------------ Le Pretre Guerrier
def pretre(C,M):
    crossed(M['shirt']); F,hd,W,sh,legs=common(C,M,blen=2.1,bk=6500,brow=900); co=C.co; head=W['head']+W['neck03']+W['neck02']; arm=armw(W)
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.33),lambda P:np.minimum(P[:,2]-.375,1.045-P[:,2]),lambda P,n:.005+.007*sides(P,n)*sm(P[:,2],.42,.485),M['trous'],smooth=8,wr=.008,fr=(12,12,7),seed=8)
    V=garment(C,F,'tunic',(arm<.55)&(head<.5)&(co[:,2]>.98),lambda P:np.minimum.reduce([P[:,2]-1.0,.168-np.abs(P[:,0])+.2*np.maximum(1.36-P[:,2],0),1.49-P[:,2]]),lambda P,n:.013+.010*np.exp(-((P[:,2]-1.13)/.07)**2),M['shirt'],smooth=9,wr=.005,fr=(9,9,11),seed=5); piping(C,F,'tpip',V,.0048,M['trim'])
    # long robe split over the front leg
    skirt(C,F,'robeb',sh,1.0,lambda a:.40-.05*gs(a,np.pi,.8),lambda a:abs(a)>.62,M['shirt'],4,flare=.30,out=.044,fold=.018,rag=.07,nf=9,na=360,legs=.42)
    skirt(C,F,'robef',sh,1.01,lambda a:.43+0*a,lambda a:abs(a)<.50,M['shirt'],7,flare=.22,out=.054,fold=.007,rag=.05,nf=9,na=420,legs=.42)
    shell(C,F,'belt',sh(1.085),sh(1.005),0,1,.030,.010,M['leather'],8,72)
    for zz in(1.088,1.012): shell(C,F,'btr%.3f'%zz,sh(zz),sh(zz-.009),0,1,.039,.005,M['trim'],1,72)
    buckle(C,F,M,sh,1.045,.038,.052)
    # prayer beads on the right hip
    pt=lambda a,z,o:(lambda d:(F.bvh.ray_cast(sh(z),d)[0]+d*o)[:])(Vector((math.sin(a),-math.cos(a),0))); L=[]
    for i in range(23): u=i/22; a=-.55-.75*u; L.append(pt(a,1.02-.0*u,.088+.03*math.sin(math.pi*u))[:2]+(1.015-.215*math.sin(math.pi*u)**.75,))
    beads(C,F,'beads',L,.0105,M['patch'],'root'); lo=min(L,key=lambda p:p[2]); v,f=join([tubepath([(lo[0],lo[1]-.004,lo[2]-.008),(lo[0],lo[1]-.004,lo[2]-.085)],.0052,8,up=(0,1,0)),tubepath([(lo[0]-.022,lo[1]-.004,lo[2]-.034),(lo[0]+.022,lo[1]-.004,lo[2]-.034)],.0050,8,up=(0,1,0))]); mesh(C,F,'bx',v,f,M['bronze'],'root')
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.22,.97,.004,.007,M['leather'],14,36); windings(C,F,'bb'+s,A,B,[(z,.055,.01*(-1)**i,i%2,.012,.0055) for i,z in enumerate((.25,.48,.71,.93))],M['trim'])
        leg_gear(C,F,M,s,sg,.16,False,[(z,.036,.02*(-1)**i,i%3,.017,.004) for i,z in enumerate((.24,.40,.56,.72,.90))])
        A,B=hd('upperarm01'+s),hd('lowerarm01'+s); windings(C,F,'ab'+s,A,B,[(.60,.05,.01,0,.003,.005)],M['strap'])
    cape_ring(C,F,'cowl',-.105,.178,M['shirt'],0,.030,.070,fold=.012,nf=3.2,seed=2,z0=.036,cap=-.004)
    finish_body(C); return blades.forge(M,7)
# ------------------------------------------------------------------ Le Sicaire
def sicaire(C,M):
    over(M['skin'],'pale',(.56,.52,.47)); over(M['skin'],'blk',(.018,.012,.014)); F,hd,W,sh,legs=common(C,M,beard=False,brow=1); co=C.co; q=C.q; ax=np.abs(q[:,0]); head=W['head']+W['neck03']+W['neck02']; arm=armw(W); me=C.body.data; exl=abs(hd('eye.L').x)
    fr=(q[:,1]<.060)*(W['head']>.4); attr(me,'pale',np.clip(W['head']+W['neck03'],0,1)*.93)
    sock=np.exp(-(((ax-exl)/.0235)**2+((q[:,2]+.001-.25*(ax-exl))/.0190)**2)**3); cheek=np.exp(-(((q[:,2]+.040+.55*(ax-.045))/.0085)**2))*(ax>.034)*(ax<.066)*.55; attr(me,'blk',np.clip(sock+cheek+np.exp(-((q[:,2]+.0745)/.0032)**2)*(ax<.040)+.9*np.exp(-(((ax-.004)/.0055)**2+((q[:,2]+.040)/.006)**2)),0,1)*fr*.94)
    0; attr(me,'stub',np.zeros(len(co)))
    garment(C,F,'trous',(legs+W['root']+W['spine04']>.55)&(co[:,2]>.36),lambda P:np.minimum(P[:,2]-.425,1.05-P[:,2]),lambda P,n:.006+((.012+.052*np.exp(-((P[:,2]-.63)/.12)**2)+.022*np.exp(-((P[:,2]-.52)/.05)**2))*sides(P,n))*sm(P[:,2],.455,.51),M['trous'],smooth=11,wr=.008,fr=(9,9,6),seed=12)
    V=garment(C,F,'vest',(arm<.60)&(head<.5)&(co[:,2]>.98),lambda P:np.minimum.reduce([P[:,2]-1.0,.176-np.abs(P[:,0])+.2*np.maximum(1.36-P[:,2],0),1.475-P[:,2]]),.010,M['vest'],smooth=5,wr=.005,fr=(12,12,9),seed=6); piping(C,F,'vpip',V,.0040,M['trim'])
    e2=Vector((0,-1,0))
    for i,(z,sx) in enumerate(((1.25,1),(1.25,-1))): ringband(C,F,'har%d'%i,(0,hd('spine02').y,z),Vector((.70*sx,0,-.71)).normalized(),e2,.014,((.015,.014+.003*i,.023+.003*i,M['leather']),))
    p=F.bvh.ray_cast(Vector((0,hd('spine02').y,1.252)),e2)[0]; b,o=disc(p+e2*.031,e2,.022,6); mesh(C,F,'hb',*join(o),M['bronze'],'spine02')
    # red sash with long torn ends
    N=88; nt=26; P=tube(F,sh(1.115),sh(.985),0,1,lambda t,a:.020+.010*math.sin(math.pi*t)+.0055*math.sin(t*22+1.6*math.sin(a+.6)+.7*math.sin(3*a)),nt,N); solid_(mesh(C,F,'sash_',P,grid(nt,N),M['red'],col=[float(np.clip(.45-.5*math.sin((i//N)/nt*22+1.6*math.sin(2*math.pi*(i%N)/N+.6)+.7*math.sin(6*math.pi*(i%N)/N)),0,1)) for i in range(len(P))]),.006)
    skirt(C,F,'coatb',sh,1.0,lambda a:.70-.10*gs(a,np.pi,.7),lambda a:abs(a)>1.7,M['coat'],6,flare=.22,out=.030,fold=.010,rag=.12,nf=12,na=360)
    skirt(C,F,'send1',sh,1.0,lambda a:.50+0*a,lambda a:-.42<a<.12,M['red'],4,flare=.17,out=.060,fold=.008,rag=.08,nf=20,na=360,legs=.40); skirt(C,F,'send2',sh,1.0,lambda a:.62+0*a,lambda a:-.72<a<-.38,M['red'],9,flare=.24,out=.070,fold=.008,rag=.07,nf=20,na=360,legs=.40); skirt(C,F,'send3',sh,1.0,lambda a:.42+0*a,lambda a:2.35<abs(a)<2.75 and a<0,M['red'],11,flare=.52,out=.060,fold=.012,rag=.08,nf=20,na=420,legs=.25)
    dd=Vector((math.sin(-.40),-math.cos(-.40),0)); qk=F.bvh.ray_cast(sh(1.04),dd)[0]+dd*.050; ro=Matrix.Rotation(-.40,3,'Z'); L=[]
    for sx,tw in((1,.5),(-1,-.5)):
        a=np.linspace(0,1,22); L.append(tubepath([(qk+ro@Vector((sx*(.032-.066*t)+.006*math.sin(t*6),-.020-.018*math.sin(math.pi*t)*(1 if sx>0 else .5),.028*math.cos(math.pi*t)+tw*.008)))[:] for t in a],.0175*(.62+.38*np.sin(np.pi*a)),12))
    v,f=join(L); mesh(C,F,'knot',v,f,M['red'],'spine04',col=np.clip(.35+.5*np.sin(np.arange(len(v))%12*2.1),0,1))
    for s,sg in(('.R',-1),('.L',1)):
        A,B=hd('upperarm01'+s),hd('lowerarm01'+s); shell(C,F,'wr'+s,A,B,.42,.80,lambda t,a:.0035+.0045*abs(math.sin(t*15+1.1*math.sin(a+sg)+.5*math.sin(2*a))),.003,M['trous'],34,44)
        A,B=hd('lowerarm01'+s),hd('wrist'+s); shell(C,F,'bracer'+s,A,B,.20,.97,.004,.006,M['leather'],14,36); windings(C,F,'bb'+s,A,B,[(z,.040,.03*(-1)**i,i%2,.009,.0045) for i,z in enumerate((.24,.36,.48,.60,.72,.84,.94))],M['wrap'])
        leg_gear(C,F,M,s,sg,.10,False,[(z,.036,.03*(-1)**i,i%3,.017,.004) for i,z in enumerate((.15,.27,.39,.51,.63,.75,.91))])
    cape_ring(C,F,'cowl2',-.150,.205,M['cloth'],0,.022,.105,fold=.012,nf=2.6,seed=3,z0=.030,cap=-.004); cape_ring(C,F,'cowl',-.070,.150,M['cloth'],1,.040,.050,fold=.013,nf=3.2,seed=1,z0=.052,cap=-.006)
    scarf_ends(C,F,M,M['cloth'],((.055,-.070,.56),(.040,.030,.44)))
    finish_body(C); return blades.forge(M,8)
muscle=lambda a,b,c:{'armslegs/*-upperarm-muscle-incr':a,'armslegs/*-upperarm-shoulder-muscle-incr':b,'armslegs/*-lowerarm-muscle-incr':b,'armslegs/*-upperleg-muscle-incr':c}
WHO.update(
 pretre=dict(f=pretre,bulk=.95,cut=1.05,art='pr_',T=cast(both({'torso/torso-vshape-incr':.35,'torso/torso-muscle-pectoral-incr':.8,'head/head-square':.35,'head/head-age-incr':.7,'head/head-fat-decr':.35,'chin/chin-width-incr':.4,'eyebrows/eyebrows-trans-down':.6,'eyebrows/eyebrows-angle-down':.8,'nose/nose-hump-incr':.5,'nose/nose-scale-depth-incr':.3,'nose/nose-width1-incr':.4,'mouth/mouth-angles-down':.6,'neck/neck-scale-horiz-incr':.5,'cheek/*-cheek-bones-incr':.6,'cheek/*-cheek-inner-decr':.5,'eyes/*-eye-bag-incr':.5,**muscle(.6,.8,.5)})),
  col=dict(skin=((.53,.230,.110),(.35,.130,.060)),leather=((.050,.026,.017),(.022,.012,.009)),shirt=((.64,.545,.390),(.47,.385,.265)),trous=((.085,.060,.044),(.050,.036,.027)),patch=((.130,.050,.022),(.060,.024,.012)),hair=((.090,.044,.024),(.022,.011,.008)),iris=((.20,.16,.09),)*2)),
 sicaire=dict(f=sicaire,bulk=.50,cut=1.15,art='si_',T=cast(both({'torso/torso-vshape-incr':.3,'head/head-oval':.6,'head/head-fat-decr':1.,'chin/chin-width-decr':.3,'chin/chin-prominent-incr':.2,'eyebrows/eyebrows-trans-down':.5,'eyebrows/eyebrows-angle-down':1.,'nose/nose-width1-decr':.4,'mouth/mouth-angles-down':.7,'cheek/*-cheek-bones-incr':1.,'cheek/*-cheek-inner-decr':1.,'cheek/*-cheek-volume-decr':.8,**muscle(.3,.35,.3)})),
  col=dict(skin=((.46,.215,.115),(.31,.125,.066)),leather=((.052,.028,.019),(.023,.013,.010)),vest=((.085,.080,.086),(.048,.045,.050)),trous=((.50,.435,.335),(.36,.30,.225)),coat=((.050,.045,.054),(.028,.025,.031)),cloth=((.046,.042,.056),(.026,.024,.033)),red=((.27,.015,.020),(.16,.009,.014)),iris=((.55,.05,.02),)*2)))
def artT():
    cross_png()
    for p in('pr_','si_'):
        for k in('tR','tL','tC','tT'): Image.new('L',(64,64)).save(p+k+'.png')
foes.artwork=artT
if __name__=='__main__': foes.main()
