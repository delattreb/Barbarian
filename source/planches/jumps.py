# largest change from one picture to the next, against the clip's own median: reveals jumps
from PIL import Image; import numpy as np,json
from concurrent.futures import ThreadPoolExecutor as X
C=json.load(open('../../godot/regles-colosse.json'))['clips']; D='../combattants/F2/colosse/'
L=lambda k,i:np.asarray(Image.open(f'{D}{k}_{i:03d}.png').convert('RGBA').resize((340,284)))[...,3].astype(float)/255
def j(k):
    a=[L(k,i) for i in range(C[k]['n'])]; d=[np.abs(x-y).sum() for x,y in zip(a,a[1:])]; i=int(np.argmax(d)); return k,round(max(d)),i,round(float(np.median(d))),a[0],a[-1]
R=dict((r[0],r) for r in X(4).map(j,C))
for k,r in R.items(): print(k,r[1:4],end='; ')
print(); print({f'{a}>{b}':round(np.abs(R[a][5]-R[b][4]).sum()) for a,b in(('gd','gw'),('gw','gu'),('gu','idle'),('gw','dec'),('a1','a1r'),('a1r','idle'),('hi','idle'),('lo','crh'),('cr','crh'),('cro','idle'),('pi','ph'),('po','idle'),('ph','pb'),('pb','ph'),('ki','idle'),('es','idle'),('hb','idle'),('cl','idle'),('back','idle'),('fwd','idle'),('hh','idle'),('hl','idle'),('hit','idle'),('gd','dec'),('kk','li'),('li','la'),('gw','gw'),('crh','crh'),('ph','ph'))})
