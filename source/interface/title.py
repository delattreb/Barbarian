import sys
from hud import *
from PIL import ImageFilter,ImageEnhance
ITEMS=['Tournoi','Combat libre','Tous les coups','Options','Quitter']
def word(s,font,sizes,x0,x1,y,mat,track=0,stroke=0,side='iron',deep=9,bevel=15,k=1.25,t=None,hammer=0,tone=1.,arc=0,grain=1.):
    """BARBARIAN lettre par lettre, étiré entre x0 et x1"""
    W='BARBARIAN'; w=[ImageFont.truetype(F%font,int(z)).getlength(c)+track for c,z in zip(W,sizes)]; g=(x1-x0-sum(w))/8; x=x0; M=[]
    for i,(c,z,q) in enumerate(zip(W,sizes,w)): M.append(s.text(c,F%font,z,x,y+arc*(abs(i-4)/4)**2,'ls',stroke=stroke)); x+=q+g
    al=np.logical_or.reduce(M); sm=al.copy()
    for j in range(1,int(deep*s.ss)): sm|=shf(al.astype('u1'),j,int(j*.35)).astype(bool)
    s.put(sm,2,side,ink=4.2,shadow=(10,16,12,.75),tone=.8)
    for m in M: d=s.dist(m); s.put(m,np.minimum(d,bevel)*k,mat,ink=1.6,shadow=None,t=t(d) if t else None,hammer=hammer,tone=tone,grain=grain)
    return al,M
def backdrop(pl,dark,blur,glow=None):
    b=Image.open(f'bg/{pl}-vide.png').convert('RGB').filter(ImageFilter.GaussianBlur(blur)); a=np.asarray(b).astype('f')/255; Y,X=np.mgrid[0:1080,0:1920]; v=1-.62*st(np.hypot((X-960)/1150,(Y-560)/760),.35,1.05); return Image.fromarray((np.clip(a*dark*v[...,None],0,1)*255).astype('uint8')).convert('RGBA')
def fig(b,path,x,foot,h,flip=False,tint=(1,1,1)):
    im=Image.open(P+path+'.webp').convert('RGBA'); im=im.resize((int(im.width*h/im.height),h),Image.LANCZOS); im=im.transpose(0) if flip else im
    a=np.asarray(im).astype('f'); a[...,:3]*=np.array(tint); im=Image.fromarray(a.clip(0,255).astype('uint8'),'RGBA')
    sh=Image.new('RGBA',b.size); ImageDraw.Draw(sh).ellipse((x-h*.32,foot-22,x+h*.32,foot+16),fill=(0,0,0,150)); b.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12))); b.alpha_composite(im,(int(x-im.width/2),foot-h))
def menu(kind):
    s=Sheet(620,520,2); Y,X=s.xy(); f=dict(acier='grenze-gotisch',os='almendra',bronze='texturina')[kind]
    for i,t in enumerate(ITEMS):
        y=62+i*90; on=i==0; x0,x1=90,530; sz=39
        if kind=='acier':
            m=s.poly([(x0,y-32),(x1,y-32),(x1+26,y),(x1,y+32),(x0,y+32),(x0-26,y)]); d=s.dist(m); s.put(m,np.minimum(d,6)*1.2,'iron',hammer=2.5,tone=1.15); 
            q=d>7; s.put(q,-np.minimum(d-7,3),'blood' if on else 'dark',t=.35,ink=1,shadow=None,tone=.8 if on else 1.3)
            for x in(x0-10,x1+10): rivet(s,x,y,6,'steel')
        elif kind=='os':
            m=torn(s,x0,y-32,x1,y+32,20+i,6); d=s.dist(m); s.put(m,np.minimum(d,4),'hide',t=.75*(1-st(d,1,14)),tone=.95 if on else .55)
            if on: cord(s,[(x0-6,y-31),(310,y-34),(x1+6,y-31)],3.4); cord(s,[(x0-6,y+32),(310,y+35),(x1+6,y+32)],3.4)
            for x,g in((x0+6,1),(x1-6,-1)):
                m,h,S,U=s.tube([(x,y-36),(x-2*g,y),(x,y+36)],7.5); s.put(m,h,'bone' if on else 'wood'); 
                for v in(-20,20): wrap(s,x,y+v,9,21,2)
        else:
            m=s.poly([(x0-22,y-32),(x1+22,y-32),(x1+4,y),(x1+22,y+32),(x0-22,y+32),(x0-4,y)]); d=s.dist(m); s.put(m,np.minimum(d,5),'blood' if on else 'patine',t=.6*(1-st(d,4,14)),tone=.62 if on else .8,hammer=1); fr=m&(d<6); s.put(fr,np.minimum(d,6-d)*1.7,'bronze',ink=1.2,shadow=None)
            for x in(x0+16,x1-16): rivet(s,x,y,5.5,'bronze')
        letter(s,t,f,sz,310,y+1,out=3.6,col=(1,.95,.80) if on else (.86,.79,.66))
    return s.image()
def version(b,font):
    s=Sheet(300,60,2); letter(s,'Version 2',font,23,284,34,'rs',out=2.6,col=(.86,.80,.68)); b.alpha_composite(s.image(),(1920-300-10,1080-60-6))
def t_acier():
    b=backdrop('neige',.92,2.2); fig(b,'page/grand2a',700,1066,745,tint=(.93,.95,1.04)); s=Sheet(1920,560,2)
    im=Image.open(P+'page/epee2a.webp').convert('RGBA'); a,c=560,1040; w2=int((c-a)*1.75); L=Image.new('RGBA',(im.width-(c-a)+w2,330)); L.paste(im.crop((0,0,a,330)),(0,0)); L.paste(im.crop((a,0,c,330)).resize((w2,330),Image.LANCZOS),(a,0)); L.paste(im.crop((c,0,im.width,330)),(a+w2,0))
    k=1720/L.width; q=L.resize((3440,int(330*k*2)),Image.LANCZOS); s.paste(q,110,372-165*k,shadow=(8,14,9,.7))
    word(s,'new-rocker',[330,250,250,250,250,250,250,250,300],140,1735,330,'steel',deep=11,bevel=40,k=1.25,stroke=2,tone=.88,grain=.5,t=lambda d:.35*(1-st(d,1,7))-.15)
    b.alpha_composite(s.image()); b.alpha_composite(menu('acier'),(1080,520)); version(b,'grenze-gotisch'); return b
def t_os():
    b=backdrop('trone',1.25,2.); s=Sheet(1920,600,2); bullskull(s,960,168,135,span=1.95,up=.80)
    n=noise((s.H,s.W),(60*2,150*2),44,4); crack=st(1-np.abs(2*n-1)*30,.3,.9)*st(noise((s.H,s.W),90*2,45,2),.42,.6)
    word(s,'caesar-dressing',[330,285,285,285,285,285,285,285,320],215,1705,552,'bone',deep=12,bevel=40,k=.95,stroke=5,side='leather',grain=.45,t=lambda d:.75*(1-st(d,1,8))-.25+.9*crack,arc=-26)
    b.alpha_composite(s.image()); b.alpha_composite(menu('os'),(650,590)); version(b,'almendra'); return b
def t_bronze():
    b=backdrop('temple',1.05,2.); fig(b,'page/debouta',1490,1068,592,tint=(1.02,.93,.90)); s=Sheet(1920,580,2)
    for g in(-1,1):
        X_=lambda a:960+g*a
        serpent(s,[(X_(150),470),(X_(300),440),(X_(460),470),(X_(620),436),(X_(770),452),(X_(868),395),(X_(872),300),(X_(810),235),(X_(836),150),(X_(780),82),(X_(660),62),(X_(520),92),(X_(380),60),(X_(250),84),(X_(150),66)],21,taper=([0,.12,.4,.85,1],[.12,.6,1,1,.95])); snakehead(s,X_(128),66,1.9,-g,.05)
    word(s,'uncial-antiqua',[300,262,262,262,262,262,262,262,262],190,1735,375,'bronze',deep=11,bevel=16,k=1.35,stroke=5,side='leather',grain=.5,hammer=1.5,t=lambda d:.25*(1-st(d,1,8))-.25,tone=1.12)
    b.alpha_composite(s.image()); b.alpha_composite(menu('bronze'),(390,540)); version(b,'texturina'); return b
if __name__=='__main__': globals()['t_'+sys.argv[1]]().convert('RGB').save(f'titre-{sys.argv[1]}.png')
