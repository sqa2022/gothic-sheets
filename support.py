"""Independent image channels for a post-hoc check of the retrieval hypotheses.
No thresholds are refitted to the blind search. Compare the observed alignment with offset controls.
"""
from core import *
from align import W,orient
def fields(bgr):
    x=cv2.resize(bgr,(W,W),interpolation=cv2.INTER_AREA)
    v=x.astype('float32')
    # red-blue difference, residual brightness in weakly drawn areas
    c=v[:,:,2]-v[:,:,0]
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY).astype('float32')
    blur=lambda a,b:cv2.GaussianBlur(a,(0,0),b)
    m=abs(g-blur(g,2))
    mask=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7)))<13.
    return np.dstack((blur(c,2)-blur(c,18),blur(g,1.2)-blur(g,7),mask.astype('float32')))
def test(x,y,a):
    xx=fields(x)
    yy=orient(fields(y),a['k'],a['mirror'])
    h=np.float32(a['H']).reshape(2,3)
    h[:,2]*=W
    yy=cv2.warpAffine(yy,h,(W,W),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    z=np.s_[125:643:3,125:643:3]
    def sim(d,e):
        b=yy[125+d:643+d:3,125+e:643+e:3]
        v=xx[z]
        valid=(v[:,:,2]>.9)&(b[:,:,2]>.9)
        u=v[valid,:2].astype(float)
        w=b[valid,:2].astype(float)
        if len(u)<500:return [0,0,float(valid.mean())]
        def norm(u):
            u-=np.median(u,axis=0)
            u=np.tanh(u/(.8+np.median(np.abs(u),axis=0)))
            u-=u.mean(axis=0)
            return u/np.maximum(np.linalg.norm(u,axis=0),1e-6)
        return [*np.sum(norm(u)*norm(w),axis=0),valid.mean()]
    color,density,frac=sim(0,0)
    controls=np.array([sim(i,j)[:2] for i in (-42,0,42) for j in (-42,0,42) if (i,j)!=(0,0)])
    return dict(quiet=round(frac,4),chroma=round(color,4),luma=round(density,4),offset_chroma=round(controls[:,0].max(),4),
               offset_luma=round(controls[:,1].max(),4),gap=round(color-controls[:,0].max(),4))
def run():
    rows=[]
    for stem,a in json.load((RESULTS/'alignment.json').open()).items():
        rows.append(dict(a=stem+'r',b=stem+'v',kind='catalogue',**test(read_img(stem+'r',True),read_img(stem+'v',True),a)))
    for pair,a in json.load((RESULTS/'challenges.json').open()).items():
        x,y=pair.split('|')
        b=read_img(y,True) if not y.endswith('b') else cv2.imread(str(DATA/'supplement/HZ-17056b.jpg'))
        rows.append(dict(a=x,b=y,kind='challenge' if not y.endswith('b') else 'extra',**test(read_img(x,True),b,a)))
    write_csv(RESULTS/'support.csv',rows)
    print('catalogue chroma, quiet luminance, min gap',np.percentile([[v['chroma'],v['luma'],v['gap']] for v in rows if v['kind']=='catalogue'],[0,5,25,50,95],axis=0))
    print(sum(v['gap']>0 for v in rows if v['kind']=='catalogue'),'positive')
    for x in sorted(rows[:139],key=lambda v:v['gap'])[:4]+rows[-7:]:print(*x.values())
if __name__=='__main__':run()
