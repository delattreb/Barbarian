import bpy,math,sys,json,numpy as np
sys.path.insert(0,'.')
from mh import *
from mathutils import Vector,Matrix,Quaternion
def conv(a): a=np.asarray(a,float); return np.stack([a[...,0],-a[...,2],a[...,1]],-1)*0.1
TARGETS={'macrodetails/caucasian-male-young':1,'macrodetails/universal-male-young-maxmuscle-averageweight':1,
 'torso/torso-muscle-pectoral-incr':.8,'torso/torso-muscle-dorsi-incr':.8,'torso/torso-vshape-incr':.25}
for s in 'lr':
    for p,w in (('lowerarm-muscle',.7),('upperarm-muscle',.9),('upperarm-shoulder-muscle',.8),('lowerleg-muscle',.6),('upperleg-muscle',.5)):
        TARGETS['armslegs/%s-%s-incr'%(s,p)]=w
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def build(targets=TARGETS):
    d,V,f=load(); V=conv(morph(V,targets)); V[:,2]-=V[f[f[:,5]==0][:,1:5]].reshape(-1,3)[:,2].min()
    F=f[f[:,5]==0][:,1:5]; used=np.unique(F); re=-np.ones(len(V),int); re[used]=np.arange(len(used))
    me=bpy.data.meshes.new('body'); me.from_pydata(V[used].tolist(),[],re[F].tolist())
    ob=bpy.data.objects.new('body',me); bpy.context.collection.objects.link(ob)
    for p in me.polygons: p.use_smooth=True
    r=json.load(open(P+'md/package/src/json/rigs/default.json')); J={k:V[v].mean(0) for k,v in r['joints'].items()}
    a=bpy.data.armatures.new('rig'); rig=bpy.data.objects.new('rig',a); bpy.context.collection.objects.link(rig)
    bpy.context.view_layer.objects.active=rig; bpy.ops.object.mode_set(mode='EDIT')
    for n,b in r['bones'].items():
        e=a.edit_bones.new(n); e.head=J[b['head']]; e.tail=J[b['tail']]
        if (e.head-e.tail).length<1e-4: e.tail=e.head+Vector((0,0,.01))
    for n,b in r['bones'].items():
        if b['parent']: a.edit_bones[n].parent=a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT')
    names=[b['name'].split('____')[0] for b in d['bones']]
    W=np.array(d['skinWeights']).reshape(-1,4)[used]; I=np.array(d['skinIndices']).reshape(-1,4)[used]
    vg={n:ob.vertex_groups.new(name=n) for n in dict.fromkeys(names)}
    for i in range(len(used)):
        for w,j in zip(W[i],I[i]):
            if w>0: vg[names[j]].add([i],float(w),'ADD')
    m=ob.modifiers.new('arm','ARMATURE'); m.object=rig; ob.parent=rig
    return ob,rig,V,f,J
def cam(loc,target,ortho,res):
    c=bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(c)
    c.data.type='ORTHO'; c.data.ortho_scale=ortho; c.location=loc
    c.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); s=bpy.context.scene; s.camera=c
    s.render.resolution_x,s.render.resolution_y=res; return c
def light(kind,loc,target,energy,color=(1,1,1),size=.5):
    l=bpy.data.lights.new('l',kind); l.energy=energy; l.color=color
    if kind=='AREA': l.size=size
    if kind=='SUN': l.angle=size
    o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def cycles(samples=24):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=samples; s.cycles.use_denoising=True; s.cycles.device='CPU'
    s.render.film_transparent=True
def render(path): s=bpy.context.scene; s.render.filepath=__import__('os').path.abspath(path); bpy.ops.render.render(write_still=True)
