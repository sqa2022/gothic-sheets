"""Physical extent, internal alignment and stroke tests for five selected groups.
All readings are from the distributed photographs. Run after atlas.py.
"""
from itertools import combinations
from core import HOME, RESULTS, json, np, cv2, read_img, write_json, write_csv, meta

def read(p):
    return json.loads((HOME/p).read_text(encoding='utf-8-sig'))

survey = read('protocol/transfers.json')
groups = survey['groups']
legacy = read('protocol/survey.json')['sheets']
catalogue = {r['id']:r for r in read('results/catalogue.json')}
for key,doc in groups['Vienna'].items():
    for field in ('frame','points'):
        doc[field] = legacy[key][field]
unit = np.array([[0,0],[1,0],[1,1],[0,1]],float)

def project(a,b,points):
    m = cv2.getPerspectiveTransform(np.float32(a),np.float32(b))
    p = np.c_[points,np.ones(len(points))] @ m.T
    return p[:,:2]/p[:,2:]

def calibration(key,doc):
    mm = np.array(catalogue[key]['size'][::-1])
    paper = np.array(doc['paper'])
    pixels = paper[2:] - paper[:2]
    assert np.all(pixels>500) and abs((mm/pixels)[0]/(mm/pixels)[1]-1)<.025
    return mm,pixels

def measure(key,doc):
    mm,pixels = calibration(key,doc)
    frame = np.array(doc['frame'],float)
    points = np.array(doc['points'],float)
    span = np.array([abs((frame[[1,2],0]-frame[[0,3],0]).mean()),
                     abs((frame[[2,3],1]-frame[[0,1],1]).mean())])
    physical = span*mm/pixels
    # A fixed perturbation envelope, not an estimate of scanner or paper shrinkage.
    lo = (span-8)*(mm-1)/(pixels+10)
    hi = (span+8)*(mm+1)/(pixels-10)
    dbl = np.linalg.norm((frame-np.roll(frame,1,axis=0))*mm/pixels,axis=1)
    uv = project(frame,unit,points)
    assert abs(dbl[1::2].mean()-physical[0])<1
    assert abs(dbl[::2].mean()-physical[1])<1
    info = dict(id=key,frame=frame,points=points,uv=uv.round(6),
                bounds=doc['paper'],mm=mm,span=physical.round(3),
                low=lo.round(3),high=hi.round(3),
                # Uniform pixel scale from either paper dimension.
                alongWidth=(span*(mm/pixels)[0]).round(3),
                alongHeight=(span*(mm/pixels)[1]).round(3),
                date=meta(key)['fields']['Datierung'])
    if key in groups['Meisenheim']:
        x,y = (points*mm/pixels).T
        horiz = np.mean([x[1]-x[0],x[5]-x[4]])
        inner = x[3]-x[2]
        rise = np.mean([y[4]-y[0],y[5]-y[1]])
        info['boss'] = dict(span=round(horiz,2),inner=round(inner,2),rise=round(rise,2),
                             spacingRatio=round(horiz/inner,4),aspect=round(rise/inner,4))
    return info

def pairs(group,docs):
    for a,b in combinations(docs.values(),2):
        # Compare points using only the frame corners for alignment.
        p,q = np.array(a['uv']),np.array(b['uv'])
        span = (a['span']+b['span'])/2
        err = np.linalg.norm((p-q)*span,axis=1)
        src = np.array(a['points'])
        dst = project(b['frame'],a['frame'],np.array(b['points']))
        fixed = np.linalg.norm((p-.5)*a['span']-(q-.5)*b['span'],axis=1)
        sep = np.maximum(b['low']-a['high'],a['low']-b['high'])
        yield dict(group=group,a=a['id'],b=b['id'],n=len(p),
                    widthRatio=round(b['span'][0]/a['span'][0],5),
                    heightRatio=round(b['span'][1]/a['span'][1],5),
                    gapX=round(max(0.,sep[0]),2),gapY=round(max(0.,sep[1]),2),
                    medianMm=round(np.median(err),3),maxMm=round(err.max(),3),
                    medianPct=round(100*np.median(err)/min(span),3),
                    sameSizeMedianMm=round(np.median(fixed),3),
                    reprojectionPx=round(np.median(np.linalg.norm(src-dst,axis=1)),3))

def values(im,xy):
    return cv2.remap(im,*(np.ascontiguousarray(a,dtype='float32') for a in np.moveaxis(xy,-1,0)),
                     cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)

def ink(im,p,q,reach=14):
    # Same search for every direction. Use only the inner part to omit joints.
    p,q = np.array(p)*860,np.array(q)*860
    normal = np.array([p[1]-q[1],q[0]-p[0]])/np.linalg.norm(q-p)
    u = np.linspace(.13,.87,141)[None,:,None]
    shift = np.arange(-reach,reach+.1,1)
    l,r = np.meshgrid(shift,shift)
    left,right = p+l.reshape(-1,1,1)*normal,q+r.reshape(-1,1,1)*normal
    path = left*(1-u)+right*u
    contrast = (values(im,path+normal*3)+values(im,path-normal*3))*.5-values(im,path)
    score = np.median(contrast,axis=1)
    best = np.argmax(score)
    return dict(signal=round(float(score[best]),2),
                start=(left[best,0]/860).round(6).tolist(),end=(right[best,0]/860).round(6).tolist(),
                coverage=round(float((contrast[best]>5).mean()),3))

def star(key,doc,reach):
    H = cv2.getPerspectiveTransform(np.float32(doc['frame']),np.float32(860*unit))
    im = cv2.warpPerspective(read_img(key).astype('float32'),H,(861,861))
    yield from stroke_search(key,im,reach)

def stroke_search(key,im,reach):
    routes = dict(centre=[[2/3,.7667],[.5,1]],side=[[.5667,2/3],[1/3,1]],
                  bypass=[[2/3,.7667],[1/3,1]])
    # Four rotations of the same three segments and their mirror images.
    for edge in ['bottom','right','top','left']:
        for hand in [1,-1]:
            for kind,coords in routes.items():
                p,q = (np.array(coords)-.5)*[hand,1]
                for _ in range(['bottom','right','top','left'].index(edge)):
                    p,q = np.array([p[1],-p[0]]),np.array([q[1],-q[0]])
                yield dict(id=key,edge=edge,hand=hand,route=kind,**ink(im,p+.5,q+.5,reach))

def projection():
    out = {}
    for key,doc in survey['verso'].items():
        mm,pixels = calibration(key,doc)
        pts = np.array(doc['trace'])*mm/pixels
        diff = np.diff(pts,axis=0)
        angle = np.unwrap(np.arctan2(diff[:,1],diff[:,0]))
        out[key] = dict(path=doc['trace'],edges=np.linalg.norm(diff,axis=1).round(3),
                        turns=np.rad2deg(np.diff(angle)).round(2),points=pts)
    a,b = [x.pop('points') for x in out.values()]
    # Align only by a half turn and the corner where the projection starts.
    delta = (a-a[1])+(b-b[1])
    return dict(fragments=out,errors=np.linalg.norm(delta,axis=1).round(2),
                aligned=[(a-a[1]).round(3),(b[1]-b).round(3)])

def corner_profiles():
    ref = survey['choir']
    a,b = survey['verso'].keys()
    def survey_line(label,trace,mm,group):
        x = np.array(trace)*mm
        moves = np.diff(x,axis=0)
        e = np.linalg.norm(moves,axis=1)
        turn = np.diff(np.unwrap(np.arctan2(moves[:,1],moves[:,0])))
        return dict(label=label,group=group,run=round(e[0],2),arm=round(e[1],2),
                    cap=round(e[2],2),returnArm=round(e[3],2),
                    capRatio=round(e[2]/e[0],4),turn=round(abs(np.degrees(turn[0])),2))
    for k in [a,b]:
        mm,px = calibration(k,survey['verso'][k])
        yield survey_line(k,survey['verso'][k]['trace'],mm/px,'mm')
    yield survey_line(b+' B',ref['other'],mm/px,'mm')
    for i,run in enumerate(ref['runs']):
        yield survey_line(f'{i+1}A',run[4::-1],1,'px')
        yield survey_line(f'{i+1}B',run[3:],1,'px')

def historical():
    ref = survey['choir']
    doc = projection()
    doc.update(ref)
    key = 'HZ-17053v'
    mm,px = calibration(key,survey['verso'][key])
    doc['otherCapMm'] = round(np.linalg.norm(np.diff(ref['cap'],axis=0)*mm/px),2)
    doc['profiles'] = list(corner_profiles())
    # Compare twelve directed steps through the recess, in sequence.
    a,b = [np.diff(np.array(ref[j])*s,axis=0) for j,s in [('elbow',mm/px),('schmidtElbow',1)]]
    doc['angles'] = np.degrees(np.arccos(np.clip((a*b).sum(1)/np.linalg.norm(a,axis=1)/np.linalg.norm(b,axis=1),-1,1))).round(2)
    # Bound cap/run under coordinate shifts up to two pixels per axis
    # with millimetres per pixel held fixed.
    for r in doc['profiles']:
        tol = 2*2**.5*2
        if r['group']=='mm':
            k = r['label'].split()[0]
            tol *= max(np.divide(*calibration(k,survey['verso'][k])))
        r['lower'] = round((r['cap']-tol)/(r['run']+tol),4)
        r['upper'] = round((r['cap']+tol)/(r['run']-tol),4)
    return doc

def circle_score(im,point,pitch,reach,step=1):
    """Fit a circular ink trace. Maximise median centreline contrast over 96 rays."""
    alpha = np.arange(96)*np.pi/48
    rays = np.stack([np.cos(alpha),np.sin(alpha)],axis=1).astype('float32')
    d = np.arange(-reach,reach+1,step,dtype='float32')
    radii = np.arange(np.floor(.049*pitch),np.ceil(.105*pitch)+.2,.5,dtype='float32')
    ix,iy = np.meshgrid(d,d)
    centres = np.c_[ix.ravel(),iy.ravel()]+point
    vals = []
    for batch in np.array_split(centres,1+len(centres)//140):
        shifts = batch[:,None,:]+np.zeros((1,len(radii),1))
        xy = shifts.reshape(-1,1,2)+np.tile(radii,len(batch))[:,None,None]*rays
        line = (values(im,xy-3*rays)+values(im,xy+3*rays))*.5-values(im,xy)
        contrast = np.median(line,axis=1).reshape(len(batch),-1)
        i,j = np.unravel_index(np.argmax(contrast),contrast.shape)
        vals.append((float(contrast[i,j]),*batch[i].tolist(),float(radii[j])))
    return max(vals)

def circles(docs):
    for key,doc in docs.items():
        im = read_img(key).astype('float32')
        p = np.array(doc['points'])
        pitch = np.linalg.norm(p[3]-p[2])
        predicted = [p[2]-.5*(p[3]-p[2]),p[3]+.5*(p[3]-p[2])]
        for idx,q in enumerate([*p,*predicted]):
            # Search within four pixels of a read centre. For the two inferred end
            # positions allow larger deviations, as the pitch is extrapolated.
            reach = 4 if idx<6 else int(.055*pitch)
            score,x,y,r = circle_score(im,q,pitch,reach)
            yield dict(id=key,station=idx+1,seedX=float(q[0]),seedY=float(q[1]),reach=reach,
                       cx=x,cy=y,radius=r,score=round(score,3))

def boss_readings(docs,rings):
    # Feet of the transverse axis are stations 3 and 4. The remaining four
    # measurements test the proportions after normalising this one interval.
    readings = {}
    for key,doc in docs.items():
        m,p = calibration(key,groups['Meisenheim'][key])
        fresh = np.array([[r['cx'],r['cy']] for r in rings if r['id']==key][:6])
        readings[key] = {}
        for name,pts in [('read',np.array(doc['points'])),('fit',fresh)]:
            vals = pts*m/p
            z = vals[:,0]+1j*vals[:,1]
            u = (z-z[2])/(z[3]-z[2])
            readings[key][name]=np.c_[u.real,u.imag][[0,1,4,5]]
        # Bound the change in vertical pitch / inner span if the centres move
        # by up to three pixels per axis in addition to the paper perturbations.
        x,y = np.array(doc['points']).T
        w,h = x[3]-x[2],(y[4]+y[5]-y[0]-y[1])/2
        bounds = [((h+6*s)*(m[1]+s)/(p[1]-10*s))/((w-6*s)*(m[0]-s)/(p[0]+10*s)) for s in [-1,1]]
        doc['boss']['bounds'] = np.round(bounds,4)
        doc['boss']['fitAspect']=round(float(np.mean(readings[key]['fit'][2:,1]-readings[key]['fit'][:2,1])),4)
    out = []
    for a,b in combinations(readings,2):
        row=dict(a=a,b=b)
        for name in ['read','fit']:
            gap=np.linalg.norm(readings[a][name]-readings[b][name],axis=1)*100
            row[name]=round(np.mean(gap),3)
            row[name+'Max']=round(max(gap),3)
        out.append(row)
    return out

def sensitivity():
    # Re-run the full three-route test with two alternative search widths,
    # as well as the principal 14-pixel test.
    for key,doc in groups['Star'].items():
        for reach in [8,14,20]:
            rows=list(star(key,doc,reach))
            for r in rows:
                yield dict(reach=reach,**r)

def from_axis(docs):
    # Repeat the search using only the two inner centres. The mid-height
    # between both model predictions defines a single search window per boss.
    for key,doc in docs.items():
        im = read_img(key).astype('float32')
        l,r = np.array(doc['points'][2:4])
        v = r-l
        d = np.linalg.norm(v)
        h = (1+np.sqrt(3)/2)/4
        low = np.array([-v[1],v[0]])
        for i,(x,y) in enumerate([(-.75,-h),(.75,-h),(-.75,h),(.75,h)]):
            point = np.rint((l+r)/2 + x*v+y*low)
            # Coarse grid, then a fine search within two pixels.
            reach = int(.075*d)
            score,cx,cy,_ = circle_score(im,point,d,reach,step=2)
            fine = circle_score(im,np.array([cx,cy]),d,2)
            score,x1,y1,radius = fine
            yield dict(id=key,corner=i,seedX=int(point[0]),seedY=int(point[1]),reach=reach,
                       cx=x1,cy=y1,radius=radius,score=round(score,3),
                       offset=round(np.linalg.norm(np.array([x1,y1])-doc['points'][[0,1,4,5][i]]),2))

def triangle_error(points,height):
    """Two axial centres fix origin, direction and scale. Four other centres are read separately."""
    p = points[...,0]+1j*points[...,1]
    base = p[...,2,None]
    delta = p[...,3,None]-base
    obs = p[...,[0,1,4,5]]
    pred = .5+np.array([-.75,.75,-.75,.75])+1j*height/2*np.array([-1,-1,1,1])
    return abs((obs-base)/delta-pred)*100

def model_tests(rings,axis):
    rng = np.random.default_rng(292026)
    for key,doc in groups['Meisenheim'].items():
        mm,px = calibration(key,doc)
        p = np.array(doc['points'])
        fit = np.array([[r['cx'],r['cy']] for r in rings if r['id']==key][:6])
        automatic = p.copy()
        automatic[[0,1,4,5]] = [[r['cx'],r['cy']] for r in axis if r['id']==key]
        # These draws stress the reading. They do not sample independent drawings.
        N = 4096
        paper = np.array(doc['paper'])+rng.uniform(-5,5,(N,4))
        scale = (mm+rng.uniform(-1,1,(N,2)))/(paper[:,2:]-paper[:,:2])
        samples = (p+rng.uniform(-3,3,(N,6,2)))*scale[:,None,:]
        for name,base in [('read',p*mm/px),('ring',fit*mm/px),('pixels',p),('axis',automatic*mm/px),('stress',samples)]:
            eq = triangle_error(base,np.sqrt(3)/2)
            sq = triangle_error(base,1.)
            yield dict(id=key,reading=name,triangular=round(eq.mean(),3),
                       equalHeight=round(sq.mean(),3),n=len(np.atleast_2d(eq)),
                       triangularCloser=int((eq.mean(axis=-1)<sq.mean(axis=-1)).sum()))

def inspect_paper():
    counts = {}
    for key,r in catalogue.items():
        if r['meder']:
            counts.setdefault(r['meder'],set()).add(key.rstrip('rv'))
    output = []
    for group,docs in groups.items():
        for key in docs:
            entry = catalogue[key]
            meder = entry['meder']
            mate = entry['mate']
            output.append(dict(group=group,id=key,date=meta(key)['fields']['Datierung'],
                         meder=meder,stems=len(counts[meder]) if meder else '',
                         wording=entry['wm'],back=mate,backTitle=catalogue[mate]['title'] if mate else '',
                         backDate=meta(mate)['fields'].get('Datierung','') if mate else '',
                         source=entry['src']))
    return output

def stress_star():
    # Use native colour channels separately so the result can be checked
    # against a local stain, fold or discoloured material.
    for key,doc in groups['Star'].items():
        H = cv2.getPerspectiveTransform(np.float32(doc['frame']),np.float32(860*unit))
        im = cv2.warpPerspective(read_img(key,True).astype('float32'),H,(861,861))
        for ch,name in enumerate('BGR'):
            for r in stroke_search(key,im[:,:,ch],14):
                yield dict(channel=name,**r)

def run():
    evidence = {g:{k:measure(k,d) for k,d in sheets.items()} for g,sheets in groups.items()}
    tests = [r for g,docs in evidence.items() for r in pairs(g,docs)]
    reps = list(sensitivity())
    strokes = [dict(r) for r in reps if r['reach']==14]
    for r in strokes:
        frame = evidence['Star'][r['id']]['frame']
        r['photo'] = project(unit,frame,np.array([r['start'],r['end']])).round(2)
    bosses = list(circles(evidence['Meisenheim']))
    check = boss_readings(evidence['Meisenheim'],bosses)
    choir = historical()
    axis = list(from_axis(evidence['Meisenheim']))
    write_csv(RESULTS/'axis.csv',axis)
    geometry = list(model_tests(bosses,axis))
    paper = inspect_paper()
    write_csv(RESULTS/'triangles.csv',geometry)
    write_csv(RESULTS/'paper.csv',paper)
    write_csv(RESULTS/'star-colour.csv',list(stress_star()))
    write_csv(RESULTS/'rings.csv',bosses)
    write_csv(RESULTS/'choir.csv',choir['profiles'])
    write_csv(RESULTS/'bosses.csv',check)
    write_csv(RESULTS/'transfers.csv',tests)
    write_csv(RESULTS/'star.csv',reps)
    doc = dict(groups=evidence,pairs=tests,strokes=strokes,choir=choir,rings=bosses,checks=check,models=geometry,paper=paper,axis=axis)
    write_json(RESULTS/'transfers.json',doc)
    (RESULTS/'transfers.js').write_text('window.TRANSFERS='+json.dumps(read('results/transfers.json'),ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf8')
    print('groups',len(groups),'sheets',sum(map(len,groups.values())),'pairs',len(tests))
if __name__=='__main__':
    run()
