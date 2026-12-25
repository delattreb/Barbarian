import sys
from relief import *
P='portraits/'
FOES=dict(foret=('Le Bandit','page-clairiere/bandit-buste',1),neige=('Le Barbare','page-col/barbare-buste',3),temple=('Le Prêtre Guerrier','page-temple/pretre-buste',5),arene=('Le Gladiateur','page-arene/gladiateur-buste',7),trone=('Le Noble Déchu','page-trone/noble-buste',10))
F='fonts/%s.ttf'; CREAM=(.98,.92,.79); INK=(.07,.045,.035)
def letter(s,t,font,size,x,y,anchor='mm',col=CREAM,out=3.2,shadow=True):
    big=s.text(t,F%font,size,x,y,anchor,stroke=out); 
    s.paint(big,INK,1,.4); s.paint(s.text(t,F%font,size,x,y,anchor),col,1,.35)
def blood(s,m,edge,mir,mat='blood',late=None):
    """jauge pleine de sang ; late : part tout juste perdue, claire"""
    d=s.dist(m); h=np.sqrt(np.clip(1-(1-np.clip(d/11,0,1))**2,0,1))*9; Y,X=s.xy()
    if late is not None: s.put(late,3,'ivory',ink=.8,shadow=None,grain=.3)
    s.put(m,h,mat,t=-.55+.5*st(Y,Y[m].min()+8,Y[m].max()) if m.any() else 0,ink=1.,shadow=(1,2,2,.5),grain=.12,cavity=0,rim=.5)
def acier(foe,name,face,num,hp):
    s=Sheet(1920,230,2); Y,X=s.xy(); im=Image.open(P+'page/epee2a.webp').convert('RGBA'); k=.52
    # lame rallongée en son milieu
    a,b=560,1040; w2=int((b-a)*1.54); long=Image.new('RGBA',(im.width-(b-a)+w2,im.height)); long.paste(im.crop((0,0,a,330)),(0,0)); long.paste(im.crop((a,0,b,330)).resize((w2,330),Image.LANCZOS),(a,0)); long.paste(im.crop((b,0,im.width,330)),(a+w2,0))
    q=long.resize((int(long.width*k*2),int(330*k*2)),Image.LANCZOS); W=q.width/2; x0=26; cy=88; y0=cy-165*k
    for i in(0,1):
        mx=lambda x:x if i==0 else 1920-x
        # bande de cuir du nom, nouée derrière la lame
        tx=(mx(262),mx(262+(330 if i==0 else 60+20*len(name))))
        m=torn(s,min(tx),cy+27,max(tx),cy+72,3+i,3,skew=0); d=s.dist(m); s.put(m,np.minimum(d,5),'leather',t=.5*(1-st(d,2,7)))
        for rx in(min(tx)+16,max(tx)-16): rivet(s,rx,cy+51,5)
        s.paste(q if i==0 else q.transpose(0),x0 if i==0 else 1920-x0-W,y0)
        g0,g1=x0+478*k,x0+(im.width+w2-(b-a)-95)*k   # gouttière, de la garde à la pointe
        hh=np.interp(X if i==0 else 1920-X,[g0,g0+34,g1-70,g1],[9,14.5,14.5,1]); wav=0
        U=(X if i==0 else 1920-X); ch=(np.abs(Y-cy)<hh)&(U>g0)&(U<g1); s.put(ch,-np.minimum(s.dist(ch),4),'dark',ink=1.2,shadow=None)
        e=g0+(g1-g0)*hp[i]; rag=5*np.sin(Y*.55+i)+4*np.sin(Y*.23+2); fill=(np.abs(Y-cy)<hh-1.5)&(U>g0+2)&(U<e+rag)
        late=((np.abs(Y-cy)<hh-1.5)&(U>g0+2)&(U<e+(g1-g0)*.11)) if i else None
        # coulures qui passent sur le tranchant
        for dx,l,r in((-26,34,3.6),(-64,25,2.8),(-150,29,3.2)):
            c=e+dx; fill|=(np.abs(U-c)<r*(1-.25*np.cos((Y-cy)*.2)))&(Y>cy)&(Y<cy+l)|((U-c)**2+(Y-cy-l)**2<(r*1.45)**2)
        blood(s,fill,e,i,late=late)
        letter(s,('Le Héros',name)[i],'grenze-gotisch',34,mx(262+30) ,cy+61,'ls' if i==0 else 'rs')
    # bouclier du milieu
    cx,cy2,R=960,84,70
    for ang in(-38,38):
        a_=np.radians(ang); pass
    m=s.disc(cx,cy2,R); s.put(m,np.minimum(s.dist(m),10)*1.1,'iron',hammer=2)
    m=s.disc(cx,cy2,R-13); pl=np.abs(((X-cx)/19+.5)%1-.5)*2; s.put(m,-6+2.2*np.minimum(1,(1-pl)*7),'wood',t=st(pl,.86,.98),shadow=None,ink=1.4)
    for j in range(12): t=j*np.pi/6+.26; rivet(s,cx+(R-6.5)*np.cos(t),cy2+(R-6.5)*np.sin(t),3.6,'steel')
    letter(s,'Combat','grenze-gotisch',21,cx,cy2-32); letter(s,str(num),'grenze-gotisch',58,cx,cy2+1,out=4); letter(s,'sur 10','grenze-gotisch',20,cx,cy2+36)
    return s
def bone(s,x0,x1,y,r=8.5,seed=0):
    P=[(x0,y),(x0+(x1-x0)*.3,y-1.6),(x0+(x1-x0)*.7,y+1.6),(x1,y)]; m,h,S,U=s.tube(P,r); 
    for x,g in((x0,-1),(x1,1)):
        for dy in(-.66,.66): Y,X=s.xy(); R=r*1.12; b=s.disc(x+g*r*.35,y+dy*r,R); h=np.maximum(h,np.sqrt(np.clip(R*R-(X-x-g*r*.35)**2-(Y-y-dy*r)**2,0,None))*b); m|=b
    s.put(m,h,'bone',t=.45*st(np.abs(X-(x0+x1)/2),abs(x1-x0)*.42,abs(x1-x0)*.5)-.05)
def fang(s,x,y,l,r,lean=0): horn(s,[(x,y),(x+lean*.4,y+l*.5),(x+lean,y+l)],r,.4,.3,'ivory')
def os_(foe,name,face,num,hp):
    s=Sheet(1920,230,2); Y,X=s.xy(); cy=74
    for i in(0,1):
        mx=lambda x:x if i==0 else 1920-x; U=X if i==0 else 1920-X; g=1 if i==0 else -1; a,b=172,842
        # collier de crocs
        nl=300 if i==0 else 70+20*len(name); nx0,nx1=205,205+nl
        fx=np.arange(nx1+34,b-22,30)
        cord(s,[(mx(nx1-10),cy+30),(mx((nx1+b)/2),cy+38),(mx(b),cy+28)],4)
        for j,x in enumerate(fx): fang(s,mx(x),cy+36+3*np.sin((x-nx1)/(b-nx1)*3.1),(30,22,34,25)[j%4],(6.5,5.5,7,5.6)[j%4],g*(3 if j%2 else -2))
        # peau du nom
        m=torn(s,min(mx(nx0),mx(nx1)),cy+24,max(mx(nx0),mx(nx1)),cy+78,8+i,5); d=s.dist(m); s.put(m,np.minimum(d,4),'hide',t=.75*(1-st(d,1,12)),tone=.62)
        # auge et sang
        ch=(np.abs(Y-cy)<19)&(U>a)&(U<b); s.put(ch,-np.minimum(s.dist(ch),6),'dark',ink=1.5)
        g0,g1=a+12,b-12; e=g0+(g1-g0)*hp[i]; rag=4*np.sin(Y*.4+i)+3*np.sin(Y*.9); fill=(np.abs(Y-cy)<17)&(U>g0)&(U<e+rag); late=((np.abs(Y-cy)<15)&(U>g0)&(U<e+(g1-g0)*.11)) if i else None; blood(s,fill,e,i,late=late)
        for y in(cy-22,cy+22): bone(s,min(mx(a),mx(b)),max(mx(a),mx(b)),y,8.2,i)
        for x,n in((a+44,5),(b-30,5)): wrap(s,mx(x),cy,30,68,n)
        for x in(nx0+34,nx1-26): wrap(s,mx(x),cy+25,13,34,2)
        letter(s,('Le Héros',name)[i],'almendra',31,mx(nx0+(nl/2)),cy+58)
        bullskull(s,mx(94),92,50,span=.86,up=.88)
    # peau tendue sur un cercle de bois
    cx,cy2,R=960,86,62; m=s.disc(cx,cy2,R); d=s.dist(m); s.put(m,np.minimum(d,3),'hide',t=.55*(1-st(d,8,34)),tone=.75)
    t=np.linspace(0,2*np.pi,13); m,h,S,U=s.tube([(cx+R*np.cos(v),cy2+R*np.sin(v)) for v in t],7.5); s.put(m,h,'wood',t=.3*np.abs(U))
    for v in np.arange(16)*np.pi/8+.2: s_,c_=np.sin(v),np.cos(v); m,h,S,U=s.tube([(cx+(R-15)*c_,cy2+(R-15)*s_),(cx+(R+9)*c_,cy2+(R+9)*s_)],2.6); s.put(m,h,'strap',ink=1,shadow=(1,1,1,.4))
    letter(s,'Combat','almendra',18.5,cx,cy2-27,out=2.6); letter(s,str(num),'grenze-gotisch',50,cx,cy2+1); letter(s,'sur 10','almendra',18,cx,cy2+31,out=2.6)
    return s
def scales(S,U,r):
    a=S/(r*.62)+0; b=U*3.1; q=np.abs(((a+b)/2)%1-.5)*2; w=np.abs(((a-b)/2)%1-.5)*2; return np.maximum(q,w)
def serpent(s,P,r,mat='bronze',taper=None,belly=0.):
    R=r*np.interp(np.linspace(0,1,80),*(taper or ([0,.08,.5,1],[.75,.8,1,.9]))); m,h,S,U=s.tube(P,R,dense=1200); c=scales(S,U,r); s.put(m,h+r*.16*(1-st(c,.70,.98)),mat,t=.62*st(c,.80,.98)-.05,cavity=.6)
def snakehead(s,x,y,k,g,ang=0.,mat='bronze'):
    """tête de serpent de profil, gueule ouverte ; g=1 regarde à droite"""
    ca,sa=np.cos(ang),np.sin(ang); T=lambda P:[(x+g*(a*ca-b*sa)*k,y+(a*sa+b*ca)*k) for a,b in P]
    s.put(s.poly(T([(18,7),(33,3),(50,5),(60,1),(53,8),(62,10),(50,10),(34,9),(18,12)]),smooth=True),2,'blood',ink=1,shadow=None)
    low=s.poly(T([(-14,3),(4,9),(22,14),(40,17),(43,20),(30,24),(8,22),(-14,16)]),smooth=True); s.put(low,np.minimum(s.dist(low),6*k)*1.2,mat,t=.25)
    up=s.poly(T([(-18,-9),(-4,-17),(12,-18),(28,-12),(42,-6),(48,1),(44,6),(30,5),(12,7),(-4,12),(-18,12)]),smooth=True); d=s.dist(up); s.put(up,np.sqrt(np.clip(d*k,0,80))*2.6,mat,t=-.05)
    for a,l in((38,11),(31,7)): horn(s,T([(a,4),(a-1,4+l*.6),(a-4,4+l)]),2.*k,.3,0,'ivory')
    for a in(35,): horn(s,T([(a,18),(a-1,13),(a-3,9)]),1.6*k,.3,0,'ivory')
    m=s.poly(T([(4,-14),(14,-14),(25,-8),(14,-8)]),smooth=True); s.put(m,np.minimum(s.dist(m),3)*1.5,mat,ink=1.,shadow=(0,1.5,1,.6))
    ex,ey=T([(14.5,-5)])[0]; s.put(s.disc(ex,ey,4.2*k),3,'blood',ink=1.6,shadow=None,tone=1.5); px,py=T([(15.2,-5)])[0]; s.paint(s.disc(px,py,1.1*k,3.4*k),(.03,.01,.01)); hx,hy=T([(13.2,-6.6)])[0]; s.paint(s.disc(hx,hy,1.1*k),(1,.85,.7))
    nx,ny=T([(41,-2)])[0]; s.paint(s.disc(nx,ny,1.5*k,1.*k),(.10,.04,.02))
def portrait(s,path,x,y,r,flip,zoom=.27,ox=0,oy=0,bg=((.36,.20,.12),(.10,.05,.05))):
    Y,X=s.xy(); d=np.hypot(X-x+r*.3,Y-y+r*.35)/r; m=s.disc(x,y,r); t=st(d,.1,1.35)[...,None]; s.put(m,0,'dark',shadow=None); a=nd.gaussian_filter(m.astype('f'),.5)[...,None]; s.rgb=s.rgb*(1-a)+(np.array(bg[0])*(1-t)+np.array(bg[1])*t)*a
    im=Image.open(P+path+'.webp').convert('RGBA'); f=zoom*1100/im.width*s.ss; im=im.resize((int(im.width*f),int(im.height*f)),Image.LANCZOS); im=im.transpose(0) if flip else im
    q=Image.new('RGBA',(s.W,s.H)); q.paste(im,(int((x+ox)*s.ss-im.width/2),int((y+oy)*s.ss))); q=np.asarray(q).astype('f')/255; al=(q[...,3]*np.asarray(a[...,0]))[...,None]; s.rgb=s.rgb*(1-al)+q[...,:3]*al
    e=st(np.hypot(X-x,Y-y)/r,.72,1.0)[...,None]*a*.55; s.rgb*=1-e
HEAD={'page/bustea':(.235,-3,-60),'page-clairiere/bandit-buste':(.25,-4,-62),'page-col/barbare-buste':(.25,6,-66),'page-temple/pretre-buste':(.25,9,-76),'page-arene/gladiateur-buste':(.215,4,-46),'page-trone/noble-buste':(.25,9,-68)}
def ring(s,x,y,r,w,mat='bronze'): 
    Y,X=s.xy(); d=np.hypot(X-x,Y-y); m=np.abs(d-r)<w; s.put(m,np.sqrt(np.clip(w*w-(d-r)**2,0,None)),mat,hammer=1.5)
def bronze(foe,name,face,num,hp):
    s=Sheet(1920,230,2); Y,X=s.xy(); cy=66
    for i in(0,1):
        mx=lambda x:x if i==0 else 1920-x; U=X if i==0 else 1920-X; g=1 if i==0 else -1; a,b=150,846; px,py,R=mx(104),106,70
        nl=250 if i==0 else 70+19*len(name); x0,x1=172,172+nl+40
        m=s.poly([(mx(x0),cy+18),(mx(x1+16),cy+18),(mx(x1-8),cy+44),(mx(x1+10),cy+70),(mx(x0),cy+70)]); d=s.dist(m); s.put(m,np.minimum(d,5),'patine',t=.5*(1-st(d,1,6))); fr=m&(d<4.2); s.put(fr,np.minimum(d,4.2-d)*1.6,'bronze',ink=.9,shadow=None)
        m=(np.abs(Y-cy)<25)&(U>a)&(U<b); d=s.dist(m); s.put(m,np.minimum(d,7)*1.1,'bronze',hammer=1.6)
        ch=(np.abs(Y-cy)<16)&(U>a)&(U<b-10); s.put(ch,-np.minimum(s.dist(ch),5),'dark',ink=1.3,shadow=None)
        g0,g1=a+24,b-13; e=g0+(g1-g0)*hp[i]; late=((np.abs(Y-cy)<13)&(U>g0-30)&(U<e+(g1-g0)*.11)) if i else None
        fill=(np.abs(Y-cy)<14.5)&(U>g0-30)&(U<e-np.abs(Y-cy)*.45+5); blood(s,fill,e,i,'bluee' if i else 'blood',late)
        for x in np.linspace(a+60,b-14,9): rivet(s,mx(x),cy+20.6,2.6,'bronze')
        letter(s,('Le Héros',name)[i],'texturina',23,mx(x0+22+nl/2),cy+45)
        z,ox,oy=HEAD['page/bustea' if i==0 else face]; portrait(s,'page/bustea' if i==0 else face,px,py,R-4,i==1,z,ox*g,oy)
        ring(s,px,py,R-4,6)
        # le serpent : un tour autour du portrait, puis le long de la jauge
        C=lambda t,q=1.:(px+g*(R+5)*q*np.cos(t),py+(R+5)*q*np.sin(t))
        Pt=[C(v,1.) for v in np.linspace(np.radians(18),np.radians(292),14)]+[(mx(178),30),(mx(236),41),(mx(300),31),(mx(364),41),(mx(428),31),(mx(492),41),(mx(556),31),(mx(620),41),(mx(684),31),(mx(748),38),(mx(800),30)]
        serpent(s,Pt,9.5,taper=([0,.10,.3,.8,1],[.15,.6,1,.95,1.05])); snakehead(s,mx(818),34,.92,g,.10)
    cx,cy2,R=960,88,58; m=s.disc(cx,cy2,R); s.put(m,np.minimum(s.dist(m),8),'patine',hammer=1); ring(s,cx,cy2,R,8.5); ring(s,cx,cy2,R-13,2.2)
    for j in range(8): t=j*np.pi/4+.39; rivet(s,cx+R*np.cos(t),cy2+R*np.sin(t),4.2)
    letter(s,'Combat','texturina',14.5,cx,cy2-25,out=2.4); letter(s,str(num),'texturina',36,cx,cy2+1,out=3.2); letter(s,'sur 10','texturina',14.5,cx,cy2+26,out=2.4)
    return s
STY=dict(acier=acier,os=os_,bronze=bronze)
if __name__=='__main__':
    k,pl=sys.argv[1],sys.argv[2].split(','); 
    for q in pl: n,f,num=FOES[q]; STY[k](q,n,f,num,(.82,.46)).image().save(f'hud-{k}-{q}.png')
