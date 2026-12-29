"""Extract Vienna catalogue data, bounded to the first member of Kulturpool's public export."""
import json, gzip,tarfile,urllib.request,hashlib,collections,re
from pathlib import Path
HOME=Path(__file__).resolve().parent
DATA=HOME/'data'
def digest(x):return hashlib.sha256(x).hexdigest()
def extract():
    src='https://s3.kpool.at/nightly/records_export_full.tar.gz'
    request=urllib.request.Request(src,headers={'Range':'bytes=0-4194303'})
    with urllib.request.urlopen(request,timeout=60) as r:
        if r.status != 206:raise ValueError('Expected partial content')
        with tarfile.open(fileobj=r,mode='r|gz') as tf:
            m=tf.next()
            if not m.name.startswith('akademie-der-bildenden-kuenste-core__') or m.size>40_000_000:raise ValueError(m.name)
            buf=tf.extractfile(m).read()
        print(m.name,len(buf),digest(buf))
        if len(buf)!=m.size:raise ValueError('Short member')
        index=json.load(gzip.open(HOME/'kulturpool-vienna-20261223.json.gz','rt',encoding='utf8'))
        if m.name!=index['member']: raise ValueError('Different snapshot. Version separately.')
        orig={r['uid']:r for r in index['rows']}
        bundle={}
        for line in buf.splitlines():
            v=json.loads(line);k=v['kp_id'];core=v['content'];a=core['aggregatedCHO'];code=orig[k]['ids'][0]
            if k not in orig or core['isShownAt']!=orig[k]['source'] or code in bundle: raise ValueError(k)
            bundle[code]=v
        if len(bundle)!=len(orig): raise ValueError(len(bundle))
        out=DATA/'vienna-edm.jsonl.gz'
        if out.exists() and digest(gzip.open(out,'rb').read())!=digest(buf):raise ValueError('Protect old input')
        if not out.exists():out.write_bytes(gzip.compress(buf,compresslevel=6,mtime=0))
        (DATA/'origin.json').write_text(json.dumps(dict(url=src,modified=r.headers['Last-Modified'],member=m.name,sha256=digest(buf),records=len(bundle)),indent=2),encoding='utf8')
def load():
    small=DATA/'research-records.json.gz'
    if small.is_file():
        with gzip.open(small,'rt',encoding='utf8') as f:
            return json.load(f)
    orig={a['uid']:a for a in json.load(gzip.open(HOME/'kulturpool-vienna-20261223.json.gz','rt',encoding='utf8'))['rows']}
    with gzip.open(DATA/'vienna-edm.jsonl.gz','rb') as f:
        d={}
        for line in f:
            v=json.loads(line);r=orig[v['kp_id']];code=r['ids'][0]
            a=v['content']['aggregatedCHO'];img=v['content'].get('isShownBy') or {}
            def get(key,lang='de'):
                return [x['@value'] if isinstance(x,dict) else x for x in a.get(key,[]) if not isinstance(x,dict) or x.get('@language',lang)==lang]
            d[code]=dict(r,code=code,provenance=get('provenance'),medium=get('medium'),mediumEN=get('medium','en'),place=get('spatial'),alt=get('alternative'),image=img.get('id',''),credit=img.get('dcRights',[]))
    return d
if __name__=='__main__':
    if not (DATA/'research-records.json.gz').exists() and not (DATA/'vienna-edm.jsonl.gz').exists():extract()
    db=load()
    from collections import Counter
    band=[x for x in db.values() if re.fullmatch(r'HZ-(\d+)[rv]?',x['code']) and 16816<=int(x['code'][3:].strip('rv'))<=17096]
    print(len(db),len(band),Counter(str(r['provenance']) for r in band).most_common(6))
    jaeger=[x for x in db.values() if 'Jäger' in str(x['provenance'])]
    print(len(jaeger),'outside',[(x['code'],x['title'][0][:28]) for x in jaeger if x not in band][:20])
    print('Other:',[(x['code'],x['provenance']) for x in band if x not in jaeger][:15])
    print('media',Counter((t['image'].split('.')[-1],str(t['credit']))for t in band).most_common(4))
