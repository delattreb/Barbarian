"""Second version of the moves: spinning beheading chop, victories, deaths, hits, jump, roll. Loaded at the end of anim.py."""
def F_(p,w=1.,R=None,L=None,open_=None,knuck=None):
    """pose p with free hands. R, L: (place, direction across the palm)"""
    d=dict(p); return d
def curve_free(keys):
    """keys: (t, pose, dict of extras). Extras are blended between keys: freeR/freeL (weight, place, direction), openR/L, spin (place, direction), knuckR/L, stick."""
    T=keys[-1][0]; cv=curve([(k[0],k[1]) for k in keys]); ts=[k[0] for k in keys]
    def f(t):
        d=sample(cv,t,T); j=max(0,min(len(ts)-2,int(np.searchsorted(ts,t,side='right'))-1)); a,b=keys[j][2],keys[j+1][2]; w=sm1(t,ts[j],ts[j+1])
        for s in'RL':
            A,B=a.get('free'+s),b.get('free'+s)
            if A is None and B is None: continue
            A0=A or (0.,B[1],B[2]); B0=B or (0.,A[1],A[2])
            d['free'+s]=(A0[0]*(1-w)+B0[0]*w,bez(A0[1],B0[1],w),bez(A0[2],B0[2],w)); d['open'+s]=a.get('open'+s,b.get('open'+s,.35))*(1-w)+b.get('open'+s,a.get('open'+s,.35))*w
        for s in'RL':
            if 'knuck'+s in a or 'knuck'+s in b: d['knuck.'+s]=bez(a.get('knuck'+s,(0,0,0)),b.get('knuck'+s,(0,0,0)),w)
        if 'spin' in a or 'spin' in b:
            hold_=(tuple(d['grip']),tuple(d['blade']/np.linalg.norm(d['blade']))); A,B=a.get('spin') or hold_,b.get('spin') or hold_; d['spin']=(bez(A[0],B[0],w),bez(A[1],B[1],w))
        st=a.get('down',0)*(1-w)+b.get('down',0)*w
        if st>0: d['X']=Matrix.Identity(4); d['stick']=st; d['lying']=st>.5
        return d,0.
    return T,f
def C_(keys,fps=60): T,f=curve_free(keys); return T,fps,f
# ---------------------------------------------------------------- spinning chop at the neck: a full turn, arms high, then the blade level
def turned(f,t0,t1,o=(0,0.,0)):
    def g(t):
        d,b=f(t); a=2*math.pi*sm1(t,t0,t1)**1.0; O=Vector(o); d['X']=Matrix.Translation(O)@Matrix.Rotation(a,4,'Z')@Matrix.Translation(-O); d['stick']=0.; d['lying']=False; return d,b
    return g
SP0=P_(G0,root=(0,.05,-.15),pelvis=(6,0,-52),spine=(12,0,-74),head=(4,0,-20),grip=(-.24,-.16,1.10),blade=(-.30,.10,1.),elbow_R=(-1,.5,-.5),elbow_L=(.2,-1,-.6),fL=(.10,-.30,.02,-8,8),fR=(-.10,.26,0,-62,4))
SP1=P_(G0,root=(0,.0,-.07),pelvis=(2,0,-44),spine=(0,0,-58),head=(2,0,-30),grip=(-.12,-.26,1.74),blade=(-.45,.62,.55),elbow_R=(-1,.1,.1),elbow_L=(.7,-.6,.0),fL=(.10,-.16,.05,-14,18),fR=(-.10,.15,0,-50,24))
SP2=P_(SP1,root=(0,.0,-.05),pelvis=(2,0,-42),spine=(-2,0,-60),grip=(-.14,-.24,1.78),blade=(-.50,.70,.35),fL=(.10,-.14,.10,-14,24),fR=(-.09,.10,0,-40,26))
SP3=P_(HIW,root=(0,.04,-.10),pelvis=(4,0,-48),spine=(2,0,-82),grip=(-.36,-.04,1.52),blade=(-.62,.72,.10),fL=(.10,-.34,.06,-8,-6),fR=(-.10,.26,0,-60,8))
SP4=P_(HII,root=(0,-.18,-.13),spine=(10,0,-10),head=(2,0,-4),grip=(-.02,-.78,1.50),blade=(-.02,-1.,.05),fL=(.10,-.66,0,-8,0))
SP5=P_(HIF,root=(0,-.21,-.15),spine=(12,0,24),head=(2,0,-6),grip=(.30,-.54,1.44),blade=(.88,-.46,.10),fL=(.10,-.66,0,-8,0))
_,spf=keyed([(0,G0),(.11,SP0),(.22,SP1),(.34,SP2),(.455,SP3),(.52,SP4),(.60,SP5),(.70,SP5),(.84,P_(HIR,fL=(.10,-.50,.05,-8,-6))),(1.0,G0)])
CLIPS['sc']=(1.0,60,turned(spf,.10,.47))
HITT['sc']=.515
# ---------------------------------------------------------------- victories, chest turned to the viewer
VF=P_(G0,root=(0,0,-.035),pelvis=(0,0,-74),spine=(-4,0,-84),head=(-3,0,-62),fL=(.0,-.25,0,-66,0),fR=(-.03,.25,0,-108,0),elbow_R=(.3,1,-.5),elbow_L=(.3,-1,-.5))
V1A=P_(VF,root=(0,.0,-.07),grip=(-.18,.34,.98),blade=(-.45,.35,-.75))
V1B=P_(VF,root=(0,.0,-.09),spine=(4,0,-80),grip=(-.34,.36,1.16),blade=(-.62,.30,.40))
V1C=P_(VF,root=(0,.02,-.02),pelvis=(-3,0,-76),spine=(-12,3,-86),head=(-18,0,-58),grip=(-.12,.34,1.98),blade=(-.06,-.80,.62),elbow_R=(-.1,1,.1),clav_R=(0,14,0))
V1D=P_(V1C,root=(0,.02,-.03),grip=(-.12,.34,1.94),blade=(-.06,-.72,.72))
LOWL=dict(freeL=(1.,(-.10,-.36,.93),(-1,.15,.1)),openL=.15)
CLIPS['v1']=C_([(0,G0,{}),(.24,V1A,LOWL),(.36,V1B,LOWL),(.58,V1C,LOWL),(.70,V1D,LOWL),(.80,V1C,LOWL)])
# sword planted in front, both arms wide open
P1=P_(G0,root=(0,0,-.06),pelvis=(0,0,-46),spine=(-4,0,-62),head=(4,0,-10),grip=(-.14,-.50,1.40),blade=(0,-.05,-1.))
P2=P_(G0,root=(0,-.04,-.20),pelvis=(6,0,-46),spine=(24,0,-60),head=(14,0,-10),grip=(-.14,-.60,.88),blade=(0,-.04,-1.))
PSW=((-.14,-.60,.88),(0,-.04,-1.))
P3=P_(VF,root=(0,.08,-.03),pelvis=(-4,0,-78),spine=(-13,0,-88),head=(-16,0,-70),grip=(-.14,-.60,.88),blade=(0,-.04,-1.),elbow_R=(.35,.4,-1),elbow_L=(.35,-.4,-1))
WIDE=dict(freeR=(1.,(-.16,.74,1.70),(-.1,-.80,.57)),freeL=(1.,(-.16,-.60,1.72),(-.1,.76,.64)),openR=.85,openL=.85,spin=PSW)
HALF=dict(freeR=(1.,(-.40,.42,1.22),(-.2,-.3,.9)),freeL=(1.,(-.40,-.34,1.28),(-.2,.3,.9)),openR=.6,openL=.6,spin=PSW)
CLIPS['v2']=C_([(0,G0,{}),(.22,P1,{}),(.34,P2,dict(spin=PSW)),(.42,P2,dict(spin=PSW)),(.60,P_(P3,root=(0,.04,-.10),spine=(4,0,-78)),HALF),(.80,P3,WIDE)])
# left hand resting on the pommel of the planted sword, right fist striking the middle of the chest
CSW=((-.10,-.47,.885),(0,-.03,-1.)); PAL=(1.,(-.11,-.46,1.115),(-.25,1,.05))
C1=P_(G0,root=(0,0,-.10),pelvis=(2,0,-50),spine=(10,0,-64),head=(6,0,-20),grip=(-.10,-.47,.95),blade=(0,-.03,-1.))
C2=P_(VF,root=(0,.02,-.03),pelvis=(-2,0,-70),spine=(-6,0,-78),head=(-8,0,-48),grip=(-.10,-.47,.885),blade=(0,-.03,-1.),elbow_R=(-.3,1,-.25),elbow_L=(.5,-1,-.2))
def fist(x): return (1.,(-.30-x*.5,.06+x*.8,1.30+x*.1),(-.1,.25,1))
def ch(x,**k): return dict(freeR=fist(x),openR=0.,freeL=PAL,openL=.55,knuckL=(-.9,0,.45),spin=CSW,**k)
CLIPS['v3']=C_([(0,G0,{}),(.24,C1,dict(spin=CSW,freeL=(0.,PAL[1],PAL[2]))),(.44,C2,ch(.30)),(.56,C2,ch(0)),(.70,P_(C2,spine=(-9,0,-79)),ch(.26)),(.82,C2,ch(0)),(.98,P_(C2,spine=(-9,0,-79)),ch(.22)),(1.08,P_(C2,spine=(-11,0,-79),head=(-14,0,-46)),ch(0)),(1.22,P_(C2,spine=(-11,0,-79),head=(-14,0,-46)),ch(0))])
for v,T0 in(('v1',.80),('v2',.80),('v3',1.22)): CLIPS[v+'h']=frozen(CLIPS[v][2],T0)
# ---------------------------------------------------------------- death: both knees, then the weight tips forward; feet and knees never leave the ground
SWF=((-.42,-.62,.035),(-.12,-1.,.0)); SWB=((-.36,-.62,.035),(-.30,-1.,.0))
B1=P_(KN4,root=(0,.06,-.49),pelvis=(12,0,-20),spine=(40,0,-22),head=(50,0,-8),fL=(.12,-.30,0,-6,0),fR=(-.10,.54,.10,-20,70))
B2=P_(KN4,root=(0,.0,-.53),pelvis=(34,0,-12),spine=(62,0,-14),head=(62,0,-8),fL=(.13,-.02,.03,-4,30),fR=(-.10,.56,.09,-14,80))
B3=P_(KN4,root=(0,-.10,-.66),pelvis=(66,0,-8),spine=(80,0,-9),head=(72,0,2),fL=(.14,.34,.08,6,74),fR=(-.10,.62,.09,-12,86))
B4=P_(KN4,root=(0,-.16,-.705),pelvis=(86,0,-6),spine=(89,0,-6),head=(82,0,26),fL=(.15,.66,.0,14,138),fR=(-.11,.72,.0,-14,134),elbow_R=(-1,.1,.2),elbow_L=(1,.1,.2))
B5=P_(B4,root=(0,-.17,-.715),head=(80,0,40),fL=(.15,.68,-.02,14,158),fR=(-.11,.74,-.02,-14,154))
fr=lambda R,L,k:dict(freeR=(1.,R,(1,.15,.1)),freeL=(1.,L,(-1,.15,.1)),openR=k,openL=k)
DIE=[(0,G0,{}),(.08,HIT1,{}),(.24,HIT2,{}),(.48,KN1,{}),(.72,KN2,{}),(.92,KN3,{}),(1.12,B1,{}),
 (1.28,B2,dict(fr((-.34,-.52,.40),(.30,-.60,.42),.5),spin=((-.36,-.60,.42),(-.10,-.55,-.8)))),
 (1.42,B3,dict(fr((-.38,-.78,.10),(.34,-.88,.10),.7),spin=((-.42,-.62,.06),(-.12,-1.,-.03)),down=.35)),
 (1.56,B4,dict(fr((-.42,-.80,.05),(.36,-.98,.05),.7),spin=SWF,down=1.)),(1.70,B5,dict(fr((-.42,-.80,.05),(.36,-.98,.05),.6),spin=SWF,down=1.)),(1.80,B5,dict(fr((-.42,-.80,.05),(.36,-.98,.05),.6),spin=SWF,down=1.))]
CLIPS['die']=C_(DIE)
# beheaded: the knees give way, the body sits back on the ground and falls on its back
D0=P_(DC3,root=(0,.12,-.30),pelvis=(-4,2,-38),spine=(6,3,-46),grip=(-.12,-.46,.74),blade=(.0,-.9,-.05),fL=(.12,-.32,0,-8,0),fR=(-.12,.34,.03,-58,14))
D1=P_(D0,root=(0,.34,-.62),pelvis=(-22,1,-26),spine=(-4,2,-32),fL=(.14,-.24,0,-4,0),fR=(-.14,.10,0,-40,0))
D2_=P_(D0,root=(0,.50,-.80),pelvis=(-56,0,-14),spine=(-48,0,-16),fL=(.16,-.22,0,2,0),fR=(-.15,-.04,0,-24,0))
D3=P_(D0,root=(0,.54,-.82),pelvis=(-84,0,-8),spine=(-87,0,-8),fL=(.17,-.24,0,8,-8),fR=(-.14,-.08,0,-18,0),elbow_R=(-1,.2,-.2),elbow_L=(1,.2,-.2))
D4=P_(D3,root=(0,.54,-.82),pelvis=(-86,0,-8),spine=(-89,0,-8),fL=(.19,-.32,.0,16,-26),fR=(-.15,-.10,0,-18,0))
bk=lambda R,L,k:dict(freeR=(1.,R,(-.3,.2,-.9)),freeL=(1.,L,(.3,.2,-.9)),openR=k,openL=k)
DEC=[(0,G0,{}),(.07,DC1,{}),(.30,DC2,{}),(.54,DC3,{}),(.74,D0,{}),
 (.92,D1,dict(bk((-.50,.18,.50),(.50,.10,.62),.5),spin=((-.30,-.50,.20),(-.20,-1.,-.1)))),
 (1.08,D2_,dict(bk((-.62,.62,.22),(.60,.66,.40),.6),spin=SWB,down=.5)),
 (1.22,D3,dict(bk((-.66,.86,.05),(.66,.98,.07),.6),spin=SWB,down=1.)),(1.40,D4,dict(bk((-.66,.88,.05),(.68,1.0,.05),.6),spin=SWB,down=1.))]
CLIPS['dec']=C_(DEC)
def dragged(fn,T,to):
    """only the legs go up into the troll's hand: seat, back and head stay on the ground"""
    def f(t):
        d,b=fn(T); w=sm1(t,0,.28)
        for k in('fL','fR'): d[k]=np.array(bez(d[k],to[k],w))
        if 'knee' in to: d['knee.L']=d['knee.R']=to['knee']
        d['X']=Matrix.Identity(4); d['stick']=1.; d['lying']=True; d['spin']=((0,0,-9),(0,0,1)); return d,b
    return f
CLIPS['gf']=(.30,60,dragged(CLIPS['die'][2],1.79,dict(fL=(.07,.63,.29,8,192),fR=(-.06,.65,.26,-8,190),knee=(0,0,-1))))
CLIPS['gb']=(.30,60,dragged(CLIPS['dec'][2],1.39,dict(fL=(.09,-.24,.33,10,-50),fR=(-.06,-.21,.30,-8,-46))))
CLIPS['sf']=(1/60,60,only_sword(SWF)); CLIPS['sb']=(1/60,60,only_sword(SWB))
# ---------------------------------------------------------------- hits: head, body, legs
HH1=P_(HIT1,root=(0,.15,-.08),pelvis=(-10,0,-52),spine=(-30,-10,-88),head=(-38,-14,-70),grip=(-.18,-.24,1.20),blade=(-.30,.35,.90))
HH2=P_(HIT2,root=(0,.20,-.13),spine=(-6,-6,-66),head=(-6,-8,-34),grip=(-.12,-.26,1.08),blade=(-.05,-.10,.95))
HB1_=P_(G0,root=(0,.17,-.15),pelvis=(16,0,-44),spine=(38,2,-52),head=(34,0,-14),grip=(-.12,-.40,.92),blade=(.0,-.75,.50),fL=(.10,-.30,.03,-8,-8),fR=(-.10,.46,.0,-62,0))
HB2_=P_(HB1_,root=(0,.20,-.18),spine=(30,0,-50),head=(18,0,-12),grip=(-.10,-.38,.96),blade=(.0,-.55,.80),fL=(.10,-.28,0,-8,0))
HL1=P_(G0,root=(0,.08,-.24),pelvis=(8,5,-46),spine=(30,8,-46),head=(20,4,-8),grip=(-.08,-.46,.92),blade=(.10,-.80,.45),fL=(.10,-.16,.12,-8,26),fR=(-.10,.40,.0,-62,0))
HL2=P_(HL1,root=(0,.12,-.22),spine=(22,3,-48),head=(10,0,-8),fL=(.10,-.24,.02,-8,8),fR=(-.10,.42,0,-62,0))
CLIPS['hh']=K_([(0,G0),(.07,HH1),(.22,HH2),(.36,HIT3),(.55,G0)])
CLIPS['hit']=K_([(0,G0),(.07,HB1_),(.22,HB2_),(.36,HIT3),(.55,G0)])
CLIPS['hl']=K_([(0,G0),(.07,HL1),(.22,HL2),(.38,P_(HIT3,root=(0,.06,-.15))),(.55,G0)])
# ---------------------------------------------------------------- jump: the arms and the sword swing, the knees come up, the landing sinks
JA=P_(G0,root=(0,.03,-.32),pelvis=(14,0,-40),spine=(38,0,-48),head=(4,0,-8),grip=(-.12,-.26,.84),blade=(-.05,-.20,1.))
JU=P_(G0,root=(0,-.03,-.0),pelvis=(-2,0,-38),spine=(-4,0,-46),head=(-6,0,-8),grip=(-.05,-.42,1.40),blade=(.0,-.10,1.),fL=(.10,-.20,.05,-8,34),fR=(-.10,.28,.07,-60,42))
JT=P_(G0,root=(0,-.02,-.06),pelvis=(12,0,-38),spine=(24,0,-46),head=(8,0,-8),grip=(-.06,-.44,1.30),blade=(.04,-.30,.95),fL=(.10,-.30,.46,-8,14),fR=(-.10,.20,.42,-54,46))
JD=P_(G0,root=(0,0,-.03),pelvis=(4,0,-38),spine=(12,0,-46),grip=(-.05,-.42,1.22),fL=(.10,-.36,.02,-8,10),fR=(-.10,.36,.03,-62,18))
JL=P_(G0,root=(0,.02,-.30),pelvis=(12,0,-38),spine=(32,0,-46),head=(6,0,-8),grip=(-.05,-.42,.88),blade=(.05,-.60,.75))
_,jf=keyed([(0,G0),(.09,JA),(.14,JU),(.32,JT),(.48,JD),(.57,JL),(.70,G0)])
# ---------------------------------------------------------------- roll: the sword is kept at arm's length beside the body, always its full length
_roll0=roll
def roll2(t,sg=1):
    d,b=_roll0(t,sg); q=t if sg>0 else .70-t; w=sm1(q,.03,.15)*(1-sm1(q,.50,.66)); g=(-.40,-.16,.34); B=(-.22,-.96,.10)
    g0=d['X']@Vector(d['grip']); hold_=((-.05-.0,-.42,1.0),tuple(np.array(G0['blade'])/np.linalg.norm(G0['blade'])))
    if w>0:
        s0=np.asarray(d['grip'],float) if q<.12 or q>.56 else np.array(g); d['spin']=(bez(s0,g,w),bez(np.asarray(d['blade'],float)/np.linalg.norm(d['blade']),B,w))
        d['freeR']=(w,(-.36,-.12,.42),(-.2,-.9,.3)); d['openR']=0.
    return d,b
CLIPS['ro']=(.70,60,roll2); CLIPS['rb']=(.70,60,lambda t:roll2(t,-1))
# ---------------------------------------------------------------- whirling guard, as in the original: arm stretched forward, free hand on the hip,
# the blade goes from up-back over the top to down-front, once on each side of the body
WH=P_(G0,root=(0,-.02,-.08),pelvis=(2,0,-42),spine=(-2,0,-44),head=(2,0,-8),grip=(-.10,-.52,1.36),blade=(0,0,1.),elbow_R=(-.6,.1,-1),elbow_L=(1,.9,-.1),fL=(.10,-.36,0,-8,0),fR=(-.10,.34,0,-62,0))
HIP=((.215,-.02,1.03),(-.35,-.75,.45)); TURN=.60
def whirl(ph,w,base=WH):
    """ph in turns of the blade, w how far into the whirl"""
    a=2*math.pi*ph; s=-math.cos(math.pi*(ph+.25)); d={k:np.array(v,float) for k,v in base.items()}
    d['grip']+=w*np.array([.12*s,.05*math.cos(a),.05*math.cos(a)-.02]); d['spine']+=w*np.array([2*math.sin(a),-3*s,13*s]); d['pelvis']+=w*np.array([0,0,5*s]); d['root']+=w*np.array([.015*s,.012*math.sin(a),-.008*(1-math.cos(a))])
    B=np.array([.36*s*(.55-.45*math.cos(a)),-math.sin(a),math.cos(a)]); B/=np.linalg.norm(B)
    d['freeL']=(w,*HIP); d['openL']=.25; d['spin']=(tuple(d['grip']),tuple(B)); d['held']=True; return d
def wh_in(t): p=t/.24; w=sm1(p,0,.9); return whirl(-1+p*p*(1.5-.5*p),w,lerpd(BLK,WH,sm1(p,0,1))),0.
def wh_loop(t): return whirl(2*t/TURN,1.),0.
def wh_out(t): p=t/.30; w=1-sm1(p,.15,1); d=whirl(1.07*(1-(1-p)**1.8),w,lerpd(WH,G0,sm1(p,0,1))); return d,0.
CLIPS.update(wi=(.24,60,wh_in),wh=(TURN,60,wh_loop),wo=(.30,60,wh_out))
# ---------------------------------------------------------------- special defeat (final boss): on both knees, sword dropped, arms hanging; then beheaded there
KSW=((-.42,-.70,.035),(-.55,-.85,.0))
KP1=P_(G0,root=(0,.06,-.46),pelvis=(2,0,-28),spine=(14,0,-34),head=(24,0,-6),grip=(-.10,-.42,.80),blade=(-.1,-.8,-.4),fL=(.13,.28,.09,-4,66),fR=(-.13,.50,.09,-12,78),elbow_R=(-1,.6,-.2),elbow_L=(1,.6,-.2))
KP2=P_(KP1,root=(0,.12,-.50),pelvis=(-4,0,-26),spine=(20,0,-30),head=(38,0,-4),fL=(.13,.46,.08,-4,80),fR=(-.13,.54,.08,-12,82))
HNG=dict(freeR=(1.,(-.33,.02,.52),(1,.1,.1)),freeL=(1.,(.32,-.02,.52),(-1,.1,.1)),openR=.45,openL=.45,spin=KSW)
CLIPS['kn']=C_([(0,G0,{}),(.08,HH1,{}),(.24,HIT2,{}),(.46,KN1,{}),(.66,KP1,dict(freeR=(.6,(-.36,-.20,.66),(1,.1,.1)),freeL=(.6,(.34,-.24,.70),(-1,.1,.1)),openR=.4,openL=.4,spin=((-.34,-.62,.40),(-.4,-.8,-.4)))),(.84,P_(KP2,spine=(28,0,-30),head=(48,0,-4)),HNG),(1.05,KP2,HNG)])
def kneel(t,T=2.4):
    a=2*math.pi*t/T; d,_=CLIPS['kn'][2](1.05); d['spine'][0]+=2.4*math.sin(a); d['head'][0]+=2.*math.sin(a-.6)+2.*math.sin(.6); d['root'][1]+=.008*math.sin(a); return d,0.
CLIPS['kl']=(2.4,20,kneel)
KD1=P_(KP2,head=(0,0,0),spine=(12,4,-34),root=(0,.14,-.50)); KD2=P_(KP2,head=(0,0,0),pelvis=(30,0,-14),spine=(54,0,-16),root=(0,.0,-.55),fL=(.14,.46,.08,0,84),fR=(-.13,.60,.08,-12,86))
gr=lambda R,L,k,**q:dict(freeR=(1.,R,(1,.15,.1)),freeL=(1.,L,(-1,.15,.1)),openR=k,openL=k,spin=KSW,**q)
CLIPS['kd']=C_([(0,P_(KP2,head=(0,0,0)),HNG),(.07,KD1,HNG),(.42,P_(KD1,spine=(17,-3,-30)),HNG),(.72,KD2,gr((-.36,-.40,.36),(.32,-.50,.38),.5)),(.88,B3,gr((-.38,-.78,.10),(.34,-.88,.10),.7,down=.35)),(1.02,B4,gr((-.42,-.80,.05),(.36,-.98,.05),.7,down=1.)),(1.30,B5,gr((-.42,-.80,.05),(.36,-.98,.05),.6,down=1.))])
