"""Relief sculpté en 2D : hauteurs, matières, lumière par paliers et encrage, comme les personnages du jeu."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
from scipy.spatial import cKDTree
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
srgb=lambda x:(lambda x:np.where(x<.0031308,x*12.92,1.055*x**(1/2.4)-.055))(np.clip(x,0,1))
_g=np.random.default_rng(5)
def noise(shape,scale,seed=0,o=4):
    """bruit entre 0 et 1, taille des taches en pixels (sx, sy)"""
    g=np.random.default_rng(seed); sx,sy=scale if isinstance(scale,tuple) else (scale,scale); s=np.zeros(shape); n=0;a=1.
    for k in range(o):
        fy,fx=max(sy/2**k,1),max(sx/2**k,1); t=g.random((int(shape[0]/fy)+4,int(shape[1]/fx)+4)).astype('f')
        yy=np.arange(shape[0])/fy+1; xx=np.arange(shape[1])/fx+1; 
        t=nd.map_coordinates(t,[yy[:,None]*np.ones(len(xx)),np.ones(len(yy))[:,None]*xx],order=1) if 0 else _bil(t,yy,xx)
        s+=a*t;n+=a;a*=.55
    s/=n; return np.clip((s-.5)*1.9+.5,0,1)
def _bil(t,yy,xx):
    i=yy.astype(int);j=xx.astype(int);f=st(yy-i,0,1)[:,None];g=st(xx-j,0,1)[None]
    return (t[i][:,j]*(1-g)+t[i][:,j+1]*g)*(1-f)+(t[i+1][:,j]*(1-g)+t[i+1][:,j+1]*g)*f
MAT=dict(steel=((.60,.63,.68),(.20,.22,.27),1.),iron=((.20,.205,.23),(.075,.075,.09),.6),bronze=((.66,.36,.085),(.23,.095,.025),1.),patine=((.10,.235,.19),(.045,.09,.075),.3),
 leather=((.22,.092,.036),(.075,.030,.014),.12),strap=((.36,.17,.066),(.16,.068,.027),.12),hide=((.40,.25,.13),(.20,.105,.050),.05),bone=((.80,.68,.47),(.40,.255,.125),.10),horn=((.30,.20,.12),(.055,.036,.026),.35),
 blood=((.62,.012,.012),(.33,.004,.008),.9),bluee=((.04,.17,.46),(.015,.06,.22),.9),dark=((.030,.022,.020),(.014,.010,.010),.05),wood=((.21,.115,.055),(.075,.038,.018),.06),ivory=((.97,.86,.62),(.80,.62,.36),.1),rope=((.42,.29,.15),(.22,.13,.06),.03))
L=np.array([-.46,-.66,.59]);L/=np.linalg.norm(L);H=L+[0,0,1];H/=np.linalg.norm(H)
class Sheet:
    def __init__(s,w,h,ss=2): s.w,s.h,s.ss=w,h,ss; s.W,s.H=int(w*ss),int(h*ss); s.rgb=np.zeros((s.H,s.W,3),'f'); s.a=np.zeros((s.H,s.W),'f'); s.seed=0
    # ---- formes : masque et distance au bord, en pixels d'écran
    def poly(s,pts,smooth=False,holes=()):
        im=Image.new('L',(s.W,s.H)); d=ImageDraw.Draw(im); f=lambda P:[(float(x*s.ss),float(y*s.ss)) for x,y in (spline(P,closed=True) if smooth else P)]
        d.polygon(f(pts),fill=255)
        for q in holes: d.polygon(f(q),fill=0)
        return np.asarray(im)>127
    def disc(s,x,y,r,ry=None): Y,X=s.xy(); return ((X-x)/r)**2+((Y-y)/(ry or r))**2<1
    def xy(s): return np.mgrid[0:s.H,0:s.W].astype('f')/s.ss
    def text(s,t,font,size,x,y,anchor='mm',track=0,stroke=0):
        im=Image.new('L',(s.W,s.H)); d=ImageDraw.Draw(im); F=ImageFont.truetype(font,int(size*s.ss))
        if track:
            w=sum(F.getlength(c) for c in t)+track*s.ss*(len(t)-1); q=x*s.ss-w/2
            for c in t: d.text((q,y*s.ss),c,font=F,fill=255,anchor='l'+anchor[1],stroke_width=int(stroke*s.ss)); q+=F.getlength(c)+track*s.ss
        else: d.text((x*s.ss,y*s.ss),t,font=F,fill=255,anchor=anchor,stroke_width=int(stroke*s.ss))
        return np.asarray(im)>127
    def dist(s,m): 
        """distance au bord à l'intérieur du masque"""
        b=box(m,4); o=np.zeros(m.shape,'f'); o[b]=nd.distance_transform_edt(m[b])/s.ss; return o
    # ---- pose d'une pièce : hauteur h, teinte t de 0 (clair) à 1 (creux sale)
    def put(s,m,h,mat,t=None,ink=1.6,shadow=(5,7,5,.55),grain=1.,tone=1.,cavity=1.,col=None,hammer=0.,rim=1.):
        s.seed+=1; b=box(m,int(24*s.ss)); m=m[b]; h=np.broadcast_to(h,s.a.shape)[b].astype('f'); ss=s.ss; c1,c2,sp=MAT[mat]; sh=m.shape
        n1=noise(sh,26*ss,s.seed*7,5); n2=noise(sh,4*ss,s.seed*7+1,3)
        if hammer: h=h+hammer*noise(sh,13*ss,s.seed*7+2,2)
        rough={'steel':.16,'bronze':.45,'iron':.9,'bone':.7,'leather':.8,'strap':.8,'hide':1.,'wood':.6,'horn':.5}.get(mat,.15)*grain
        h2=h+rough*(n2-.5)*1.1+rough*(n1-.5)*1.2
        k=max(ss*.55,.6); hs=nd.gaussian_filter(h2,k); gy,gx=np.gradient(hs*ss); N=np.stack([-gx,-gy,np.ones(sh)],-1); N/=np.linalg.norm(N,axis=-1,keepdims=True)
        di=N@L; cav=np.clip((nd.gaussian_filter(h,7*ss)-h)/7,0,1)*cavity
        q=st(n1*.65+n2*.35,.38,.74)*.8; q=np.clip(q+cav*.9+(0 if t is None else np.broadcast_to(t,s.a.shape)[b]),0,1)[...,None]
        base=(np.array(c1)*(1-q)+np.array(c2)*q)*tone
        if col is not None: base=col[b]
        b1=st(di,.05,.24)[...,None];b2=st(di,.56,.74)[...,None]; b3=st(di,.84,.95)[...,None]
        c=base*(np.array([.30,.27,.42])*(1-b1)+(np.array([.72,.66,.70])*(1-b2)+np.array([1.12,1.04,.94])*b2)*b1+.22*b3)
        if sp>.25: # métal : reflet du ciel et du sol
            e=st(np.sin(N[...,1]*5.2+N[...,0]*2.1+.7),.35,.9)[...,None]; c=c*(1-.30*sp*(1-e))+base*e*.30*sp
        g=np.clip(N@H,0,1); c=c+sp*(st(g,.955,.985)*.42*(1-.5*q[...,0]))[...,None]*np.array([1,.96,.86])
        r=st(N[...,0]*.62+N[...,1]*.62-N[...,2]*.12,.38,.55)*rim; c=c+r[...,None]*(base*.8+.015)*np.array([1.25,.72,.40])
        c=srgb(c)
        # encrage : contour de la pièce, ombre portée sur ce qui est dessous
        al=np.clip(nd.gaussian_filter(m.astype('f'),.55*ss)*2.2-.6,0,1); o=np.clip((ink*ss+.8-nd.distance_transform_edt(~m)),0,1) if ink else al
        al=al*m if False else np.clip(al,0,1)
        if shadow:
            dx,dy,bl,op=shadow; q2=shf(nd.gaussian_filter(m.astype('f'),bl*ss),int(dy*ss),int(dx*ss))*op; under=s.a[b]; s.rgb[b]*=(1-q2*(under>.02))[...,None]; na=under+q2*(1-under)*.75; s.a[b]=na
        inkc=np.array([.075,.050,.045])
        for cc,aa in((inkc,o),(c,al)): aa=aa[...,None]; s.rgb[b]=cc*aa+s.rgb[b]*(1-aa); s.a[b]=aa[...,0]+s.a[b]*(1-aa[...,0])
    def paint(s,m,c,op=1.,soft=.5):
        """teinte à plat, sur ce qui est déjà posé"""
        a=np.clip(nd.gaussian_filter(np.asarray(m,'f'),soft*s.ss),0,1)*op; s.rgb=s.rgb*(1-a[...,None])+np.array(c)*a[...,None]; s.a=a+s.a*(1-a)
    def paste(s,im,x,y,shadow=(5,7,5,.55)):
        W=np.zeros((s.H,s.W,4),'f'); q=Image.new('RGBA',(s.W,s.H)); q.alpha_composite(im,(int(x*s.ss),int(y*s.ss))) if x>=0 and y>=0 else q.paste(im,(int(x*s.ss),int(y*s.ss)))
        W=np.asarray(q).astype('f')/255; a=W[...,3]
        if shadow: dx,dy,bl,op=shadow; q2=shf(nd.gaussian_filter(a,bl*s.ss),int(dy*s.ss),int(dx*s.ss))*op; s.rgb*=(1-q2)[...,None]; s.a=s.a+q2*(1-s.a)*.75
        s.rgb=W[...,:3]*a[...,None]+s.rgb*(1-a[...,None]); s.a=a+s.a*(1-a)
    def tube(s,P,r,n=None,dense=700):
        """tube lisse : renvoie masque, hauteur, abscisse le long (px), écart signé (-1..1)"""
        P=spline(P,dense); T=np.gradient(P,axis=0); T/=np.maximum(np.linalg.norm(T,axis=1,keepdims=True),1e-6); l=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; R=np.interp(np.linspace(0,1,len(P)),np.linspace(0,1,len(r)),r) if np.ndim(r) else np.full(len(P),float(r))
        x0,y0=P.min(0)-R.max()-2;x1,y1=P.max(0)+R.max()+2; ss=s.ss; i0,i1,j0,j1=max(int(y0*ss),0),min(int(y1*ss)+1,s.H),max(int(x0*ss),0),min(int(x1*ss)+1,s.W)
        Y,X=np.mgrid[i0:i1,j0:j1]/ss; d,k=cKDTree(P).query(np.stack([X.ravel(),Y.ravel()],1)); d=d.reshape(X.shape);k=k.reshape(X.shape); u=d/np.maximum(R[k],.01); sg=np.sign((X-P[k,0])*-T[k,1]+(Y-P[k,1])*T[k,0])
        M=np.zeros((s.H,s.W),bool);Hh=np.zeros((s.H,s.W),'f');S=np.zeros((s.H,s.W),'f');U=np.ones((s.H,s.W),'f'); w=(slice(i0,i1),slice(j0,j1)); M[w]=u<1; Hh[w]=np.sqrt(np.clip(1-u*u,0,1))*R[k]; S[w]=l[k]; U[w]=u*sg; return M,Hh,S,U
    def image(s): 
        a=np.maximum(s.a,1e-4)[...,None]; A=np.concatenate([np.where(s.a[...,None]>.003,s.rgb/a,0),s.a[...,None]],-1); p=np.concatenate([s.rgb,s.a[...,None]],-1)
        q=np.stack([np.asarray(Image.fromarray(p[...,k].astype('f')).resize((s.w,s.h),Image.LANCZOS)) for k in range(4)],-1); q=np.clip(q,0,1); al=q[...,3:4]
        return Image.fromarray((np.clip(np.concatenate([q[...,:3]/np.maximum(al,.004),al],-1),0,1)*255+.5).astype('uint8'),'RGBA')
def shf(a,dy,dx):
    o=np.zeros_like(a); H,W=a.shape; o[max(dy,0):H+min(dy,0),max(dx,0):W+min(dx,0)]=a[max(-dy,0):H-max(dy,0),max(-dx,0):W-max(dx,0)]; return o
def box(m,pad):
    r=np.flatnonzero(m.any(1));c=np.flatnonzero(m.any(0))
    if not len(r): return slice(0,2),slice(0,2)
    return slice(max(r[0]-pad,0),r[-1]+pad+1),slice(max(c[0]-pad,0),c[-1]+pad+1)
def spline(P,n=400,closed=False):
    P=np.asarray(P,float)
    if len(P)==2: return P[0]+(P[1]-P[0])*np.linspace(0,1,n)[:,None]
    Q=np.vstack([P[-1],P,P[:2]]) if closed else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); m=len(P)-(0 if closed else 1); t=np.linspace(0,m-1e-9,n); i=t.astype(int); f=(t-i)[:,None]
    a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
# ---- pièces communes
def rivet(s,x,y,r,mat='iron'): m=s.disc(x,y,r); Y,X=s.xy(); s.put(m,np.sqrt(np.clip(r*r-(X-x)**2-(Y-y)**2,0,None))*1.1,mat,ink=1.2,shadow=(1.5,2,1.5,.5),grain=.4)
def horn(s,P,r0,r1=.6,ridge=1.,mat='horn',tip=1.):
    m,h,S,U=s.tube(P,r0*(1-np.linspace(0,1,60))**.72+r1); l=S[m].max(); f=S/l; w=S/(r0*.42)+.5*np.abs(U); rg=(np.sin(w*2*np.pi)*.5+.5)*(1-st(f,.55,.85)); s.put(m,h+rg*r0*.085*ridge,mat,t=(1-f)*-.75+.35+.32*rg-.35*st(1-f,.8,1),cavity=.4)
def cord(s,P,r,mat='strap',pitch=3.2,shadow=(2,3,2,.55)):
    m,h,S,U=s.tube(P,r); tw=np.abs(((S/(r*pitch)+U*.45)%1)-.5)*2; s.put(m,h*.8+st(1-tw,.0,.55)*r*.7,mat,t=st(tw,.62,.98)*.8,ink=1.3,shadow=shadow,grain=.5)
def wrap(s,x,y,w,hh,n,mat='strap',tilt=.18):
    """ligature : n tours serrés autour d'une pièce horizontale"""
    for i in range(n): q=x+(i-(n-1)/2)*w/n; m,h,S,U=s.tube([(q+hh*tilt*.5,y-hh/2),(q+w/n*.12,y),(q-hh*tilt*.5,y+hh/2)],w/n*.56); s.put(m,h,mat,ink=1.2,shadow=(1.5,2,2,.5),t=.25*np.abs(U)**3)
def torn(s,x0,y0,x1,y1,seed=0,amp=5,skew=0,step=9):
    """bord de cuir ou de peau déchiré"""
    g=np.random.default_rng(seed); P=[]
    for a,b in(((x0,y0),(x1,y0+skew)),((x1,y0+skew),(x1,y1+skew)),((x1,y1+skew),(x0,y1)),((x0,y1),(x0,y0))):
        a,b=np.array(a,float),np.array(b,float); n=max(int(np.hypot(*(b-a))/step),2); d=(b-a)/np.hypot(*(b-a)); q=np.array([d[1],-d[0]])
        for t in np.linspace(0,1,n,endpoint=False): P.append(a+(b-a)*t+q*g.normal(0,amp*.38)*(1 if g.random()>.16 else 1.9))
    return s.poly(P)
def bullskull(s,x,y,k,horns=True,span=1.,up=1.,mat='bone'):
    """crâne de taureau de face, k = largeur du front en pixels"""
    q=k/100; T=lambda P:[(x+a*q,y+b*q) for a,b in P]; mir=lambda P:P+[(-a,b) for a,b in P[::-1]]
    if horns:
        for g in(-1,1): horn(s,[(x+g*a*q*span,y+b*q*up) for a,b in((36,-42),(74,-50),(124,-44),(166,-72),(178,-124),(160,-176))],20*q,.8,1.)
    out=mir([(0,-62),(26,-60),(45,-52),(50,-36),(46,-22),(56,-8),(55,8),(42,17),(34,32),(29,58),(25,84),(27,104),(22,122),(10,128),(4,120)])
    m=s.poly(T(out),smooth=True); d=s.dist(m); Y,X=s.xy(); a=(X-x)/q;b=(Y-y)/q
    h=np.sqrt(np.clip(1-(1-np.clip(d/(24*q),0,1))**2,0,1))*17*q
    aa=np.abs(a); h+=q*(7*np.exp(-(a/7)**2)*st(b,-40,0)*(1-st(b,60,80))+6*np.exp(-((aa-30)/10)**2-((b+20)/9)**2)-5*np.exp(-(a/11)**2-((b+30)/14)**2)+5*np.exp(-((aa-26)/6)**2-((b-40)/22)**2)-4*np.exp(-((aa-13)/5)**2-((b-38)/26)**2))
    eye=np.clip(1-(((aa-37)*.92+(b-2)*.40)/12.5)**2-((-(aa-37)*.40+(b-2)*.92)/9.5)**2,0,1); nose=(np.abs(aa-7-(b-84)*.02)<6.4*np.sqrt(np.clip(1-((b-90)/24)**2,0,1)))
    h-=q*17*np.sqrt(eye); nd_=s.dist(nose); h-=np.clip(nd_*1.6,0,12*q)
    g=noise(h.shape,(10*q*s.ss,46*q*s.ss),91,3); cr=st(1-np.abs(2*g-1)*9,.35,.95)*st(aa,3,9)*(1-st(eye,0,.2)); h-=1.6*q*cr
    t=1.0*st(eye,.05,.4)+1.0*st(nd_,0,2*q)+.55*cr+.30*st(b,70,128)+.35*st(aa,38,56)-.12
    s.put(m,h,mat,t=t,ink=1.8,cavity=.7); s.paint(st(eye,.10,.42),(.05,.03,.03),.93); s.paint(st(nd_,.6*q,3*q),(.05,.03,.03),.93)
    s.paint(np.exp(-(a/1.1)**2)*(b>-58)*(b<-10)*st(noise(h.shape,(9*q*s.ss,7*q*s.ss),12,2),.35,.6)>.5,(.16,.09,.05),.55)
