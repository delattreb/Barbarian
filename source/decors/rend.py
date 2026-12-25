"""Blender render of one layer to passes, then the barbarian's painted cel look."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,math,numpy as np,OpenEXR
from mathutils import Vector
from PIL import Image
from scipy import ndimage as nd
from geo import *
PPM=272;GY=772;D=8.;EYE=1.30;OX=90;OY=20;FW=int(os.environ.get('FW',1600));TOP,BOT=(int(os.environ.get('TALL',0)) and (483,997)) or (20,920);SW,SH=FW+2*OX,TOP+BOT   # stage px per metre at the fight plane, overscan
def scr(x,y,z): k=D/(D+y); return FW/2+x*PPM*k,GY+EYE*PPM*(1-1)+(EYE-z)*PPM*k-EYE*PPM
def wx(sx,y): return (sx-FW/2)/PPM*(D+y)/D
def reset(ss,samples=10,sun=(1.9,-2.6,3.6)):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.device='CPU'; s.cycles.samples=samples; s.cycles.use_denoising=False; s.cycles.max_bounces=0; s.render.film_transparent=True; s.cycles.use_adaptive_sampling=False
    s.render.resolution_x=int(SW*ss);s.render.resolution_y=int(SH*ss); vl=s.view_layers[0]
    for k in('normal','z','material_index','diffuse_color','diffuse_direct'): setattr(vl,'use_pass_'+k,True)
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; o.location=(0,-D,EYE); o.rotation_euler=(math.pi/2,0,0); c.sensor_width=36; c.sensor_fit='HORIZONTAL'; c.lens=36*D/(SW/PPM); c.shift_y=(GY-EYE*PPM-(BOT-TOP)/2)/SW; c.clip_end=200
    l=bpy.data.lights.new('l','SUN'); l.energy=math.pi; l.angle=.10; l.color=(0,0,1) if TORCH else (1,1,1); lo=bpy.data.objects.new('l',l); s.collection.objects.link(lo); lo.rotation_euler=Vector(sun).to_track_quat('Z','Y').to_euler()
    im=s.render.image_settings; 
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; s.world=bpy.data.worlds.new('w'); s.render.use_persistent_data=False; reset.i=0
def add(name,g,smooth=True):
    v,f,c=g; m=bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co',v.astype('f').ravel()); tri=f[:,2]==f[:,3]; nl=np.where(tri,3,4); ls=np.r_[0,np.cumsum(nl)[:-1]]; keep=np.ones(f.shape,bool); keep[:,3]=~tri
    m.loops.add(int(nl.sum())); m.loops.foreach_set('vertex_index',f[keep].astype('i')); m.polygons.add(len(f)); m.polygons.foreach_set('loop_start',ls.astype('i')); m.update(calc_edges=True); m.polygons.foreach_set('use_smooth',np.full(len(f),smooth))
    a=m.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[c,np.ones(len(c))].astype('f').ravel())
    reset.i+=1; mt=bpy.data.materials.new(name); mt.use_nodes=True; mt.pass_index=reset.i; nt=mt.node_tree; b=nt.nodes.new('ShaderNodeBsdfDiffuse'); at=nt.nodes.new('ShaderNodeAttribute'); at.attribute_name='Col'; nt.links.new(at.outputs['Color'],b.inputs[0]); nt.links.new(b.outputs[0],[n for n in nt.nodes if n.type=='OUTPUT_MATERIAL'][0].inputs[0]); m.materials.append(mt)
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
def raw(path):
    s=bpy.context.scene; s.render.filepath=os.path.abspath(path); bpy.ops.render.render(write_still=True); out={}
    for pt in OpenEXR.File(os.path.abspath(path)).parts:
        for k,v in pt.channels.items(): out['%s|%s'%(pt.name(),k)]=np.asarray(v.pixels)
    os.remove(path); return out
def get(o,n):
    for k in o:
        if n in k: return o[k].astype(np.float32)
    raise KeyError((n,list(o)))
srgb=lambda x:(lambda x:np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055))(np.clip(x,0,1))
LIGHT=[(.30,.33,.47),(.78,.74,.70),(1.30,1.16,.86),(1.7,1.25,.62)]   # shadow, middle, lit, rim
TORCH=None   # rgb: the sun is then blue, torch() lights are red, and each keeps its own tint
def torch(at,power):
    l=bpy.data.lights.new('t','POINT'); l.energy=power; l.color=(1,0,0); l.shadow_soft_size=.12; o=bpy.data.objects.new('t',l); o.location=at; bpy.context.scene.collection.objects.link(o)
def look(o,ss,ink=.85,fog=None,rimside=0.,rim=1.,leaf=(),flat=(),size=None,tone=1.):
    """fog(dist,xs,ys)->(amount, rgb). leaf: material indices whose inner edges stay un-inked."""
    size=size or(SW,SH); al=get(o,'Combined')[...,3]; dc=get(o,'Diffuse Color')[...,:3]; dd=get(o,'Diffuse Direct')[...,:3]; wm=dd[...,0]; dd=dd[...,2] if TORCH else dd.mean(-1); a=np.maximum(al,1e-3)[...,None]; dc=dc/a
    N=np.stack([get(o,'Normal.'+k) for k in 'XYZ'],-1); N/=np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-3); Z=get(o,'Depth'); Z=Z[...,0] if Z.ndim==3 else Z; I=get(o,'Material Index'); I=np.rint(I[...,0] if I.ndim==3 else I).astype(int)
    li=nd.gaussian_filter(dd,.7*ss/1.5); s1=lambda x,a,b:np.clip((x-a)/(b-a),0,1); b1=s1(li,.08,.20)[...,None];b2=s1(li,.50,.66)[...,None]
    c=dc*tone*(np.array(LIGHT[0])*(1-b1)+(np.array(LIGHT[1])*(1-b2)+np.array(LIGHT[2])*b2)*b1)
    if TORCH: w=nd.gaussian_filter(nd.median_filter(wm,5),1.6*ss); c=c+dc*np.array(TORCH)*(.30*s1(w,.02,.07)+.45*s1(w,.13,.21)+.70*s1(w,.42,.58)+.9*s1(w,1.3,1.7))[...,None]
    r=s1(np.abs(N[...,0])*.45*(1 if rimside==0 else 0)+N[...,0]*rimside*.85+N[...,2]*.38+N[...,1]*.55,.62,.76)*(al>.5); c=c+rim*r[...,None]*(dc*.9+.02)*np.array(LIGHT[3])
    e=np.zeros(I.shape); zz=np.where(al>.5,Z,99.); lf=np.isin(I,leaf)
    for ax in(0,1):
        q=np.roll(I,1,ax)!=I; j=np.abs(np.roll(zz,1,ax)-zz); lb=lf&np.roll(lf,1,ax); e=np.maximum(e,np.where(np.isin(I,flat)&np.roll(np.isin(I,flat),1,ax),.55*(j>.16*zz/8),np.where(lb,.62*(j>.045*zz/8),(q&(j>.004))|(j>.040*zz/8))))
    e=np.clip(nd.gaussian_filter(nd.grey_dilation(e,size=(2,2)),.55*ss/1.5)*1.25,0,1)*ink
    ic=np.array([.012,.010,.014]); c=c*(1-e)[...,None]+ic*e[...,None]; oa=np.clip(nd.gaussian_filter(nd.grey_dilation(al,size=(3,3)),.5),0,1); rgb=srgb(c)
    if fog:
        h,w=al.shape; ys,xs=np.mgrid[0:h,0:w]; f,fc=fog(nd.grey_erosion(np.where(al>.05,Z,60.),size=(3,3)),xs/ss-OX,ys/ss-TOP); rgb=rgb*(1-f[...,None])+fc*f[...,None]; ic2=srgb(ic)*(1-f[...,None])+fc*f[...,None]
    else: ic2=srgb(ic)
    rgb=rgb*np.clip(al,0,1)[...,None]+ic2*np.clip(oa-al,0,1)[...,None]; im=np.concatenate([np.clip(rgb,0,1),oa[...,None]],-1)
    im=np.clip(np.stack([np.asarray(Image.fromarray(im[...,k].astype('f')).resize(size,Image.LANCZOS)) for k in range(4)],-1),0,1); A=im[...,3:4]
    return Image.fromarray((np.clip(np.concatenate([np.where(A>.003,im[...,:3]/np.maximum(A,.003),0),A],-1),0,1)*255+.5).astype(np.uint8),'RGBA')
