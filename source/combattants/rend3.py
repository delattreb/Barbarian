"""Frames of one fighter. python rend2.py WHO OUT CLIPS EVERY   (PART=i, CUT=body|head, WHO: hero bandit pirate)"""
import sys,os
who,out,names,every=sys.argv[1],sys.argv[2],sys.argv[3].split(','),int(sys.argv[4]); part=int(os.environ.get('PART',0)); cut=os.environ.get('CUT')
import time,foes,hero2,anim,importlib
PLACE=dict(barbare="snow",berserker="snow",pretre="temple",sicaire="temple",gladiateur="arena",legionnaire="arena",mercenaire="throne",noble="throne",colosse="colossus")
if who in PLACE: importlib.import_module(PLACE[who])
from foes import *
if who=="colosse": import boss
BLADE=('a1','a2','a3','hi','lo','sc','ex'); T0={'sc':.47,'a1':.25,'a2':.13,'a3':.09,'hi':.155,'lo':.115}
if who=='colosse': T0.update(a1=.54,hi=.46,ex=.78)
C=hero2.character2() if who=='hero' else foes.build(who)
if who=='hero': reforge(C,2)
if cut: look.behead(C,cut)
view(W_PX/PPM,(W_PX,H_PX),(0,CX,CZ),samples=int(os.environ.get('SPP',8))); bpy.context.view_layer.update(); R=np.array(bpy.context.scene.camera.matrix_world.to_3x3()); bpy.context.scene.render.use_persistent_data=True
pose(C,spec(G0)); C.hc=C.G['head']@(C.J['head____head']+Vector((0,-.02,.08))); anim.C=C; os.makedirs(out,exist_ok=True)
# nothing shows below the ground: cloth that touches it is cut there
_p=bpy.data.meshes.new('ground'); _p.from_pydata([(-9,-9,-.012),(9,-9,-.012),(9,9,-.012),(-9,9,-.012)],[],[(0,1,2,3)]); GR=bpy.data.objects.new('ground',_p); bpy.context.collection.objects.link(GR); GR.is_holdout=True
for k in('diffuse','glossy','shadow','transmission','volume_scatter'): setattr(GR,'visible_'+k,False)
meshes=[o for o in bpy.data.objects if o.type=='MESH' and o.parent!=C.sw and o!=GR]; hid={o:o.hide_render for o in meshes}
def shot(n,i,f,t,T):
    if os.path.exists(f'{out}/{n}_{i:03d}.png'): return
    place_sword(C,C.sw,edge=C.sword[1].cross(Vector((1,0,0)))); bpy.context.view_layer.update()
    im=ink(raw(f'{out}/x{os.getpid()}.exr'),.8,R,'a'); tr=trail(f,t,T,T0[n]) if n in BLADE and not(who=='colosse' and t>(1.2 if n=='ex' else .9)) else trail(f,t,T,-9 if n=='wh' else .10,.16) if n in('wh','wi') else None
    if tr is not None:   # the crescent goes under the fighter
        a=tr[...,3]; k=np.asarray(Image.fromarray((a*255).astype('uint8')).resize((W_PX,H_PX),Image.LANCZOS)); L=Image.merge('RGBA',[Image.new('L',(W_PX,H_PX),v) for v in(255,242,209)]+[Image.fromarray(k)]); L.alpha_composite(im); im=L
    im.save(f'{out}/{n}_{i:03d}.png')
anim.shot=shot; t0=time.time()
def only(n):
    for o in meshes: o.hide_render=hid[o] or n in('sf','sb')
anim.only=only
m=anim.run(C,names,every,out); json.dump(m,open(f'{out}/meta{"-"+cut if cut else ""}.json','w')); os.path.exists(f'{out}/x{os.getpid()}.exr') and os.remove(f'{out}/x{os.getpid()}.exr'); print('SECONDS',round(time.time()-t0,1))
