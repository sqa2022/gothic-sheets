"""How exceptional is the three-plan comparison when the lozenges are hidden?
Post-discovery specificity check on the fixed collection. Each of the three drawings serves as the query in turn.
"""
from core import *
from vault import SHEETS
from concurrent.futures import ThreadPoolExecutor
T='HZ-16915r'
def contour(img):
    x=img.astype('float32')
    diff=cv2.GaussianBlur(x,(0,0),1.85)-cv2.GaussianBlur(x,(0,0),.52)
    r=np.maximum(diff,0)
    return np.tanh(.6*r/np.sqrt(1+cv2.GaussianBlur(diff**2,(0,0),4)))
def templates(T=T, wide=False):
    x=read_img(T)
    for u in [17,16,15,14,12,10,8]:
        w,h=12*u,8*u
        H=cv2.getPerspectiveTransform(np.float32(SHEETS['sheets'][T]['frame']),np.float32([[0,0],[w,0],[w,h],[0,h]]))
        src=cv2.warpPerspective(x,H,(w,h),flags=cv2.INTER_LINEAR)
        src=contour(src)
        y,z=np.indices((h,w))/u
        ok=(z>.36)&(z<11.64)&(y>.36)&(y<7.64)
        for j in [1,5,7,11]:
            if wide:
                ok &= np.abs(z-j)+np.abs(y-4)/1.65>1.12
            else:
                ok &= (z-j)**2+(y-4)**2>.84**2
        mask=ok.astype('float32')
        v=(src-src[ok].mean())*mask
        v/=np.linalg.norm(v)
        # Crop to the active template support.
        cut=int(u*.34)
        sl=np.s_[cut:-cut,cut:-cut]
        for tr in range(8):
            orient=lambda a:np.ascontiguousarray(np.rot90(a[:,::-1] if tr>=4 else a,tr%4))
            yield u,tr,orient(v[sl]),orient(mask[sl])
def measure(k,templates,T=T):
    x=read_img(k)
    t=240/max(x.shape)
    photo=cv2.resize(x,None,fx=t,fy=t,interpolation=cv2.INTER_AREA)
    feat=contour(photo)
    squares=feat**2
    best=(-1,0,0,0,0)
    for u,tr,v,m in templates:
        if any(a>b for a,b in zip(v.shape,feat.shape)): continue
        # Score only the unmasked area, including normalization.
        num=cv2.matchTemplate(feat,v,cv2.TM_CCORR)
        den=cv2.matchTemplate(squares,m,cv2.TM_CCORR)
        s=num/np.sqrt(np.maximum(den,.4))
        _,peak,_,(a,b)=cv2.minMaxLoc(s)
        best=max(best,(peak,u,tr,a,b))
    w,u,tr,a,b=best
    tit=meta(k)['fields']['Titel']
    return dict(code=k,query=int(k==T),score=round(w,6) if u else None,unit=u,orientation=tr,x240=a,y240=b,
                vault_title=int(bool(re.search('gewölb|Rippenfigur|Chorjoch',tit,re.I) and 'Grundriss' in tit)))
def experiment(T,wide=False):
    rows=list(templates(T,wide))
    with ThreadPoolExecutor(max_workers=3) as pool:
        allrows=list(pool.map(lambda k:measure(k,rows,T),files()))
    ranked=sorted(allrows,key=lambda x:-(x['score'] or -1))
    name='masked-pattern.csv' if T=='HZ-16915r' else 'masked-'+T+'.csv'
    if wide:name="rim-"+T+".csv"
    write_csv(RESULTS/name,ranked)
    print(T,flush=True)
    for x in [r for r in ranked if r['vault_title'] and r['code']!=T][:4]:print(x['code'],x['score'],x['unit'],x['orientation'],meta(x['code'])['fields']['Titel'][:50])
    print('searched',sum(x['score'] is not None for x in ranked),'vault titles',sum(x['vault_title'] for x in ranked),'vault eligible',sum(x['vault_title'] and x['score'] is not None for x in ranked))
if __name__=='__main__':
    for k in SHEETS['sheets']:
        if '--wide' not in sys.argv:experiment(k)
        experiment(k,True)

