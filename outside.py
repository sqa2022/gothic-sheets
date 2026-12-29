"""Supplemental verification with all nine further r/v pairs exposed by this export."""
from core import *
import collect
from retrieve import feature,compare
def extra():
    db=load()
    return sorted(k[:-1] for k in db if k.endswith('r') and k[:-1]+'v' in db and k not in SPLIT['universe'])
def inputs():
    p=DATA/'other'
    collect.IMAGES=p/'studies';collect.PAGES=p/'details'
    for f in [collect.IMAGES,collect.PAGES]:f.mkdir(exist_ok=True,parents=True)
    return collect.IMAGES,collect.PAGES
def download():
    inputs()
    db=load()
    for s in extra():
        for k in [s+'r',s+'v']:
            print(k,collect.collect(db[k]),flush=True)
def test():
    img,detail=inputs()
    add=[s+t for s in extra() for t in 'rv' if (img/(s+t+'.jpg')).exists()]
    ks=files()+add
    feats=[feature(read_img(c)) if c not in add else feature(cv2.imread(str(img/(c+'.jpg')),0)) for c in ks]
    q=[ks.index(c) for c in add]
    S,P,K,D=compare(feats,q)
    rows=[]
    for stem in extra():
        a,b=stem+'r',stem+'v'
        if a in add and b in add:
            i=add.index(a);j=ks.index(b)
            s=S[i];p=P[i]
            s[q[i]]=p[q[i]]=-1
            rows.append(dict(sheet=stem,rank=int(np.sum(s>=s[j]-1e-7)),texture_rank=int(np.sum(p>=p[j]-1e-7)),
                          score=round(float(s[j]),4),top=ks[s.argmax()],gallery=len(ks)))
            print(rows[-1])
    write_csv(RESULTS/'outside.csv',rows)
if __name__=='__main__':
    if '--collect' in sys.argv:download()
    test()
