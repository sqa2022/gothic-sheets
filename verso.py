"""Check the same twelve locations in the three separate reverse photographs.

The crop, registration and score are functions of the stored frame, patch
matches and photographs. No hand-marked interior node or lozenge is used.
This is a post-discovery check. Both photographs depict the same support.
"""
from core import *
from vault import SHEETS, project, matrix, gsearch
from align import W

def measure(k, s, alignment):
    assert k.endswith('r')
    mate=k[:-1]+'v'
    h,w=read_img(k).shape
    back=read_img(mate)[:,::-1].copy()
    row=alignment[k[:-1]]
    assert row['k']==0 and row['mirror']
    patches=np.array(row['samples'])
    frame=np.asarray(s['frame'])
    source_axis=project([[u,4] for u in (1,5,7,11)],np.linalg.inv(matrix(frame)))
    search_y=source_axis[:,1]*W/h
    # Use only even-grid 72 px patches with centres more than 114 px
    # from every station ordinate. No measurement of a lozenge enters this fit.
    keep=(patches[:,5]==0)&(np.abs(patches[:,1,None]-search_y)>114).all(axis=1)
    src,rev=patches[keep,:2],patches[keep,2:4]
    fit,ok=cv2.estimateAffine2D(src,rev,method=cv2.RANSAC,ransacReprojThreshold=4.5)
    assert fit is not None and ok.sum()>=6
    fit[:,2]/=W
    U=np.vstack([fit,[0,0,1]])
    M=np.diag([*back.shape[::-1],1]) @ U @ np.diag([1/w,1/h,1])
    mirror_frame=project(frame,M)
    result=gsearch(back,mirror_frame)
    control=max(t['response'] for t in result[4:])
    # A single per-back display window derived from the inner region.
    # All contrast scores use the original unwindowed 8-bit photograph.
    ny,nx=back.shape
    region=back[ny//5:-ny//5,nx//5:-nx//5]
    lo,hi=np.percentile(region,[.5,99.5])
    display=dict(mate=mate,selected=len(src),inliers=int(ok.sum()),
                 fit=U.tolist(),frame=mirror_frame.tolist(),
                 toMirror=np.linalg.inv(matrix(mirror_frame)).flatten().tolist(),
                 window=[int(lo),int(hi)],maximum=control,sites=result[:4])
    return display,[dict(mate=mate,**t,maximum=control,above=bool(t['response']>control)) for t in result]

def run():
    alignment=json.loads((RESULTS/'alignment.json').read_text(encoding='utf8'))
    info={}
    rows=[]
    for k,s in SHEETS['sheets'].items():
        d,z=measure(k,s,alignment)
        rows.extend(z)
        info[k]=d
        print(k,d['window'],d['selected'],d['inliers'],d['maximum'],
              [float(r['response']) for r in d['sites']])
    write_json(RESULTS/'verso.json',info)
    write_csv(RESULTS/'verso.csv',rows)

if __name__=='__main__':
    run()
