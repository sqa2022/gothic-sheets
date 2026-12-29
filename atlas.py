"""Generate the catalogue, graph and offline browser index from frozen evidence."""
from core import *
from review import placecode
from vault import SHEETS,matrix
from datetime import date
from urllib.parse import urlsplit
PLACES='Wien|Gaming|Meisenheim|Prag|Esslingen|Steyr|Freiburg|Straßburg|Donnersmark|Pressburg|Monzingen|Mödling|Konstanz|Mainz|Waidhofen an der Ybbs|Melk (?)|Kuttenberg|Melk|Augsburg|Ulm|Krems (?)|Regensburg|Köln|Schwäbisch Gmünd|Wasserburg am Inn|Emmersdorf an der Donau|Wien (?)|Perchtoldsdorf (?)|Krems|München|Nürnberg|Schwallenbach'.split('|')
OTHERS=['HZ-17032','HZ-17054','HZ-17070']
def motif(w):
    if not w or w=='nicht vorhanden':return ''
    for s in ['Waage','Anker','Ochsenkopf','Lilie','Dreiberg','Glocke','Bär','Posthorn','Krone','Leiter','Hand','Wappen','Stadttor']:
        if s.lower() in w.lower().split('quelle')[0]:return s
    if re.search(r'\bP\b',w):return 'P'
    return w.split(' (')[0].strip(' ,')[:56]
def getjson(path):return json.loads((RESULTS/path).read_text(encoding='utf8'))
def rows(fn):
    with (RESULTS/fn).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def ptr(c):
    return c.rstrip('rv')
def evidence():
    db=study()
    lookup={r['source']:k for k,r in db.items()}
    pairs=set(SPLIT['test']+SPLIT['development'])
    image_rows=[];allitems={};network=[]
    sources=collections.defaultdict(list)
    out=getjson('outlines.json')
    for k,row in db.items():
        m=meta(k);props=m['fields'];media=m['media'][0] if len(m['media'])==1 else row['image']
        src=m['source'];title=props['Titel']
        sh=file_sha(IMAGES/(k+'.jpg'));sources[sh].append(k)
        assert media in m['media'] and set(m['captions'])=={'CC BY 4.0'}
        assert k==props['Inventarnummer']
        href='https://creativecommons.org/licenses/by/4.0/'
        credit=row['credit'][0]
        image_rows.append(dict(code=k,title=title,credit=credit,licence='CC BY 4.0',license_url=href,source=src,
             photo=media,export_photo=row['image'],kulturpool_id=row['uid'],sha256=sh,retrieved=m['fetched'][:10],page_sha256=m['html_sha256']))
        other=ptr(k)+('v' if k.endswith('r') else 'r') if ptr(k) in pairs else ''
        wh=read_img(k).shape[::-1];wz=props.get('Wasserzeichen','')
        names=row['artist'];who=names[-1] if names else ''
        if who=='Unbekannt':who=''
        place=title.split(',')[0]
        place=place if place in PLACES else ''
        building=title.split(',')[1].strip() if place and ',' in title else ''
        if re.search('riss|grund|entwurf|Schema|zeichnung|Detail|Aufnahme|Ansicht|^Profil|^Schnitt',building,re.I):building=''
        when=props.get('Datierung','')
        de=when.split(': ',1)[-1]
        yrs=re.findall(r'\b(1[234568]\d\d)\b',de)
        facet=yrs[0][:3]+'0–'+yrs[0][:3]+'9' if yrs else ''
        topic=motif(wz)
        med=re.search(r'Meder\s*WZ\s*(\d+)',wz,re.I)
        group='outgroup' if k in OTHERS else 'range' if 16816<=int(ptr(k)[3:])<=17096 else 'supplement'
        linked=[lookup[x] for x in m['related'] if x in lookup]
        q=dict(id=k,title=title,artist=who,date=de,action=when.split(':')[0],size=dim(row),place=place,building=building,
               geo=out[k].get('ratio'),mate=other,group=group,period=facet,paper=props.get('Trägermaterial',''),wm=wz,type=topic,
               meder=med[1] if med else '',sector=placecode(wz),method=props.get('Material / Technik',''),
               prov=props.get('Provenienz',''),src=src,photo=media,image=list(wh),related=linked,
               split='test' if ptr(k) in SPLIT['test'] else 'development' if other else 'singleton')
        allitems[k]=q
        for target in linked:
            network.append(dict(source=k,kind='catalogue_link',target=target,reason=src))
        if other and k.endswith('r'):
            network.append(dict(source=k,kind='other_face',target=other,reason=ptr(k)))
        for kind,value in [('place',place),('building',(place+', '+building) if building else ''),('artist',who),('period',facet),('motif',topic),('meder',q['meder'])]:
            if value:network.append(dict(source=k,kind=kind,target=kind+'/'+value,reason=value))
    for v in sources.values():
        if len(v)>1:
            for k in v:allitems[k]['samePhoto']=[x for x in v if x!=k]
    for a,b in [('HZ-16906r','HZ-16915r'),('HZ-16906r','HZ-16955r'),('HZ-16955r','HZ-16915r')]:
        network.append(dict(source=a,kind='scheme_hypothesis',target=b,reason='24 internal nodes, protocol/survey.json'))
    write_csv(RESULTS/'edges.csv',network)
    write_csv(RESULTS/'credits.csv',image_rows)
    write_csv(RESULTS/'catalogue.csv',[{k:('|'.join(map(str,x))if isinstance(x,list) else x) for k,x in q.items() if k!='samePhoto'} for q in allitems.values()])
    write_json(RESULTS/'catalogue.json',list(allitems.values()))
    return allitems
def compile_data():
    check=getjson('alignment.json')
    for a in check.values():
        # Display geometrically distributed test patches and provide all patches separately.
        a['samples']=[p for p in a['samples'] if p[5]]
    neigh=collections.defaultdict(list)
    for r in rows('gallery.csv'):
        neigh[r['query']].append([r['candidate'],float(r['score']),int(r['flag']),int(r['k']),int(r['dx']),int(r['dy'])])
    for k,c in check.items():c['confirmed']=bool(neigh[k+'r'][0][2] and neigh[k+'r'][0][0]==k+'v')
    idx=evidence()
    for c in idx:idx[c]['top']=neigh[c]
    stats=getjson('three-plans.json')
    for a,t in SHEETS['sheets'].items():
        t['fromOther']={b:(np.linalg.inv(matrix(t['frame']))@matrix(u['frame'])).flatten().round(12).tolist() for b,u in SHEETS['sheets'].items()}
    extra=getjson('challenges.json')['HZ-17056|HZ-17056b']
    srows=rows('support.csv')
    # Each result list excludes both photographs of the query sheet.
    masked={}
    for c in SHEETS['sheets']:
        masked[c]=[]
        for f in ['masked-pattern.csv' if c=='HZ-16915r' else 'masked-'+c+'.csv','rim-'+c+'.csv']:
            candidates=[r for r in rows(f) if r['score'] and ptr(r['code'])!=ptr(c)]
            assert len(candidates)==407
            masked[c].append(dict(file=f,best=[[r['code'],float(r['score'])] for r in candidates[:3]]))
        s=SHEETS['sheets'][c]
        s['toPhoto']=np.linalg.inv(matrix(s['frame'])).flatten().round(10).tolist()
    package=dict(verso=getjson('verso.json'),masked=masked,arms=rows('arms.csv'),items=idx,alignment=check,piccard=json.loads((DATA/'piccard-lookup.json').read_text(encoding='utf8'))['rows'],extra=extra,stats=stats,survey=SHEETS,summary=getjson('summary.json'),
                       water={z['sheet']:z['status'] for z in rows('watermarks.csv')},
                       evidence={z['a'].rstrip('r'):z for z in srows if z['kind']=='catalogue'},
                       diff=[r for r in rows('measurements.csv') if r['same']=='False'],
                       edges={r['sheet']:r for r in rows('profile-check.csv')},
                       lines=[r for r in rows('line-test.csv') if r['control']=='False'],
                       links=rows('cross-sheet.csv')[:20])
    (RESULTS/'atlas.js').write_text('window.ATLAS='+json.dumps(package,ensure_ascii=False,allow_nan=False,separators=(',',':'))+';\n',encoding='utf8')
    print(len(idx),'face records, graph',len(rows('edges.csv')),'edges, cities',len(set(x['place'] for x in idx.values() if x['place'])),
          'buildings',len([x for x in idx.values() if x['building']]),'Meder entries',len([t for t in idx.values() if t['meder']]))
if __name__=='__main__':compile_data()
