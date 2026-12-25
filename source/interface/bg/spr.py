import json,sys
from PIL import Image
S='../../godot/sprites/'
want={'hero':[('die',107),('idle',5),('a1',13),('hi',18),('sc',30),('wh',8),('es',16),('a2',10)],'bandit':[('idle',10),('pb',6),('hit',8)],'barbare':[('v1h',10),('idle',10),('pb',6),('hit',8)],'pretre':[('idle',10),('pb',6)],'gladiateur':[('idle',10),('pb',6),('a1',8)],'noble':[('idle',10),('pb',6),('a1',8)]}
out={};cache={}
for w,L in want.items():
    j=json.load(open(S+w+'.json'))['frames']
    for c,i in L:
        p,x,y,ww,h,ox,oy=[*map(float,j[c][i])]
        k=(w,int(p))
        if k not in cache: cache[k]=Image.open(S+f'{w}-{int(p)}.bin').convert('RGBA')
        n=f'{w}-{c}'; cache[k].crop((int(x),int(y),int(x+ww),int(y+h))).save(f'bg/site/{n}.png'); out[n]=[ox,oy,ww,h]
        if len(cache)>3: cache.pop(next(iter(cache)))
json.dump(out,open('bg/site/spr.json','w'))
W=1500;im=Image.new('RGB',(W,1300),'#889');x=y=0
for n in out:
    a=Image.open(f'bg/site/{n}.png'); a=a.resize((a.width//2,a.height//2))
    if x+a.width>W: x=0;y+=300
    im.paste(a,(x,y),a); x+=a.width+10
im.save('bg/sheet.png')
