"""Images séparées de l'habillage Acier, à l'échelle 1920x1080 ; puis essai d'assemblage comme dans le jeu."""
import json,inspect,sys
import hud,title
from hud import *
from title import *
O='parts/'; LONG=lambda k:None
def cut(s,name,pad=0):
    im=s.image(); b=im.getbbox(); im.crop(b).save(O+name+'.png'); return b[:2]
pos={}
im=Image.open(P+'page/epee2a.webp').convert('RGBA'); k=.52; a,b=560,1040; w2=int((b-a)*1.54); L_=Image.new('RGBA',(im.width-(b-a)+w2,330)); L_.paste(im.crop((0,0,a,330)),(0,0)); L_.paste(im.crop((a,0,b,330)).resize((w2,330),Image.LANCZOS),(a,0)); L_.paste(im.crop((b,0,im.width,330)),(a+w2,0)); q=L_.resize((int(L_.width*k*2),int(330*k*2)),Image.LANCZOS)
x0,cy=26,88; g0,g1=x0+478*k,x0+(im.width+w2-(b-a)-95)*k
hh=lambda U:np.interp(U,[g0,g0+34,g1-70,g1],[9,14.5,14.5,1])
s=Sheet(960,230,2); Y,X=s.xy(); s.paste(q,x0,cy-165*k); ch=(np.abs(Y-cy)<hh(X))&(X>g0)&(X<g1); s.put(ch,-np.minimum(s.dist(ch),4),'dark',ink=1.2,shadow=None); pos['epee']=cut(s,'epee')
s=Sheet(960,230,2); m=(np.abs(Y-cy)<hh(X)-1.5)&(X>g0+2)&(X<g1-4); blood(s,m,0,0); pos['sang']=cut(s,'sang')
s=Sheet(960,230,2); s.put(m,3,'ivory',ink=.8,shadow=None,grain=.3); pos['perte']=cut(s,'perte')
# bout du sang : repère e à x=300 ; les 170 px de gauche recouvrent la jauge
s=Sheet(400,230,2); Y,X=s.xy(); e=300; rag=5*np.sin(Y*.55)+4*np.sin(Y*.23+2); m=(np.abs(Y-cy)<13)&(X>60)&(X<e+rag)
for dx,l,r in((-26,34,3.6),(-64,25,2.8),(-150,29,3.2)): c=e+dx; m|=(np.abs(X-c)<r*(1-.25*np.cos((Y-cy)*.2)))&(Y>cy)&(Y<cy+l)|((X-c)**2+(Y-cy-l)**2<(r*1.45)**2)
blood(s,m,0,0); r=s.image(); r.crop((e-170,cy-20,e+16,cy+46)).save(O+'sang-bout.png')
s=Sheet(560,120,2); Y,X=s.xy(); m=torn(s,20,20,540,65,3,3); d=s.dist(m); s.put(m,np.minimum(d,5),'leather',t=.5*(1-st(d,2,7))); rivet(s,36,44,5); rivet(s,524,44,5); cut(s,'plaque')
s=Sheet(200,200,2); Y,X=s.xy(); cx=cy2=100; R=70; m=s.disc(cx,cy2,R); s.put(m,np.minimum(s.dist(m),10)*1.1,'iron',hammer=2); m=s.disc(cx,cy2,R-13); pl=np.abs(((X-cx)/19+.5)%1-.5)*2; s.put(m,-6+2.2*np.minimum(1,(1-pl)*7),'wood',t=st(pl,.86,.98),shadow=None,ink=1.4)
for j in range(12): t=j*np.pi/6+.26; rivet(s,cx+(R-6.5)*np.cos(t),cy2+(R-6.5)*np.sin(t),3.6,'steel')
s.image().crop((20,20,190,190)).save(O+'bouclier.png')
# écran de titre : fond avec le héros, titre avec l'épée, boutons vides
src=inspect.getsource(title.t_acier).replace("b.alpha_composite(s.image()); b.alpha_composite(menu('acier'),(1080,520)); version(b,'grenze-gotisch'); return b","return b,s.image()")
exec(src); B,T=t_acier(); B.convert('RGB').save(O+'fond-titre.webp',quality=90); T.save(O+'titre.png')
title.letter=lambda *a,**k:None; M=menu('acier')
for n,y in(('bouton-choisi',62),('bouton',152)): M.crop((52,y-42,572,y+48)).save(O+n+'.png')
json.dump(dict(origine_epee=pos['epee'],origine_sang=pos['sang'],origine_perte=pos['perte'],axe_y=cy,gauge_x0=g0,gauge_x1=g1),open(O+'reperes.json','w'),indent=1); print(open(O+'reperes.json').read())
