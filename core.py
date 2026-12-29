"""Common read-only access to the study frame. No downloads."""
from pathlib import Path
import sys, os, json, re, csv, hashlib, collections
from source import HOME, DATA, load, digest
from collect import IMAGES, PAGES, sample
sys.path.insert(0,str(HOME/'lib'))
os.environ['OPENBLAS_NUM_THREADS']='4'
os.environ['OMP_NUM_THREADS']='2'
import numpy as np
import cv2
cv2.setNumThreads(1)
RESULTS=HOME/'results'
SPLIT=json.loads((HOME/'protocol/split.json').read_text(encoding='utf8'))
def study():
    d=sample(load())
    assert list(d)==SPLIT['universe']
    return d
def meta(code):
    f=PAGES/(code+'.json')
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
def files():
    return [c for c in SPLIT['universe'] if (IMAGES/(c+'.jpg')).exists()]
def read_img(c,color=False):
    a=cv2.imread(str(IMAGES/(c+'.jpg')),cv2.IMREAD_COLOR if color else cv2.IMREAD_GRAYSCALE)
    if a is None:raise FileNotFoundError(c)
    return a
def write_json(file,obj):
    file.parent.mkdir(exist_ok=True,parents=True)
    file.write_text(json.dumps(obj,ensure_ascii=False,allow_nan=False,indent=1,default=lambda v:v.item() if isinstance(v,np.generic) else v.tolist()),encoding='utf8')
def write_csv(file,rows):
    if not rows:return
    with file.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
def dim(row):
    for s in row['extent']:
        m=re.search(r'(\d+(?:[.,]\d+)?)\s*[×x]\s*(\d+(?:[.,]\d+)?)\s*(cm|mm)',s)
        if m:return [float(m[k].replace(',','.'))*(10 if m[3]=='cm' else 1) for k in (1,2)]
def readable(k):
    return str(k).replace('HZ-','HZ ')
def split_codes(which):
    return [p+x for p in SPLIT[which] for x in ('r','v')]
def file_sha(path):
    return digest(path.read_bytes())

