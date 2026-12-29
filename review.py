"""Catalogue diagnostics. Mark positions are transcriptions, not mark identifications from the photos."""
from core import *
from geometry import ratios
from scipy.ndimage import gaussian_filter1d
def placecode(mark):
    found=re.findall(r'\(((?:oben|unten|Mitte) (?:links|rechts|Mitte)|Mitte)\)',mark or '')
    if len(found)!=1:return ''
    return found[0]
def unit(l):
    return np.array([int('rechts' in l)-int('links' in l),int('unten' in l)-int('oben' in l)])
def predict(l,k):
    # The four reflections are involutions in normalized photo coordinates.
    x,y=unit(l)
    q=((-x,y),(y,x),(x,-y),(-y,-x))[k]
    return 'Mitte' if q==(0,0) else ['oben','Mitte','unten'][q[1]+1]+' '+['links','Mitte','rechts'][q[0]+1]
def audit():
    db=study()
    m={k:meta(k)['fields'].get('Wasserzeichen','') for k in db}
    out=[]
    for k,a in json.load((RESULTS/'alignment.json').open()).items():
        u=placecode(m[k+'r']);v=placecode(m[k+'v']);p=predict(u,a['k']) if u else ''
        z='unspecified'
        if u and v:
            if p==v:z='invariant' if p==u else 'reflected'
            else:z='repeated' if u==v else 'other'
        out.append(dict(sheet=k,k=a['k'],recto=u,verso=v,expected=p,status=z,recto_text=m[k+'r'],verso_text=m[k+'v']))
    print('watermarks',collections.Counter(x['status'] for x in out))
    print('exceptional',[(x['sheet'],x['recto'],x['verso'],x['expected']) for x in out if x['status']=='other'][:8])
    write_csv(RESULTS/'watermarks.csv',out)
    print('recorded',sum(bool(s) for s in m.values()),'absent stated',sum(s=='nicht vorhanden' for s in m.values()))
def first(a,t):
    # Independent edge locator. A dark paper step persists to the interior; a thin rule usually does not.
    h,w=a.shape
    profiles=np.median(a[round(.15*h):round(.85*h),:min(w//4,181)],axis=0)
    p=gaussian_filter1d(profiles.astype(float),1.5)
    s=np.arange(8,len(p)-14)
    if len(s)<3:return None
    delta=p[s-5]-p[s+5]
    reliable=(delta>=t)&(p[s-5]-p[s+12]>=.72*t)
    if not reliable.any():return None
    c=s[reliable][0];ix=(abs(s-c)<=7)&reliable
    return int(s[ix][delta[ix].argmax()])
def check(k):
    a=read_img(k,True);h,w=a.shape[:2]
    items=[]
    for plane in [a[:,:,0],a[:,:,1]]:
        for t in [7,12,17]:
            e=[first(p,t) for p in (plane,plane[:,::-1],plane.T,plane.T[:,::-1])]
            if None not in e:
                u,v=w-sum(e[:2]),h-sum(e[2:])
                if min(u,v)>0:items.append([*e,max(u,v)/min(u,v)])
    if not items:return dict(code=k,runs=0,ratio='',left='',right='',top='',bottom='',scatter='',clean=False)
    p=np.median(items,axis=0)
    d=np.max(np.ptp(np.array(items)[:,:4],axis=0))
    return dict(code=k,runs=len(items),ratio=round(p[4],5),left=p[0],right=p[1],top=p[2],bottom=p[3],
                scatter=d,clean=len(items)>=4 and d<=7 and bool(np.max(p[:4])<85))
def edges():
    records=[check(k) for k in split_codes('test')+split_codes('development')]
    write_csv(RESULTS/'profile-edges.csv',records)
    v={r['code']:r for r in records};d=study()
    out=[]
    for k in sorted(SPLIT['test']+SPLIT['development']):
        x,y=[sorted(dim(d[k+t])) for t in 'rv']
        u,h=[v[k+t] for t in 'rv']
        a,b=u['ratio'],h['ratio']
        clean=bool(u['clean'] and h['clean'] and abs(a/b-1)<.01)
        def deviation(p,m):
            return round(100*(p*m[0]/m[1]-1),3) if p else None
        out.append(dict(sheet=k,same=x==y,clean=clean,recto=a,verso=b,recto_recto=deviation(a,x),verso_recto=deviation(b,x),recto_verso=deviation(a,y),verso_verso=deviation(b,y)))
        if x!=y:print(k,clean,a,b,deviation(a,x),deviation(b,y))
    write_csv(RESULTS/'profile-check.csv',out)
    controls=[max(abs(r['recto_recto']),abs(r['verso_verso'])) for r in out if r['clean'] and r['same']]
    print('controls',len(controls),np.percentile(controls,[50,95,100]))
if __name__=='__main__':audit();edges()
