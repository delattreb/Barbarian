# bossrules.py: gathers the boss's frames in combattants/F2/colosse and writes godot/regles-colosse.json (moves, reach and strength), in scene pixels
import json,os,glob,re
H=os.path.abspath('../combattants')+'/'; D=H+'F2/colosse/'; os.makedirs(D,exist_ok=True); C={}
for f in glob.glob(D+'*'): os.remove(f)
def take(dr,meta,keep=None):
    m=json.load(open(H+meta))
    for k,c in m['clips'].items():
        if k in C or keep and k not in keep: continue
        C[k]=dict(c,cx=m.get('cx',609),ground=m.get('ground',943))
        for i in range(c['n']): os.symlink(f'{H}{dr}/{k}_{i:03d}.png',f'{D}{k}_{i:03d}.png')
take('B1','B1/meta.json',('idle','fwd','hi','hit','a1')); take('B2/b','B2/b/meta.json')
C['a1']['pt']=[1071,639]; C['hi']['pt']=[1050,558]  # these two were computed for the first trial, without their point
dev=not os.path.exists(H+'B3/meta.json')
if dev:  # before the end of the computing: lengths only
    C.update({k:dict(c,cx=609,ground=943) for k,c in json.load(open(H+'T9/c/meta.json'))['clips'].items() if k not in C})
    for k,n,f in(('gd',42,60),('gw',42,30),('gu',48,60),('back',48,60),('pb',20,60),('po',12,60),('cro',10,60),('die',130,60)): C[k]=dict(n=n,fps=f,dx=[-x for x in C['fwd']['dx']][:n] if k=='back' else [0]*n,hit=None,cx=609,ground=943)
else: take('B3','B3/meta.json')
take('B3','B3/meta-body.json',('dec','gb','sb')); take('B3','B3/meta-head.json',('hd',))
a=C['a1']; assert a['n']==96; C['a1r']=dict(a,n=48,dx=a['dx'][48:],hit=None); C['a1r'].pop('pt'); C['a1']=dict(a,n=48,dx=a['dx'][:48])
for i in range(48): os.rename(f'{D}a1_{i+48:03d}.png',f'{D}a1r_{i:03d}.png')
R={}
for k,c in C.items():
    if k in('gf','gb','sf','sb','hd'): continue
    q=dict(n=c['n'],fps=c['fps'],hit=c['hit'],dx=[round(x*1.25,3) for x in c['dx']])
    if k in('ex','kk'): q['hit']=None  # played by finale.gd, they strike nobody
    if c.get('pt'): q['pt']=[round((c['pt'][0]-c['cx'])*1.25),round((c['pt'][1]-c['ground'])*1.25)]
    if c.get('neck'): q['neck']=[[round((a-c['cx'])*1.25),round((b-c['ground'])*1.25)] for a,b in c['neck']]
    R[k]=q
bad=[f for f in glob.glob(D+'*') if not os.path.exists(f)]; print('missing',len(bad),bad[:5])
json.dump(dict(clips=R,victim={k:dict(n=n,fps=f,hit=None,dx=[0]*n) for k,n,f in(('kn',63,60),('kl',48,20),('kd',78,60))},gap=300,force=1.25,frail=.7,entrance=5),open('../../godot/regles-colosse.json','w'),separators=(',',':'))
print({k:(c['n'],c['hit'],c.get('pt')) for k,c in R.items()}); print('step',sum(R['fwd']['dx']),'neck',R['dec']['neck'][:1])
