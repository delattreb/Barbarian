"""Build the barbarian body from MakeHuman data. Returns numpy geometry, bones, weights."""
import json,os,zipfile,numpy as np
P=os.environ.get('MAKEHUMAN',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','makehuman'))+'/'   # mh/ and md/, see the README
D=P+'md/package/public/data/'
def load():
    d=json.load(open(D+'models/human_full_size.json'))
    V=np.array(d['vertices']).reshape(-1,3)
    f=np.array(d['faces']).reshape(-1,10 if d['faces'][0]&1 else 11)
    return d,V,f
def morph(V,targets):
    z=zipfile.ZipFile(P+'mh/makehuman/data/targets.npz'); V=V.copy()
    for n,w in targets.items():
        i=np.load(z.open('targets/%s.index.npy'%n)); v=np.load(z.open('targets/%s.vector.npy'%n))
        V[i]+=v*1e-3*w
    return V
