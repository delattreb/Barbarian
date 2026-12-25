"""Menus restants et images séparées pour le jeu. python menus2.py images|portraits|phrases|apercu NOM"""
import re,json
from menus import *
WIN=dict(tournoi=(360,400,1200,600,'Tournoi',300),options=(170,62,1580,972,'Options',300),libre=(480,430,960,530,'Combat libre',380),duo=(420,410,1080,600,'Deux joueurs',400),coups=(30,46,1860,1012,'Tous les coups',420),pause=(640,190,640,730,'Pause',260),defaite=(490,330,940,480,None,0))
BUST=dict(colosse=('page-colosse/colosse-buste',True,.29,4,-98,'Le Colosse'),hero=('page/bustea',False,.345,-3,-88,'Le Héros'),bandit=('page-clairiere/bandit-buste',True,.36,2,-92,'Le Bandit'),pirate=('page-clairiere/pirate-buste',True,.36,-12,-92,'Le Pirate'),barbare=('page-col/barbare-buste',True,.36,-22,-96,'Le Barbare'),berserker=('page-col/berserker-buste',True,.36,-16,-96,'Le Berserker'),pretre=('page-temple/pretre-buste',True,.36,-18,-108,'Le Prêtre Guerrier'),sicaire=('page-temple/sicaire-buste',True,.36,-10,-96,'Le Sicaire'),gladiateur=('page-arene/gladiateur-buste',True,.31,-8,-68,'Le Gladiateur'),legionnaire=('page-arene/legionnaire-buste',True,.31,-8,-68,'Le Légionnaire'),mercenaire=('page-trone/mercenaire-buste',True,.36,-10,-96,'Le Mercenaire'),noble=('page-trone/noble-buste',True,.36,-18,-98,'Le Noble Déchu'))
def shield(k):
    s=Sheet(520,300,2); Y,X=s.xy(); cx,cy,R=260,150,112
    for g in(-1,1): m=s.poly([(cx,cy+30),(cx+g*170,cy+18),(cx+g*245,cy+34),(cx+g*170,cy+50),(cx,cy+58)]); s.put(m,np.clip(18-np.abs(Y-cy-34),0,None)*.7,'steel',ink=2)
    f,flip,z,ox,oy,_=BUST[k]; portrait(s,f,cx,cy,R-12,flip,z,ox,oy); d=np.hypot(X-cx,Y-cy); m=np.abs(d-(R-6))<14; s.put(m,np.sqrt(np.clip(196-(d-(R-6))**2,0,None))*.8,'iron',hammer=2,tone=1.3,ink=2.2)
    for j in range(16): t=j*np.pi/8+.2; rivet(s,cx+(R-6)*np.cos(t),cy+(R-6)*np.sin(t),4.4,'steel')
    return s.image()
def phrase(t,z):
    w=int(fnt('new-rocker',z).getlength(t))+60; s=Sheet(w,int(z*1.9),2); m=s.text(t,F%'new-rocker',z,w/2,z*.93,stroke=.6); s.put(m,np.minimum(s.dist(m),8*z/58)*1.5,'steel',tone=1.35,t=-.3,grain=.4,ink=3); return s.image()
def bandeau():
    """bande de cuir clouée entre deux lames : annonce du début et de la victoire"""
    s=Sheet(1500,190,2); Y,X=s.xy(); c=95
    for g in(-1,1): m=s.poly([(750+g*560,c-26),(750+g*650,c-20),(750+g*735,c),(750+g*650,c+20),(750+g*560,c+26)]); s.put(m,np.clip(26-np.abs(Y-c),0,None)*.7,'steel',ink=2)
    m=s.poly([(150,c-62),(1350,c-62),(1386,c),(1350,c+62),(150,c+62),(114,c)]); d=s.dist(m); s.put(m,np.minimum(d,8)*1.2,'iron',hammer=2.2,tone=1.15); s.put(d>12,-np.minimum(np.maximum(d-12,0),5),'leather',t=.55,tone=.36,ink=1.4,shadow=None)
    for i in range(9):
        for y in(c-56,c+56): rivet(s,190+i*142.5,y,4,'steel')
    for x in(134,1366): rivet(s,x,c,6,'bronze')
    return s.image()
def libre():
    b=base(True); x,y,w,h=WIN['libre'][:4]; b.alpha_composite(frame(*WIN['libre'])); X=x+110; W=w-220
    button(b,X,y+76,W,72,'Combattre',36,'on')
    button(b,X,y+176,80,72,'<',36); button(b,X+126,y+176,W-252,72,'Adversaire : Le Prêtre Guerrier',33); button(b,X+W-80,y+176,80,72,'>',36)
    button(b,X,y+276,W,72,'Ordinateur : facile',33); rule(b,x+90,x+w-90,y+382); button(b,x+w/2-150,y+416,300,64,'Retour',30); ver(b); return b
def duo():
    b=base(True); x,y,w,h=WIN['duo'][:4]; b.alpha_composite(frame(*WIN['duo'])); X=x+110; W=w-220
    button(b,X,y+76,W,72,'Combattre',36)
    for i,t in enumerate(('Joueur 1 : Le Héros','Joueur 2 : Le Bandit')):
        q=y+176+i*96; button(b,X,q,80,72,'<',36); button(b,X+126,q,W-252,72,t,33,'on' if i else ''); button(b,X+W-80,q,80,72,'>',36)
    txt(b,'Joueur 1 : manette ou clavier      Joueur 2 : clavier (pas de manette 2)',27,960,y+394,c=(214,196,164)); rule(b,x+90,x+w-90,y+440); button(b,x+w/2-150,y+476,300,64,'Retour',30); ver(b); return b
def pause():
    b=Image.open('bg/foret.png').convert('RGB'); b=Image.fromarray((np.asarray(b)*.5).astype('uint8')).convert('RGBA'); x,y,w,h=WIN['pause'][:4]; b.alpha_composite(frame(*WIN['pause']))
    for i,t in enumerate(('Reprendre','Tournoi','Combat libre','Deux joueurs','Tous les coups','Options','Quitter')): button(b,x+100,y+72+i*88,w-200,64,t,34,'' if i else 'on')
    ver(b); return b
KEYS=dict(left=('Q','Croix gauche'),right=('D','Croix droite'),up=('Z','Croix haut'),down=('S','Croix bas'),strike=('Espace','X'),block=('J','RB'),kick=('K','B'),roll=('L','A'))
def coups():
    b=base(False); x,y,w,h=WIN['coups'][:4]; b.alpha_composite(frame(*WIN['coups'])); src=open('../../godot/menu.gd').read(); M=src[src.index('const MOVES'):src.index('var options')]
    CW=[258,276,276,456,396]; q=y+56; x0=x+52; D=ImageDraw.Draw(b)
    def wrapt(t,z,w_):
        L=[''];
        for v in t.split(' '):
            if fnt('texte',z).getlength(L[-1]+' '+v)>w_ and L[-1]: L.append(v)
            else: L[-1]=(L[-1]+' '+v).strip()
        return L
    for part in re.findall(r'"([^"]+)": \[\n(.*?)\n\t\]',M,re.S):
        c=x0
        for t,wc in zip((part[0],'Clavier','Manette','Effet','Comment le contrer'),CW): txt(b,t,29,c,q+15,'lm',G); c+=wc+22
        q+=36; D.line((x0,q,x+w-52,q),fill=(110,72,40),width=2); q+=6
        for k,r in enumerate(re.findall(r'\["(.*?)", "(.*?)", "(.*?)", "(.*?)"\]',part[1])):
            com=[' '.join(KEYS[p][i] if p in KEYS else p for p in r[1].split(' ')) for i in(0,1)]; cells=[(r[0],25,CR),(com[0],25,G),(com[1],25,G),(r[2],23,CR),(r[3],23,CR)]; LL=[wrapt(t,z,wc) for (t,z,_),wc in zip(cells,CW)]; hh=max(max(len(l) for l in LL)*25+9,46)
            if k%2==0: o=Image.new('RGBA',(w-92,hh),(0,0,0,70)); b.alpha_composite(o,(x+46,q)); D=ImageDraw.Draw(b)
            c=x0
            for l,(t,z,col),wc in zip(LL,cells,CW):
                for n,v in enumerate(l): txt(b,v,z,c,q+hh/2+(n-(len(l)-1)/2)*25,'lm',col)
                c+=wc+22
            q+=hh
        q+=10
    print('bas du tableau',q-y,'sur',h); txt(b,"Avancer : vers l'adversaire. Reculer : à l'opposé. Sur la manette, le stick gauche déplace aussi.",23,960,y+h-104,c=(214,196,164))
    button(b,x+w/2-330,y+h-82,370,50,'Touches : joueur 1',29); button(b,x+w/2+100,y+h-82,250,50,'Retour',29,'on'); return b
def victoire():
    b=Image.open('bg/temple.png').convert('RGBA'); b.alpha_composite(bandeau(),(210,170)); t=phrase('Le Héros l’emporte',82); b.alpha_composite(t,(960-t.width//2,265-int(82*.93))); txt(b,'Frapper pour affronter Le Sicaire      Échap : menu',34,960,1040); return b
if __name__=='__main__':
    a=sys.argv[1]; O='mj/'
    if a=='apercu':
        for k in sys.argv[2:]: globals()[k]().convert('RGB').save(f'menu-{k}.png')
    elif a=='images':
        for k,v in WIN.items(): f=frame(*v); x,y,w,h=v[:4]; f.crop((x-30,y-46,x+w+30,y+h+46)).save(O+f'fenetre-{k}.webp',quality=92)
        bandeau().save(O+'bandeau.png')
        for h in(76,64,50):
            for k in('','on','off'): plate(260,h,k)[0].save(O+f"bouton-{h}{dict(on='-choisi',off='-inactif').get(k,'')}.png")
    elif a=='portraits':
        for k in BUST: shield(k).save(O+f'portrait-{k}.png')
    elif a=='phrases':
        for k,v in BUST.items(): phrase(v[5]+' l’emporte',82).save(O+f'emporte-{k}.png'); k!='hero' and phrase(v[5]+' vous a vaincu',58).save(O+f'vaincu-{k}.png')
        phrase('Combattez !',92).save(O+'combattez.png'); phrase('Vous remportez le tournoi',82).save(O+'tournoi-gagne.png')
