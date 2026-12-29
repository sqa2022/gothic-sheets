"""Check catalogue references against public Piccard Print Online volume indexes.
Only index IDs and hashes are retained. No watermark images are copied."""
from core import *
from urllib.request import urlopen
import time
VOLS=('4','5','6','7','13','15.2','15.3','16')
ROMANS='0 I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI'.split()
def rom(s):
    return ROMANS.index(s) if s in ROMANS else int(s) if s.isnumeric() else None
def ref(s):
    q=s.split('Piccard')[-1].replace('XV, 2: Raubtiere','Raubtiere')
    m=re.search(r'(?:\s|,|:)([IVX]+|1)\s*,\s*(?:Nr\. )?(\d+)(?:-(\d+))?(f\.)?',q)
    if not m:return
    if 'Ochsenkopf' in s:return
    vol=None
    for n,label in [('4','Buchstabe'),('5','Waage'),('6','Anker'),('7','Horn'),('13','Lilie'),('15.2','Raubtiere'),('15.3','Vierfü'),('16','Dreiberg')]:
        if label in s:vol=n
    if vol is None:return
    v=rom(m[1])
    if v is None:return
    lo=int(m[2]);hi=int(m[3]) if m[3] else lo+bool(m[4])
    if hi-lo>14 or hi<lo:return
    return vol,v,lo,hi
def get_refs():
    f=DATA/'piccard-lookup.json'
    if f.exists():return json.loads(f.read_text(encoding='utf8'))
    tabs={}
    for vol in VOLS:
        u='https://wzma.at/PPO.php?vol='+vol
        with urlopen(u,timeout=30) as response:payload=response.read(4_000_000)
        ids=set(re.findall("loadWmarkPiccard\\('([^']+)'\\)",payload.decode('utf8','replace')))
        print(vol,len(ids),sorted(ids)[:1],flush=True)
        tabs[vol]=dict(source=u,sha256=digest(payload),count=len(ids),references=ids)
        time.sleep(1.05)
    lookup={}
    for k in files():
        w=meta(k)['fields'].get('Wasserzeichen','')
        if 'Piccard' not in w:continue
        m=ref(w)
        if not m:continue
        vol,v,lo,hi=m
        codes=[vol+'-'+str(v)+'-'+str(n) for n in range(lo,hi+1)]
        found=[t for t in codes if t in tabs[vol]['references']]
        lookup[k]=dict(volume=vol,division=v,start=lo,end=hi,source=tabs[vol]['source'],verified=len(codes)==len(found),
            n=len(found),flag='IV / VI' if 'IV, Anker' in w else '',
            other='|'.join(sorted(s for s in tabs[vol]['references'] if s.endswith('-'+str(lo)))) if not found else '')
    for t in tabs.values():del t['references']
    z=dict(volumes=tabs,rows=lookup)
    write_json(f,z)
    return z
if __name__=='__main__':
    z=get_refs()['rows']
    print('PPO',len(z),sum(v['verified'] for v in z.values()),collections.Counter(t['volume'] for t in z.values() if not t['verified']))
    write_csv(RESULTS/'piccard.csv',[dict(code=k,**v) for k,v in z.items()])
