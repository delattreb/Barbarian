# rules.json: clip lengths, travel and hit points shared by every fighter, in scene pixels (272 per metre)
import json,sys
S='../'
m=json.load(open(S+'combattants/t3/a/meta.json')); m['clips']=json.load(open(S+'combattants/n4/a/meta.json')); old=json.load(open(S+'planches/g4/anim.json'))['clips']; C={}
import os
N_=S+'combattants/F2/hero/meta-body.json' if os.path.exists(S+'combattants/F2/hero/meta-body.json') else S+'combattants/n1/d/meta-body.json' if os.path.exists(S+'combattants/n1/d/meta-body.json') else S+'combattants/t3/c/meta-body.json'
NECK=json.load(open(N_)); NECK=NECK.get('clips',NECK)['dec']['neck']; print('neck',N_)
def mono(P):  # samples every 1/30 s of a 42-frame clip, made monotone and smoothed
    import numpy as np
    from scipy.interpolate import PchipInterpolator
    p=np.maximum.accumulate(np.array(P,float)); p=np.clip(p,0,None); p=np.convolve(np.pad(p,2,mode='edge'),[.1,.2,.4,.2,.1],'valid'); p=(p-p[0])/(p[-1]-p[0])*658; f=PchipInterpolator(np.linspace(0,42,len(p)),p)(np.arange(43)); return [round(float(x),2) for x in np.diff(f)]
F=[0,-10,-28,-46,-28,18,74,148,238,313,356,381,406,430,468,539,595,619,634,647,656,658]; B=[0,-3,-11,-24,-39,-63,-119,-190,-228,-252,-277,-303,-346,-421,-510,-585,-641,-686,-704,-686,-668,-658]
sm=lambda t,a,b:(lambda x:x*x*(3-2*x))(min(max((t-a)/(b-a),0),1))
for k,c in m['clips'].items():
    if k in('sf','sb','gf','gb','hd'): continue
    q=dict(n=c['n'],fps=c['fps'],hit=c['hit'],dx=[round(x*1.25,3) for x in c['dx']])
    if c.get('pt'): q['pt']=[round((c['pt'][0]-m['cx'])*1.25),round((c['pt'][1]-m['ground'])*1.25)]
    if k in old and k not in('die','dec','hit','wi','wh','wo','v1','v2','v3'): assert old[k]['n']==q['n'] and old[k]['fps']==q['fps'] and old[k]['hit']==q['hit'],k
    if k in old and old[k].get('pt'): print(k,q['pt'],[old[k]['pt'][0]-418,old[k]['pt'][1]-730])
    C[k]=q
C['ro']['dx']=mono(F); C['rb']['dx']=[-x for x in mono([-x for x in B])]
C['es']['dx']=[90*(sm((i+1)/60,.12,.25)-sm(i/60,.12,.25)) for i in range(C['es']['n'])]
C['dec']['neck']=[[round((a-m['cx'])*1.25),round((b-m['ground'])*1.25)] for a,b in NECK]
for v in('v1','v2','v3'): C[v+'o']=dict(C[v])
json.dump(dict(clips=C),open(S+'../godot/rules.json','w'),separators=(',',':')); print(len(C),sum(C['ro']['dx']),C['ro']['dx'][:12])
