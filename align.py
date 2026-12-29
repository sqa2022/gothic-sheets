"""Local checks on top of retrieval. Registration works in the projected photo square.
Fit even grid points only; estimate transfer error on odd points. No digitized anchors.
"""
from retrieve import *
W=768
def channels(gray):
    p=cv2.resize(gray.astype(np.float32),(W,W),interpolation=cv2.INTER_AREA)
    f=lambda n:cv2.GaussianBlur(p,(0,0),n)
    return normal(f(.85)-f(4.5),10)*.6+normal(f(2.2)-f(15),19)*.4
def align(x,y,k,dx,dy,flip=True):
    a=channels(x);b=np.ascontiguousarray(orient(channels(y),k,flip))
    shift=np.rint(np.array((dx,dy))*(.77*W/N)).astype(int)
    points=[]
    size=36;reach=39
    for row,c in enumerate(range(104,665,70)):
        for col,r in enumerate(range(104,665,70)):
            u,v=np.array([r,c])+shift
            s=size+reach
            corr=cv2.matchTemplate(b[v-s:v+s,u-s:u+s],a[c-size:c+size,r-size:r+size],cv2.TM_CCOEFF_NORMED)
            _,q,_,(da,db)=cv2.minMaxLoc(corr)
            if q>=.24 and 0<da<reach*2 and 0<db<reach*2:
                points.append([r,c,u+da-reach,v+db-reach,q,(row+col)%2])
    L=np.float32(points).reshape(-1,6)
    train=L[L[:,5]==0];test=L[L[:,5]==1]
    H=np.float32([[1,0,shift[0]],[0,1,shift[1]]])
    fit='shift'
    if len(train)>=7:
        m,ok=cv2.estimateAffine2D(train[:,:2].copy(),train[:,2:4].copy(),ransacReprojThreshold=4.5,maxIters=1000)
        if m is not None and ok.sum()>=6 and np.max(abs(m[:,:2]-np.eye(2)))<.10 and np.max(abs(m[:,2]))<64:
            H=m
            fit='affine'
    pred=L[:,:2]@H[:,:2].T+H[:,2]
    error=np.linalg.norm(pred-L[:,2:4],axis=1)
    hold=L[:,5]==1
    support=(error<=5)&hold
    # Matrix maps source in unit square to already oriented mate in unit square.
    out=H.copy().astype(float);out[:,2]/=W
    return dict(method=fit,H=out.flatten().round(7).tolist(),k=int(k),mirror=flip,n_train=len(train),n_test=len(test),
                n_ok=int(support.sum()),median=round(float(np.median(error[hold])),2) if len(test) else None,
                accepted=bool(fit=='affine' and support.sum()>=6 and support.sum()>=.5*len(test)),
                samples=[list(map(int,p[:4]))+[round(float(p[4]),3),int(p[5]),round(float(e),2)] for p,e in zip(L,error)])
def run():
    rows=list(csv.DictReader((RESULTS/'orientation.csv').open(encoding='utf-8-sig')))
    out={}
    for i,r in enumerate(rows):
        a,b=r['sheet']+'r',r['sheet']+'v'
        out[r['sheet']]=align(read_img(a),read_img(b),int(r['k']),int(r['dx']),int(r['dy']))
    negative=json.load((RESULTS/'no-mate.json').open())['masked_flags']
    controls={}
    for pair in negative+[['HZ-17056','HZ-17056b']]:
        a,b=pair[:2];img1=read_img(a)
        img2=read_img(b) if b!='HZ-17056b' else cv2.imread(str(DATA/'supplement/HZ-17056b.jpg'),0)
        s,p,k,d=compare([feature(img1),feature(img2)],[0])
        controls[a+'|'+b]=dict(score=round(float(s[0,1]),5),**align(img1,img2,int(k[0,1]),*d[0,1]))
    write_json(RESULTS/'alignment.json',out)
    write_json(RESULTS/'challenges.json',controls)
    write_csv(RESULTS/'registration.csv',[dict(sheet=k,**{j:l for j,l in r.items() if j not in ('samples','H')},**dict(zip('abcdef',r['H']))) for k,r in out.items()])
    for subset in [SPLIT['test'],SPLIT['development']]:
        q=[out[k] for k in subset]
        print(len(q),sum(t['accepted'] for t in q),[k for k in subset if not out[k]['accepted']],'median of medians',np.median([t['median'] for t in q if t['accepted']]))
    for k,t in controls.items():print(k,t['score'],t['n_ok'],t['n_test'],t['accepted'],t['median'])
if __name__=='__main__':run()
