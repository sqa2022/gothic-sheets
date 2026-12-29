"""Local line checks at every station, independent of the hand-marked inner nodes.
Contrast units are luminance levels on the 8-bit photograph. Locations are estimated
from the four corners only. This follow-up was designed after seeing the variants.
"""
from core import *
from vault import SHEETS, matrix

def line_score(g, a, b):
    # For each cross-section compare the line with flanks three pixels away.
    # Use the median to keep stains and isolated intersections from driving the fit.
    step = np.linspace(0, 1, 41, dtype=np.float32)
    shift = np.arange(-9, 10, dtype=np.float32)
    nx, ny = np.array([a[1]-b[1], b[0]-a[0]])
    unit = np.array([nx, ny]) / np.hypot(nx, ny)
    x, y = np.meshgrid(shift, shift)
    drift = x.ravel()[:, None]*(1-step) + y.ravel()[:, None]*step
    path = a[None, :] + step[:, None]*(b-a)[None, :]
    def along(offset):
        m = path[None, :, :] + (drift+offset)[:, :, None]*unit
        return cv2.remap(g, np.float32(m), None, cv2.INTER_LINEAR)
    values = (along(-3)+along(3))/2 - along(0)
    scores = np.median(values,axis=1)
    i = np.argmax(scores)
    return float(scores[i]), float(x.ravel()[i]), float(y.ravel()[i])

def experiment():
    rows=[]
    for k, s in SHEETS['sheets'].items():
        H = np.diag([80.,80.,1.]) @ matrix(s['frame'])
        img = cv2.warpPerspective(read_img(k).astype('float32'), H, (960,640))
        g = cv2.GaussianBlur(img,(0,0),.8)
        for letter, u in zip('ABCD', [1,5,7,11]):
            c=np.array([u,4.])
            ends = {'N':np.array([0,-1.65]),'E':np.array([1.,0]),'S':np.array([0,1.65]),'W':np.array([-1.,0])}
            def trace(family, name, a, b):
                score, d1, d2 = line_score(g, 80*(c+a), 80*(c+b))
                rows.append(dict(code=k,station=letter,family=family,segment=name,
                            u1=round(u+a[0],4),v1=round(4+a[1],4),u2=round(u+b[0],4),v2=round(4+b[1],4),
                            start_shift=d1,end_shift=d2,contrast=round(score,3)))
            for side, v in ends.items():
                trace('arm',side,v*(.61/np.linalg.norm(v)),v*.91)
            for ab in ['NE','ES','SW','WN']:
                a,b = (ends[i] for i in ab)
                trace('rim',ab,.8*a+.2*b,.2*a+.8*b)
            print(k, letter, [r['contrast'] for r in rows[-8:]])
    write_csv(RESULTS/'arms.csv',rows)
if __name__=='__main__':
    experiment()
