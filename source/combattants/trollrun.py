"""Troll clips. python trollrun.py OUT CLIPS EVERY (PART=i)"""
import sys,os
out,names,every=sys.argv[1],sys.argv[2].split(','),int(sys.argv[3]); part=int(os.environ.get('PART',0)); sys.argv=['x']
import look,troll
from troll import *
D2=lambda **k:{**{a:v for a,v in STANCE.items()},**{a.replace('_','.'):v for a,v in k.items()}}
def mix(p,q,w):
    """blend two pose dictionaries of the same layout"""
    def m(a,b): return tuple(m(x,y) for x,y in zip(a,b)) if isinstance(a,(tuple,list)) else a+(b-a)*w
    return {k:(v if k=='X' else m(v,q[k])) for k,v in p.items()}
def feet(ph,A,lift,base=.0,wide=.13):
    """both feet of a walk cycle that moves forward (-y); ph in turns"""
    o={}
    for s,sg,f0 in(('L',1,0.),('R',-1,.5)):
        q=(ph+f0)%1
        if q<.5: y=-A+4*A*q; z=0; pit=0 if q<.38 else 34*sm1(q,.38,.5)
        else: r=(q-.5)*2; e=r*r*(3-2*r); y=A-2*A*e; z=lift*math.sin(math.pi*r); pit=34*(1-r)*(r<.6 or 1)*(1-e)-16*sm1(r,.7,1)
        z+=max(0,math.sin(math.radians(pit)))*.16; o['foot.'+s]=((sg*wide,y+base,z),sg*14.,pit); o['knee.'+s]=(sg*.5,-1,.1)
    return o
WT,WA=.62,.26; DT,DA=.72,.23
def walk(t,T=WT,A=WA):
    ph=t/T; c=math.cos(4*math.pi*ph); s=math.sin(2*math.pi*ph); d=D2(root=(.02*s,.02,-.15+.030*c),pelvis=(20,3*s,-10+9*math.cos(2*math.pi*ph)),spine=(54+3*c,-3*s,-8-10*math.cos(2*math.pi*ph)),head=(6-3*c,0,-10))
    d.update(feet(ph,A,.13)); g=math.cos(2*math.pi*ph)
    d['hand.R']=((-.36,-.36-.24*g,.52+.06*abs(g)),(.15,-1,.25+.3*g)); d['hand.L']=((.34,-.40+.24*g,.56+.06*abs(g)),(-.15,-1,.25-.3*g)); return d,A*4*t/T
# hop, then a long swing of the right leg into the head
KA=D2(root=(0,.02,-.16),pelvis=(20,0,-14),spine=(50,0,-10),head=(10,0,-8),foot_L=((.12,-.12,0),10.,0.),foot_R=((-.14,.18,0),-14.,10.),hand_R=((-.36,-.44,.62),(.15,-1,.25)),hand_L=((.36,-.30,.62),(-.15,-1,.25)))
KB=D2(root=(0,.05,-.13),pelvis=(12,0,-34),spine=(44,0,-2),head=(14,0,-8),foot_L=((.10,-.12,0),10.,0.),foot_R=((-.14,.52,.30),-14.,58.),hand_R=((-.46,-.62,.80),(.15,-1,.25)),hand_L=((.46,.06,.80),(-.15,-1,.25)))
KC=D2(root=(0,-.04,-.10),pelvis=(-4,0,8),spine=(20,0,-34),head=(4,0,-4),foot_L=((.10,-.12,0),10.,0.),foot_R=((-.10,-.66,.40),-8.,-38.),hand_R=((-.52,.10,.86),(.15,-1,.25)),hand_L=((.40,-.62,.90),(-.15,-1,.25)))
KE=D2(root=(0,-.02,-.08),pelvis=(-8,0,2),spine=(12,0,-30),head=(-6,0,-4),foot_L=((.10,-.12,0),10.,0.),foot_R=((-.10,-.58,.52),-8.,-44.),hand_R=((-.58,-.02,1.02),(.15,-.8,.6)),hand_L=((.52,-.42,1.10),(-.15,-.8,.6)))
def poses(keys):
    t=[k[0] for k in keys]
    def f(x):
        for (a,p),(b,q) in zip(keys[:-1],keys[1:]):
            if x<=b: w=(x-a)/(b-a); return mix(p,q,w*w*(3-2*w)),0.
        return keys[-1][1],0.
    return f
# bend over the corpse's feet and take one
GA=D2(root=(0,.02,-.17),foot_L=((.14,-.16,0),12.,0.),foot_R=((-.14,.16,0),-20.,0.),hand_R=((-.36,-.36,.52),(.15,-1,.25)),hand_L=((.34,-.40,.56),(-.15,-1,.25)))
GB=D2(root=(0,.10,-.27),pelvis=(34,0,-30),spine=(86,0,-52),head=(-10,0,-20),foot_L=((.14,-.16,0),12.,0.),foot_R=((-.14,.16,0),-20.,0.),hand_R=((-.40,.06,.13),(1,-.25,0)),knuck_R=(0,.25,0),curl_R=.12,hand_L=((.30,-.62,.55),(-.15,-1,.25)))
GC=D2(**{**{k.replace('.','_'):v for k,v in GB.items() if k!='X'},'curl_R':1.05})
def drag(t):
    ph=t/DT; c=math.cos(4*math.pi*ph); s=math.sin(2*math.pi*ph); d=D2(root=(.02*s,-.06,-.17+.022*c),pelvis=(26,2*s,-22+6*math.cos(2*math.pi*ph)),spine=(62+3*c,-2*s,-40-5*math.cos(2*math.pi*ph)),head=(2-3*c,0,14))
    d.update(feet(ph,DA,.10,-.02)); g=math.cos(2*math.pi*ph); d['hand.R']=((-.30,.46+.02*c,.46+.015*c),(1,-.15,.1)); d['knuck.R']=(0,0,0); d['curl.R']=1.05; d['elbow.R']=(-1,.4,.6); d['hand.L']=((.34,-.44+.16*g,.60),(-.15,-1,.25)); return d,DA*4*t/DT
G0D=drag(0.)[0]
W0=walk(0.)[0]
# special defeat: a goalkeeper. Swaying on wide feet, catching the head against the belly, then laughing with it held up by the hair
def keeper(t,T=.80):
    a=2*math.pi*t/T; s=math.sin(a); c=abs(math.sin(a)); return D2(root=(0,.02+.02*s,-.21+.035*c),pelvis=(24,4*s,-14),spine=(52-4*c,-4*s,-8),head=(2,0,-10),foot_L=((.20,-.24,.02*max(s,0)),16.,0.),foot_R=((-.20,.20,.02*max(-s,0)),-22.,0.),hand_R=((-.44,-.52,.82+.05*s),(.5,-.5,.7)),hand_L=((.44,-.56,.84-.05*s),(-.5,-.5,.7)),curl_R=.25,curl_L=.25),0.
GK0=keeper(0.)[0]; GKF={k.replace('.','_'):v for k,v in GK0.items() if k!='X'}
def P2(b,**k): return D2(**{**{a.replace('.','_'):v for a,v in b.items() if a!='X'},**k})
SV1=P2(GK0,root=(0,-.02,-.17),spine=(44,0,-8),hand_R=((-.20,-.62,.86),(.9,.1,.3)),hand_L=((.20,-.64,.86),(-.9,.1,.3)))
SV2=P2(GK0,root=(0,.14,-.27),pelvis=(30,0,-14),spine=(74,0,-8),head=(-4,0,-10),foot_R=((-.20,.30,0),-22.,14.),hand_R=((-.15,-.40,.66),(.95,.1,.2)),hand_L=((.15,-.42,.66),(-.95,.1,.2)),curl_R=.7,curl_L=.7)
SV3=P2(SV2,root=(0,.10,-.24),spine=(66,0,-8),foot_R=((-.20,.30,0),-22.,0.))
def t_laugh(t,T=1.0):
    a=2*math.pi*t/T; s=math.sin(a); h=abs(math.sin(2*a)); return D2(root=(0,.08+.04*s,-.13-.055*h),pelvis=(8,0,-26),spine=(16+15*s-9*h,4*s,-34),head=(-26-10*s+16*h,5*s,-20),foot_L=((.17,-.18,0),16.,0.),foot_R=((-.17,.24,0),-24.,0.),hand_R=((-.34,-.74+.03*s,1.02+.07*h),(.3,-1,.35)),hand_L=((.10,-.27+.03*s,.80+.03*h),(-.95,.2,.25)),curl_R=1.05,curl_L=.5),0.
TL0=t_laugh(0.)[0]
TC={'gk':(.80,60,keeper),'gs':(1.10,60,poses([(0,GK0),(.12,SV1),(.22,SV2),(.45,SV3),(.75,P2(SV3,spine=(48,0,-14),hand_R=((-.28,-.60,.84),(.5,-.7,.5)),hand_L=((.15,-.42,.70),(-.95,.1,.2)),curl_R=1.05)),(1.10,TL0)])),'tl':(1.0,60,t_laugh),'tw':(WT,60,walk),'tk':(.72,60,poses([(0,W0),(.10,KA),(.28,KB),(.40,KC),(.50,KE),(.72,W0)])),'tg':(.70,60,poses([(0,W0),(.14,GA),(.34,GB),(.45,GC),(.70,G0D)])),'td':(DT,60,drag)}
if __name__=='__main__':
    os.makedirs(out,exist_ok=True); C=foes.build('troll'); PK=PPM*K; CZ_=.98
    view(W_PX/PK,(W_PX,H_PX),(0,-.05,CZ_),samples=int(os.environ.get('SPP',8))); bpy.context.view_layer.update(); R=np.array(bpy.context.scene.camera.matrix_world.to_3x3()); bpy.context.scene.render.use_persistent_data=True
    p=bpy.data.meshes.new('ground'); p.from_pydata([(-9,-9,-.012),(9,-9,-.012),(9,9,-.012),(-9,9,-.012)],[],[(0,1,2,3)]); GR=bpy.data.objects.new('ground',p); bpy.context.collection.objects.link(GR); GR.is_holdout=True
    for k in('diffuse','glossy','shadow','transmission','volume_scatter'): setattr(GR,'visible_'+k,False)
    cam_=bpy.context.scene.camera; q=cam_.matrix_world.inverted()@Vector((0,0,0)); org=[W_PX/2+q.x*PK,H_PX/2-q.y*PK]; hnd={}
    M={}
    for n,(T,fps,f) in TC.items():
        N=round(T*fps); sp=Springs(C); dx=[]; hand=[]
        if n in('tw','td'):
            for i in range(N): d,b=f(i/fps); sp.world=b; pose(C,d)
            sp.shift(f(T)[1]); 
        else:
            for i in range(30): pose(C,f(0.)[0])
        for i in range(N):
            d,b=f(i/fps); sp.world=b; pose(C,d); dx.append(round((f((i+1)/fps)[1]-b)*PK*math.cos(CAMYAW),3))
            h=cam_.matrix_world.inverted()@(C.G['wrist.R']@C.J['finger3-1.R____head']); hand.append([round(W_PX/2+h.x*PK,1),round(H_PX/2-h.y*PK,1)])
            if n in names and i%every==part and not os.path.exists(f'{out}/{n}_{i:03d}.png'): bpy.context.view_layer.update(); ink(raw(f'{out}/x{os.getpid()}.exr'),.8,R,'a').save(f'{out}/{n}_{i:03d}.png')
        M[n]=dict(fps=fps,n=N,dx=dx,hand=hand)
    json.dump(dict(org=org,clips=M),open(f'{out}/meta.json','w')); print('DONE',org)
