"""Evaluate frozen gallery retrieval and release the face-level audit trail."""
from retrieve import *
from math import sqrt
from datetime import datetime,timezone
METHODS=['reflected','texture','no_reflection','photo_shape','object_shape','object_mm']
SCORE=.270
MARGIN_MIN=.050
def photo_id(k):return file_sha(IMAGES/(k+'.jpg'))
def gallery():
    return sorted(files(),key=photo_id)
def extract(keys):
    feats=[feature(read_img(k)) for k in keys]
    aspect=np.abs([f[1] for f in feats])
    ratios=-np.abs(aspect[:,None]-aspect[None,:])
    dims=np.log(np.sort([dim(study_db[c]) or [np.nan,np.nan] for c in keys],axis=1))
    long=dims[:,1]-dims[:,0]
    shape=-np.abs(long[:,None]-long[None,:])
    mm=-np.linalg.norm(dims[:,None,:]-dims[None,:,:],axis=2)
    S,P,K,D=compare(feats,list(range(len(keys))))
    N=compare(feats,list(range(len(keys))),False)[0]
    scores=dict(zip(METHODS,[S,P,N,ratios,shape,mm]))
    for s in scores.values():
        s[~np.isfinite(s)]=-np.inf
        np.fill_diagonal(s,-np.inf)
    return scores,K,D
def worst_rank(row,j):
    if j is None or not np.isfinite(row[j]):return None
    return int(np.sum(row>=row[j]-1e-7))
def topk(row,k=5):
    return np.argsort(-row,kind='stable')[:k]
def credible(s):
    order=np.argsort(-s,axis=1,kind='stable')
    best=order[:,0];runner=order[:,1]
    q=np.arange(len(best))
    ok=(s[q,best]>=SCORE)&(s[q,best]-s[q,runner]>=MARGIN_MIN)
    return (best[best]==q)&ok&ok[best]
def interval(x,n):
    z=1.959964
    t=x/n
    m=t+z*z/(2*n)
    d=z*sqrt(t*(1-t)/n+z*z/(4*n*n))
    return [round((m-d)/(1+z*z/n),4),round((m+d)/(1+z*z/n),4)]
def test_hit(keys,s,split,model):
    audit=[]
    flag=credible(s)
    for stem in SPLIT[split]:
        a=stem+'r';b=stem+'v'
        found=a in keys and b in keys
        x=dict(split=split,model=model,sheet=stem,available=found,rank=None,reverse_rank=None,top='',matched_score=None,next_score=None,accept=False)
        if found:
            i,j=keys.index(a),keys.index(b)
            h=s[i]
            t=topk(h)
            if np.isfinite(h[j]):
                x.update(rank=worst_rank(h,j),reverse_rank=worst_rank(s[j],i),
                     top='|'.join(keys[v] for v in np.flatnonzero(h>=h[t[0]]-1e-7)),
                     matched_score=round(float(h[j]),6),next_score=round(float(np.max(np.delete(h,j))),6),
                     accept=bool(flag[i] and t[0]==j and model=='reflected'))
        audit.append(x)
    n=len(audit)
    win=sum(x['rank']==1 for x in audit)
    hits=dict(split=split,model=model,n=n,available=sum(x['available'] for x in audit),top1=win,
              top5=sum((x['rank'] or 1e5)<=5 for x in audit),
              both=sum(x['rank']==x['reverse_rank']==1 for x in audit),
              mrr=round(sum(1/x['rank'] if x['rank'] else 0 for x in audit)/n,4),
              interval=interval(win,n),accepted=sum(x['accept'] for x in audit) if model=='reflected' else None)
    return audit,hits
def masked(keys,s):
    # Remove all designated pair edges before recomputing reciprocal candidates.
    other=s.copy()
    for stem in SPLIT['test']+SPLIT['development']:
        if stem+'r' in keys and stem+'v' in keys:
            i,j=keys.index(stem+'r'),keys.index(stem+'v')
            other[i,j]=other[j,i]=-np.inf
    def flags(h):
        good=credible(h)
        return [(keys[i],keys[j],round(float(h[i,j]),5)) for i,j in enumerate(h.argmax(1)) if good[i] and i<j]
    singles=[k for k in SPLIT['singleton'] if k in keys]
    return dict(single_n=len(singles),single_flags=[p for p in flags(s) if p[0] in singles or p[1] in singles],
                masked_flags=flags(other),original_flags=flags(s))
def neighbours(keys,s,K,D):
    out=[]
    accept=credible(s)
    for i,k in enumerate(keys):
        for pos,j in enumerate(topk(s[i])):
            out.append(dict(query=k,position=pos+1,candidate=keys[j],score=round(float(s[i,j]),6),
                ties=int((abs(s[i]-s[i,j])<1e-7).sum()),k=int(K[i,j]),dx=int(D[i,j,0]),dy=int(D[i,j,1]),
                margin=round(float(s[i,j]-np.max(np.delete(s[i],j))),6),
                flag=int(accept[i] and pos==0)))
    return out
def config():
    return {n:file_sha(HOME/n) for n in ['retrieve.py','evaluate.py','protocol/plan.md','protocol/split.json','protocol/scoring.md']}
def freeze():
    lock=HOME/'protocol/lock.json'
    assert not lock.exists()
    write_json(lock,dict(time=datetime.now(timezone.utc).isoformat(),code=config(),photos={c:photo_id(c) for c in gallery()}))
def evaluate():
    lock=json.loads((HOME/'protocol/lock.json').read_text())
    keys=gallery()
    assert lock['code']==config() and lock['photos']=={c:photo_id(c) for c in keys}
    print('photos',len(keys),'unique hashes',len(set(lock['photos'].values())),flush=True)
    scores,K,D=extract(keys)
    details=[];report=[]
    for split in ['test','development']:
        for model,s in scores.items():
            rows,rec=test_hit(keys,s,split,model)
            details+=rows;report.append(rec);print(rec,flush=True)
    neg=masked(keys,scores['reflected'])
    print('unknown',neg['single_n'],neg['single_flags'],'masked',neg['masked_flags'])
    write_json(RESULTS/'summary.json',report)
    write_json(RESULTS/'no-mate.json',neg)
    write_csv(RESULTS/'ranks.csv',details)
    write_csv(RESULTS/'gallery.csv',neighbours(keys,scores['reflected'],K,D))
    write_csv(RESULTS/'orientation.csv',[dict(sheet=stem,k=int(K[i,j]),dx=int(D[i,j,0]),dy=int(D[i,j,1]),
        score=round(float(scores['reflected'][i,j]),6),coarse_rank=worst_rank(scores['reflected'][i],j)) for stem in sorted(SPLIT['test']+SPLIT['development'])
        if stem+'r' in keys and stem+'v' in keys for i,j in [(keys.index(stem+'r'),keys.index(stem+'v'))]])
if __name__=='__main__':
    study_db=study()
    if sys.argv[1:]==['freeze']:freeze()
    else:evaluate()
