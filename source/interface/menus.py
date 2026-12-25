"""Proposition d'ornements pour les menus, style Acier, à l'échelle 1920x1080. python menus.py tournoi|options|defaite"""
import sys
from functools import lru_cache
from title import *
CR=(250,235,201); G=(236,176,84); DIM=(150,132,112)
fnt=lru_cache(None)(lambda n,z:ImageFont.truetype(F%n,z))
def txt(b,t,z,x,y,a='mm',c=CR,f='texte',o=2): ImageDraw.Draw(b).text((x,y),t,font=fnt(f,z),fill=c,anchor=a,stroke_width=o,stroke_fill=(18,12,9))
@lru_cache(None)
def plate(w,h,kind):
    """bouton : plaque de fer ; choisi : rouge sang, liseré d'acier et deux pointes d'épée"""
    M=46; s=Sheet(w+2*M,h+36,2); Y,X=s.xy(); x0,x1,y0,y1=M,M+w,16,16+h; c=(y0+y1)/2; k=min(h*.36,16)
    if kind=='on':
        for g,x in((-1,x0),(1,x1)):
            m=s.poly([(x+g*36,c),(x+g*14,c-h*.27),(x-g*10,c-h*.27),(x-g*10,c+h*.27),(x+g*14,c+h*.27)]); d=np.abs(Y-c); s.put(m,np.clip(h*.27-d,0,None)*.9,'steel',tone=1.25,ink=1.6)
    m=s.poly([(x0+k,y0),(x1-k,y0),(x1,y0+k),(x1,y1-k),(x1-k,y1),(x0+k,y1),(x0,y1-k),(x0,y0+k)]); d=s.dist(m); s.put(m,np.minimum(d,5)*1.2,'steel' if kind=='on' else 'iron',hammer=2,tone=1.1 if kind=='on' else .9 if kind=='off' else 1.25)
    s.put(d>5,-np.minimum(np.maximum(d-5,0),3),'blood' if kind=='on' else 'dark',t=.30,ink=1,shadow=None,tone=.85 if kind=='on' else .9 if kind=='off' else 1.5)
    if h>50:
        for x in(x0+15,x1-15): rivet(s,x,c,4,'steel')
    return s.image(),M
def button(b,x,y,w,h,t,z,kind='',align='mm'):
    im,M=plate(int(w),int(h),kind); b.alpha_composite(im,(int(x-M),int(y-16))); txt(b,t,z,x+w/2,y+h/2,c=(255,247,226) if kind=='on' else DIM if kind=='off' else CR,o=3 if kind=='on' else 2)
def frame(x,y,w,h,crest=None,cw=330):
    """fenêtre : cuir sombre, cadre de fer riveté, coins en lames, écusson portant le titre"""
    s=Sheet(1920,1080,1.5); Y,X=s.xy(); x1,y1=x+w,y+h
    out=s.poly([(x,y),(x1,y),(x1,y1),(x,y1)]); d=s.dist(out); s.put(out,np.minimum(d,9)*1.0,'iron',hammer=2.2,shadow=(8,14,14,.75),tone=1.1)
    ins=d>17; e=np.clip(d-17,0,200); s.put(ins,-np.minimum(e,5),'leather',t=.55+.25*(1-st(e,4,60)),shadow=None,ink=1.6,tone=.36,grain=.8)
    s.paint((e>9)&(e<11),(.42,.25,.12),.55,.3)
    n=int(w//150); 
    for i in range(1,n):
        for yy in(y+8.5,y1-8.5): rivet(s,x+w*i/n,yy,4,'steel')
    for i in range(1,int(h//140)):
        for xx in(x+8.5,x1-8.5): rivet(s,xx,y+h*i/int(h//140),4,'steel')
    # coins : équerres d'acier à pointe
    for cx,g in((x,1),(x1,-1)):
        for cy,q in((y,1),(y1,-1)):
            T=lambda P:[(cx+g*a,cy+q*c) for a,c in P]
            m=s.poly(T([(-20,-20),(0,-9),(52,-8),(104,8),(56,20),(38,24),(27,38),(22,56),(8,104),(-8,52),(-9,0)])); s.put(m,np.minimum(s.dist(m),12)*1.15,'steel',tone=1.02,t=.05,grain=.6); rivet(s,cx+g*11,cy+q*11,7,'bronze')
    if crest:
        c=x+w/2; yy=y+6
        for g in(-1,1): # deux lames partent de l'écusson
            L_=min(w/2-150,cw/2+230); m=s.poly([(c+g*cw*.4,yy-13),(c+g*(L_-46),yy-10),(c+g*L_,yy),(c+g*(L_-46),yy+10),(c+g*cw*.4,yy+13)]); s.put(m,np.clip(13-np.abs(Y-yy),0,None)*.75,'steel',tone=1.05,ink=2)
            fu=(np.abs(Y-yy)<2.4)&(np.abs(X-c-g*(cw*.4+L_-70)/2)<(L_-70-cw*.4)/2); s.put(fu,-2,'dark',ink=.6,shadow=None,tone=3)
        m=s.poly([(c-cw/2-26,yy),(c-cw/2,yy-40),(c+cw/2,yy-40),(c+cw/2+26,yy),(c+cw/2,yy+40),(c-cw/2,yy+40)]); dd=s.dist(m); s.put(m,np.minimum(dd,7)*1.3,'steel',hammer=2,tone=.95,ink=2.2,shadow=(4,8,7,.7)); s.put(dd>8,-np.minimum(np.maximum(dd-8,0),4),'dark',shadow=None,ink=1.2,tone=1.3)
        for g in(-1,1): rivet(s,c+g*(cw/2+3),yy,6,'bronze')
        t=s.text(crest,F%'new-rocker',50,c,yy+1,stroke=.6); s.put(t,np.minimum(s.dist(t),7)*1.5,'steel',tone=1.35,ink=2.2,grain=.4,t=-.3,shadow=None)
    return s.image()
def base(title_too):
    b=backdrop('neige',.72,3.5)
    if title_too: t=Image.open('parts/titre.png'); t=t.resize((int(1920*.70),int(t.height*.70)),Image.LANCZOS); b.alpha_composite(t,(288,-4))
    return b
def ver(b): txt(b,'Version 2.1',23,1894,1041,'rs',c=(220,204,173))
def rule(b,x0,x1,y):
    D=ImageDraw.Draw(b); D.line((x0,y,x1,y),fill=(92,60,34),width=2); c=(x0+x1)/2; D.polygon([(c-12,y),(c,y-6),(c+12,y),(c,y+6)],fill=(190,140,66),outline=(18,12,9))
def tournoi():
    b=base(True); x,y,w,h=360,400,1200,600; b.alpha_composite(frame(x,y,w,h,'Tournoi',300))
    txt(b,'Battez chaque adversaire pour affronter le suivant. La partie est enregistrée après chaque victoire.',26,960,y+78)
    for i,(t,e) in enumerate((('Partie 1 : Le Prêtre Guerrier, combat 5 sur 10 (moyen)',1),('Partie 2 : Le Pirate, combat 2 sur 10 (facile)',1),('Partie 3 : nouvelle partie',0))):
        yy=y+118+i*96; button(b,x+72,yy,760 if e else 1056,72,t,33,'on' if i==0 else '')
        if e: button(b,x+888,yy,240,72,'Effacer',31)
    rule(b,x+90,x+w-90,y+424)
    button(b,x+250,y+462,440,64,'Nouvelle partie : facile',30); button(b,x+734,y+462,216,64,'Retour',30)
    ver(b); return b
def options():
    b=base(False); x,y,w,h=170,62,1580,972; b.alpha_composite(frame(x,y,w,h,'Options',300))
    for i,t in enumerate(('Sang : oui','Musique : 80 %','Effets : 100 %','Écran : plein')): button(b,x+66+i*368,y+66,344,58,t,30)
    rule(b,x+80,x+w-80,y+150)
    cx=[x+440+i*366 for i in range(3)]
    for c,t in zip(cx,('Clavier joueur 1','Clavier joueur 2','Les deux manettes')): txt(b,t,30,c+162,y+182,c=G)
    K=(('Gauche','Q','Gauche','Croix gauche'),('Droite','D','Droite','Croix droite'),('Sauter','Z','Haut','Croix haut'),('Se baisser','S','Bas','Croix bas'),('Frapper','Espace','Entrée','X'),('Parer','J','Ctrl','RB'),('Coup de pied','K','M','B'),('Roulade','L','Retour arrière','A'))
    for j,r in enumerate(K):
        yy=y+208+j*62; txt(b,r[0],31,x+130,yy+25,'lm')
        for i in range(3): button(b,cx[i],yy,324,50,r[i+1],28,'on' if (j,i)==(4,2) else '')
    txt(b,'Choisissez une commande, puis appuyez sur la nouvelle touche ou le nouveau bouton.',26,960,y+728); txt(b,'Les coups spéciaux combinent ces commandes (garde tournoyante : maintenir Parer). Tous sont dans « Tous les coups ».',25,960,y+764,c=(214,196,164))
    rule(b,x+80,x+w-80,y+800)
    for t,q,ww in(('Rétablir les commandes',x+230,420),('Tous les coups',x+700,340),('Retour',x+1090,260)): button(b,q,y+832,ww,64,t,30)
    ver(b); return b
def defaite():
    b=Image.open('bg/defaite.png').convert('RGB'); a=np.asarray(b).astype('f')/255*.62; b=Image.fromarray((a*255).astype('uint8')).convert('RGBA'); x,y,w,h=490,330,940,480; b.alpha_composite(frame(x,y,w,h))
    # portrait du vainqueur dans un bouclier
    s=Sheet(520,300,2); Y,X=s.xy(); cx,cy,R=260,150,112
    for g in(-1,1):
        m=s.poly([(cx,cy+30),(cx+g*170,cy+18),(cx+g*245,cy+34),(cx+g*170,cy+50),(cx,cy+58)]); s.put(m,np.clip(18-np.abs(Y-cy-34),0,None)*.7,'steel',ink=2)
    portrait(s,'page-col/barbare-buste',cx,cy,R-12,True,.36,-22,-96); d=np.hypot(X-cx,Y-cy); m=np.abs(d-(R-6))<14; s.put(m,np.sqrt(np.clip(196-(d-(R-6))**2,0,None))*.8,'iron',hammer=2,tone=1.3,ink=2.2)
    for j in range(16): t=j*np.pi/8+.2; rivet(s,cx+(R-6)*np.cos(t),cy+(R-6)*np.sin(t),4.4,'steel')
    b.alpha_composite(s.image(),(700,y-172))
    s=Sheet(940,110,2); t=s.text('Le Barbare vous a vaincu',F%'new-rocker',58,470,54,stroke=.6); s.put(t,np.minimum(s.dist(t),8)*1.5,'steel',tone=1.35,t=-.3,grain=.4,ink=3); b.alpha_composite(s.image(),(490,y+100))
    button(b,x+200,y+212,540,76,'Recommencer',37,'on'); button(b,x+200,y+308,540,76,'Abandonner',37)
    txt(b,'Votre partie est enregistrée : vous pourrez la reprendre plus tard.',25,960,y+426); return b
if __name__=='__main__': globals()[sys.argv[1]]().convert('RGB').save(f'menu-{sys.argv[1]}.png')
