"""Exploratory search across different catalogue stems, including non-reflected photographs."""
from retrieve import *
from itertools import combinations
def neighbours():
    db=study()
    codes=files()
    idx={k:i for i,k in enumerate(codes)}
    look={v['source']:k for k,v in db.items()}
    links={k:set(look[r] for r in meta(k)['related'] if r in look) for k in codes}
    feat=[feature(read_img(c)) for c in codes]
    sha=[file_sha(IMAGES/(k+'.jpg')) for k in codes]
    # keep direction consistent with the better scoring window
    A=[]
    for mirror in [False,True]:
        corr,offsets=correlations(feat,list(range(len(codes))),mirror)
        p=corr[:,0].max(axis=0)
        k=corr[:,0].argmax(axis=0)
        i,j=np.indices(k.shape)
        A.append((None,p,k,offsets[k,i,j]))
    vals=np.stack([a[1] for a in A])
    ranked=[]
    banned={'HZ-17032','HZ-17054','HZ-17070'}
    for a,b in combinations(codes,2):
        if a.rstrip('rv')==b.rstrip('rv') or a in banned or b in banned:continue
        i,j=idx[a],idx[b]
        if sha[i]==sha[j]:continue
        p=np.stack([vals[:,i,j],vals[:,j,i]])
        side=int(np.argmax(p.mean(axis=0)))
        if p[0,side]<p[1,side]:a,b=b,a;i,j=j,i
        _,_,k,d=A[side]
        ranked.append(dict(a=a,b=b,texture=float(p[:,side].mean()),reflected=int(side),k=int(k[i,j]),dx=int(d[i,j,0]),dy=int(d[i,j,1]),
                 direct=int(a in links[b] or b in links[a]),common=int(bool(links[a]&links[b]))))
    ranked.sort(key=lambda r:-r['texture'])
    for i,r in enumerate(ranked,1):
        r.update(rank=i,texture=round(r['texture'],6))
    write_csv(RESULTS/'cross-sheet.csv',[r for r in ranked if r['rank']<=250 or r['direct'] or r['common']])
    print('gallery',len(ranked),'direct',sum(r['direct'] for r in ranked))
    for r in ranked[:25]:
        print(r['rank'],r['a'],r['b'],round(r['texture'],3),str(r['reflected'])+str(r['k']),r['direct'],r['common'],db[r['a']]['title'][0][:22],db[r['b']]['title'][0][:22])
if __name__=='__main__':neighbours()
