"""The Colosse's own moves (trial): heavy guard, stamping step, overhead smash, wide sweep, small hit reaction. Imported by rend3.py after colossus.py."""
import math,numpy as np,look,anim,foes
from anim import *
from anim import P_,K_,C_,sm1,keyed
for m in(look,anim): m.PPM,m.W_PX,m.H_PX=foes.PPM,foes.W_PX,foes.H_PX   # frames and blade trail at the boss's size
# guard: wide and low, the blade stands upright in front, clear of the face
B0=P_(G0,root=(0,.02,-.13),pelvis=(4,0,-42),spine=(12,0,-54),head=(8,0,-6),grip=(-.10,-.50,1.10),blade=(-.02,-.24,.97),elbow_R=(-1,.4,-.5),elbow_L=(.7,-.3,-1),fL=(.15,-.42,0,-10,0),fR=(-.15,.42,0,-64,0))
IT=3.0
def b_idle(t,T=IT):
    """slow, deep breath; the weight rolls from one leg to the other"""
    a=2*math.pi*t/T; s=math.sin; d={k:np.array(v,float) for k,v in B0.items()}
    d['root']+=(.010*s(a),.024*s(a),-.012*(1-math.cos(2*a))/2); d['pelvis']+=(0,1.6*s(a),1.5*s(a)); d['spine']+=(3.0*s(2*a-.5)+3.0*s(.5),-1.2*s(a),2.4*s(a)); d['head']+=(-2.6*s(2*a-.8)-2.6*s(.8),0,1.5*s(a))
    d['grip']+=(.006*s(a),.022*s(a),.020*(s(2*a-.7)+s(.7))); d['blade']+=(.03*s(a),.07*(s(a-1.)+s(1.)),0); d['clav.R']+=(0,3*(s(2*a-.4)+s(.4)),0); d['clav.L']+=(0,-3*(s(2*a-.4)+s(.4)),0); return d
BT,BS=.86,.62
def b_step(t,sg):
    """one foot is lifted high and stamped, then the other follows; the body drops at each stamp"""
    p=t/BT; b=BS*sg*(p-.62*math.sin(2*math.pi*p)/(2*math.pi)); d={k:np.array(v,float) for k,v in B0.items()}
    for key,first in(('fL',sg>0),('fR',sg<0)):
        a0,a1=(.03,.46) if first else (.50,.93); q=float(np.clip((p-a0)/(a1-a0),0,1)); m=q*q*(3-2*q); f=d[key]; f[1]+=-BS*sg*m+b
        pit=(24*math.sin(math.pi*min(q*1.7,1))*(1-q))-(12*math.sin(math.pi*max(0,(q-.45)/.55)) if key=='fL' and sg>0 else 0); f[2]+=.13*math.sin(math.pi*q**1.25)**1.1+max(0,math.sin(math.radians(pit)))*.14; f[4]+=pit
    w=math.sin(2*math.pi*p); drop=lambda c:math.exp(-((((p-c+.5)%1)-.5)/.055)**2); k=drop(.50)+.8*drop(.97)-.8*drop(0.97-1); k0=.8*(math.exp(-(.03/.055)**2)); up=math.sin(math.pi*min(p/.46,1))**2+.7*(math.sin(math.pi*min(max((p-.50)/.43,0),1))**2)
    d['root']+=(.040*w,-.03*sg*w,.022*up-.040*(drop(.50)+.8*drop(.97)-k0)); d['pelvis']+=(0,3.0*w,6*w*sg); d['spine']+=(4*(drop(.52)+.8*drop(.98)-.8*math.exp(-(.02/.055)**2)),-3.5*w,-5*w*sg); d['head']+=(-2*up,2*w,0)
    d['grip']+=(.01*w,-.02*sg*w,.014*up-.034*(drop(.54)-math.exp(-(.46/.055)**2))); d['blade']+=(0,-.08*sg*up,0); return d,b
# overhead smash: the blade goes far behind the head, hangs, then the whole weight falls with it down to the ground
S1=P_(B0,root=(0,.10,-.17),pelvis=(6,0,-50),spine=(16,0,-70),head=(2,0,-10),grip=(-.24,-.12,1.12),blade=(-.12,.30,.95),fL=(.14,-.40,.02,-10,4))
S2=P_(B0,root=(0,.12,-.04),pelvis=(-6,0,-52),spine=(-16,0,-72),head=(6,0,-10),grip=(-.18,-.06,1.84),blade=(-.10,.86,.22),elbow_R=(-1,.2,.1),elbow_L=(.8,-.5,.0),fL=(.14,-.50,.13,-10,14),fR=(-.15,.42,0,-64,0),clav_R=(0,10,-4),clav_L=(0,-8,0))
S3=P_(S2,root=(0,.13,-.03),spine=(-19,0,-74),grip=(-.18,-.02,1.86),blade=(-.10,.95,-.04),fL=(.14,-.55,.17,-10,12))
S4=P_(B0,root=(0,-.08,-.10),pelvis=(8,0,-36),spine=(12,0,-48),head=(4,0,-8),grip=(-.10,-.44,1.70),blade=(-.05,-.18,1.),elbow_R=(-1,.1,-.3),elbow_L=(.8,-.4,-.5),fL=(.14,-.74,.03,-10,-8),fR=(-.15,.40,.02,-60,8))
S5=P_(B0,root=(0,-.26,-.24),pelvis=(18,0,-26),spine=(36,0,-18),head=(-6,0,-4),grip=(-.02,-.82,1.06),blade=(.03,-1.,-.06),elbow_R=(-.9,.2,-1),elbow_L=(.8,.1,-1),fL=(.14,-.80,0,-10,0),fR=(-.15,.36,.05,-46,30))
S6=P_(S5,root=(0,-.32,-.33),pelvis=(26,0,-22),spine=(52,0,-10),head=(-20,0,-4),grip=(.02,-.80,.60),blade=(.05,-.86,-.52),fR=(-.15,.34,.07,-42,40))
S7=P_(S6,root=(0,-.31,-.30),spine=(48,0,-11),grip=(.02,-.79,.65),blade=(.05,-.89,-.46))
S8=P_(B0,root=(0,-.18,-.20),pelvis=(12,0,-32),spine=(30,0,-34),head=(-4,0,-6),grip=(-.04,-.56,.94),blade=(.04,-.60,.70),fL=(.14,-.70,.04,-10,-4),fR=(-.15,.36,.03,-54,18))
SMASH=[(0,B0),(.16,S1),(.40,S2),(.54,S3),(.62,S4),(.68,S5),(.73,S6),(.80,S7),(1.00,S6),(1.28,S8),(1.60,B0)]
# wide sweep at chest height: the trunk winds up, the front foot steps in, the blade crosses the whole width
W1=P_(B0,root=(0,.12,-.18),pelvis=(4,0,-58),spine=(6,0,-96),head=(4,0,-2),grip=(-.40,.06,1.22),blade=(-.45,.88,.10),elbow_R=(-1,.6,.0),elbow_L=(.2,-1,-.3),fL=(.15,-.44,.06,-10,6))
W2=P_(W1,root=(0,.15,-.18),pelvis=(4,0,-60),spine=(4,0,-104),grip=(-.40,.12,1.24),blade=(-.35,.93,.02),fL=(.15,-.52,.12,-10,10))
W3=P_(B0,root=(0,-.08,-.17),pelvis=(8,0,-36),spine=(12,0,-52),head=(4,0,-6),grip=(-.40,-.46,1.28),blade=(-.94,-.32,.06),elbow_R=(-1,.3,-.2),elbow_L=(.5,-.7,-.4),fL=(.15,-.72,.02,-10,-6),fR=(-.15,.40,.02,-60,8))
W4=P_(B0,root=(0,-.22,-.19),pelvis=(12,0,-22),spine=(18,0,-10),head=(2,0,-4),grip=(-.04,-.80,1.26),blade=(-.05,-1.,.03),elbow_R=(-.8,.2,-1),elbow_L=(.8,.0,-1),fL=(.15,-.76,0,-10,0),fR=(-.15,.34,.04,-50,24))
W5=P_(W4,root=(0,-.24,-.20),pelvis=(10,0,-10),spine=(18,0,26),head=(2,0,-30),grip=(.36,-.56,1.24),blade=(.92,-.38,.04),elbow_L=(1,.4,-.6),elbow_R=(-.3,-.8,-.8))
W6=P_(W5,spine=(17,0,36),grip=(.42,-.46,1.22),blade=(.92,.10,.12))
W7=P_(B0,root=(0,-.14,-.17),pelvis=(8,0,-28),spine=(16,0,-24),grip=(.06,-.54,1.10),blade=(.26,-.40,.88),fL=(.15,-.62,.05,-10,-4),fR=(-.15,.36,.03,-58,12))
SWEEP=[(0,B0),(.28,W1),(.46,W2),(.55,W3),(.605,W4),(.69,W5),(.80,W6),(1.02,W7),(1.30,B0)]
# a blow barely moves the boss: the head turns, the shoulder gives, both feet stay where they are
H1=P_(B0,root=(0,.09,-.13),pelvis=(-2,0,-48),spine=(-7,-5,-72),head=(-14,-8,-44),grip=(-.14,-.40,1.17),blade=(-.10,.12,.99))
H2=P_(B0,root=(0,.07,-.17),pelvis=(5,0,-44),spine=(17,-1,-60),head=(14,0,-16),grip=(-.11,-.46,1.05),blade=(-.04,-.20,.97))
# ---- special defeat: the boss's part. A slow execution stroke at the height of a kneeling neck, a kick, a long laugh
X1=P_(S2,root=(0,.12,-.07),pelvis=(0,0,-56),spine=(-6,0,-88),grip=(-.34,.00,1.62),blade=(-.38,.80,.46),fL=(.15,-.46,.06,-10,8))
X2=P_(X1,root=(0,.14,-.06),spine=(-9,0,-94),grip=(-.34,.05,1.64),blade=(-.38,.90,.22),fL=(.15,-.50,.10,-10,10))
X3=P_(W3,root=(0,-.10,-.20),spine=(22,0,-48),grip=(-.38,-.48,1.02),blade=(-.88,-.46,.02))
X4=P_(W4,root=(0,-.24,-.31),pelvis=(18,0,-22),spine=(42,0,-10),head=(-10,0,-4),grip=(-.04,-.78,.70),blade=(-.05,-1.,-.15))
X5=P_(W5,root=(0,-.25,-.31),pelvis=(16,0,-10),spine=(39,0,22),head=(-9,0,-26),grip=(.34,-.56,.66),blade=(.92,-.36,-.10))
EXE=[(0,B0),(.22,S1),(.52,X1),(.78,X2),(.88,X3),(.935,X4),(1.02,X5),(1.22,P_(X5,spine=(32,0,26))),(1.50,W7),(1.75,B0)]
Q1=P_(B0,root=(0,-.02,-.12),pelvis=(6,0,-34),spine=(14,0,-52),grip=(-.20,-.30,1.20),blade=(-.12,.25,.95),fL=(.13,-.34,0,-10,0),fR=(-.13,.56,.26,-30,56))
Q2=P_(Q1,root=(0,-.12,-.07),pelvis=(-12,0,-8),spine=(-10,0,-56),head=(12,0,-8),grip=(-.26,-.18,1.24),blade=(-.12,.45,.88),fR=(-.09,-.78,.22,-8,-30))
Q3=P_(Q2,root=(0,-.12,-.06),pelvis=(-18,0,-2),spine=(-16,0,-56),head=(14,0,-8),fR=(-.09,-.86,.52,-8,-46))
Q4=P_(B0,root=(0,-.06,-.12),grip=(-.16,-.38,1.16),blade=(-.05,.0,1.),fL=(.13,-.34,0,-10,0),fR=(-.13,-.02,.20,-34,10))
KICK=[(0,B0),(.26,Q1),(.36,Q2),(.45,Q3),(.66,Q4),(.92,B0)]
LSW=((-.44,-.42,.915),(-.02,-.06,-1.)); BEL=((.10,-.275,1.13),(-1,.1,.25))
L1=P_(B0,root=(0,.0,-.07),pelvis=(0,0,-56),spine=(4,0,-70),head=(2,0,-10),grip=(-.40,-.44,1.02),blade=(-.05,-.10,-1.),fL=(.14,-.32,0,-20,0),fR=(-.14,.32,0,-74,0))
L2=P_(L1,root=(0,.05,-.045),pelvis=(-6,0,-52),spine=(-12,0,-58),head=(-20,0,-12),grip=LSW[0],blade=LSW[1])
def b_laugh(t,T=1.2):
    a=2*math.pi*t/T; d={k:np.array(v,float) for k,v in L2.items()}; h=abs(math.sin(2*a)); s=math.sin(a)
    d['spine'][0]+=11*s-6*h; d['spine'][1]+=4*math.sin(a+.8); d['head'][0]+=-12*s+13*h; d['root'][2]+=-.040*h; d['root'][1]+=.035*s; d['clav.R'][1]+=12*h; d['clav.L'][1]-=12*h
    d['freeL']=(1.,(BEL[0][0],BEL[0][1]-.02*h+.03*s*.5,BEL[0][2]-.02*h),BEL[1]); d['openL']=.45; d['spin']=LSW; return d,0.
LIN=C_([(0,B0,{}),(.30,L1,dict(spin=((-.42,-.44,1.02),(-.05,-.15,-1.)),freeL=(.5,BEL[0],BEL[1]),openL=.45)),(.52,P_(L2,spine=(-6,0,-70)),dict(spin=LSW,freeL=(1.,BEL[0],BEL[1]),openL=.45)),(.70,unflat(flat(b_laugh(0.)[0])),dict(spin=LSW,freeL=(1.,b_laugh(0.)[0]['freeL'][1],BEL[1]),openL=.45))])
BOSS={'idle':(IT,30,lambda t:(b_idle(t),0.)),'fwd':(BT,60,lambda t:b_step(t,1)),'a1':K_(SMASH),'hi':K_(SWEEP),'hit':K_([(0,B0),(.06,H1),(.20,H2),(.46,B0)]),'ex':K_(EXE),'kk':K_(KICK),'li':LIN,'la':(1.2,60,b_laugh)}
HITB={'ex':.935,'kk':.36,'a1':.68,'hi':.605}
# ---- everything else comes from the common moves, slower, and starts and ends in the boss's own guard
OFF=flat(B0)-flat(G0); FEET=np.concatenate([np.full(len(G0[k]),k in('fL','fR')) for k in KEYS])
def heavy(n,k):
    T,fps,f=CLIPS[n]
    def g(t):
        d,b=f(min(t/k,T)); v=flat(d); u=lambda q,s:float(np.sum((np.asarray(d[q],float)/(np.linalg.norm(d[q]) if q=='blade' else 1)-np.asarray(G0[q],float)/(np.linalg.norm(G0[q]) if q=='blade' else 1))**2))/s**2
        near=math.exp(-u('grip',.25)-u('blade',.6)-u('root',.15)); feet=math.exp(-u('root',.25)**2); d.update(unflat(v+OFF*np.where(FEET,feet,near))); return d,b
    if n in HITT: HITB[n]=HITT[n]*k
    return round(T*k*fps)/fps,fps,g
SLOW=dict(lo=1.35,ki=1.2,es=1.3,hb=1.2,cl=1.15,cr=1.2,crh=1.,cro=1.2,pi=1.,ph=1.,pb=1.1,po=1.1,die=1.2,gf=1.,sf=1.,hd=1.)
for n_,k_ in SLOW.items(): BOSS[n_]=heavy(n_,k_)
HH=P_(H1,spine=(-10,-7,-76),head=(-24,-12,-58)); HL=P_(B0,root=(0,.06,-.20),pelvis=(6,4,-46),spine=(24,5,-50),head=(12,4,-8),grip=(-.11,-.50,1.0),blade=(.0,-.45,.90),fL=(.15,-.34,.05,-10,14))
BOSS['hh']=K_([(0,B0),(.06,HH),(.22,H2),(.50,B0)]); BOSS['hl']=K_([(0,B0),(.07,HL),(.24,P_(HL,root=(0,.05,-.17),spine=(18,2,-52),fL=(.15,-.40,0,-10,0))),(.50,B0)])
# ---- nearly beaten: down on one knee, both hands on the planted sword; gets up, or loses their head there
NSW=((-.12,-.60,.905),(0,-.03,-1.))
N1=P_(B0,root=(0,.08,-.24),pelvis=(6,0,-40),spine=(26,4,-56),head=(20,4,-10),grip=(-.10,-.50,1.02),blade=(.05,-.70,.40),fL=(.15,-.42,0,-10,0),fR=(-.15,.46,.05,-44,30))
N2=P_(B0,root=(0,.02,-.45),pelvis=(12,0,-30),spine=(32,0,-34),head=(22,0,-8),grip=NSW[0],blade=NSW[1],fL=(.15,-.40,0,-10,0),fR=(-.14,.50,.11,-26,64),elbow_R=(-1,.2,-.4),elbow_L=(1,.2,-.4))
N3=P_(N2,root=(0,.03,-.47),spine=(39,0,-34),head=(30,0,-8))
def b_wait(t,T=1.4):
    a=2*math.pi*t/T; d={k:np.array(v,float) for k,v in N3.items()}; d['spine'][0]+=4*math.sin(a); d['head'][0]+=3*math.sin(a-.6)+3*math.sin(.6); d['root'][2]+=.006*math.sin(a); d['clav.R'][1]+=5*math.sin(a); d['clav.L'][1]-=5*math.sin(a); return d
BOSS.update(gd=K_([(0,B0),(.12,H1),(.34,N1),(.58,N2),(.70,N3)]),gw=(1.4,30,lambda t:(b_wait(t),0.)),gu=K_([(0,N3),(.14,P_(N3,spine=(44,0,-34),root=(0,.0,-.48))),(.44,P_(N1,grip=(-.12,-.56,1.0),blade=(-.02,-.40,.6))),(.80,B0)]))
NH=lambda p:P_(p,head=(0,0,0))
E1=P_(NH(N3),spine=(26,5,-40),root=(0,.05,-.45)); E2=P_(NH(N3),spine=(44,-3,-26),root=(0,-.02,-.50))
rl=lambda w:dict(freeR=(w,(-.36,-.50,.55),(1,.15,.1)),freeL=(w,(.34,-.52,.55),(-1,.15,.1)),openR=.4,openL=.4)
fr=lambda R,L,k:dict(freeR=(1.,R,(1,.15,.1)),freeL=(1.,L,(-1,.15,.1)),openR=k,openL=k)
BOSS['dec']=C_([(0,NH(N3),dict(spin=NSW)),(.08,E1,dict(spin=NSW)),(.50,P_(E1,spine=(30,2,-36)),dict(spin=NSW)),(.80,E2,dict(rl(.6),spin=((-.20,-.66,.80),(-.12,-.40,-.9)))),
 (1.02,P_(NH(B2),fL=(.15,-.02,.03,-4,30)),dict(fr((-.38,-.56,.40),(.34,-.62,.42),.5),spin=((-.36,-.70,.42),(-.12,-.85,-.5)))),(1.18,NH(B3),dict(fr((-.42,-.80,.10),(.38,-.88,.10),.7),spin=((-.44,-.70,.08),(-.12,-1.,-.03)),down=.35)),
 (1.34,NH(B4),dict(fr((-.46,-.82,.06),(.40,-.98,.06),.7),spin=SWF,down=1.)),(1.60,NH(B5),dict(fr((-.46,-.82,.06),(.40,-.98,.06),.6),spin=SWF,down=1.))])
gf0=CLIPS['gf'][2]
def b_gb(t): d,b=gf0(t); d['head']=(0,0,0); return d,b
BOSS['gb']=(.30,60,b_gb); BOSS['sb']=BOSS['sf']
BOSS['back']=(BT,60,lambda t:b_step(t,-1)); _,sm_=keyed(SMASH); BOSS['a1']=(.80,60,sm_); BOSS['a1r']=(.80,60,lambda t:sm_(min(t+.80,1.60)))
for k_ in('dec','gb'): BOSS[k_]=BOSS.pop(k_)  # computed after the knee, whose cloth they carry on
FREE=('gd','a1','pi','pb','die','dec','gf','gb','cr','lo','li'); LOOPS=('gw','idle','fwd','back','ph','crh','hd','la')
PREV={'gw':'gd','gu':'gw','la':'li','a1r':'a1','ph':'pi','pb':'ph','po':'ph','cl':'a1','crh':'cr','lo':'crh','cro':'crh','gf':'die','gb':'dec','dec':'gw'}
def b_run(C,names,every=1,out='fr'):
    sp=anim.Springs(C); meta={}; ends={}; part=int(os.environ.get('PART',0))
    for i in range(int(IT*60)*2): pose(C,spec(b_idle(i/60)))
    st0=({k:v.copy() for k,v in sp.p.items()},{k:v.copy() for k,v in sp.v.items()}); ref={n:v.copy() for n,v in sp.dir.items()}
    for n in [m for m in BOSS if m in names or m in [PREV.get(q) for q in names]]:
        T,fps,f=BOSS[n]; N=round(T*fps); sp.p={k:v.copy() for k,v in st0[0].items()}; sp.v={k:v.copy() for k,v in st0[1].items()}; sp.world=0.; dx=[]; sub=round(60/fps); loop=n in LOOPS; end=ends.get(PREV.get(n)); sp.p,sp.v=({k:v.copy() for k,v in q.items()} for q in (end or st0)); free=n in FREE
        if n in('fwd','back','hd'):
            for i in range(N): d,b=f(i/fps); sp.world=b; pose(C,spec(d))
            sp.shift(f(T)[1])
        neck=[]
        for i in range(N):
            for q in range(sub):
                t=(i+(q-sub+1)/sub)/fps; t=t%T if loop else max(t,0); d,b=f(t); sp.world=b; sp.blend=None if loop or free else (float(sm(np.array(t/T),.55,1.)),ref); pose(C,spec(d))
            dx.append(round((f((i+1)/fps)[1]-b)*PPM*math.cos(CAMYAW),3))
            if n=='dec' and hasattr(C,'neck'): neck.append([round(x) for x in look.project(C.G['neck02']@C.neck)])
            if n in names and i%every==part: anim.only(n); anim.shot(n,i,f,t,T)
        ends[n]=({k:v.copy() for k,v in sp.p.items()},{k:v.copy() for k,v in sp.v.items()})
        meta[n]=dict(fps=fps,n=N,dx=dx,hit=round(HITB[n]*fps) if n in HITB else None,**({'neck':neck} if neck else {}))
        if n in HITB: d=f(HITB[n])[0]; g=Vector(d['grip'])+Vector(d['blade']).normalized()*.75 if n not in('ki','kk','hb') else Vector(d['fR'][:3])+Vector((0,-.10,.06)) if n!='hb' else Vector((0,-.80,1.45)); meta[n]['pt']=[round(x) for x in look.project(g)]
    return dict(w=W_PX,h=H_PX,ppm=PPM,ground=round(look.project((0,0,0))[1]),cx=round(look.project((0,0,0))[0]),clips=meta)
W_PX,H_PX,PPM=foes.W_PX,foes.H_PX,foes.PPM
anim.run=b_run
