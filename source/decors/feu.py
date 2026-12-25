"""python feu.py : three hand-drawn looking flames, looping sheets -> feu-a|b|c.png + feu.json. Foot of the flame at (ox,oy) from the cell's corner."""
import numpy as np,json
from PIL import Image
from scipy import ndimage as nd
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rng=np.random.default_rng(12); TB=rng.random((64,64,8))
def noise(x,y,py,s):
    """value noise, periodic in y every py cells"""
    i=np.floor(x).astype(int);j=np.floor(y).astype(int);f=x-i;g=y-j;f=f*f*(3-2*f);g=g*g*(3-2*g); T=lambda a,b:TB[a%64,(b%py)%64,s]
    return (T(i,j)*(1-f)+T(i+1,j)*f)*(1-g)+(T(i,j+1)*(1-f)+T(i+1,j+1)*f)*g
def heat(W,H,t,ss,licks,seed,rough,bw=52.,hh=200.):
    """t in 0..1. Sum of tongues that are born on the coals, climb, thin out and break away. >0 inside."""
    X,Y=np.meshgrid((np.arange(W*ss)+.5)/ss-W/2,H-16-(np.arange(H*ss)+.5)/ss); v=Y/hh
    # the air: everything leans and curls more as it climbs
    n1=noise(X/46+9,Y/62-4*t,4,0)-.5; n2=noise(X/21+3,Y/30-8*t,8,1)-.5; x=X+np.clip(v,0,1.4)*(46*n1+rough*26*n2)+4*np.sin(2*np.pi*t)*v
    g=np.random.default_rng(seed); F=np.full(X.shape,-9.)
    # bed: a low mound, always there
    F=np.maximum(F,1-(np.abs(x)/bw)**2.2-np.maximum(Y-4,0)/(hh*.22)-np.maximum(-Y,0)/9)
    for k in range(licks):
        ph=(t+(k+.35*g.random())/licks)%1; x0=bw*.72*(((k*.618+g.random()*.1)%1)*2-1); L=hh*g.uniform(.72,1.05)*(1-.55*(abs(x0)/bw)**1.5); w0=bw*g.uniform(.36,.52)
        top=L*(st(ph,0,.62)*.80+.38*ph); foot=L*.95*st(ph,.50,1.05)-6; life=1-st(ph,.72,1.); s=(Y-foot)/np.maximum(top-foot,1); c=x0*(1-.75*np.clip(v,0,1)); prof=np.where(s<.22,np.sqrt(np.clip(s/.22,0,1)),np.clip(1-(s-.22)/.78,0,1)**.85); w=w0*prof*life*(1-.35*st(ph,.4,.9)); F=np.maximum(F,np.where((s>0)&(s<1)&(w>.3),1-np.abs(x-c)/np.maximum(w,.3),-9))
    return F,X,Y,v
def shrink(im,k): return Image.fromarray(im).resize((im.shape[1]//k,im.shape[0]//k),Image.LANCZOS)
def paint(layers,shape):
    """flat colours over each other, alpha from the first"""
    o=np.zeros(shape+(4,),'f')
    for m,c in layers: o[m]=[*c,255]
    return o.astype('uint8')
def pre(o,k):
    # reduce with premultiplied alpha, so no dark fringe
    f=o.astype('f'); a=f[...,3:]/255; f[...,:3]*=a; r=np.stack([nd.zoom(f[...,i].reshape(o.shape[0]//k,k,o.shape[1]//k,k).mean((1,3)),1) for i in range(4)],-1); r[...,:3]/=np.maximum(r[...,3:]/255,1e-3); return Image.fromarray(np.clip(r,0,255).astype('uint8'),'RGBA')
hexc=lambda h:[int(h[i:i+2],16) for i in(0,2,4)]
W,H=200,272; J={}
def sheet(n,fr,cols,fps,**k):
    w,h=fr[0].size; s=Image.new('RGBA',(w*cols,h*-(-len(fr)//cols))); [s.paste(f,(i%cols*w,i//cols*h)) for i,f in enumerate(fr)]; s.save(f'feu-{n}.png'); J[n]=dict(n=len(fr),cols=cols,w=w,h=h,ox=W/2,oy=H-16,fps=fps,**k)
core=lambda F,X,Y,v,a,b:F-a-b*np.clip(v,0,1.2)
# a: comic ink. Few big tongues, flat colours, a brush line that swells below
fr=[]; S=4
for i in range(24):
    F,X,Y,v=heat(W,H,i/24,S,6,3,.8); F=nd.gaussian_filter(np.maximum(F,-.6),1.2*S/2); m=F>.06
    d=nd.distance_transform_edt(~m)/S; ink=(d<2.6+1.5*st(-v,-.7,0))
    fr.append(pre(paint([(ink,hexc('1c0806')),(m,hexc('c4260f')),(core(F,X,Y,v,.24,.22)>0,hexc('f0641a')),(core(F,X,Y,v,.40,.62)>0,hexc('ffb127')),(core(F,X,Y,v,.56,1.25)>0,hexc('fff0a0'))],F.shape),S))
sheet('a',fr,6,16)
# b: 16-bit arcade. Cells of 4 px, five colours, no smoothing
fr=[]; P=4
for i in range(16):
    F,X,Y,v=heat(W,H,i/16,1,7,5,1.0); q=lambda A:A.reshape(H//P,P,W//P,P).mean((1,3)); F=q(np.maximum(F,-.8)); v=q(v); dz=(np.indices(F.shape).sum(0)%2-.5)*.10; m=F>.05
    o=paint([(m,hexc('8c1010')),(core(F,0,0,v,.16,.10)+dz>0,hexc('d8300c')),(core(F,0,0,v,.28,.34)+dz>0,hexc('f87818')),(core(F,0,0,v,.42,.72)+dz>0,hexc('ffc038')),(core(F,0,0,v,.58,1.35)>0,hexc('fff8c0'))],F.shape); fr.append(Image.fromarray(o,'RGBA'))
W0,H0=W,H; sheet('b',fr,8,12,px=P); 
# c: modern action game. Sharp blades without outline, crimson edge to white heart
fr=[]
for i in range(32):
    F,X,Y,v=heat(W,H,i/32,S,8,21,.55,52,195); F=np.maximum(F,-.6); F=nd.gaussian_filter(F,.5*S)
    fr.append(pre(paint([(F>.04,hexc('4a0616')),(core(F,X,Y,v,.12,.06)>0,hexc('a80d1c')),(core(F,X,Y,v,.27,.22)>0,hexc('ee2a16')),(core(F,X,Y,v,.44,.62)>0,hexc('ff8a24')),(core(F,X,Y,v,.62,1.5)>0,hexc('ffe9a8'))],F.shape),S))
sheet('c',fr,8,24)
json.dump(J,open('feu.json','w'))
b=Image.new('RGBA',(200*6,272*3),(22,16,24,255))
for r,n in enumerate('abc'):
    s=Image.open(f'feu-{n}.png'); q=J[n]
    for k in range(6): i=k*(1 if n=='b' else 2); f=s.crop((i%q['cols']*q['w'],i//q['cols']*q['h'],(i%q['cols']+1)*q['w'],(i//q['cols']+1)*q['h'])).resize((200,272),0); b.alpha_composite(f,(k*200,r*272))
b.save('planche.png')
