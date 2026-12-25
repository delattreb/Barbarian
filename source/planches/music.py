"""Two short pieces made from scratch: war drums and a low horn, then a limping tune for the troll."""
import numpy as np, wave
from scipy.signal import butter,sosfilt,fftconvolve
SR=44100; rng=np.random.default_rng(7)
def bp(x,a,b=None,o=2): return sosfilt(butter(o,[a,b] if a and b else (b or a),'band' if a and b else ('low' if b else 'high'),fs=SR,output='sos'),x)
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-np.maximum(0,t-a)/d)
class Mix:
    def __init__(s,T): s.b=np.zeros(int(T*SR)+SR*3)
    def add(s,x,t,g=1.):
        i=int(t*SR); s.b[i:i+len(x)]+=x[:len(s.b)-i]*g
def drum(f=58,d=.42,snap=.5):
    n=int(SR*1.6); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f*(1+1.6*np.exp(-t/.028)))/SR
    x=np.sin(ph)*env(n,.002,d)+.45*np.sin(ph*1.59+1)*env(n,.002,d*.45)+.25*np.sin(ph*2.3)*env(n,.002,d*.25)
    return np.tanh(1.6*(x+snap*bp(rng.normal(size=n),180,1400)*env(n,.001,.035)*2.2))*.8
def horn(f,T,bend=0,bright=1.):
    n=int(SR*T); t=np.arange(n)/SR; v=1+.004*np.sin(2*np.pi*4.6*t)*np.minimum(1,t/.8)+bend*np.exp(-t/.10); y=np.zeros(n)
    for det in(-.004,.0,.005):
        ph=2*np.pi*np.cumsum(f*v*(1+det))/SR
        for k in range(1,15): y+=np.sin(k*ph+k*det*300)/k*np.exp(-k*(.34/bright))*np.minimum(1,t/(.05+.022*k))
    e=np.minimum(1,t/.12)*np.minimum(1,(T-t)/.35); y=bp(y+.05*bp(rng.normal(size=n),300,1500),60,2600); return np.tanh(y*e*.9)*.6
def reed(f,T,g=1.):   # nasal pipe
    n=int(SR*T); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*6*t)*np.minimum(1,t/.15)-.05*np.exp(-t/.025)))/SR
    y=sum(np.sin(k*ph)*a for k,a in((1,.5),(2,.75),(3,1.),(4,.55),(5,.5),(6,.25),(7,.2))); e=np.minimum(1,t/.018)*np.minimum(1,np.maximum(0,T-t)/.05); return np.tanh(y*e*.45)*g*.5
def tuba(f,T=.30):
    n=int(SR*T); t=np.arange(n)/SR; ph=2*np.pi*np.cumsum(f*(1+.25*np.exp(-t/.018)))/SR; y=sum(np.sin(k*ph)/k**1.1 for k in range(1,8)); return np.tanh(y*np.minimum(1,t/.012)*np.exp(-t/.16)*np.minimum(1,(T-t)/.04))*.6
def wood(f): n=int(SR*.25); t=np.arange(n)/SR; return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*2.7*t))*np.exp(-t/.03)*.5
def rattle(): n=int(SR*.2); return bp(rng.normal(size=n),2500,7000)*env(n,.004,.045)*.6
def room(x,T,w):
    n=int(SR*T); h=bp(rng.normal(size=n),120,4200)*np.exp(-np.arange(n)/SR/(T*.24)); h/=np.sqrt((h**2).sum()); return x+w*fftconvolve(x,h)[:len(x)]
def save(name,x,T,fade=.8):
    x=x[:int(T*SR)].copy(); k=int(fade*SR); x[-k:]*=np.cos(np.linspace(0,np.pi/2,k))**2; x=bp(x,32); x=np.tanh(1.15*x/np.abs(x).max()); x*=.80/np.abs(x).max()
    w=wave.open(name,'w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x*32767).astype('<i2').tobytes()); print(name,T,'rms',round(float(np.sqrt((x**2).mean())),3))
# 7.6 s, 100 beats a minute: the drums tighten up to a last blow
m=Mix(7.6); q=.6
for b,g in((0,1),(.75,.5),(1,.8),(2,1),(2.75,.55),(3,.85),(3.5,.5),(4,1),(4.75,.55),(5,.85),(5.5,.6),(6,1),(6.5,.7),(7,.9),(7.25,.6),(7.5,.8),(7.75,.7),(8,1),(8.33,.7),(8.66,.8),(9,1),(9.25,.75),(9.5,.85),(9.75,.95)): m.add(drum(56 if g>.8 else 74,.42 if g>.8 else .22),b*q,g)
m.add(drum(44,.9,.8),10*q,1.5); m.add(drum(66,.5,.6),10*q+.012,.8)
D=73.42
m.add(horn(D,2.5,-.04),2*q,.75); m.add(horn(D*1.5,1.1,-.03),6*q,.7); m.add(horn(D*1.782,1.25,-.03),7.7*q,.75); m.add(horn(D*2,1.9,-.03,1.4),10*q,.85); m.add(horn(D,1.9,-.03),10*q,.8)
save('../../godot/sons/musique-debut.wav',room(m.b,1.8,.55),7.6,1.1)
# troll: a limp in three (long short), loops; the hit on the head kick is a separate sound played by the game
q=.46; bars=6; m=Mix(bars*3*q); A=110.
S=lambda n:A*2**(n/12)
bass=[(0,-12),(3,-5),(6,-12),(9,-6),(12,-12),(15,-4)]
for k,n in bass:
    m.add(tuba(S(n)),k*q,1.); m.add(tuba(S(n+7),.2),(k+2)*q,.65); m.add(wood(700),(k+2)*q,.35); m.add(rattle(),(k+1.5)*q,.4); m.add(drum(70,.14,.3),k*q,.6)
tune=[(0,.9,12),(1,.4,15),(1.5,.35,14),(2,.8,12),(3,.9,18),(4,.4,17),(4.5,.35,15),(5,.8,14),(6,.4,12),(6.5,.35,15),(7,.4,19),(7.5,.35,18),(8,.8,17),(9,.4,18),(9.5,.35,17),(10,.4,15),(10.5,.35,14),(11,.8,11),(12,.9,12),(13,.4,15),(13.5,.35,14),(14,.8,12),(15,.4,20),(15.5,.35,19),(16,.4,18),(16.5,.35,17),(17,.7,11)]
for b,l,n in tune: m.add(reed(S(n),l*q*.92),b*q+(.02 if b%1 else 0),.62)
x=room(m.b,.8,.28); T=bars*3*q; n=int(T*SR); y=x[:n].copy(); tail=x[n:n+SR]; y[:len(tail)]+=tail   # the tail wraps so that it loops
y=bp(np.tile(y,2),32)[n:]; y=np.tanh(1.1*y/np.abs(y).max())*.72
w=wave.open('../../godot/sons/musique-troll.wav','w'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((y*32767).astype('<i2').tobytes()); print('troll loop',round(T,2),'rms',round(float(np.sqrt((y**2).mean())),3))
# the hit under the head kick: drum and falling reed
m=Mix(1.2); m.add(drum(62,.4,.9),0,1.2); m.add(tuba(S(-12),.5),0,1.); k=int(.5*SR); t=np.arange(k)/SR; ph=2*np.pi*np.cumsum(660*np.exp(-t*1.6))/SR; m.add(sum(np.sin(j*ph)/j for j in(1,2,3,4))*np.exp(-t/.25)*.3,.03,1.); save('../../godot/sons/musique-tete.wav',room(m.b,.8,.3),1.2,.4)
