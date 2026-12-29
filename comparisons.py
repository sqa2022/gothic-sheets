"""External control, authorized high-resolution open data from Wien Museum."""
from core import *
from urllib.request import urlopen
from collect import atomic,get
def controls():
    url='https://sammlung.wienmuseum.at/objekt/980812-dom-zu-st-stephan-in-wien-schematische-darstellung-des-grundrisses-in-seiner-historischen-entwicklung-nach-den-haupt-bau-epochen/'
    photo='https://sammlung.wienmuseum.at/images/objects/980812/3301433_full.jpg'
    out=DATA/'supplement';out.mkdir(exist_ok=True)
    p=out/'Schmidt-1881.jpg'
    if not p.exists():
        with urlopen(url,timeout=25) as r:html=r.read().decode('utf8')
        assert photo in html and 'data-caption>CC0' in html and '157226' in html
        with urlopen(photo,timeout=36) as r:b=r.read(24_000_000)
        assert b.startswith(b'\xff\xd8') and b.rstrip().endswith(b'\xff\xd9')
        atomic(p,b)
    d=meta('HZ-17056')
    f=out/'HZ-17056b.jpg'
    assert set(d['captions'])=={'CC BY 4.0'} and study()['HZ-17056']['image']!=d['media'][0]
    if not f.exists():atomic(f,get(d['media'][0]))
    write_json(out/'index.json',[dict(file=p.name,credit='Friedrich von Schmidt, 1881, Wien Museum, Inv.-Nr. 157226',source=url,
                                  rights='CC0',media=photo,sha256=file_sha(p)),
                          dict(file=f.name,credit='Kupferstichkabinett der Akademie der bildenden Künste Wien, HZ-17056',source=d['source'],
                               rights='CC BY 4.0',media=d['media'][0],sha256=file_sha(f))])
    print('Comparison material',p.stat().st_size,f.stat().st_size)
if __name__=='__main__':controls()
