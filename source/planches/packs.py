# python packs.py WHO DIR [dev]: sheets of one fighter as WebP (.bin so that Godot leaves them alone) and its frame table.
# frame: [page, x, y, w, h, left, top], left and top from the point on the ground under the fighter, in sheet pixels
import json,sys,glob,os
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
who,D=sys.argv[1],sys.argv[2]; dev='dev' in sys.argv; V='../../godot/'
import numpy as np
if who=='troll':
    m=json.load(open(D+'/meta.json')); ox,oy=m['org']; need={k:c['n'] for k,c in m['clips'].items()}
else:
    BIG=who=='colosse'; r=json.load(open(V+('regles-colosse.json' if BIG else 'rules.json')))['clips']; ox,oy=(609,943) if BIG else (334,584); need={k:c['n'] for k,c in r.items() if k not in('v1o','v2o','v3o')}; need.update(hd=24,gf=18,gb=18,sf=1,sb=1)
    if who=='hero': need.update(kn=63,kl=48,kd=78)
have={}
for f in glob.glob(D+'/*.png'):
    k,i=os.path.basename(f)[:-4].rsplit('_',1); have.setdefault(k,{})[int(i)]=f
miss=[k for k in need if len(have.get(k,{}))<need[k]]; print('missing',{k:need[k]-len(have.get(k,{})) for k in miss}); assert dev or not miss
def crop(j):
    k,i=j; q=have.get(k) or have.get('idle') or next(iter(have.values())); f=q[min(q,key=lambda a:abs(a-i))]; im=Image.open(f).convert('RGBA'); who=='colosse' and k!='hd' and im.paste((0,0,0,0),(0,oy+60,im.width,im.height)); a=np.asarray(im)[...,3]>6; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; b=tuple(map(int,(xs[0],ys[0],xs[-1]+1,ys[-1]+1))) if len(xs) else (0,0,4,4)
    edge=[s for s,t in zip('LTRB',(b[0]==0,b[1]==0,b[2]==im.width,b[3]==im.height)) if t]; cx,cy=(im.width/2,im.height/2) if k=='hd' else (ox,oy)
    return im.crop(b),k,i,round(float(b[0]-cx),2),round(float(b[1]-cy),2),edge
J=[(k,i) for k,n in need.items() for i in range(n)]
with ThreadPoolExecutor(4) as X: L=list(X.map(crop,J))
cut=sorted({(k,''.join(e)) for _,k,_,_,_,e in L if e}); print('touch the border:',cut)
F={k:[None]*n for k,n in need.items()}; seen={}; W=4096; pages=[]; x=y=h=0; cur=Image.new('RGBA',(W,W)); a4=lambda v:-(-v//4)*4
L.sort(key=lambda q:-q[0].height)
for im,k,i,l,t,_ in L:
    key=im.tobytes()
    if key in seen and seen[key][3:5]==[im.width,im.height]: F[k][i]=seen[key][:5]+[l,t]; continue
    w,hh=a4(im.width+2),a4(im.height+2)
    if x+w>W: x=0; y+=h; h=0
    if y+hh>W: pages.append(cur); cur=Image.new('RGBA',(W,W)); x=y=h=0
    cur.paste(im,(x,y)); F[k][i]=[len(pages),x,y,im.width,im.height,l,t]; seen[key]=F[k][i]; x+=w; h=max(h,hh)
pages.append(cur.crop((0,0,W,y+h)))
for f in glob.glob(f'{V}sprites/{who}-*.bin'): os.remove(f)
def out(p): pages[p].save(f'{V}sprites/{who}-{p}.bin',format='WEBP',quality=86,alpha_quality=90,method=4)
with ThreadPoolExecutor(4) as X: list(X.map(out,range(len(pages))))
info=dict(pages=len(pages),frames=F)
if who=='troll':
    S=1.25; info['clips']={k:dict(n=c['n'],fps=c['fps'],dx=[round(v*S,3) for v in c['dx']],hand=[[round((a-ox)*S,1),round((b-oy)*S,1)] for a,b in c['hand']]) for k,c in m['clips'].items()}
    info['feet']=json.load(open('feet.json'))
else:
    for v in() if BIG else('v1','v2','v3'): F[v+'o']=F[v][::-1]
    if have.get('gf') and have.get('gb') and who in('hero','colosse'):
        ft={}
        for k,c in(('die','gf'),('dec','gb')):
            a=np.asarray(Image.open(have[c][max(have[c])]).convert('RGBA'))[...,3]>40; xs=np.where(a.any(0))[0]; X_=(xs[0]+30 if c=='gf' or BIG else xs[-1]-14); ys=np.where(a[:,X_])[0]; ft[k]=dict(x=round((X_-ox)*1.25),y=round((ys.mean()-oy)*1.25))
        if BIG: q=json.load(open(V+'regles-colosse.json')); q['feet']=ft; json.dump(q,open(V+'regles-colosse.json','w'),separators=(',',':'))
        else: json.dump(ft,open('feet.json','w'))
        print(ft)
json.dump(info,open(f'{V}sprites/{who}.json','w'),separators=(',',':')); n=len(glob.glob(f'{V}sprites/{who}-*.bin')); print(who,len(J),'frames',len(seen),'unique',n,'pages',round(sum(os.path.getsize(f) for f in glob.glob(f'{V}sprites/{who}-*.bin'))/1e6,1),'MB')
