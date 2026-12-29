"""Fixed evaluation protocol. Designed before retrieval scores were computed."""
import hashlib, json
from collect import HOME, sample, load, PRIORITY
def plan():
    db=sample(load())
    pairs=sorted(k[:-1] for k in db if k.endswith('r') and k[:-1]+'v' in db)
    # The first inspection included material examples that must not be treated as blind.
    inspected={p[:-1] for p in PRIORITY}
    key=lambda k:hashlib.sha256(('Vienna, December 2026 | study 1 | '+k).encode()).digest()
    held=sorted(set(pairs)-inspected,key=key)[:100]
    return dict(universe=list(db),test=sorted(held),development=sorted(set(pairs)-set(held)),
                singleton=sorted(k for k in db if k.rstrip('rv') not in pairs))
def freeze():
    p=plan()
    assert len(p['test'])==100 and len(p['universe'])==2*(100+len(p['development']))+len(p['singleton'])
    file=HOME/'protocol'/'split.json'
    file.parent.mkdir(exist_ok=True)
    if not file.exists():file.write_text(json.dumps(p,indent=2),encoding='utf8')
    assert json.loads(file.read_text(encoding='utf8'))==p
    print({k:len(v) for k,v in p.items()},hashlib.sha256(file.read_bytes()).hexdigest())
if __name__=='__main__':freeze()
