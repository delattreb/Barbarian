"""Clips: keyed poses + spring secondary motion + blade trail."""
from look import *
from scipy.interpolate import PchipInterpolator
from PIL import ImageDraw
FPS=60; T_STEP=.54; STEP=.46
KEYS=['root','pelvis','spine','head','grip','blade','elbow.R','elbow.L','fL','fR','clav.R','clav.L']
G0=dict(root=(0,0,-.10),pelvis=(4,0,-38),spine=(10,0,-46),head=(4,0,-6),grip=(-.05,-.40,1.08),blade=(.05,-.42,.90),
 **{'elbow.R':(-.9,.5,-.8),'elbow.L':(.5,-.2,-1),'fL':(.10,-.34,0,-8,0),'fR':(-.10,.36,0,-62,0),'clav.R':(0,0,0),'clav.L':(0,0,0)})
def P_(b,**k): d=dict(b); d.update({a.replace('_','.') if a.startswith(('elbow','clav')) else a:v for a,v in k.items()}); return d
WIND=P_(G0,root=(0,.09,-.07),pelvis=(0,0,-52),spine=(-7,0,-84),head=(4,0,-8),grip=(-.29,.08,1.47),blade=(-.10,.72,.55),elbow_R=(-1,.5,-.1),elbow_L=(.2,-1,-.2),fL=(.10,-.37,.05,-8,10),clav_R=(0,8,-6))
WIND2=P_(WIND,root=(0,.12,-.06),spine=(-10,0,-90),grip=(-.31,.13,1.49),blade=(-.08,.92,.28),fL=(.10,-.42,.09,-8,4))
MID=P_(G0,root=(0,-.06,-.11),pelvis=(6,0,-34),spine=(10,0,-46),head=(6,0,-6),grip=(-.12,-.36,1.66),blade=(-.05,-.10,1.),elbow_R=(-1,.1,-.4),elbow_L=(.6,-.5,-.6),fL=(.10,-.60,.04,-8,-14))
IMP=P_(G0,root=(0,-.20,-.17),pelvis=(12,0,-24),spine=(24,0,-14),head=(4,0,-4),grip=(-.02,-.74,1.30),blade=(.06,-1.,.22),elbow_R=(-.8,.2,-1),elbow_L=(.7,.1,-1),fL=(.10,-.68,0,-8,0),fR=(-.10,.34,.03,-50,22))
FOL=P_(IMP,root=(0,-.25,-.23),pelvis=(16,0,-16),spine=(36,0,8),head=(-2,0,-2),grip=(.08,-.66,.84),blade=(.18,-.80,-.62),fR=(-.10,.33,.05,-42,34))
SET=P_(FOL,root=(0,-.235,-.21),pelvis=(15,0,-17),spine=(32,0,6),grip=(.09,-.62,.86),blade=(.22,-.86,-.50))
R1=P_(G0,root=(0,-.14,-.13),pelvis=(8,0,-28),spine=(18,0,-26),grip=(.0,-.54,1.0),blade=(.10,-.85,.45),fL=(.10,-.52,.05,-8,-6),fR=(-.10,.35,.02,-56,12))
LOAD2=P_(SET,root=(0,-.20,-.24),pelvis=(12,0,-6),spine=(26,0,26),head=(0,0,-6),grip=(.16,-.48,.92),blade=(.22,.10,-.90),elbow_L=(1,.4,-.6),elbow_R=(-.5,-.4,-1),fR=(-.10,.28,.03,-48,18))
MID2=P_(IMP,root=(0,-.27,-.16),pelvis=(8,0,-14),spine=(16,0,-4),grip=(.10,-.66,1.02),blade=(.35,-.92,-.35),fR=(-.10,.22,.03,-52,16))
IMP2=P_(IMP,root=(0,-.30,-.12),pelvis=(6,0,-26),spine=(8,0,-30),grip=(-.06,-.72,1.32),blade=(.0,-.90,.45),fR=(-.10,.20,0,-58,6))
FIN2=P_(IMP2,root=(0,-.27,-.08),pelvis=(0,0,-46),spine=(-8,0,-76),head=(0,0,-8),grip=(-.30,-.22,1.52),blade=(-.10,.45,.88),elbow_R=(-1,.4,-.2),elbow_L=(.2,-1,-.3),fR=(-.10,.20,0,-60,0))
FSET=P_(FIN2,root=(0,-.25,-.10),spine=(-6,0,-72),grip=(-.31,-.18,1.47),blade=(-.10,.60,.75))
R2=P_(G0,root=(0,-.12,-.12),pelvis=(4,0,-40),spine=(8,0,-52),grip=(-.12,-.40,1.24),blade=(-.02,-.12,1.),fL=(.10,-.50,.05,-8,-4),fR=(-.10,.30,.03,-62,10))
HIT1=P_(G0,root=(0,.13,-.10),pelvis=(-8,0,-50),spine=(-24,-6,-74),head=(-26,-6,-34),grip=(-.16,-.30,1.16),blade=(-.10,.10,1.),fL=(.10,-.33,.03,-8,-14),fR=(-.10,.40,.04,-62,0))
HIT2=P_(G0,root=(0,.17,-.15),pelvis=(2,0,-44),spine=(4,-4,-60),head=(14,0,-16),grip=(-.10,-.26,1.02),blade=(-.05,-.30,.95),fL=(.10,-.30,0,-8,0),fR=(-.10,.50,0,-62,0))
HIT3=P_(G0,root=(0,.07,-.12),spine=(12,0,-48),fR=(-.10,.44,.04,-62,8))
BLK=P_(G0,root=(0,.07,-.17),pelvis=(2,0,-44),spine=(2,0,-58),head=(10,0,-10),grip=(-.12,-.50,1.27),blade=(.10,.20,1.),elbow_R=(-1,.2,-.6),elbow_L=(.5,-.3,-1),fR=(-.10,.40,0,-62,0))
BLK1=P_(BLK,root=(0,.13,-.21),spine=(-6,0,-66),head=(-2,0,-16),grip=(-.15,-.36,1.31),blade=(.02,.48,.90))
CLA=P_(IMP,root=(0,-.08,-.10),pelvis=(-2,0,-38),spine=(-12,0,-52),head=(-10,0,-14),grip=(-.14,-.40,1.62),blade=(-.05,.35,.95),fL=(.10,-.56,.05,-8,-12),fR=(-.10,.37,0,-60,0))
CLB=P_(G0,root=(0,.08,-.13),spine=(0,0,-58),head=(6,0,-10),grip=(-.12,-.34,1.32),blade=(-.05,.10,1.),fL=(.10,-.38,.02,-8,0))
KN1=P_(G0,root=(0,.10,-.26),pelvis=(4,0,-34),spine=(24,4,-50),head=(22,4,-8),grip=(-.06,-.44,1.02),blade=(.05,-.70,.40),fR=(-.10,.42,.05,-40,30))
KN2=P_(G0,root=(0,.06,-.44),pelvis=(8,0,-26),spine=(20,0,-34),head=(14,0,-6),grip=(-.03,-.55,.94),blade=(.03,-.50,-.70),fL=(.10,-.36,0,-8,0),fR=(-.10,.52,.12,-25,62))
KN3=P_(KN2,root=(0,.05,-.47),pelvis=(10,0,-24),spine=(30,0,-28),head=(40,0,-8),grip=(-.02,-.56,.83),blade=(0,-.06,-1.))
KN4=P_(KN3,root=(0,.05,-.48),spine=(35,0,-27),head=(52,0,-8),grip=(-.02,-.56,.82))
VI1=P_(G0,root=(0,.02,-.17),spine=(20,0,-40),head=(12,0,-8),grip=(-.04,-.44,.98),blade=(.05,-.60,.60))
VI2=P_(G0,root=(0,-.02,-.05),pelvis=(-3,0,-44),spine=(-14,0,-60),head=(-20,0,-24),grip=(-.12,-.40,1.83),blade=(-.02,-.62,.80),elbow_R=(-1,.2,-.2),elbow_L=(.6,-.6,-.3),clav_R=(0,10,0),clav_L=(0,-10,0))
VI3=P_(VI2,root=(0,-.02,-.06),spine=(-12,0,-59),grip=(-.12,-.40,1.80))
CR=P_(G0,root=(0,.02,-.42),pelvis=(14,0,-36),spine=(36,0,-44),head=(6,0,-6),grip=(-.06,-.52,.72),blade=(.05,-.55,.72),fL=(.12,-.38,0,-14,0),fR=(-.12,.38,.03,-58,18))
LOW=P_(CR,root=(0,.08,-.42),spine=(28,0,-78),grip=(-.34,-.02,.86),blade=(-.45,.80,.30),elbow_R=(-1,.4,.2),elbow_L=(.2,-1,-.2))
LOI=P_(CR,root=(0,-.08,-.44),pelvis=(16,0,-26),spine=(42,0,-14),grip=(-.06,-.70,.60),blade=(-.10,-1.,-.24),fL=(.12,-.46,0,-14,0))
LOF=P_(LOI,spine=(42,0,8),grip=(.16,-.60,.60),blade=(.62,-.72,-.12))
HIW=P_(G0,root=(0,.09,-.10),pelvis=(2,0,-50),spine=(-2,0,-88),head=(4,0,-8),grip=(-.36,.0,1.40),blade=(-.50,.80,.30),elbow_R=(-1,.6,.1),elbow_L=(.1,-1,-.2),fL=(.10,-.40,.05,-8,-6))
HIM=P_(G0,root=(0,-.08,-.12),pelvis=(6,0,-34),spine=(8,0,-44),grip=(-.30,-.46,1.47),blade=(-.80,-.62,.26),elbow_R=(-1,.3,-.1),elbow_L=(.5,-.6,-.4),fL=(.10,-.56,.03,-8,-10))
HII=P_(IMP,root=(0,-.18,-.13),pelvis=(8,0,-24),spine=(12,0,-14),grip=(-.03,-.74,1.46),blade=(-.05,-1.,.20))
HIF=P_(HII,root=(0,-.20,-.15),spine=(14,0,18),grip=(.26,-.56,1.40),blade=(.80,-.55,.24),elbow_L=(1,.4,-.5))
HIR=P_(R1,grip=(.06,-.52,1.16),blade=(.30,-.60,.75))
JA=P_(G0,root=(0,.02,-.27),pelvis=(8,0,-38),spine=(24,0,-46),grip=(-.05,-.40,.98))
JU=P_(G0,root=(0,-.02,-.02),spine=(6,0,-46),grip=(-.05,-.40,1.18),fL=(.10,-.26,.06,-8,26),fR=(-.10,.30,.08,-60,34))
JT=P_(G0,root=(0,-.02,-.05),spine=(18,0,-46),grip=(-.05,-.42,1.12),fL=(.10,-.32,.30,-8,6),fR=(-.10,.26,.26,-60,40))
JD=P_(G0,root=(0,0,-.05),spine=(10,0,-46),grip=(-.05,-.40,1.14),fL=(.10,-.34,.03,-8,8),fR=(-.10,.36,.04,-62,16))
K1=P_(G0,root=(0,-.14,-.09),pelvis=(-4,0,-26),spine=(6,0,-46),head=(4,0,-6),grip=(-.18,-.34,1.20),blade=(-.05,.02,1.),fL=(.08,-.34,0,-10,0),fR=(-.09,-.34,.46,-14,10))
K2=P_(K1,root=(0,-.24,-.05),pelvis=(-20,0,-14),spine=(-20,0,-48),head=(2,0,-8),grip=(-.20,-.26,1.18),blade=(-.06,.22,1.),fR=(-.06,-1.02,.86,-6,-78))
K3=P_(K2,root=(0,-.23,-.06),spine=(-17,0,-48),fR=(-.06,-.98,.83,-6,-74))
K4=P_(G0,root=(0,-.10,-.10),pelvis=(0,0,-30),spine=(6,0,-46),grip=(-.12,-.38,1.12),blade=(.0,-.24,.95),fL=(.09,-.34,0,-9,0),fR=(-.09,-.16,.34,-34,14))
TK0=P_(G0,root=(0,-.04,-.44),pelvis=(24,0,-20),spine=(58,0,-24),head=(60,0,-6),grip=(-.10,-.56,.62),blade=(-.75,-.55,.30),elbow_R=(-1,.2,-.3),elbow_L=(1,.2,-.3),fL=(.11,-.26,0,-6,0),fR=(-.11,.16,.02,-30,20))
TK=P_(TK0,root=(0,0,-.53),pelvis=(34,0,-4),spine=(88,0,-4),head=(118,0,0),grip=(-.04,-.50,.42),blade=(-.98,-.13,.10),fL=(.11,-.20,.04,-4,8),fR=(-.11,-.17,.04,-6,8))
ES1=P_(G0,root=(0,.10,-.13),pelvis=(2,0,-50),spine=(4,0,-76),head=(4,0,-8),grip=(-.24,-.10,1.12),blade=(-.02,-1.,.10),elbow_R=(-1,.6,-.3),elbow_L=(.3,-.8,-.7),fL=(.10,-.38,.04,-8,6))
ES2=P_(IMP,root=(0,-.22,-.20),pelvis=(8,0,-22),spine=(20,0,-14),head=(2,0,-4),grip=(-.04,-.80,1.22),blade=(.0,-1.,.03),fL=(.10,-.74,0,-8,0),fR=(-.10,.36,.04,-48,26))
ES3=P_(ES2,root=(0,-.24,-.21),spine=(22,0,-11),grip=(-.03,-.82,1.21))
def flat(p): return np.concatenate([np.asarray(p[k],float) for k in KEYS])
def unflat(v):
    o={};i=0
    for k in KEYS: n=len(G0[k]); o[k]=v[i:i+n]; i+=n
    return o
def curve(keys):
    t=[k[0] for k in keys]; return PchipInterpolator(t,np.array([flat(k[1]) for k in keys]),axis=0)
LAG={'pelvis':-.018,'root':-.018,'spine':-.008,'head':.012}
def sample(cv,t,T,lagged=True):
    base=unflat(cv(t))
    if lagged:
        e=min(1,min(t,T-t)/.05)
        for k,l in LAG.items(): base[k]=unflat(cv(min(max(t-l*e,0),T)))[k]
    return base
def spec(d):
    f=lambda a:(tuple(a[:3]),a[3],a[4]); o={}; g=np.asarray(d['grip'],float); B=np.asarray(d['blade'],float); B=B/np.linalg.norm(B)
    for s,off in(('L',-.115),('R',0.)):
        if 'free'+s in d: w,P,b=d['free'+s]; o['hand.'+s]=(tuple((g+B*off)*(1-w)+np.asarray(P,float)*w),tuple(B*(1-w)+np.asarray(b,float)*w)); o['curl.'+s]=1-d.get('open'+s,.35)*w
    if 'spin' in d: o['spin']=d['spin']
    o.update({k:tuple(d[k]) for k in('knuck.L','knuck.R') if k in d}); o['lying']=d.get('lying'); o['held']=d.get('held')
    return dict(**o,X=d.get('X'),stick=d.get('stick',1.),root=tuple(d['root']),pelvis=tuple(d['pelvis']),spine=tuple(d['spine']),head=tuple(d['head']),sword=(tuple(d['grip']),tuple(d['blade'])),**{k:tuple(d[k]) for k in('elbow.R','elbow.L','clav.R','clav.L')},**{k:tuple(d[k]) for k in('knee.L','knee.R') if k in d},**{'foot.L':f(d['fL']),'foot.R':f(d['fR'])})
def idle(t,T=2.):
    a=2*math.pi*t/T; d={k:np.array(v,float) for k,v in G0.items()}; s=math.sin
    d['root']+=(.004*s(a),.016*s(a),-.011*(1-math.cos(a))); d['spine']+=(1.8*s(a-.5)+1.8*s(.5),0,1.8*s(a)); d['head']+=(-1.4*s(a-.8)-1.4*s(.8),0,0)
    d['grip']+=(.004*s(a),.016*s(a)-.006*s(2*a),.014*(s(a-.9)+s(.9))); d['blade']+=(.03*s(a),.05*(s(a-1.2)+s(1.2)),0); d['clav.R']+=(0,1.5*(s(a-.4)+s(.4)),0); return d
def step(t,sg):
    """sg=+1 advance, -1 retreat; returns pose (in place) and body travel."""
    p=t/T_STEP; b=STEP*sg*(p-.5*math.sin(2*math.pi*p)/(2*math.pi)); d={k:np.array(v,float) for k,v in G0.items()}
    for key,first in(('fL',sg>0),('fR',sg<0)):
        a0,a1=(.02,.52) if first else (.46,.98); q=float(np.clip((p-a0)/(a1-a0),0,1)); m=q*q*(3-2*q); f=d[key]; f[1]+=-STEP*sg*m+b
        lift=math.sin(math.pi*q); pit=(26*math.sin(math.pi*min(q*1.8,1))*(1-q) if (sg>0)==(key=='fR') or key=='fL' else 0)-(13*math.sin(math.pi*max(0,(q-.45)/.55)) if key=='fL' and sg>0 else 0)
        f[2]+=.075*lift**1.2+max(0,math.sin(math.radians(pit)))*.14; f[4]+=pit
    s2=math.sin(math.pi*p)**2; w=math.sin(2*math.pi*p)
    d['root']+=(.012*w,-.02*sg*w,-.030*s2+.012*math.sin(2*math.pi*p)**2); d['pelvis']+=(1.5*s2*sg,0,5*w*sg); d['spine']+=(3*s2*sg,1.2*w,-4*w*sg); d['head']+=(-1*s2,0,0)
    d['grip']+=(0,-.018*sg*w,-.022*s2+.014*w); d['blade']+=(0,-.10*sg*s2,0); return d,b
def keyed(keys):
    T=keys[-1][0]; cv=curve(keys); return T,lambda t:(sample(cv,t,T),0.)
CLIPS={
 'idle':(2.,30,lambda t:(idle(t),0.)), 'fwd':(T_STEP,60,lambda t:step(t,1)), 'back':(T_STEP,60,lambda t:step(t,-1)),
 'a1':(*[(T,60,f) for T,f in[keyed([(0,G0),(.17,WIND),(.25,WIND2),(.305,MID),(.35,IMP),(.42,FOL),(.52,SET)])]][0],),
 'a1r':(*[(T,60,f) for T,f in[keyed([(0,SET),(.18,R1),(.40,G0)])]][0],),
 'a2':(*[(T,60,f) for T,f in[keyed([(0,SET),(.13,LOAD2),(.195,MID2),(.235,IMP2),(.32,FIN2),(.42,FSET)])]][0],),
 'a2r':(*[(T,60,f) for T,f in[keyed([(0,FSET),(.20,R2),(.44,G0)])]][0],),
 'a3':(*[(T,60,f) for T,f in[keyed([(0,FSET),(.09,P_(WIND2,root=(0,-.12,-.08),fL=(.10,-.66,.03,-8,-8),fR=(-.10,.28,0,-60,4))),(.15,P_(MID,root=(0,-.18,-.12),fL=(.10,-.68,0,-8,0))),(.195,IMP),(.265,FOL),(.37,SET)])]][0],),
 'hit':(*[(T,60,f) for T,f in[keyed([(0,G0),(.07,HIT1),(.22,HIT2),(.36,HIT3),(.55,G0)])]][0],)}
K_=lambda keys:[(T,60,f) for T,f in[keyed(keys)]][0]
def hold(p,T=1.):
    def f(t):
        a=2*math.pi*t/T; d={k:np.array(v,float) for k,v in p.items()}; d['spine'][0]+=1.*math.sin(a); d['root'][2]-=.005*(1-math.cos(a)); d['grip'][2]+=.006*math.sin(a); return d,0.
    return (T,30,f)
CLIPS.update(pi=K_([(0,G0),(.10,BLK),(.15,BLK)]),ph=hold(BLK),pb=K_([(0,BLK),(.05,BLK1),(.13,BLK1),(.30,BLK)]),po=K_([(0,BLK),(.18,G0)]),
 cl=K_([(0,IMP),(.07,CLA),(.16,CLA),(.34,CLB),(.55,G0)]),die=K_([(0,G0),(.08,HIT1),(.24,HIT2),(.48,KN1),(.72,KN2),(.90,KN3),(1.15,KN4)]),win=K_([(0,G0),(.22,VI1),(.46,VI2),(.62,VI3),(.80,VI2)]))
_,jf=keyed([(0,G0),(.09,JA),(.14,JU),(.32,JT),(.49,JD),(.56,JA),(.70,G0)])
def jump(t):
    d,_=jf(t); p=min(max((t-.10)/.40,0),1); h=4*.46*p*(1-p)
    for k in('root','grip','fL','fR'): d[k]=np.array(d[k],float); d[k][2]+=h
    return d,0.
CLIPS.update(cr=K_([(0,G0),(.12,CR)]),crh=hold(CR),cro=K_([(0,CR),(.14,G0)]),lo=K_([(0,CR),(.12,LOW),(.185,LOI),(.25,LOF),(.31,LOF),(.48,CR)]),
 hi=K_([(0,G0),(.16,HIW),(.20,HIM),(.24,HII),(.31,HIF),(.38,HIF),(.52,HIR),(.68,G0)]),jp=(.70,60,jump))
_,rf=keyed([(0,G0),(.11,TK0),(.20,TK),(.44,TK),(.53,TK0),(.70,G0)])
ROLL=1.15
def roll(t,sg=1):
    q=t if sg>0 else .70-t
    d,_=rf(min(max(q,0),.70)); a=2*math.pi*float(sm(np.array(q),.08,.56)); o=Vector((0,-.10,.40)); d['X']=Matrix.Translation(o)@Matrix.Rotation(a,4,'X')@Matrix.Translation(-o); d['stick']=float(sm(np.array(q),.03,.12)*(1-sm(np.array(q),.52,.62)))
    b=ROLL*float(sm(np.array(q),.07,.56)); return d,(b if sg>0 else b-ROLL)
DC1=P_(HIT1,root=(0,.10,-.09),spine=(-14,-4,-66),head=(0,0,0),grip=(-.12,-.34,1.10),blade=(.0,-.45,.90))
DC2=P_(G0,root=(0,.05,-.10),pelvis=(2,4,-42),spine=(2,5,-52),head=(0,0,0),grip=(-.06,-.40,.98),blade=(.05,-.80,.45),fL=(.10,-.36,0,-8,0),fR=(-.10,.42,0,-62,0))
DC3=P_(DC2,root=(0,.08,-.12),pelvis=(2,-3,-42),spine=(-5,-4,-54),grip=(-.06,-.40,.93),blade=(.05,-.85,.10))
N0=lambda p:P_(p,head=(0,0,0))
DEC_=None

# ---------------------------------------------------------------- death: the fighter ends lying on the ground
def lerpd(a,b,w): fa,fb=flat(a),flat(b); return unflat(fa+(fb-fa)*w)
FLATF=P_(G0,root=(0,0,0),pelvis=(0,0,-6),spine=(-6,0,-4),head=(-4,0,-46),fL=(.13,.05,0,14,62),fR=(-.13,.03,.03,-16,60),elbow_R=(-1,.1,.2),elbow_L=(1,.1,.2))
FLATB=P_(G0,root=(0,0,0),pelvis=(0,0,-8),spine=(3,0,-6),head=(0,0,0),fL=(.17,.02,0,24,26),fR=(-.13,-.03,.16,-20,22),elbow_R=(-1,.2,-.2),elbow_L=(1,.2,-.2))
def sm1(x,a,b): return float(sm(np.array(float(x)),a,b))
def lay(d,ang,o,dy=0.): o=Vector(o); d['X']=Matrix.Translation((0,dy,0))@Matrix.Translation(o)@Matrix.Rotation(math.radians(ang),4,'X')@Matrix.Translation(-o); d['stick']=1.; return d
def bez(a,b,w): return tuple(np.asarray(a,float)*(1-w)+np.asarray(b,float)*w)
SWF=((-.42,-.62,.035),(-.12,-1.,.0)); SWB=((-.36,-.70,.035),(-.30,-1.,.0))
_,dief=keyed([(0,G0),(.08,HIT1),(.24,HIT2),(.48,KN1),(.72,KN2),(.90,KN3),(1.10,KN4),(3.,KN4)])
def dying(t):
    d,_=dief(min(t,1.10)); q=max(t-1.02,0)
    if q>0:
        a=sm1(q,0,.46)**1.35; w=sm1(q,0,.40); g0=d['grip'].copy(); b0=d['blade']/np.linalg.norm(d['blade']); d=lerpd(d,FLATF,w)
        lay(d,88*a-3.*math.sin(math.pi*min(max((q-.44)/.16,0),1)),(0,.10,.42))
        d['freeR']=(sm1(q,.04,.34),(-.40,-.13,1.62),(-.2,-.2,1)); d['freeL']=(sm1(q,.02,.30),(.34,-.12,1.80),(.2,-.2,1)); d['openR']=d['openL']=.6
        s=sm1(q,.05,.42); b=np.array(bez(b0,SWF[1],s)); d['spin']=(bez(g0,SWF[0],s)[:2]+(max(.035,(g0[2]*(1-s**1.6)+.035*s)),),tuple(b))
    return d,0.
CLIPS['die']=(1.66,60,dying)
_,decf=keyed([(0,G0),(.07,DC1),(.30,DC2),(.58,DC3),(3.,DC3)])
FALLB=.62
def beheaded(t):
    d,_=decf(min(t,.62)); q=max(t-.56,0); b=0.
    if q>0:
        a=sm1(q,.02,.62)**1.5; w=sm1(q,0,.55); g0=d['grip'].copy(); b0=d['blade']/np.linalg.norm(d['blade']); d=lerpd(d,FLATB,w); d['root'][2]-=.20*math.sin(math.pi*sm1(q,0,.62)); b=-FALLB*sm1(q,.10,.62)
        lay(d,-88*a+4.*math.sin(math.pi*min(max((q-.62)/.16,0),1)),(0,.30,.0),dy=-b*0-.62*sm1(q,.10,.62))
        d['freeR']=(sm1(q,.02,.28),(-.56,.02,1.20),(-.3,-.8,.3)); d['freeL']=(sm1(q,.0,.24),(.58,.0,1.42),(.3,-.8,.3)); d['openR']=d['openL']=.6
        s=sm1(q,.03,.40); d['spin']=(bez(g0,SWB[0],s)[:2]+(g0[2]*(1-s**1.7)+.035*s,),tuple(bez(b0,SWB[1],s)))
    return d,b
CLIPS['dec']=(1.40,60,beheaded)
def dragged(fn,T,sg):
    def f(t):
        d,b=fn(T); w=sm1(t,0,.28); lay(d,sg*88,(0,.10,.42) if sg>0 else (0,.30,.0),dy=0 if sg>0 else -.62)
        o=Vector((0,-.83 if sg>0 else 1.03,.05)); d['X']=Matrix.Translation(o)@Matrix.Rotation(math.radians((12 if sg>0 else -14)*w),4,'X')@Matrix.Translation(-o)@d['X']   # feet up, the chest stays on the ground
        d['spin']=((0,0,-9),(0,0,1)); return d,b
    return f
CLIPS['gf']=(.30,60,dragged(dying,1.659,1)); CLIPS['gb']=(.30,60,dragged(beheaded,1.399,-1))
def only_sword(sw): return lambda t:(dict(P_(G0),spin=sw),0.)
CLIPS['sf']=(1/60,60,only_sword(SWF)); CLIPS['sb']=(1/60,60,only_sword(SWB))
# ---------------------------------------------------------------- whirling guard, one hand, the blade turns in the plane of the fight
WH=P_(BLK,root=(0,.02,-.13),pelvis=(4,0,-42),spine=(8,0,-58),head=(4,0,-6),grip=(-.27,-.50,1.24),blade=(-.05,-.1,1.),elbow_R=(-1,.3,-.7))
FL=((.30,.02,1.02),(.2,-.7,.7)); TURN=.40
def whirl(t,phi,w,base=WH):
    a=2*math.pi*phi; d={k:np.array(v,float) for k,v in base.items()}; d['grip']+=w*np.array([.0,-.035*math.sin(a),.035*math.cos(a)]); d['spine']+=w*np.array([1.5*math.sin(a),0,2.*math.cos(a)]); d['root']+=w*np.array([0,.008*math.sin(a),-.006*(1-math.cos(a))])
    d['freeL']=(w,*FL); u=math.radians(11.)*(1-w); d['spin']=(tuple(d['grip']),(-.10,-math.sin(a)+.18*(1-w),math.cos(a))); return d
def wh_in(t): p=t/.24; return whirl(t,p*p*(1.6-.6*p),sm1(p,0,.8),lerpd(BLK,WH,sm1(p,0,1))),0.
def wh_loop(t): return whirl(t,t/TURN,1.),0.
def wh_out(t):
    p=t/.30; w=1-sm1(p,.2,1); a=math.atan2(.42,.90)/(2*math.pi); d=whirl(t,(1+a)*(1-(1-p)**1.8),w,lerpd(WH,G0,sm1(p,0,1))); return d,0.
CLIPS.update(wi=(.24,60,wh_in),wh=(TURN,60,wh_loop),wo=(.30,60,wh_out))
# ---------------------------------------------------------------- headbutt
HB1=P_(G0,root=(0,.07,-.13),pelvis=(-2,0,-42),spine=(-14,0,-54),head=(-26,0,-14),grip=(-.14,-.27,1.08),blade=(-.10,.30,.95),fL=(.10,-.40,.05,-8,4))
HB2=P_(G0,root=(0,-.30,-.15),pelvis=(12,0,-28),spine=(40,0,-22),head=(36,0,2),grip=(-.24,-.30,.90),blade=(-.30,.55,.78),fL=(.10,-.70,0,-8,0),fR=(-.10,.33,.04,-48,28))
HB3=P_(HB2,root=(0,-.30,-.16),spine=(38,0,-22),head=(26,0,0))
CLIPS['hb']=K_([(0,G0),(.11,HB1),(.175,HB2),(.25,HB3),(.36,P_(R1,grip=(-.08,-.42,1.02))),(.50,G0)])
# ---------------------------------------------------------------- victories 2 and 3: sword planted and arms spread; fist on the chest
PL1=P_(G0,root=(0,0,-.06),pelvis=(0,0,-46),spine=(-4,0,-62),head=(4,0,-10),grip=(-.16,-.46,1.42),blade=(0,-.05,-1.))
PL2=P_(G0,root=(0,-.04,-.20),pelvis=(6,0,-46),spine=(24,0,-60),head=(14,0,-10),grip=(-.16,-.56,.88),blade=(0,-.04,-1.))
PL3=P_(G0,root=(0,.06,-.02),pelvis=(-4,0,-58),spine=(-14,0,-84),head=(-20,0,16),grip=(-.16,-.56,.88),blade=(0,-.04,-1.),elbow_R=(-.6,-.6,-1),elbow_L=(-.6,.6,-1),fR=(-.10,.36,0,-62,0))
_,plf=keyed([(0,G0),(.22,PL1),(.34,PL2),(.46,PL2),(.80,PL3)])
def planted(t):
    d,_=plf(t); w=sm1(t,.46,.78); 
    if t>.34: d['spin']=((-.16,-.56,.88),(0,-.04,-1.))
    if w>0: d['freeR']=(w,(-.30,-.76,1.78),(-.6,-.3,.6)); d['freeL']=(w,(-.12,.78,1.80),(-.6,.3,.6)); d['openR']=d['openL']=.75
    return d,0.
CH1=P_(G0,root=(0,0,-.05),pelvis=(0,0,-46),spine=(0,0,-62),head=(2,0,-10),grip=(-.02,-.50,1.02),blade=(.02,-.05,-1.))
CH2=P_(CH1,root=(0,.02,-.03),pelvis=(-3,0,-50),spine=(-9,0,-70),head=(-10,0,-6),grip=(.02,-.52,.885),elbow_R=(-1,-.3,-.7),elbow_L=(.9,-.2,-.7))
_,chf=keyed([(0,G0),(.24,CH1),(.40,CH2),(3.,CH2)])
def chest(t):
    d,_=chf(t); w=sm1(t,.36,.58); beat=max(0.,math.sin(math.pi*min(max((t-.66)/.24,0),1)))+max(0.,math.sin(math.pi*min(max((t-.92)/.26,0),1)))
    if t>.24: d['spin']=(tuple(d['grip']),tuple(d['blade']))
    if w>0:
        d['freeR']=(w,(-.21-.05*beat,-.27-.17*beat,1.31),(-.25,-.25,1)); d['openR']=0.
        d['freeL']=(1.,tuple(d['grip']),(.1,.1,1)); d['spine'][0]-=2.5*beat
    return d,0.
def frozen(fn,T0,T=1.6):
    def f(t):
        a=2*math.pi*t/T; d,_=fn(T0); d['spine'][0]+=1.1*math.sin(a); d['root'][2]-=.005*(1-math.cos(a)); d['head'][0]-=.8*math.sin(a-.6)+.8*math.sin(.6); return d,0.
    return (T,20,f)
CLIPS.update(v1=CLIPS['win'],v2=(.80,60,planted),v3=(1.22,60,chest)); del CLIPS['win']
CLIPS.update(v1h=frozen(CLIPS['v1'][2],.80),v2h=frozen(planted,.80),v3h=frozen(chest,1.22))
def headspin(t,T=.8):
    d={k:np.array(v,float) for k,v in G0.items()}; o=C.hc; d['X']=Matrix.Translation((0,-.24,1.22))@Matrix.Rotation(2*math.pi*t/T,4,'X')@Matrix.Translation(-o); d['stick']=0.; return d,0.
CLIPS['hd']=(.8,30,headspin)
CLIPS.update(es=K_([(0,G0),(.14,ES1),(.18,ES1),(.25,ES2),(.34,ES3),(.46,R1),(.62,G0)]),ki=K_([(0,G0),(.12,K1),(.185,K2),(.26,K3),(.37,K4),(.52,G0)]),ro=(.70,60,roll),rb=(.70,60,lambda t:roll(t,-1)))
HITT={'hb':.18,'es':.24,'a1':.345,'a2':.225,'a3':.19,'hi':.235,'ki':.18,'lo':.18}
LOOP=('kl','hd','wh','v1h','v2h','v3h','idle','fwd','back','ph','crh')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'moves2.py')).read())
class Springs:
    K=dict(hairb=(190,13,.55),kF=(260,17,.35),kB=(260,17,.35))
    def __init__(s,C): s.C=C; s.p={}; s.v={}; s.dt=1/60; s.world=0.; s.active=True; s.blend=None; C.presolve=s
    def __call__(s,G):
        for n,(par,pv,d) in s.C.SP.items():
            k,c,gr=s.K[n]; gr=gr*(.35 if s.C.lying else 1); g=G[par]; o=g@pv+Vector((0,-s.world,0)); dp=g.to_3x3()@d; tgt=o+(dp*(1-gr)+d*gr).normalized()*d.length
            if n not in s.p: s.p[n]=tgt.copy(); s.v[n]=Vector()
            if s.active:
                h=s.dt/4
                for _ in range(4):
                    s.v[n]+=((tgt-s.p[n])*k-s.v[n]*c)*h; s.p[n]+=s.v[n]*h; q=(s.p[n]-o).normalized()*d.length; s.p[n]=o+q; s.v[n]-=q.normalized()*s.v[n].dot(q.normalized())
            r=(s.p[n]-o).normalized()
            if s.blend: r=(r*(1-s.blend[0])+s.blend[1][n]*s.blend[0]).normalized()
            if n=='kF' and not s.C.lying: r.y=min(r.y,dp.normalized().y+.10)
            if n=='kB' and not s.C.lying: r.y=max(r.y,dp.normalized().y-.10)
            r.normalize(); s.C.spring[n]=dp.normalized().rotation_difference(r); s.dir=getattr(s,'dir',{}); s.dir[n]=r.copy()
    def shift(s,dy):
        for n in s.p: s.p[n].y+=dy
def trail(f,t,T,t0,last=.055):
    """Premultiplied RGBA crescent of the last ~55 ms of blade travel."""
    ts=np.linspace(max(t0,t-last),t,40 if last<.1 else 90); A=[];B=[]
    for q in ts:
        d=f(q)[0]; g,b=d['spin'] if 'spin' in d else (d['grip'],d['blade']); g=Vector(g); b=Vector(b).normalized(); A.append(project(g+b*.42)); B.append(project(g+b*.93))
    sp=math.dist(B[0],B[-1])/PPM/last if last<.1 else 12.
    k=min(1,max(0,(sp-5)/5)); 
    if k<=0 or t<t0+.02: return None
    w,h=int(W_PX*SS),int(H_PX*SS); im=Image.new('L',(w,h)); dr=ImageDraw.Draw(im)
    for i in range(len(ts)-1):
        u,u2=i/len(ts),(i+1)/len(ts); a=lambda j,w:tuple((B[j][c]+(A[j][c]-B[j][c])*w*.8)*SS for c in(0,1)); dr.polygon([a(i,0),a(i+1,0),a(i+1,u2),a(i,u)],fill=int(235*u2**1.5*k))
    m=np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)),float)/255*.85; return np.concatenate([m[...,None]*np.array([1,.95,.82]),m[...,None]],-1)
def run(C,names,every=1,out='fr'):
    os.makedirs(out,exist_ok=True); sp=Springs(C); meta={}
    # idle settle state, reference for clip ends
    for lp in range(2):
        for i in range(120): sp.dt=1/60; pose(C,spec(idle(i/60)))
    ref={n:v.copy() for n,v in sp.dir.items()}; st0=({k:v.copy() for k,v in sp.p.items()},{k:v.copy() for k,v in sp.v.items()}); ends={}
    prev={'a1r':'a1','a2':'a1','a2r':'a2','a3':'a2','ph':'pi','pb':'ph','po':'ph','cl':'a1','crh':'cr','lo':'crh','cro':'crh','wi':'ph','wh':'wi','wo':'wh','gf':'die','gb':'dec','v1h':'v1','v2h':'v2','v3h':'v3','kl':'kn','kd':'kl'}
    for n in ['idle','fwd','back','a1','a1r','a2','a2r','a3','hit','pi','ph','pb','po','cl','die','v1','cr','crh','lo','cro','hi','jp','ki','ro','rb','es','sc','hh','hl','dec','hd','wi','wh','wo','hb','gf','gb','sf','sb','v1h','v2','v2h','v3','v3h','kn','kl','kd']:
        T,fps,f=CLIPS[n]; N=round(T*fps); s0=ends.get(prev.get(n),st0); sp.p={k:v.copy() for k,v in s0[0].items()}; sp.v={k:v.copy() for k,v in s0[1].items()}; sp.world=0; info=dict(fps=fps,n=N,dx=[],hit=None,**({'neck':[]} if n=='dec' else {}))
        if n in('fwd','back'):
            for i in range(N): d,b=f(i/fps); sp.world=b; pose(C,spec(d))
            sp.shift(CLIPS[n][2](T)[1]); 
        if n=='hd':  # one turn first, else the hair starts from rest and the loop jumps
            for i in range(round(T*60)): d,b=f(i/60); sp.world=b; pose(C,spec(d))
        dt=1/fps; sub=round(60/fps)
        for i in range(N):
            for q in range(sub):
                t=(i+(q-sub+1)/sub)/fps; t=max(t,0) if n not in LOOP else t%T; d,b=f(t); sp.world=b; sp.blend=None if n in LOOP or n in('a1','a2','a3','pi','pb','die','dec','v1','v2','v3','gf','gb','wi','cr','lo','kn','kd') else (float(sm(np.array(t/T),.55,1.)),ref)
                pose(C,spec(d))
            if n=='dec': info['neck'].append([round(x) for x in project(C.G['neck02']@C.neck)] if hasattr(C,'neck') else None)
            b2=f((i+1)/fps)[1]; info['dx'].append(round((b2-b)*PPM*math.cos(CAMYAW),3))
            if n in names and i%every==int(os.environ.get('PART',0)):
                only(n); shot(n,i,f,t,T)
        if n in HITT:
            info['hit']=round(HITT[n]*fps); d=f(HITT[n])[0]; g=Vector(d['grip'])+Vector(d['blade']).normalized()*.75 if n not in('ki','hb') else Vector(d['fR'][:3])+Vector((0,-.10,.06)) if n=='ki' else Vector((0,-.80,1.45)); info['pt']=[round(x) for x in project(g)]
        ends[n]=({k:v.copy() for k,v in sp.p.items()},{k:v.copy() for k,v in sp.v.items()}); meta[n]=info
    json.dump(dict(w=W_PX,h=H_PX,ppm=PPM,ground=round(project((0,0,0))[1]),cx=round(project((0,0,0))[0]),clips=meta),open(f'{out}/meta.json','w')); return meta
g3=lambda x:x.mean(-1,keepdims=True)
SWAP=dict(cloth=lambda x:g3(x)*np.array([.25,.75,1.5]),hair=lambda x:g3(x)*np.array([4.2,2.9,1.2]),fur=lambda x:g3(x)*np.array([1.5,1.55,1.65]),hide=lambda x:g3(x)*np.array([1.3,1.35,1.5]),skin=lambda x:np.where((x[:,2]>x[:,0])[:,None],np.array([.42,.03,.02]),x))
if __name__=='__main__':
    C=character(); setup(8); a=sys.argv
    if os.environ.get('CUT'): behead(C,os.environ['CUT'])
    pose(C,spec(G0)); C.hc=C.G['head']@(C.J['head____head']+Vector((0,-.02,.08)))
    m=run(C,a[1].split(',') if len(a)>1 else list(CLIPS),int(a[2]) if len(a)>2 else 1,a[3] if len(a)>3 else 'fr'); print({k:(v['n'],v['hit'],v.get('pt')) for k,v in m.items()})
