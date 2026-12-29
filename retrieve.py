"""Image-only catalogue retrieval. All pairs are scored without identifiers or dimensions.
Feature, compare and compare_both take only pixel arrays / photograph shape. Lower-level
functions never receive an inventory number. A caller joins catalogue labels for evaluation.
"""
from core import *
N=112
MARGIN=17
def normal(d,s):
    scale=cv2.GaussianBlur(d*d,(0,0),s)
    return np.tanh(d/np.sqrt(scale+1.0))
def signal(a,pixels=N):
    # Use only central content. No OCR. Only luminance; avoid red/blue catalogue marks.
    h,w=a.shape[:2]
    crop=a[round(.115*h):round(.885*h),round(.115*w):round(.885*w)]
    g=cv2.resize(crop.astype(np.float32),(pixels,pixels),interpolation=cv2.INTER_AREA)
    def smooth(s):return cv2.GaussianBlur(g,(0,0),s)
    d=normal(g-smooth(2.4),5)*.70 + normal(smooth(.95)-smooth(6.0),9)*.30
    d=d-.7*(d.mean(0,keepdims=True)+d.mean(1,keepdims=True))
    return np.ascontiguousarray(d,dtype=np.float32)
def feature(a):
    return signal(a),np.log(a.shape[1]/a.shape[0])
def vectors(d):
    x=d.reshape(len(d),-1).copy()
    x-=x.mean(1,keepdims=True)
    return x/np.maximum(1e-6,np.linalg.norm(x,axis=1,keepdims=True))
def orient(img,k,mirror):
    return np.rot90(img[:,::-1] if mirror else img,k,axes=(0,1))
def correlations(feats,query_idx,mirror):
    a=np.stack([e[0] for e in feats])
    asp=np.array([e[1] for e in feats])
    sl=slice(MARGIN,N-MARGIN)
    Q=vectors(a[query_idx,sl,sl])
    scores=[]; offsets=[]
    for k in range(4):
        d=np.rot90(a[:,:,::-1] if mirror else a,k,axes=(1,2))
        delta=np.abs(asp[query_idx,None]-(-1)**k*asp[None,:])
        # A scale-invariant log-aspect term from JPEG geometry, softened beyond 3%.
        ratio=.055*np.exp(-delta/.05)+.065*np.exp(-delta/.012)
        peak=np.full((len(query_idx),len(d)),-2.,np.float32)
        loc=np.zeros((*peak.shape,2),np.int8)
        for dx in range(-2,3):
            for dy in range(-2,3):
                view=d[:,MARGIN+dy:N-MARGIN+dy,MARGIN+dx:N-MARGIN+dx]
                r=Q@vectors(view).T
                better=r>peak
                loc[better]=[dx,dy];peak[better]=r[better]
        scores.append(np.stack([peak,peak+ratio],axis=0))
        offsets.append(loc)
    return np.stack(scores),np.stack(offsets)
def compare(feats,query_idx,mirror=True):
    S,dx=correlations(feats,query_idx,mirror)
    take=S[:,1].argmax(axis=0)
    i,j=np.indices(take.shape)
    return S[:,1].max(axis=0),S[:,0].max(axis=0),take,dx[take,i,j]
if __name__=='__main__':
    # Development queries only. Other images are galleries.
    dev=SPLIT['development']
    codes=files()
    qcodes=[q for q in dev if q+'r' in codes and q+'v' in codes]
    print('dev',len(qcodes),'gallery',len(codes))
    idx=[codes.index(q+'r') for q in qcodes]
    features=[feature(read_img(k)) for k in codes]
    s,p,rot,off=compare(features,idx)
    ranks=[]
    for i,q in enumerate(qcodes):
        j=codes.index(q+'v')
        s[i,idx[i]]=p[i,idx[i]]=-1
        true=s[i,j]
        rank=1+int((s[i]>true).sum())
        rp=1+int((p[i]>p[i,j]).sum())
        ranks.append((rank,rp))
        print(q,'rank',rank,rp,'score',round(true,3),'k',rot[i,j],off[i,j],'gap',round(true-np.max(np.delete(s[i],j)),3))
    print('dev top 1',np.mean(np.array(ranks)==1,axis=0))

