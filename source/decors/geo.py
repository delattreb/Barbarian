"""Procedural forest geometry: numpy arrays (verts, faces, vertex colours), no Blender here."""
import numpy as np
pi=np.pi
_r=np.random.default_rng(3); _T=_r.random(1<<16)
def vn(p):
    i=np.floor(p).astype(np.int64); f=p-i; f=f*f*(3-2*f); o=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                h=((i[...,0]+a)*73856093^(i[...,1]+b)*19349663^(i[...,2]+c)*83492791)&0xffff
                o=o+_T[h]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o
def fbm(p,o=4):
    s=0;a=.5;n=0
    for k in range(o): s=s+a*vn(p*2**k+k*17.3);n+=a;a*=.5
    return s/n
st=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:np.asarray(a)*(1-t[...,None])+np.asarray(b)*t[...,None]
def grid(nu,nv,wrap=False):
    a=np.arange(nu*nv).reshape(nv,nu); b=np.roll(a,-1,1) if wrap else a[:,1:]; a2=a if wrap else a[:,:-1]
    return np.stack([a2[:-1],b[:-1],b[1:],a2[1:]],-1).reshape(-1,4)
def join(L):
    V=[];F=[];C=[];n=0
    for v,f,c in L: V.append(v);F.append(f+n);C.append(np.broadcast_to(c,v.shape));n+=len(v)
    return np.concatenate(V),np.concatenate(F),np.concatenate(C)
def tree_r(th,z,r,seed,flare=1.):
    """trunk radius without bark, also used to lay the snake on it"""
    g=np.random.default_rng(seed); o=0
    for k in range(6):
        a=k*2*pi/6+g.uniform(-.35,.35); w=g.uniform(.20,.34); h=g.uniform(.35,.75)
        d=(th-a-.25*z+pi)%(2*pi)-pi; o=o+np.exp(-(d/w)**2)*(.62*np.exp(-np.maximum(z,-.1)/(h*.50))+.13*np.exp(-np.maximum(z,0)/2.2))
    q=np.stack([np.cos(th)*1.3,np.sin(th)*1.3,z*.8+seed],-1)
    return r*(.86+.10*np.exp(-np.maximum(z,0)/.9)+flare*.8*o+.30*(fbm(q,2)-.5))
BEND=.12
MOSS=[(.085,.135,.022),(.27,.34,.060)]; BARK=[(.215,.150,.105),(.40,.31,.225)]   # a decor may replace these
def trunk(x,y,r,h,seed,nu,nv,moss=1.,bend=.12,back=True,z0=-.12):
    th=np.linspace(0,2*pi,nu,endpoint=False) if back else np.linspace(-pi-.35,.35,nu)
    TH,Z=np.meshgrid(th,np.linspace(0,1,nv)**1.12*(h-z0)+z0); R=tree_r(TH,Z,r,seed); c,s=np.cos(TH),np.sin(TH)
    k=1/max(r,.12); w=fbm(np.stack([c*2,s*2,Z*1.5+seed],-1),2)*1.4
    p=np.stack([c*r*k*5.2+w,s*r*k*5.2+w,Z*k*.62+seed],-1)
    n1=1-np.abs(2*fbm(p,3)-1)*2.6; n2=fbm(np.stack([c*r*34,s*r*34,Z*13],-1),3)
    fur=st(n1,.25,.86); hgt=-fur*.075+(n2-.5)*.035          # furrows, grain
    m=st(fbm(np.stack([c*r*2.6,s*r*2.6,Z*1.5+seed*3],-1),4)+.20*np.exp(-Z/.7)+.10*np.cos(TH-2.6)-.02,.50,.60)*moss
    fz=fbm(np.stack([c*r*48+n2*3,s*r*48+n1,Z*48+n2*3],-1),3); hgt=hgt*(1-.55*m)+m*(.030+.030*fz)
    R=R+hgt*min(r,.6)*1.6
    bx=bend*np.sin(Z*.9+seed)*r*1.5
    V=np.stack([x+c*R+bx-bend*np.sin(seed)*r*1.5,y+s*R,Z],-1).reshape(-1,3)
    col=mix(*BARK,st(n2,.35,.7)); col=mix(col,(.045,.028,.030),fur*.92)
    li=st(fbm(np.stack([c*r*7,s*r*7,Z*7+9],-1),3),.62,.66)*(1-fur)*.55; col=mix(col,(.42,.47,.36),li)
    mc=mix(*MOSS,st(fz*.55+.45*fbm(np.stack([c*r*9,s*r*9,Z*9],-1),2),.34,.66)); col=mix(col,(1,1,1),m*0); col=col*(1-m[...,None])+mc*m[...,None]
    return V,grid(nu,nv,back),col.reshape(-1,3)
def tube(P,R,nu=10,col=(.12,.08,.055)):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); up=np.array([.31,.2,.93]); S=np.cross(T,up); S/=np.linalg.norm(S,axis=1,keepdims=True); U=np.cross(S,T)
    a=np.linspace(0,2*pi,nu,endpoint=False); V=P[:,None]+np.asarray(R)[:,None,None]*(np.cos(a)[None,:,None]*S[:,None]+np.sin(a)[None,:,None]*U[:,None]); return V.reshape(-1,3),grid(nu,len(P),True),np.tile(col,(len(P)*nu,1))
def cat(P,n):
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]; t=np.linspace(0,len(P)-1-1e-9,n); i=t.astype(int); f=(t-i)[:,None]
    a,b,c,d=Q[i],Q[i+1],Q[i+2],Q[i+3]; return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f*f+(3*b-a-3*c+d)*f**3)
# leaf templates: x along the leaf (0..1), y across, z fold; triangles written as degenerate quads
def _fan(pts,fold=.18,curl=.15):
    pts=np.array(pts,float); n=len(pts); mid=np.array([[.45,0]]); q=np.vstack([mid,pts]); z=np.abs(q[:,1])*fold-curl*q[:,0]**2
    f=np.array([[0,1+i,1+(i+1)%n,1+(i+1)%n] for i in range(n)]); return np.c_[q,z],f
OVAL=_fan([(0,0),(.2,.20),(.5,.27),(.8,.14),(1,0),(.8,-.14),(.5,-.27),(.2,-.20)])
IVY=_fan([(0,.0),(-.1,.28),(.12,.5),(.38,.28),(.62,.34),(.7,.16),(1,0),(.7,-.16),(.62,-.34),(.38,-.28),(.12,-.5),(-.1,-.28)],.12,.1)
PINNA=_fan([(0,-.10),(0,.10)]+[(x,y) for k in range(5) for x,y in((.10+.17*k,.17-.024*k),(.17+.17*k,.105-.018*k))]+[(1,0)]+[(x,-y) for k in reversed(range(5)) for x,y in((.17+.17*k,.105-.018*k),(.10+.17*k,.17-.024*k))],.1,.22)
_b=np.linspace(0,1,6); BLADE=(np.concatenate([np.c_[_b,.5*(1-_b**1.6),-.45*_b**2.2],np.c_[_b,-.5*(1-_b**1.6),-.45*_b**2.2]]),np.array([[i,i+1,i+7,i+6] for i in range(5)]))
def leaves(tpl,P,D,N,L,W,C,shade=.25):
    """P base points, D directions, N approximate normals, L lengths, W widths, C colours"""
    t,f=tpl; D=D/np.linalg.norm(D,axis=1,keepdims=True); S=np.cross(N,D); S/=np.maximum(np.linalg.norm(S,axis=1,keepdims=True),1e-6); N=np.cross(D,S); L=np.broadcast_to(L,len(P))[:,None,None]; W=np.broadcast_to(W,len(P))[:,None,None]
    V=P[:,None]+D[:,None]*t[None,:,0:1]*L+S[:,None]*t[None,:,1:2]*W+N[:,None]*t[None,:,2:3]*L
    n=len(t); F=(f[None]+np.arange(len(P))[:,None,None]*n).reshape(-1,4); c=np.repeat(C[:,None],n,1)*(1-shade+2*shade*t[None,:,0:1]); return V.reshape(-1,3),F,c.reshape(-1,3)
def tint(g,n,a,b): return mix(a,b,g.random(n))
def fern(at,g,n=9,L=.6,a=(.050,.105,.022),b=(.20,.29,.050),az=(0,2*pi),up=1.):
    out=[]
    for k in range(n):
        t=az[0]+(az[1]-az[0])*(k+g.uniform(.1,.9))/n; l=L*g.uniform(.7,1.1); h=np.array([np.cos(t),np.sin(t),0]); e=g.uniform(.75,1.15)*up; s=np.linspace(0,1,40)
        P=np.asarray(at)+l*(h*(s*.74)[:,None]+np.array([0,0,1.])*(e*(s*1.55-1.02*s**2.4))[:,None]); T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True)
        side=np.cross(T,[0,0,1.]);side/=np.linalg.norm(side,axis=1,keepdims=True); N=np.cross(side,T); c=tint(g,1,a,b)[0]
        out.append(tube(P[::3],np.linspace(.010,.003,14)*l*1.6,5,c*.7))
        for q in(1,-1):
            i=np.arange(4,39,1 if l>9 else 2); w=np.sin(pi*np.clip((s[i]-.06)/1.0,0,1)**.62)**.9*.30*l+.012
            out.append(leaves(PINNA,P[i],side[i]*q+T[i]*.42-N[i]*.18,N[i],w,w*.80+.016,np.tile(c,(len(i),1))*g.uniform(.82,1.18,(len(i),1))))
    return join(out)
def grass(P,g,H,a=(.075,.125,.026),b=(.26,.33,.070),lean=.55,w=.016):
    n=len(P); t=g.random(n)*2*pi; k=lean*g.random(n); D=np.c_[np.cos(t)*k,np.sin(t)*k,np.ones(n)]; N=np.c_[np.cos(t),np.sin(t),-k]*-1
    return leaves(BLADE,P,D,N,H*g.uniform(.5,1.2,n),w*g.uniform(.7,1.4,n),tint(g,n,a,b))
def clump(c,r,n,g,size=.10,a=(.045,.090,.020),b=(.23,.30,.055),tpl=OVAL,droop=.6):
    d=g.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); P=np.asarray(c)+d*np.asarray(r)*g.uniform(.62,1.05,(n,1)); D=d+g.normal(size=(n,3))*.6+[0,0,-droop]; N=d+g.normal(size=(n,3))*.45+[0,-.2,.5]
    k=st(d[:,2]*.7+g.random(n)*.8,-.3,1.2); s=size*g.uniform(.65,1.25,n); return leaves(tpl,P,D,N,s,s,mix(a,b,k))
def ivy(x,y,r,seed,g,vines,leaf=.085,z1=(1.2,3.2)):
    """vines climbing a trunk, leaves lying on the bark"""
    out=[]
    for k in range(vines):
        n=90; z=np.linspace(.02,g.uniform(*z1),n); th=g.uniform(-2.7,-.2)+np.cumsum(g.normal(size=n))*.035+.30*np.sin(z*g.uniform(1,2.4)+k)
        R=tree_r(th,z,r,seed)+.03; c,s=np.cos(th),np.sin(th); bx=BEND*r*1.5*(np.sin(z*.9+seed)-np.sin(seed)); P=np.c_[x+c*R+bx,y+s*R,z]; out.append(tube(P,np.linspace(.016,.005,n),6,(.15,.095,.055)))
        m=g.integers(170,260); i=g.integers(0,n,m); O=np.c_[c,s,np.zeros(n)][i]; tg=np.c_[-s,c,np.zeros(n)][i]; a=g.uniform(-1.2,1.2,m)[:,None]
        out.append(leaves(IVY,P[i]+O*.03+tg*g.normal(size=(m,1))*.05,tg*a-np.array([0,0,1.])+O*.35,O+g.normal(size=(m,3))*.25,leaf*g.uniform(.6,1.25,m),leaf*g.uniform(.6,1.25,m),tint(g,m,(.035,.085,.026),(.15,.25,.050))))
    return join(out)
def ground(x0,x1,y0,y1,nx,ny,g):
    X,Y=np.meshgrid(np.linspace(x0,x1,nx),y0+(y1-y0)*np.linspace(0,1,ny)**1.8); p=np.stack([X,Y,X*0],-1)
    far=st(Y,1.2,5); z=(fbm(p*.7,3)-.5)*.55*far+(fbm(p*5,3)-.5)*.035*(1-far)+(vn(p*22)-.5)*.010
    dirt=st(fbm(p*np.array([.8,1.5,1])+4,4)+.16*np.exp(-((Y+.25)/1.0)**2)-.10*st(np.abs(X),1.6,3.2),.47,.60); f=fbm(p*15,3)
    c=mix((.075,.105,.024),(.20,.235,.058),st(f,.3,.7)); d=mix((.155,.100,.058),(.33,.235,.14),st(f*.7+.3*vn(p*50),.3,.68)); peb=st(vn(p*17+5),.80,.86); d=mix(d,(.40,.36,.30),peb*.7); c=c*(1-dirt[...,None])+d*dirt[...,None]
    return (np.stack([X,Y,z+peb*dirt*.014],-1).reshape(-1,3),grid(nx,ny),c.reshape(-1,3)),dirt,z
def menhir(x,y,w,h,seed,lean=.08):
    nu,nv=160,200; th=np.linspace(0,2*pi,nu,endpoint=False); TH,Z=np.meshgrid(th,np.linspace(0,1,nv)); c,s=np.cos(TH),np.sin(TH)
    sq=1/(np.abs(c)**3.2+np.abs(s)**3.2)**(1/3.2); top=np.sqrt(np.clip(1-((Z-.90)/.10).clip(0)**2.4,0,1)); pr=np.stack([c*1.6,s*1.6,Z*3+seed],-1)
    R=w*sq*(1-.22*Z)*top*(.86+.34*(fbm(pr,4)-.4)); n=fbm(pr*np.array([5,5,5]),4); crack=st(1-np.abs(2*fbm(pr*1.7,3)-1)*3,.55,.95)
    V=np.stack([x+c*R+lean*Z*h,y+s*R*.6,Z*h*(1+.20*c*top*np.sign(lean))-.05],-1); V[...,1]+=crack*.02
    col=mix((.17,.175,.17),(.38,.38,.345),st(n,.32,.68)); col=mix(col,(.05,.05,.055),crack*.8); m=st(fbm(pr*1.5+7,3)+.35*st(Z,.7,1)+.22*(1-st(Z,0,.3)),.56,.66); col=mix(col,(1,1,1),m*0)*(1-m[...,None])+mix(*MOSS,st(n,.35,.65))*m[...,None]
    return V.reshape(-1,3),grid(nu,nv,True),col.reshape(-1,3)
# ---- the snake
def snake(x,y,r,seed,side,t,tongue=0.,nu=88,n=2400):
    """side +1: trunk on the left, head towards +x. t in 0..1 loops. Built facing +x then mirrored by the caller's trunk angle."""
    B=.098; w=2*pi*t; pts=[];ref=[]
    def on(th,z,k=1.):
        T=th if side>0 else pi-th; q=tree_r(np.array(T),np.array(z),r,seed)+B*k*.80+.018; bx=BEND*r*1.5*(np.sin(z*.9+seed)-np.sin(seed)); return np.array([x+np.cos(T)*q+bx,y+np.sin(T)*q,z]),np.array([np.cos(T),np.sin(T),.25])
    A=np.linspace(-1.25*pi-2*pi,-.30*pi+0*pi,26) # three visible passes over the front
    A=np.linspace(-4.9*pi,-.42*pi,44)
    for k,a in enumerate(A):
        f=k/(len(A)-1); p,o=on(a,.38+1.02*f**1.05,min(1,.25+f*2.2)); pts.append(p);ref.append(o)
    e=pts[-1]; X=np.array([side,0,0.]);Z=np.array([0,0,1.]);Y=np.array([0,1.,0]); sw=np.sin(w);cw=np.cos(w);s2=np.sin(2*w)
    for q,o in(((.21,-.03,.03),(.1,-.7,.8)),((.42,-.10,.05+.008*sw),(0,-.5,1)),((.59,-.17,.17+.014*sw),(-.5,-.35,.9)),((.60+.012*sw,-.20,.335+.018*sw),(-.9,-.2,.4)),((.555+.028*sw,-.20,.475+.018*cw),(-.7,-.1,.7)),((.63+.040*sw,-.21,.590+.020*cw),(-.2,-.1,1)),((.80+.046*sw,-.225-.02*s2,.580+.026*cw),(.12,-.1,1)),((1.00+.048*sw,-.25-.035*s2,.500+.034*cw),(.2,-.12,1))):
        pts.append(e+X*q[0]*1.0+Y*q[1]+Z*q[2]);ref.append(np.array(o)*[side,1,1])
    P=cat(pts,6000);O=cat(ref,6000); L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; tot=L[-1]
    s=np.r_[np.linspace(0,tot-.5,n-700),np.linspace(tot-.5,tot,701)[1:]]; P=np.stack([np.interp(s,L,P[:,k]) for k in range(3)],1); O=np.stack([np.interp(s,L,O[:,k]) for k in range(3)],1); n=len(s)
    T=np.gradient(P,s,axis=0);T/=np.linalg.norm(T,axis=1,keepdims=True); U=O-(O*T).sum(1,keepdims=True)*T;U/=np.linalg.norm(U,axis=1,keepdims=True); S=np.cross(T,U)
    d=tot-s; k=np.array([0,.012,.04,.09,.15,.21,.27,.33,.40,.52,.8]) # distance from the nose
    wid=np.interp(d,k,np.array([.012,.034,.050,.064,.092,.118,.122,.104,.080,.080,.098])); hei=np.interp(d,k,np.array([.010,.026,.038,.050,.072,.080,.076,.070,.068,.074,.098]))
    from scipy.ndimage import gaussian_filter1d as gf
    q=n-700; wid[q:]=gf(wid[q:],14,mode='nearest');hei[q:]=gf(hei[q:],14,mode='nearest'); wid[-1]=hei[-1]=.004
    body=st(d,.45,.9); tail=np.interp(s,[0,.25,1.3],[.12,.4,1.]); br=1+.045*np.sin(w-s*2.2)*body; wid=wid*tail*br;hei=hei*tail*br
    a=np.linspace(0,2*pi,nu,endpoint=False); Aa,_=np.meshgrid(a,s); ca,sa=np.cos(Aa),np.sin(Aa); D=d[:,None]*np.ones(nu); hd=1-st(D,.36,.46)
    ex=np.where(sa>0,.80,.9); cx=np.sign(ca)*np.abs(ca)**ex; sx=np.sign(sa)*np.abs(sa)**np.where(sa>0,1.0,.75)
    brow=hd*np.exp(-((D-.165)/.050)**2)*np.exp(-((np.abs(np.arctan2(sa,np.abs(ca)))-.80)/.26)**2)*(sa>0); sock=hd*np.exp(-((D-.150)/.026)**2)*np.exp(-((np.arctan2(sa,np.abs(ca))-.36)/.22)**2)
    W=wid[:,None]*(cx)+brow*.022*np.sign(ca)-sock*.016*np.sign(ca); H=hei[:,None]*sx+brow*.026
    # scales
    NU=22; ds=2*pi*.098/NU*1.25; uu=Aa/(2*pi)*NU; vv=s[:,None]/ds; p1=uu+vv;p2=uu-vv; c1=np.floor(p1)+.5;c2=np.floor(p2)+.5; f1=np.abs(p1-c1)*2;f2=np.abs(p2-c2)*2; ed=np.maximum(f1,f2); cu=(c1+c2)/2;cv=(c1-c2)/2*ds
    ang=(cu/NU*2*pi)%(2*pi); top=np.abs((ang-pi/2+pi)%(2*pi)-pi); lift=(1-ed**3)*.006*(1-hd*.75)
    W=W+ca*lift;H=H+sa*lift
    V=P[:,None]+S[:,None]*W[...,None]+U[:,None]*H[...,None]
    per=.44; tri=np.abs(((cv/per)%1)-.5)*2; dm=top/1.55+tri*1.0-.80  # <0 inside a saddle
    base=mix((.50,.27,.050),(.34,.13,.030),st(top,.3,1.5)); col=mix(base,(.045,.022,.022),st(-dm,-.14,-.04)); col=mix(col,(.36,.055,.028),st(-dm,.20,.30)); belly=st(top,2.0,2.2); col=mix(col,(.62,.47,.25),belly*0)*(1-belly[...,None])+np.array([.62,.47,.25])*belly[...,None]
    col=col*(1-.62*st(ed,.72,.95)*(1-.5*hd))[...,None]*(.86+.28*_T[(np.abs(c1*131+c2*57).astype(int))&0xffff])[...,None]
    el=np.arctan2(sa,np.abs(ca)); jaw=hd*(el<-.10); hc=mix((.42,.17,.035),(.56,.33,.07),st(D,.02,.25)); hc=mix(hc,(.62,.47,.25),jaw); stripe=st(.085-np.abs(el-.30-.0*D),0,.02)*st(D,.17,.19); hc=mix(hc,(.045,.022,.022),np.maximum(stripe,st(sa,.86,.93)*st(D,.10,.13)))
    hc=hc*(1-.30*st(ed,.78,.95))[...,None]; col=col*(1-hd[...,None])+hc*hd[...,None]
    mouth=hd*np.exp(-((el+.13+.35*np.maximum(D-.16,0)*4)/.050)**2)*(D<.285)*(D>.006); col=col*(1-.95*np.clip(mouth*1.4,0,1))[...,None]
    nos=np.exp(-((D-.022)/.006)**2-((el-.42)/.16)**2); col=col*(1-.9*nos)[...,None]
    parts=[(V.reshape(-1,3),grid(nu,n,True),col.reshape(-1,3))]
    i=np.argmin(np.abs(d-.150)); eyes=[]
    for q in(1,-1):
        th=np.linspace(0,pi,24);ph=np.linspace(0,2*pi,32,endpoint=False);PH,TH=np.meshgrid(ph,th); n3=np.stack([np.sin(TH)*np.cos(PH),np.sin(TH)*np.sin(PH),np.cos(TH)],-1)
        c0=P[i]+S[i]*q*(wid[i]*.86)+U[i]*hei[i]*.36; ax=S[i]*q; ax=ax/np.linalg.norm(ax); f=(n3@ax); fw=n3@T[i]; pup=(np.abs(fw)<.20)&(f>.2); co=np.where(pup[...,None],np.array([.01,.006,.004]),np.array([.95,.52,.02])); eyes.append((c0+n3.reshape(-1,3)*.0235,grid(32,24,True),co.reshape(-1,3)))
    parts+=eyes
    if tongue>.02:
        nose=P[-1]-U[-1]*.012;l=.20*tongue; q=np.linspace(0,1,12)[:,None]
        for z in(1,-1): parts.append(tube(nose+T[-1]*(q-.12)*l+U[-1]*(-.10*l*q**2+z*.16*l*np.maximum(q-.6,0)**1.0*1.6),np.linspace(.0085,.003,12),8,(.42,.02,.03)))
    return join(parts)
