"""Read public Academy pages and their openly licensed, published study JPEGs.
Only the illustrations listed by the museum or Austrian public catalogue are read.
Keeps a local catalogue extract for repeatable analysis without repeat requests.
"""
from source import load, DATA, HOME, digest
import sys, re, time, json, threading, html, http.client, collections, os, concurrent.futures, random
from urllib.parse import urlsplit, urljoin
from datetime import datetime,timezone

DOMAIN='collection.kunstsammlungenakademie.at.zetcom.net'
PAGES=DATA/'details'
IMAGES=DATA/'studies'
SUPPLEMENT=['HZ-9707r','HZ-9707v','HZ-10931','HZ-35043','HZ-35044','HZ-35045','HZ-17262']
PRIORITY=[f'HZ-{i}{s}' for i in (16921,16984,16906,16835,16915,16901,16817,17031,16849,16975,17004) for s in 'rv']
def sample(db):
    return {k:row for k,row in sorted(db.items()) if k in SUPPLEMENT or (re.fullmatch(r'HZ-\d+[rv]?',k) and 16816<=int(k[3:].rstrip('rv'))<=17096)}
def parse(text,src):
    page=text.split('<script id="__NEXT_DATA__"')[0]
    def clean(s):
        return ' '.join(html.unescape(re.sub('<[^>]+>', ' ',s)).split())
    props={clean(k):clean(v) for k,v in re.findall(r'<div class="CollectionItem-detailsLabel">(.*?)</div><div class="CollectionItem-detailsText[^"]*">(.*?)<hr',page,re.S)}
    captions=[clean(x) for x in re.findall(r'<figcaption[^>]*>(.*?)</figcaption>',page,re.S)]
    media=[urljoin(src,html.unescape(p)) for p in re.findall(r'<img [^>]*?src="([^"]*?/multimedia/[^"]+)"',page)]
    links=list(dict.fromkeys([urljoin(src,v).rstrip('/')+'/' for v in re.findall(r'href="(/de/collection/item/\d+/?)"',page) if urljoin(src,v).rstrip('/')!=src.rstrip('/')]))
    return dict(fields=props,captions=captions,media=media,related=links)
thread=threading.local()
lock=threading.Lock()
next_time=0.0
stop=threading.Event()
def get(url):
    global next_time
    u=urlsplit(url)
    if u.scheme!='https' or u.netloc!=DOMAIN or not u.path.startswith(('/de/collection/item/','/multimedia/')):raise ValueError(url)
    for tries in range(2):
        if stop.is_set():raise RuntimeError('halt')
        with lock:
            time.sleep(max(0,next_time-time.monotonic()))
            next_time=time.monotonic()+0.53
        client=getattr(thread,'client',None)
        if client is None:client=thread.client=http.client.HTTPSConnection(u.netloc,timeout=32)
        try:
            client.request('GET',u.path,headers={'User-Agent':'GothicSheets/0.1 (art history research; public catalogue)','Accept':'image/jpeg,text/html;q=0.9,*/*;q=0.8'})
            response=client.getresponse()
            if response.status in (403,429):
                stop.set()
                raise RuntimeError('Host requested stop '+str(response.status))
            if response.status!=200:raise RuntimeError('HTTP '+str(response.status))
            body=response.read(10_000_001)
            if len(body)>10_000_000: raise ValueError('oversize')
            return body
        except (OSError,http.client.HTTPException) as exc:
            client.close();thread.client=None
            if tries: raise exc
            time.sleep(1.8)
        except Exception:
            client.close();thread.client=None
            raise
def atomic(file,body):
    dest=file.with_suffix('.part')
    dest.write_bytes(body)
    os.replace(dest,file)
def details(row):
    out=PAGES/(row['code']+'.json')
    if out.exists():return json.loads(out.read_text(encoding='utf8'))
    s=get(row['source'])
    info=parse(s.decode('utf8'),row['source'])
    if info['fields'].get('Inventarnummer')!=row['code']:raise ValueError('id mismatch: '+str(info['fields'].get('Inventarnummer')))
    info.update(source=row['source'],fetched=datetime.now(timezone.utc).isoformat(),html_sha256=digest(s))
    atomic(out,json.dumps(info,ensure_ascii=False,indent=1).encode())
    return info
def image(row,info):
    file=IMAGES/(row['code']+'.jpg')
    if file.exists():return 'cached'
    if not info['captions'] or info['captions'][0] not in ('CC BY 4.0','CC0 1.0','CC0','Public Domain Mark 1.0','Public Domain'):return 'rights-check'
    # Prefer the catalogue export where still shown (HZ-17056 has two photos).
    # For HZ-10931 and HZ-16985 use the current replacement photograph.
    if len(info['media'])!=1 and (row['image'] not in info['media'] or set(info['captions'])!={'CC BY 4.0'}):return 'address-check'
    buf=get(info['media'][0] if len(info['media'])==1 else row['image'])
    if not (buf.startswith(b'\xff\xd8') and buf.rstrip().endswith(b'\xff\xd9')):raise ValueError('not complete jpeg')
    atomic(file,buf)
    return 'image'
def collect(row):
    if stop.is_set():return 'stopped'
    try:
        page=details(row)
        return image(row,page)
    except Exception as e:
        print(row['code'],str(e)[:142],flush=True)
        return 'failed'
def run(limit=None):
    PAGES.mkdir(exist_ok=True);IMAGES.mkdir(exist_ok=True)
    db=sample(load())
    order=PRIORITY+[k for k in db if k not in PRIORITY]
    pending=[db[k] for k in order if not (IMAGES/(k+'.jpg')).exists()]
    n=collections.Counter()
    print('catalogue',len(db),'pending',len(pending),'batch',limit,flush=True)
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        for i,result in enumerate(pool.map(collect,pending[:limit]),1):
            n[result]+=1
            if i%15==0 or i<=3:print(i,n,flush=True)
            if n['failed']>12 and n['failed']>.3*i: stop.set()
    print('batch done',n,flush=True)
if __name__=='__main__':run(int(sys.argv[1]) if len(sys.argv)>1 else None)
