"""Estimate the aspect of a photographed support. No object dimensions enter the estimator."""
from core import *
def side(a,frac,mode):
    h,w=a.shape
    x=min(w//4,155)
    rows=np.linspace(round(frac*h),round((1-frac)*h)-1,65).astype(int)
    blur=cv2.GaussianBlur(a[:,:x+5],(5,5),.94)
    grad=blur[rows,:x]-blur[rows,4:4+x]
    # Local maximum in each of 65 profiles, preferably a clean step.
    grad[:,:max(1,int(w*.005))]=0
    j=grad.argmax(1); i=np.arange(len(j)); v=grad[i,j]
    take=(v>5)&(j<x-2)
    pos=j+2.
    # Use all candidate point-pairs, eliminating steep and very short baselines.
    u,t=np.triu_indices(len(pos),1)
    valid=take[u]&take[t]&((rows[t]-rows[u])>.20*h)
    u,t=u[valid],t[valid]
    slopes=(pos[t]-pos[u])/(rows[t]-rows[u])
    slopes[np.abs(slopes)>.09]=100
    intercept=pos[u]+slopes*(h*.5-rows[u])
    delta=abs(intercept[:,None]+slopes[:,None]*(rows-h*.5)-pos)
    tol=max(2.4,min(w,h)*.0045)
    if not len(u):return None
    best=np.argmax(np.sum((1-np.minimum(delta/tol,1.)**2)*take,axis=1))
    ok=take&(delta[best]<=tol)
    if ok.sum()<8:return None
    m,b=np.polyfit(rows[ok]-h*.5,pos[ok],1)
    if abs(m)>.09:return None
    return [round(b,2),round(m,5),round(float(ok.mean()),3),round(float(np.median(v[ok])),2)]
def outline(img,alt=False):
    # Four mid-edge intercepts. A second pass uses different rows, and luma instead of blue.
    a=(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY) if alt else img[:,:,0]).astype('float32')
    h,w=a.shape
    e=[side(b,.23 if alt else .10,alt) for b in [a,a[:,::-1],a.T,a.T[:,::-1]]]
    if not all(e):return {}
    left,right,top,bottom=e
    width=w-left[0]-right[0]
    height=h-top[0]-bottom[0]
    return dict(edges=e,w=round(width,2),h=round(height,2),ratio=round(max(width,height)/min(width,height),6),
                support=min(a[2] for a in e),skew=round(max(abs(left[1]+right[1]),abs(top[1]+bottom[1])),4))
def measure(k):
    img=read_img(k,True)
    e=outline(img)
    a=outline(img,True)
    if e and a:
        e.update(control=a['ratio'],change=round(100*abs(e['ratio']/a['ratio']-1),3))
    e['stable']=bool(e and a and e['support']>=.55 and e['skew']<=.025 and e['change']<=1.0)
    return e
def ratios(db,outline):
    items=[]
    for stem in sorted(SPLIT['development']+SPLIT['test']):
        r=stem+'r';v=stem+'v'
        x=dim(db[r]);y=dim(db[v])
        if not x or not y:continue
        a=outline.get(r,{});b=outline.get(v,{})
        xr=max(x)/min(x);yr=max(y)/min(y)
        ar=a.get('ratio');br=b.get('ratio')
        support=meta(r)['fields'].get('Trägermaterial','')
        row=dict(sheet=stem,material=support,recto='x'.join('%g'%n for n in x),verso='x'.join('%g'%n for n in y),
                 same=sorted(x)==sorted(y),stable=bool(a.get('stable') and b.get('stable')),
                 r_label=round(xr,6),v_label=round(yr,6),r_photo=ar,v_photo=br)
        for name,i,j in [('r_r',ar,xr),('r_v',ar,yr),('v_r',br,xr),('v_v',br,yr),('photo',ar,br)]:
            row[name+'_pct']=round((i/j-1)*100,3) if i and j else None
        items.append(row)
    return items
def analyse(db,outline):
    rows=ratios(db,outline)
    write_csv(RESULTS/'measurements.csv',rows)
    for x in rows:
        if x['same']:continue
        print(*[x[k] for k in ('sheet','recto','verso','stable','r_r_pct','r_v_pct','v_r_pct','v_v_pct')])
    errs=[]
    for r in rows:
        if r['same'] and r['stable']:
            errs.append([abs(r['r_r_pct']),abs(r['v_v_pct']),abs(r['photo_pct'])])
    print('stable controls',len(errs))
    if errs:
        print('err pct median/p95/max',np.percentile(errs,[50,95,100],axis=0))
        write_json(RESULTS/'geometry-summary.json',dict(controls=len(errs),
             med_p95_max_r_v_between=np.percentile(errs,[50,95,100],axis=0).round(4),
             agreeing=sum(x['same'] for x in rows),n=len(rows)))
if __name__=='__main__':
    fp=RESULTS/'outlines.json'
    outlines={c:measure(c) for c in files()}
    write_json(fp,outlines)
    analyse(study(),outlines)
