"""Page d'écoute : python3 build.py <dossier des sons extraits (ki, kr, sw, ye)> <gabarit> <page.html> <dossier des WAV retenus>"""
import subprocess,sys,json,base64,os,wave,numpy as np
src,tpl,out,dst=sys.argv[1:]; os.makedirs(dst,exist_ok=True); LIST=[]; R=44100
K=('Kenney, Impact Sounds','https://kenney.nl/assets/impact-sounds'); G=('Kenney, RPG Audio','https://kenney.nl/assets/rpg-audio')
S=('StarNinjas','https://opengameart.org/content/20-sword-sound-effects-attacks-and-clashes'); H=('HaelDB','https://opengameart.org/content/male-gruntyelling-sounds')
BANK=dict(ki=K,kr=G,sw=S,ye=H,lg=('Eldritch Grim','https://opengameart.org/content/evil-laughs-pack'),dl=('Tim Rockk','https://opengameart.org/content/demon-voice'),wi=('AntumDeluge','https://opengameart.org/content/witch-cackle'))
voix=lambda *f:[(f'Voix {i+1}',[('ye/'+x,0,1)]) for i,x in enumerate(f)]
one=lambda *p:[(n,[(f,0,1)]) for n,f in p]
FX=[ # id, titre, usage, candidats : (nom, [(fichier, décalage s, volume, vitesse, durée max s)])
('rire-colosse','Rire du Colosse','Nouveau. Énorme et grave, au fond de son casque',[
 ('Rire de poitrine',[('lg/Laugh_6.mp3',0,1,.9,2.3)]),
 ('Rire de géant',[('lg/Laugh_5.mp3',0,1,.8,2.4)]),
 ('Rire de démon',[('dl/DL_DEMON_MOOHAAA_LAUGH.wav',0,1,.9,2.6)])]),
('rire-troll','Rire du troll','Nouveau. Aigu, moqueur, éraillé',[
 ('Ricanement',[('lg/Laugh_4.mp3',0,1,1.15,2.3)]),
 ('Fou rire',[('lg/Laugh_7.mp3',0,1,1.35,2.2)]),
 ('Gloussement de sorcière',[('wi/witch_cackle-1.ogg',0,1),('wi/witch_cackle-1.ogg',1.1,.9,1.08)])]),
('victoire-levee','Victoire : épée levée','Un long cri triomphant',[
 ('Cri de clan, trois voix',[('ye/3yell1.wav',0,1,.85),('ye/yell10.wav',.05,.8,.8),('ye/2yell4.wav',.1,.8,.75)]),
 ('Colosse',[('ye/3yell6.wav',0,1,.74),('ye/3yell6.wav',.02,.6,.58)])]),
('victoire-plantee','Victoire : épée plantée au sol',"La lame s'enfonce, puis un rugissement",[
 ('Choc et rugissement',[('ki/impactMining_003.ogg',0,.35),('ye/3yell14.wav',.35,1,.7),('ye/yell5.wav',.4,.6,.65)]),
 ('Choc et rugissement profond',[('ki/impactMining_000.ogg',0,.35),('ye/3yell2.wav',.35,1,.62),('ye/2yell11.wav',.4,.6,.55)])]),
('victoire-poing','Victoire : poing sur la poitrine','Trois coups de poing, trois cris',[
 ('Seul',[('ki/impactPunch_heavy_001.ogg',0,.35),('ye/3grunt5.wav',.05,1,.8),('ki/impactPunch_heavy_001.ogg',.55,.35),('ye/3yell4.wav',.6,1,.8),('ki/impactPunch_heavy_003.ogg',1.15,.4),('ye/3yell12.wav',1.2,1,.8)]),
 ('Avec le clan',[('ki/impactPunch_heavy_001.ogg',0,.35),('ye/1yell12.wav',.05,1,.8),('ye/yell13.wav',.07,.8,.8),('ki/impactPunch_heavy_001.ogg',.7,.35),('ye/1yell16.wav',.75,1,.8),('ye/3yell4.wav',.77,.8,.75),('ki/impactPunch_heavy_003.ogg',1.4,.4),('ye/yell2.wav',1.45,1,.8),('ye/3yell12.wav',1.5,.8,.75)])]),
('attaque',"Coup d'épée","La lame fend l'air",one(('Bref','sw/sword.1.ogg'),('Moyen','sw/sword.5.ogg'),('Long','sw/sword.9.ogg'))),
('choc',"Choc d'épées",'Deux lames se rencontrent. Provisoire : bruits de métal, en attendant la banque de chocs',one(('Métal léger','ki/impactMetal_light_003.ogg'),('Métal sonore','kr/metalPot3.ogg'),('Métal plein','kr/metalPot2.ogg'))),
('touche','Coup qui touche','La lame atteint le corps',one(('Tranchant','kr/knifeSlice2.ogg'),('Hachoir','kr/chop.ogg'))+[('Tranchant et choc sourd',[('kr/knifeSlice2.ogg',0,1),('ki/impactPunch_medium_002.ogg',.04,.9)])]),
('parade','Parade',"La garde bloque le coup. Nouvelles propositions : montages d'un impact net et d'un métal qui résonne",[
 ('Acier qui résonne',[('kr/metalLatch.ogg',0,.8),('ki/impactMetal_light_003.ogg',0,.8),('ki/impactBell_heavy_000.ogg',.01,.35)]),
 ('Lame contre lame',[('ki/impactMetal_light_000.ogg',0,1),('kr/metalPot2.ogg',.01,.6),('sw/sword.3.ogg',.03,.35)]),
 ('Blocage lourd',[('ki/impactPlate_heavy_000.ogg',0,1),('ki/impactMetal_light_003.ogg',.01,.7),('kr/metalPot3.ogg',.02,.45)]),
 ('Lame qui glisse',[('ki/impactMetal_light_001.ogg',0,1),('kr/knifeSlice.ogg',.03,.7),('ki/impactBell_heavy_001.ogg',.02,.25)])]),
('pied','Coup de pied','Le pied frappe le torse',one(('Sec','ki/impactPunch_medium_000.ogg'),('Lourd','ki/impactPunch_heavy_000.ogg'),('Étouffé','ki/impactSoft_heavy_003.ogg'))),
('roulade','Roulade','Le corps roule au sol',[
 ('Tissu et herbe',[('kr/cloth1.ogg',0,1),('ki/impactSoft_heavy_001.ogg',.12,.45),('ki/footstep_grass_001.ogg',.42,.5)]),
 ('Cuir et herbe',[('kr/dropLeather.ogg',0,1),('kr/cloth3.ogg',.15,1),('ki/footstep_grass_002.ogg',.45,.5)]),
 ('Corps lourd',[('ki/impactSoft_heavy_002.ogg',0,.6),('kr/cloth1.ogg',.1,1),('ki/impactSoft_heavy_004.ogg',.4,.5)])]),
('cri-attaque',"Cri d'attaque",'Un effort bref, au moment de frapper',voix('1yell4.wav','2yell7.wav','3grunt1.wav','yell12.wav')),
('cri-douleur','Cri de douleur','Le combattant encaisse',voix('1yell5.wav','2yell9.wav','3yell3.wav','yell7.wav')),
('mort','Mort','Le dernier cri',voix('1yell3.wav','2yell8.wav','3yell9.wav','yell11.wav'))]
# écho de clairière, pour les victoires et Le Colosse seulement
rev=np.random.default_rng(1).normal(size=int(.9*R))*np.exp(-np.arange(int(.9*R))/(.16*R)); rev/=np.sqrt((rev**2).sum())
def load(f,k=1,n=None):
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{src}/{f}','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32)
    on=np.where(np.abs(a)>.02*np.abs(a).max())[0]; a=a[max(0,on[0]-200):on[-1]+2000]
    if k!=1: a=np.interp(np.arange(0,len(a)-1,k),np.arange(len(a)),a) # k<1 : plus grave et plus lent
    if n and len(a)>n*R: a=a[:int(n*R)].copy(); f=int(.2*R); a[-f:]*=np.linspace(1,0,f)
    return a
data=[]
for id,t,u,cs in FX:
    L=[]
    for n,parts in cs:
        ls=[(load(f,*k),int(d*R),v) for f,d,v,*k in parts]; m=np.zeros(max(d+len(a) for a,d,_ in ls))
        for a,d,v in ls: m[d:d+len(a)]+=a*v
        if id.startswith(('victoire','rire-colosse')): n2=len(m)+len(rev)-1; z=1<<n2.bit_length(); w2=np.fft.irfft(np.fft.rfft(m,z)*np.fft.rfft(rev,z),z)[:n2]; m=np.pad(m,(0,len(rev)-1))+.3*w2
        # même niveau ressenti pour tous : RMS de la fenêtre de 50 ms la plus forte, crête limitée
        w=R//20; e=np.sqrt(np.convolve(m**2,np.ones(w)/w,'same').max()); m*=.22/e
        m=np.tanh(m/.9)*.9; m[-400:]*=np.linspace(1,0,400); assert .1<np.abs(m).max()<=.9
        mp3=subprocess.run(['ffmpeg','-v','error','-f','f32le','-ar',str(R),'-ac','1','-i','-','-b:a','128k','-f','mp3','-'],input=m.astype(np.float32).tobytes(),capture_output=True,check=True).stdout
        k=len(L)+1; fn=f'{id}-voix{k}.wav' if n.startswith('Voix') else f'{id}-{k}.wav'
        with wave.open(f'{dst}/{fn}','wb') as o: o.setnchannels(1); o.setsampwidth(2); o.setframerate(R); o.writeframes((m*32767).astype('<i2').tobytes())
        LIST.append(f"| {t} | `{fn}` | {n} | "+' + '.join(dict.fromkeys(f'[{f[3:]}]({BANK[f[:2]][1]}) ({BANK[f[:2]][0]})' for f,*_ in parts))+' | CC0 |')
        pk=[round(float(np.abs(b).max()),2) for b in np.array_split(m,48)]
        b=BANK[parts[0][0][:2]]; bs=list(dict.fromkeys(BANK[f[:2]][0] for f,*_ in parts))
        L.append(dict(n=n,f=' + '.join(dict.fromkeys(f[3:] for f,*_ in parts)),b=' et '.join(bs),s=round(len(m)/R,1),p=pk,a=base64.b64encode(mp3).decode()))
    data.append(dict(id=id,t=t,u=u,c=L))
open(out,'w').write(open(tpl).read().replace('/*DATA*/',json.dumps(data,ensure_ascii=False)))
open(f'{dst}/SOURCES.md','w').write('''# Sons du combat retenus

Validés par Bruno le 24/12/2026. WAV mono 16 bits, 44,1 kHz, silences coupés, volumes égalisés.

- Pour un même effet, tirer un son au hasard à chaque fois.
- Pour les cris et la mort, garder la même voix (voix1 à voix4) pour un combattant.
- `choc-*.wav` est provisoire : à remplacer si `sword_clash_-_starninjas_0.zip` arrive.

| Effet | Fichier | Nom | Sources | Licence |
|---|---|---|---|---|
'''+'\n'.join(LIST)+'\n')
