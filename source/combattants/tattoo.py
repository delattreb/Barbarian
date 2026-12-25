"""Original tribal line art, drawn as masks (white = ink). u to the right, v up."""
import math,numpy as np
from PIL import Image,ImageDraw,ImageFilter
S=1400
class Art:
    def __init__(s,ratio): s.w,s.h=S,int(S*ratio); s.im=Image.new('L',(s.w,s.h)); s.d=ImageDraw.Draw(s.im)
    def P(s,p): return p[0]*s.w,s.h-p[1]*s.w      # units of the width, origin bottom left
    def stroke(s,pts,w,taper=(1,1),fill=255):
        """w: max width; taper: 1 pointed end, 0 blunt, for each end"""
        p=np.array(pts,float); d=np.gradient(p,axis=0); d/=np.maximum(np.linalg.norm(d,axis=1,keepdims=True),1e-9); n=np.stack([-d[:,1],d[:,0]],1); t=np.linspace(0,1,len(p)); k=np.ones(len(p))
        if taper[0]: k*=np.minimum(1,t/.45)**.8
        if taper[1]: k*=np.minimum(1,(1-t)/.45)**.8
        a=p+n*(w/2*k)[:,None]; b=p-n*(w/2*k)[:,None]; s.d.polygon([s.P(q) for q in np.vstack([a,b[::-1]])],fill=fill)
    def arc(s,c,r,a0,a1,w,taper=(1,1),r1=None,fill=255): a=np.radians(np.linspace(a0,a1,90)); R=np.linspace(r,r if r1 is None else r1,90); s.stroke(np.stack([c[0]+R*np.cos(a),c[1]+R*np.sin(a)],1),w,taper,fill)
    def dot(s,c,r,fill=255): x,y=s.P(c); r*=s.w; s.d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
    def curve(s,ctrl,w,taper=(1,1)):
        c=np.array(ctrl,float); t=np.linspace(0,1,80)[:,None]; q=[c]
        n=len(c)-1; s.stroke(sum(math.comb(n,i)*(1-t)**(n-i)*t**i*c[i] for i in range(n+1)),w,taper)
    def medal(s,c,r,g=0):
        s.dot(c,r*.17); 
        for k in range(8): a=g+k*45; q=math.radians(a); s.stroke([(c[0]+math.cos(q)*r*x,c[1]+math.sin(q)*r*x) for x in np.linspace(.22,.44,12)],r*.13,(0,1))
        s.arc(c,r*.56,0,360,r*.09,(0,0))
        for k in range(3): s.arc(c,r*.76,g+k*120+8,g+k*120+112,r*.15,(1,1))
        for k in range(2): s.arc(c,r*.99,g+k*180+6,g+k*180+172,r*.13,(1,1))
    def spiral(s,c,r,g=0,sg=1,turns=2.2,w=.2): s.arc(c,r*.10,g,g+sg*360*turns,r*w,(0,1),r1=r)
    def save(s,f): s.im.filter(ImageFilter.GaussianBlur(1.2)).save(f); return s.im
def arm(f,sg):
    # u: turn around the arm (0.5 = outer side), v: 1.0 at the top of the shoulder
    A=Art(1.0); X=lambda x:.5+sg*(x-.5); m=lambda *p:[(X(a),b) for a,b in p]
    A.medal((X(.5),.70),.150,20)
    for d,w in((.185,.026),(.222,.020)):
        A.arc((X(.5),.70),d,-60,75,w); A.arc((X(.5),.70),d,115,250,w)
    for x0,k in((.74,1),(.26,-1)):
        A.curve(m((x0,.93),(x0+k*.09,.80),(x0+k*.09,.66),(x0-k*.01,.50)),.036); A.curve(m((x0+k*.07,.90),(x0+k*.17,.74),(x0+k*.10,.58),(x0+k*.05,.48)),.024)
        A.curve(m((x0+k*.02,.78),(x0+k*.07,.74),(x0+k*.02,.66)),.026)
    A.spiral((X(.46),.355),.105,200,1,2.3,.19)
    A.arc((X(.46),.355),.142,-150,95,.022); A.spiral((X(.70),.385),.062,20,-1,1.9,.22); A.spiral((X(.235),.385),.060,160,1,1.9,.22)
    A.curve(m((.60,.46),(.66,.30),(.56,.20),(.40,.20)),.034); A.curve(m((.33,.48),(.27,.32),(.33,.22),(.42,.235)),.028)
    A.curve(m((.80,.33),(.74,.22),(.62,.22),(.56,.255)),.028); A.curve(m((.16,.33),(.20,.22),(.28,.20),(.34,.24)),.026)
    for i in range(9): u=.10+i*.1; A.stroke([(X(u-.045),.145),(X(u),.185),(X(u+.045),.145)],.020,(0,0))
    A.stroke([(.03,.118),(.97,.118)],.020,(0,0)); A.stroke([(.03,.082),(.97,.082)],.011,(0,0)); return A.save(f)
def chest(f):
    # u: 0 breastbone .. 1 armpit, v: 0 waist .. 1.9 collarbone
    A=Art(1.9)
    A.spiral((.60,1.42),.20,40,1,2.2,.17); A.arc((.60,1.42),.265,-160,60,.050); A.arc((.60,1.42),.335,-140,20,.036)
    A.curve([(.95,1.75),(.60,1.88),(.34,1.72),(.20,1.50)],.075); A.curve([(.30,1.36),(.16,1.42),(.10,1.58)],.050); A.curve([(.36,1.22),(.22,1.20),(.12,1.28)],.045)
    A.curve([(.92,1.18),(.66,1.02),(.44,1.10),(.30,.98)],.070); A.curve([(.60,1.02),(.46,.94),(.34,.86)],.048)
    A.spiral((.70,.70),.19,120,-1,2.2,.18); A.arc((.70,.70),.255,60,290,.048); A.curve([(.44,.66),(.34,.56),(.30,.40)],.05); A.curve([(.56,.44),(.62,.26),(.84,.28),(.98,.10)],.070); A.curve([(.50,.36),(.52,.18),(.68,.10)],.045)
    return A.save(f)
def thigh(f):
    A=Art(1.15)
    A.spiral((.50,.62),.105,-60,1,2.0,.20); A.arc((.50,.62),.145,20,250,.030)
    A.curve([(.52,.76),(.60,.86),(.52,.98),(.40,1.10)],.050); A.curve([(.60,.76),(.72,.86),(.70,.98),(.78,1.08)],.040); A.curve([(.47,.80),(.38,.84),(.28,.96)],.036); A.curve([(.66,.92),(.60,.98),(.62,1.08)],.026)
    A.curve([(.62,.50),(.72,.38),(.58,.28),(.46,.10)],.052); A.curve([(.44,.47),(.34,.38),(.44,.28),(.36,.16)],.042); A.spiral((.56,.385),.045,100,-1,1.5,.26); A.curve([(.66,.30),(.72,.22),(.66,.12)],.03); A.curve([(.36,.60),(.26,.56),(.20,.66)],.032)
    return A.save(f)
def draw_all(): arm('tR.png',1); arm('tL.png',-1); chest('tC.png'); thigh('tT.png')
if __name__=='__main__':
    draw_all(); I=[Image.open(f) for f in('tR.png','tC.png','tT.png')]; w=Image.new('L',(1500,960))
    for i,m in enumerate(I): m=m.resize((490,int(490*m.height/m.width))); w.paste(m,(i*500,0))
    w.save('tat.png')
