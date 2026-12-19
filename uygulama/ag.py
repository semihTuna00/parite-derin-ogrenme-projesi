"""Karakter üçlüleriyle sayfa sınıflandırma. Çıkarım için standart kütüphane yeterli."""
import json, math, re, unicodedata
from pathlib import Path

FILE = Path(__file__).resolve().parents[1]/'model'/'agirliklar.json'
model = json.loads(FILE.read_text(encoding='utf8')) if FILE.exists() else None

def features(text):
    text = unicodedata.normalize('NFKD',text.lower().replace('ı','i')).encode('ascii','ignore').decode()
    return {w[i:i+3] for v in re.findall('[a-z]+',text) if len(v)>2
            for w in ['^'+v+'$'] for i in range(len(w)-2)}

def predict(text):
    if not model: return None,0
    ids=[model['vocab'][s] for s in sorted(features(text)) if s in model['vocab']]
    if len(ids)<2: return None,0
    active=[(i,1/math.sqrt(len(ids))) for i in ids]
    for W,b in model['layers']:
        z=b.copy()
        for i,a in active:
            for j,v in enumerate(W[i]): z[j]+=a*v
        active=[(i,x) for i,x in enumerate(z) if x>0]
    m=max(z)
    return model['pages'][z.index(m)],1/sum(math.exp(x-m) for x in z)

