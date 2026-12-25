"""python pack.py DECOR   (images of a decor are read in out/ for foret, out-DECOR/ otherwise)"""
import json,os,sys,numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
what=sys.argv[1]; D=f'site/{what}/'; O='out/' if what=='foret' else f'out-{what}/'; os.makedirs(D,exist_ok=True); J={}
def sheet(name,ims,cols,q=84,dx=0,dy=0):
    bb=[i.getbbox() for i in ims];x0=min(b[0] for b in bb);y0=min(b[1] for b in bb);x1=max(b[2] for b in bb);y1=max(b[3] for b in bb);w,h=x1-x0,y1-y0
    s=Image.new('RGBA',(w*cols,h*-(-len(ims)//cols)))
    for k,i in enumerate(ims): s.paste(i.crop((x0,y0,x1,y1)),(k%cols*w,k//cols*h))
    s.save(D+name+'.webp',quality=q,method=4); J[name]=dict(n=len(ims),cols=cols,w=w,h=h,ox=x0+dx,oy=y0+dy); print(name,s.size,os.path.getsize(D+name+'.webp')//1024)
if what=='arene':
    # darker than the temple: light only pools around the torches and on the fighting ground
    _open=Image.open
    def dim(im,f): v=np.asarray(im.convert('RGBA')).astype('f'); v[...,:3]*=f; return Image.fromarray(v.clip(0,255).astype('uint8'),'RGBA')
    ys,xs=np.mgrid[0:1480,0:2740]; xs=xs-90.;ys=ys-483.; m=.40+.52*sum(np.exp(-((xs-x)/330)**2-((ys+100)/300)**2) for x in(853,1280,1707))+.24*np.exp(-((xs-1280)/760)**2-((ys-800)/150)**2); m=np.clip(m,0,1)[...,None]*np.array([1,.97,1.04])
    def opened(p):
        im=_open(p); n=os.path.basename(p); return dim(im,m) if n=='mid.png' else dim(im,.60) if n=='front.png' or n[:4]=='fern' else dim(im,.80) if n[:3]=='pub' else dim(im,.88)
    Image.open=opened
if what=='trone':
    # the darkest place: light only around the braziers, the red windows and the fighting ground
    _open=Image.open
    def dim(im,f): v=np.asarray(im.convert('RGBA')).astype('f'); v[...,:3]*=f; return Image.fromarray(v.clip(0,255).astype('uint8'),'RGBA')
    ys,xs=np.mgrid[0:1480,0:2740]; xs=xs-90.;ys=ys-483.; G=lambda x,y,a,b:np.exp(-((xs-x)/a)**2-((ys-y)/b)**2); L=json.load(open(O+'feux.json')); warm=sum(G(x,y-20,250 if k<2 else 210,270) for k,(x,y,_) in enumerate(L)); heads=sum(G(x,y,230,130) for x,y in((720,250),(1840,250))); m=np.array([.155,.170,.255])+G(1551,190,45,150)[...,None]*.35+warm[...,None]*np.array([.50,.41,.34])+heads[...,None]*np.array([.44,.44,.47])+(G(1280,-60,430,330)[...,None]*np.array([.44,.32,.32]))+G(1280,800,820,130)[...,None]*np.array([.22,.21,.25]); m=np.clip(m,0,1)
    def opened(p):
        im=_open(p); n=os.path.basename(p); return dim(im,m) if n=='mid.png' else dim(im,np.array([.36,.37,.46])) if n=='front.png' else dim(im,np.array([.52,.52,.58])) if n[:4]=='fern' else dim(im,.80)
    Image.open=opened
# offsets become stage positions: trunks, snakes and ferns were drawn on a 1600 px stage, the right side moves by 960
N=len([f for f in os.listdir(O) if f.startswith('snL')])
sheet('serpentL',[Image.open(f'{O}snL{i:02}.png') for i in range(N)],8,84,-90,-20); sheet('serpentR',[Image.open(f'{O}snR{i:02}.png') for i in range(N)],8,84,1220-90+960,-20)
for i in range(4): sheet(f'plante{i}',[Image.open(f'{O}fern{i}.png')],1,88,-90+960*(i%2),-20)
im=np.asarray(Image.open(O+'front.png')).copy(); im[...,3]=(im[...,3]*np.clip((838+483-np.arange(1480))/45,0,1)[:,None]).astype('uint8'); im=Image.fromarray(im)
for n,x,d in(('troncL',0,0),('troncR',890,960)):
    k=Image.new('RGBA',im.size); c=im.crop((x,0,x+890,1480)); k.paste(c,(x,0)); sheet(n,[k],1,90,-90+d,-483)
for i in(0,1):
    if os.path.exists(f'{O}pub{i}.json'): sheet(f'public{i}',[Image.open(f'{O}pub{i}_{f:02}.png') for f in range(25)],5,88,*json.load(open(f'{O}pub{i}.json')))
if os.path.exists(O+'feux.json'): J['feux']=json.load(open(O+'feux.json'))
for n in [n for n in('far','mid') if os.path.exists(f'{O}{n}.png')]: Image.open(f'{O}{n}.png').save(f'{D}{n}.webp',quality=88,method=5)
g=np.random.default_rng(2);H,W=260,1600;f=sum(gaussian_filter(g.normal(size=(H,W)),(s*.45,s*1.6),mode=('constant','wrap'))*s*k for s,k in((70,1),(32,.55),(14,.25)));f=(f-f.min())/(f.max()-f.min());f=np.clip((f-.38)/.45,0,1)*np.sin(np.linspace(0,np.pi,H))[:,None]**1.3
Image.fromarray(np.dstack([np.full((H,W,3),{'foret':[232,232,205],'neige':[196,212,232],'temple':[150,92,96],'arene':[70,76,120],'trone':[92,40,52]}[what]),f*255]).astype('uint8'),'RGBA').save(D+'brume.webp',quality=80)
json.dump(J,open(D+'data.json','w'),separators=(',',':'))
