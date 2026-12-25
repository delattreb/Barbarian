"""Materials, multi-pass render and the painted cel post-process."""
from gear import *
import OpenEXR,os
from PIL import Image,ImageFilter
from scipy import ndimage as nd
IDS=['skin','leather','strap','bronze','fur','hide','cloth','hair','eye','iris','steel','gem','blood']
COL=dict(skin=((.62,.33,.19),(.42,.19,.10)),leather=((.17,.080,.040),(.075,.032,.018)),strap=((.36,.19,.085),(.20,.095,.04)),bronze=((.80,.47,.13),(.42,.21,.06)),
 fur=((.42,.27,.15),(.13,.075,.045)),hide=((.13,.08,.05),(.07,.04,.03)),cloth=((.55,.045,.035),(.30,.018,.022)),hair=((.17,.055,.022),(.045,.016,.012)),eye=((.85,.82,.75),)*2,iris=((.02,.03,.05),)*2,steel=((.62,.67,.74),(.36,.41,.50)),gem=((.05,.45,.55),)*2,blood=((.38,.012,.010),(.20,.004,.004)))
SC=dict(skin=(9,55),leather=(25,120),strap=(30,150),bronze=(30,110),cloth=(12,140),steel=(14,90),hide=(40,120))
def mat(k):
    m=bpy.data.materials.new(k); m.use_nodes=True; m.pass_index=IDS.index(k)+1; nt=m.node_tree; b=nt.nodes['Principled BSDF']; N=nt.nodes.new; L=nt.links.new
    b.inputs['Roughness'].default_value={'steel':.28,'bronze':.35,'skin':.5,'eye':.1}.get(k,.75); b.inputs['Metallic'].default_value={'steel':.0,'bronze':.0}.get(k,0)
    c1,c2=COL[k]; mix=N('ShaderNodeMix'); mix.data_type='RGBA'; mix.inputs[6].default_value=(*c1,1); mix.inputs[7].default_value=(*c2,1)
    if k in('fur','hair'): a=N('ShaderNodeAttribute'); a.attribute_name='tint'; L(a.outputs['Fac'],mix.inputs[0])
    elif k in SC:
        a=N('ShaderNodeAttribute'); a.attribute_name='rest'
        if k=='steel': a=N('ShaderNodeTexCoord'); vec=a.outputs['Object']
        else: vec=a.outputs['Vector']
        n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=SC[k][0]; n1.inputs['Detail'].default_value=5; n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=SC[k][1]; n2.inputs['Detail'].default_value=3
        L(vec,n1.inputs['Vector']);L(vec,n2.inputs['Vector']); ad=N('ShaderNodeMath');ad.operation='ADD';L(n1.outputs[0],ad.inputs[0]);L(n2.outputs[0],ad.inputs[1])
        r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.82; r.inputs[2].default_value=1.28; r.inputs[3].default_value=0; r.inputs[4].default_value=.85 if k!='skin' else .6; L(ad.outputs[0],r.inputs[0]); L(r.outputs[0],mix.inputs[0])
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35 if k!='skin' else .08; bp.inputs['Distance'].default_value=.004; L(ad.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
        if k=='skin':
            p=N('ShaderNodeAttribute'); p.attribute_name='paint'; q=N('ShaderNodeMath'); q.operation='MULTIPLY_ADD'; L(n2.outputs[0],q.inputs[0]); q.inputs[1].default_value=-.55; q.inputs[2].default_value=0; L(p.outputs['Fac'],q.inputs[2])
            rr=N('ShaderNodeMapRange'); rr.inputs[1].default_value=.18; rr.inputs[2].default_value=.32; L(q.outputs[0],rr.inputs[0])
            m2=N('ShaderNodeMix'); m2.data_type='RGBA'; L(rr.outputs[0],m2.inputs[0]); L(mix.outputs[2],m2.inputs[6]); m2.inputs[7].default_value=(.02,.10,.20,1); mix=m2
    L(mix.outputs[2],b.inputs['Base Color']); return m
W_PX,H_PX,PPM,SS=768,640,217.6,1.5   # frame size, px per metre, supersampling
CAMYAW=math.radians(18); CX,CZ=-.24,1.22  # frame centre: forward offset (y), height
def setup(samples=12):
    cycles(samples); s=bpy.context.scene; s.cycles.use_denoising=False; s.render.resolution_percentage=100
    vl=s.view_layers[0]; vl.use_pass_normal=True; vl.use_pass_z=True; vl.use_pass_material_index=True; vl.use_pass_diffuse_color=True; vl.use_pass_diffuse_direct=True; vl.use_pass_glossy_direct=True
    t=Vector((0,CX,CZ)); d=Vector((-math.cos(CAMYAW),-math.sin(CAMYAW),.06))
    cam(t+d*6,t,W_PX/PPM,(int(W_PX*SS),int(H_PX*SS))); light('SUN',(-2.2,-2.4,4.2),(0,0,1),math.pi,size=.06)
    im=s.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; s.world=bpy.data.worlds.new('w')
def project(p):
    """world point -> sprite pixel"""
    c=bpy.context.scene.camera; q=c.matrix_world.inverted()@Vector(p); return (W_PX/2+q.x*PPM,H_PX/2-q.y*PPM)
def passes(path):
    out={}
    for pt in OpenEXR.File(path).parts:
        for k,v in pt.channels.items(): out['%s|%s'%(pt.name(),k)]=np.asarray(v.pixels)
    return out
def get(o,n):
    for k in o:
        if n in k: return o[k].astype(np.float32),k
    raise KeyError((n,list(o)))
def srgb(x): x=np.clip(x,0,1); return np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055)
def stylise(o,trail=None,swap=None):
    al=get(o,'Combined')[0][...,3]; dc=get(o,'Diffuse Color')[0][...,:3]; dd=get(o,'Diffuse Direct')[0][...,:3].mean(-1); gl=get(o,'Glossy Direct')[0][...,:3].mean(-1)
    N=np.stack([get(o,'Normal.'+k)[0] for k in 'XYZ'],-1); Z=get(o,'Depth')[0]; Z=Z[...,0] if Z.ndim==3 else Z; I=get(o,'Material Index')[0]; I=np.rint(I[...,0] if I.ndim==3 else I).astype(int)
    a=np.maximum(al,1e-3)[...,None]; dc=dc/a
    if swap:
        for k,f in swap.items(): m=I==IDS.index(k)+1; dc[m]=f(dc[m])
    fur=np.isin(I,[IDS.index(k)+1 for k in('fur','hair')])
    li=nd.gaussian_filter(dd,.8); st=lambda x,a,b:np.clip((x-a)/(b-a),0,1)
    b1=st(li,.10,.20)[...,None]; b2=st(li,.52,.66)[...,None]
    sh=np.array([.34,.30,.50]); mid=np.array([.80,.72,.74]); hi=np.array([1.22,1.12,.98])
    c=dc*(sh*(1-b1)+(mid*(1-b2)+hi*b2)*b1)
    # warm rim from behind, cool fill
    cam=bpy.context.scene.camera.matrix_world.to_3x3(); R=np.array(cam); Nc=N@R  # camera space normals
    n=Nc/np.maximum(np.linalg.norm(Nc,axis=-1,keepdims=True),1e-3)
    rim=st(-n[...,0]*.8+n[...,1]*.45-n[...,2]*.55,.30,.42)*(al>.5); c=c+rim[...,None]*(dc*.9+.03)*np.array([1.5,.95,.55])
    met=np.isin(I,[IDS.index(k)+1 for k in('steel','bronze','gem','eye')]); sp=st(gl,.25,.6)*met+0; c=c+sp[...,None]*np.array([.55,.5,.42]); s2=st(gl,.10,.25)*(~met&~fur); c=c*(1+.25*s2[...,None])
    # ink: silhouette + material borders + depth steps
    e=np.zeros(I.shape); zz=np.where(al>.5,Z,99)
    for ax in(0,1):
        d=np.roll(I,1,ax)!=I; both=fur&np.roll(fur,1,ax); jump=np.abs(np.roll(zz,1,ax)-zz); e=np.maximum(e,(d&~both&(jump>.002))|((jump>.045)&~both)|((jump>.09)))
    e=nd.gaussian_filter(nd.binary_dilation(e>0,iterations=1).astype(np.float32),.7)
    c=c*(1-.88*np.clip(e*1.15,0,1))[...,None]+np.array([.012,.007,.012])*.88*np.clip(e*1.15,0,1)[...,None]
    out_a=np.clip(nd.gaussian_filter(nd.grey_dilation(al,size=(3,3)),.6),0,1)
    ink=np.clip(out_a-al,0,1); rgb=srgb(c)*np.clip(al,0,1)[...,None]+srgb(np.array([.012,.007,.012]))*ink[...,None]
    im=np.concatenate([np.clip(rgb,0,1),out_a[...,None]],-1)  # premultiplied
    if trail is not None: t=trail; im=im+t*(1-im[...,3:4]) if t.shape==im.shape else im
    im=nd.zoom(im,(1/SS,1/SS,1),order=1) if False else np.stack([np.asarray(Image.fromarray(im[...,k].astype('f')).resize((W_PX,H_PX),Image.LANCZOS)) for k in range(4)],-1)
    im=np.clip(im,0,1); A=im[...,3:4]; rgb=np.where(A>.003,im[...,:3]/np.maximum(A,.003),0)
    return Image.fromarray((np.clip(np.concatenate([rgb,A],-1),0,1)*255+.5).astype(np.uint8),'RGBA')
def raw(path):
    s=bpy.context.scene; s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True); return passes(path)
def character():
    reset(); C=make(1.,1.0); C.hscale=.95; M={k:mat(k) for k in IDS}; C.sw=dress(C,M); return C
def behead(C,part):
    """part: 'body' removes the head, 'head' keeps only the head. Needs a fresh character."""
    UP=('head','hairb','neck03'); m=bpy.data.materials['blood']; F=type('F',(),{'names':[]})(); J=C.J; a,b=J['neck02____head'],J['neck03____head']
    for o in [o for o in bpy.data.objects if o.type=='MESH' and o.parent==C.rig]:
        up={g.index for g in o.vertex_groups if g.name in UP}; w=np.array([sum(g.weight for g in v.groups if g.group in up) for v in o.data.vertices]); keep=(w<=.5) if part=='body' else (w>.5)
        if not keep.any(): o.hide_render=True; continue
        if keep.all(): continue
        g=o.vertex_groups.new(name='keep'); g.add([int(i) for i in np.nonzero(keep)[0]],1.,'REPLACE'); k=o.modifiers.new('keep','MASK'); k.vertex_group='keep'
    if part=='head':
        for o in C.sw.children: o.hide_render=True
    body=C.W['head']+C.W['neck03']; band=C.co[(body>.35)&(body<.65)]; c=band.mean(0); r=np.abs(band-c).max(0)*.93
    ball(C,F,'stump',c,1.,m,'neck02' if part=='body' else 'neck03',(r[0],r[1],.022 if part=='body' else .03)); C.neck=Vector(c); return C
