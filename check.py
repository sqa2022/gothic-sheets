"""Check the released study without a network connection or re-running retrieval."""
import csv
import gzip
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
def data(name):
    return json.loads((root/name).read_text(encoding='utf8'))
def rows(name):
    with (root/'results'/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def sha(name):
    return hashlib.sha256((root/name).read_bytes()).hexdigest()

def main():
    if not __debug__:
        raise RuntimeError('Run without -O so that the checks are enabled')
    split = data('protocol/split.json')
    lock = data('protocol/lock.json')
    for src, h in lock['code'].items():
        assert sha(src) == h, src
    with gzip.open(root/'data/research-records.json.gz','rt',encoding='utf8') as f:
        records=json.load(f)
    assert len(records)==443
    assert set(split['universe'])==set(lock['photos'])
    assert len(rows('credits.csv'))==425 and len(rows('other-credits.csv'))==18
    seen=set()
    for table, folder in [('credits.csv','data'),('other-credits.csv','data/other')]:
        for obj in rows(table):
            k=obj['code']
            meta=data(f'{folder}/details/{k}.json')
            assert set(meta['captions'])=={'CC BY 4.0'}
            assert meta['source']==obj['source'] and obj['photo'] in meta['media']
            h=sha(f'{folder}/studies/{k}.jpg')
            assert h==obj['sha256'] and k in records
            assert h==lock['photos'].get(k,h)
            seen.add(k)
    assert seen==set(records)
    for obj in data('data/supplement/index.json'):
        assert sha('data/supplement/'+obj['file'])==obj['sha256']
    print('Frozen inputs, 443 records and 445 photo credits OK')
    for model, expected in [('reflected',99),('texture',100),('no_reflection',41),('photo_shape',8),('object_mm',98)]:
        run=[r for r in rows('ranks.csv') if r['split']=='test' and r['model']==model]
        assert len(run)==100 and sum(r['rank']=='1' for r in run)==expected
        if model=='reflected':
            assert max(int(r['rank']) for r in run)<=5
            assert sum(r['accept']=='True' and r['rank']=='1' for r in run)==97
    print('Retrieval counts OK')
    plans=set(data('protocol/survey.json')['sheets'])
    for q in plans:
        for name in ['rim-'+q+'.csv', 'masked-pattern.csv' if q=='HZ-16915r' else 'masked-'+q+'.csv']:
            a=rows(name)
            r=[v for v in a if v['score'] and v['code'].rstrip('rv')!=q[:-1]]
            assert len(a)==425 and len(r)==407
            assert {v['code'] for v in r[:2]}==plans-{q}
            assert all(float(a['score'])>=float(b['score']) for a,b in zip(r,r[1:]))
    assert len(rows('landmarks.csv'))==72
    assert max(r['median_short_pct'] for r in data('results/three-plans.json')['comparisons'])<.82
    arms=rows('arms.csv')
    assert len(arms)==96
    def at_d(a):
        return a['code']=='HZ-16955r' and a['station']=='D'
    assert max(float(a['contrast']) for a in arms if at_d(a) and a['family']=='arm')<1.85
    assert min(float(a['contrast']) for a in arms if not at_d(a) and a['family']=='arm')>8.83
    assert min(float(a['contrast']) for a in arms if at_d(a) and a['family']=='rim')>8.85
    reverse=rows('verso.csv')
    assert len(reverse)==84
    weak=[(a['mate'],a['station']) for a in reverse if a['control']=='False' and a['above']=='False']
    assert weak==[('HZ-16955v','D')]
    print('Twelve reverse sites checked against 72 displaced windows')
    print('Six masked searches, 72 landmarks and 96 local segments OK')

def check_transfers():
    d=data('results/transfers.json')
    assert len(d['groups'])==5 and len(d['pairs'])==12
    assert sum(map(len,d['groups'].values()))==len(d['paper'])==13
    assert len({v['id'] for v in d['paper']})==13
    a,b=d['groups']['Star'].values()
    assert (a['low'][0]>b['high'][0]) or (b['low'][0]>a['high'][0])
    star=next(p for p in d['pairs'] if p['group']=='Star')
    assert 1.14<star['widthRatio']<1.15 and 1.14<star['heightRatio']<1.15
    assert .46<star['medianPct']<.48
    for name in ('star.csv','star-colour.csv'):
        samples=rows(name)
        assert len(samples)==144
        for r in samples:
            odd=(r['id']=='HZ-16965' and r['edge']=='bottom' and r['hand']=='1')
            present=odd==(r['route']=='bypass')
            assert float(r['signal'])>30 if present else float(r['signal'])<2
    assert len(d['axis'])==16 and max(r['offset'] for r in d['axis'])<=1.42
    for r in d['models']:
        tri=r['id'] in {'HZ-16962r','HZ-17053r'}
        assert (r['triangular']<r['equalHeight'])==tri
        assert (r['triangularCloser'] if tri else r['n']-r['triangularCloser'])/r['n']>.99
    assert len(d['rings'])==32
    for c in d['rings']:
        missing=c['id']=='HZ-17068r' and c['station']>=7
        assert c['score']<4 if missing else c['score']>12
    assert len(d['choir']['angles'])==12 and max(d['choir']['angles'])<3.6
    assert max(d['choir']['errors'])<1.7
    paths=d['choir']['profiles']
    assert len(paths)==11 and min(r['lower'] for r in paths[:3])>max(r['upper'] for r in paths[3:])
    script=(root/'results/transfers.js').read_text(encoding='utf8')
    assert json.loads(script.split('=',1)[1].rstrip(';\n'))==d
    print('Five groups, 32 ring windows, 16 axis predictions, 288 stroke tests and choir profiles OK')

if __name__=='__main__':
    main()
    check_transfers()
