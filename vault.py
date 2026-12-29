"""Three plans, a repeated construction and its fourth station. All readings in JPEG order."""
from core import *
from itertools import combinations
SHEETS=json.loads((HOME/'protocol/survey.json').read_text(encoding='utf8'))
FRAME=np.float32([[0,0],[12,0],[12,8],[0,8]])
def project(x,H):
    p=np.atleast_2d(np.float32(x))
    return cv2.perspectiveTransform(p.reshape(1,-1,2),H).reshape(p.shape).astype(float)
def matrix(p):return cv2.getPerspectiveTransform(np.float32(p),FRAME)
def transform(frm):
    # An affine transformation from four corners is reported alongside the projective fit.
    m=np.linalg.lstsq(np.column_stack((frm,np.ones(4))),FRAME,rcond=None)[0].T
    return np.vstack((m,[0,0,1]))
def distances(p,q):return np.linalg.norm(p-q,axis=-1)
def frame_ratio(p):
    e=distances(p,np.roll(p,-1,axis=0))
    return (e[0]+e[2])/(e[1]+e[3])
def reportpoints(k,v):
    M=matrix(v['frame'])
    u=project(v['points'],M)
    return [dict(code=k,node=label,x=x,y=y,u=round(a,4),v=round(b,4)) for label,(x,y),(a,b) in zip(SHEETS['nodes'],v['points'],u)]
def read_sites(k,v):
    M=matrix(v['frame'])
    items=[]
    for j,(x,t) in enumerate(zip((1,5,7,11),v['diamonds'])):
        q=dict(code=k,station='ABCD'[j],ideal_x=x,ideal_y=4,visible=bool(t),center_x=None,center_y=None,width=None,height=None,diameter=None)
        if t:
            p=project(t,M)
            a,b=p.mean(axis=0);diam=distances(p[:2],p[2:])
            q.update(center_x=round(a,4),center_y=round(b,4),width=round(diam[0],4),height=round(diam[1],4),diameter=round(np.mean(diam),4))
        items.append(q)
    return items
def gsearch(gray,frame):
    """Read line contrast blind to marked internal points. Rectify page frame to 80 pixels per unit.
    Search ±10 pixels around predicted centres over a range of radii. Calculate the mean of the two
    weakest diagonal side responses to reduce matches to a single crossing. 24 control windows
    are displaced vertically by ±0.75, ±1.5 and ±2.5 units from the four sites.
    """
    H=np.diag([80.,80.,1.])@matrix(frame)
    rect=cv2.warpPerspective(gray.astype('float32'),H,(960,640))
    d=cv2.GaussianBlur(rect,(0,0),3.4)-cv2.GaussianBlur(rect,(0,0),.90)
    d=np.clip(d,-8,32)
    cx=np.tile(np.array([1.,5.,7.,11.]),7)*80
    cy=np.repeat(np.array([4.,1.5,2.5,3.25,4.75,5.5,6.5]),4)*80
    # Scan all sites in parallel using four oriented prefix sums.
    grid=np.array([(x,y)for x in range(-10,11) for y in range(-10,11)])
    x=cx[:,None].astype(int)+grid[None,:,0]
    y=cy[:,None].astype(int)+grid[None,:,1]
    def prefixes(img):
        p=np.zeros_like(img)
        p[0]=img[0]
        for j in range(1,len(p)):
            p[j]=img[j]
            p[j,1:]+=p[j-1,:-1]
        return p
    z=prefixes(d)
    back=prefixes(d[:,::-1])[:,::-1]
    best=np.full(len(cx),-100.)
    loc=np.zeros((len(cx),3))
    for r in range(21,51):
        a=round(r*.15);b=r-a
        E=np.stack([z[y-r+b,x+b]-z[y-r+a-1,x+a-1],
                    z[y+b,x-r+b]-z[y+a-1,x-r+a-1],
                    back[y-r+b,x-b]-back[y-r+a-1,x-a+1],
                    back[y+b,x+r-b]-back[y+a-1,x+r-a+1]])/(b-a+1)
        score=np.sort(E,axis=0)[:2].mean(axis=0)
        j=score.argmax(1)
        vals=score[np.arange(len(j)),j];ok=vals>best
        best[ok]=vals[ok];loc[ok]=np.c_[x[ok,j[ok]],y[ok,j[ok]],np.full(ok.sum(),r)]
    return [dict(station='ABCD'[i%4],control=bool(i>=4),u=a/80,v=b/80,pick_u=round(u/80,4),pick_v=round(v/80,4),
                 best_diameter=round(r/40,4),response=round(score,4))for i,(a,b,(u,v,r),score) in enumerate(zip(cx,cy,loc,best))]
def compare(a,b):
    p=SHEETS['sheets'][a];q=SHEETS['sheets'][b]
    def errors(m,n):return distances(project(p['points'],m),project(q['points'],n))
    d=errors(matrix(p['frame']),matrix(q['frame']))
    e=errors(transform(p['frame']),transform(q['frame']))
    t=np.random.default_rng(217)
    samples=np.array([np.median(errors(matrix(p['frame']+t.uniform(-5,5,(4,2))),matrix(q['frame']+t.uniform(-5,5,(4,2)))))for _ in range(1000)])
    return dict(a=a,b=b,median=round(np.median(d),4),median_short_pct=round(100*np.median(d)/8,3),max=round(d.max(),4),
                n=len(d),affine_median=round(np.median(e),4),jitter_p025_p975=np.percentile(samples,[2.5,97.5]).round(4).tolist(),
                residuals=d.round(4).tolist())
def main():
    points=[];sites=[];search=[];widths=[]
    for k,s in SHEETS['sheets'].items():
        points+=reportpoints(k,s)
        temp=read_sites(k,s)
        sites+=temp
        diam=[r['diameter'] for r in temp]
        base=np.median(diam[:3])
        widths.append(dict(code=k,aspect=round(frame_ratio(np.array(s['frame'])),4),diameters=diam,medianABC=round(base,4),
                           changePct=round(100*(diam[3]/base-1),1) if diam[3] else None))
        obs=gsearch(read_img(k),s['frame'])
        search.extend(dict(code=k,**r) for r in obs)
        print(widths[-1])
        print('search',[(j['best_diameter'],j['response']) for j in obs[:4]],'max control',max(j['response'] for j in obs[4:]))
    comparisons=[compare(a,b) for a,b in combinations(SHEETS['sheets'],2)]
    for c in comparisons:print({k:v for k,v in c.items() if k!='residuals'})
    write_csv(RESULTS/'stations.csv',sites)
    write_csv(RESULTS/'landmarks.csv',points)
    write_csv(RESULTS/'line-test.csv',search)
    write_json(RESULTS/'three-plans.json',dict(widths=widths,comparisons=comparisons))
if __name__=='__main__':main()
