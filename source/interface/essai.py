import json,numpy as np
from PIL import Image,ImageDraw,ImageFont
O='parts/'; I=lambda n:Image.open(O+n+'.png').convert('RGBA'); R=json.load(open(O+'reperes.json')); g0,g1,cy=R['gauge_x0'],R['gauge_x1'],R['axe_y']
def side(hp,late,name):
    b=Image.new('RGBA',(960,230)); p=I('plaque'); F=ImageFont.truetype('fonts/grenze-gotisch.ttf',34); w=int(F.getlength(name))+104
    n=Image.new('RGBA',(w,p.height)); n.paste(p.crop((0,0,40,p.height)),(0,0)); n.paste(p.crop((40,0,w-40,p.height)),(40,0)); n.paste(p.crop((p.width-40,0,p.width,p.height)),(w-40,0)); b.alpha_composite(n,(262,cy+25)); b.alpha_composite(I('epee'),tuple(R['origine_epee']))
    def bar(n,o,v):
        im=I(n); x=int(g0+(g1-g0)*v-o[0]); 
        if x>0: b.alpha_composite(im.crop((0,0,min(x,im.width),im.height)),tuple(o))
    bar('perte',R['origine_perte'],late); e=g0+(g1-g0)*hp; bar('sang',R['origine_sang'],hp-(8/(g1-g0) if e<g1-70 else 0))
    if 0<e-g0 and e<g1-70 and hp>0:
        z=min(1,np.interp(e,[g0,g0+34,g1-70,g1],[9,14.5,14.5,1])/14.5); c=I('sang-bout'); left=int(max(0,170-(e-g0-3))); c=c.crop((left,0,c.width,c.height)); c=c.resize((c.width,max(1,int(c.height*z)))); b.alpha_composite(c,(int(e-170+left),int(cy-20*z)))
    return b,w
out=Image.new('RGB',(1920,1080))
D='grenze-gotisch'
def txt(b,t,size,x,y,a): ImageDraw.Draw(b).text((x,y),t,font=ImageFont.truetype('fonts/grenze-gotisch.ttf',size),fill=(250,235,201),anchor=a,stroke_width=3,stroke_fill=(18,12,9))
for i,(p,u,v) in enumerate((('foret',1,.97),('neige',.6,.12),('trone',.03,0))):
    b=Image.open(f'bg/{p}.png').convert('RGBA')
    l,w=side(u,u,'Le Héros'); b.alpha_composite(l,(0,0)); r,w2=side(v,min(v+.1,1),'Le Prêtre Guerrier'); b.alpha_composite(r.transpose(0),(960,0)); b.alpha_composite(I('bouclier'),(880,4)); txt(b,'Le Héros',34,262+58,154,'ls'); txt(b,'Le Prêtre Guerrier',34,1920-262-58,154,'rs'); txt(b,'Combat',21,960,52,'mm');txt(b,'5',58,960,85,'mm');txt(b,'sur 10',20,960,120,'mm'); out.paste(b.crop((0,0,1920,200)).convert('RGB'),(0,200*i))
b=Image.open(O+'fond-titre.webp').convert('RGBA'); b.alpha_composite(I('titre'),(0,0))
for j,t in enumerate(['Tournoi','Combat libre','Tous les coups','Options','Quitter']): b.alpha_composite(I('bouton-choisi' if j==1 else 'bouton'),(1132,540+90*j)); txt(b,t,39,1390,583+90*j,'mm')
out.paste(b.convert('RGB').resize((853,480)),(0,600)); out.save('c.png')
