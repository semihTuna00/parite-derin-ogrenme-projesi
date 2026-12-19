"""Eğitim ve sabit test kümesinde değerlendirme. Python 3.12, NumPy 2.3.5."""
import os, sys, json
from pathlib import Path
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'uygulama'))
import ag

def run():
    pages=[]; train=[]; test=[]
    for row in (here/'veri.txt').read_text(encoding='utf8').splitlines():
        p,a,b=row.split('|')
        pages.append(int(p))
        for s in a.split(';'):
            for template in ['{}','{} nedir','{} nasıl yorumlanır','{} hakkında bilgi verir misin']:
                train.append((template.format(s),int(p)))
        test.extend((s,int(p)) for s in b.split(';'))
    vocab={f:i for i,f in enumerate(sorted(set().union(*(ag.features(s) for s,_ in train))))}
    X=np.zeros((len(train),len(vocab)))
    for i,(s,_) in enumerate(train):
        for f in ag.features(s): X[i,vocab[f]]=1
    X/=np.linalg.norm(X,axis=1,keepdims=True)
    Y=np.eye(len(pages))[[pages.index(p) for _,p in train]]
    rng=np.random.default_rng(42)
    dims=[len(vocab),48,24,len(pages)]
    params=[]
    for a,b in zip(dims,dims[1:]):
        params.extend([rng.normal(0,(2/a)**0.5,(a,b)),np.zeros(b)])
    M=[np.zeros_like(p) for p in params]
    V=[np.zeros_like(p) for p in params]
    for step in range(1,121):
        w,u,v,b,r,c=params
        h=np.maximum(0,X@w+u)
        k=np.maximum(0,h@v+b)
        z=k@r+c
        prob=np.exp(z-z.max(axis=1,keepdims=True))
        prob/=prob.sum(axis=1,keepdims=True)
        d=(prob-Y)/len(X)
        e=(d@r.T)*(k>0)
        f=(e@v.T)*(h>0)
        grads=[X.T@f,f.sum(0),h.T@e,e.sum(0),k.T@d,d.sum(0)]
        for j,g in enumerate(grads):
            M[j]=.9*M[j]+.1*g
            V[j]=.999*V[j]+.001*g*g
            params[j]-=.01*(M[j]/(1-.9**step))/(np.sqrt(V[j]/(1-.999**step))+1e-8)
    ag.model=dict(vocab=vocab,pages=pages,layers=[[w.round(7).tolist(),b.round(7).tolist()] for w,b in zip(params[::2],params[1::2])])
    ag.FILE.write_text(json.dumps(ag.model),encoding='utf8')
    import app
    rows=[]
    for s,p in test:
        pred,score=ag.predict(s)
        base=(app.rank(s) or [None])[0]
        rows.append(dict(soru=s,hedef=p,ag=pred,kural=base,birlesik=(app.route(s) or [None])[0]))
    stats=dict(mimari=dims,egitim=len(train),test=len(test),dogru={k:sum(row[k]==row['hedef'] for row in rows) for k in ['ag','kural','birlesik']})
    print(stats)
    (here/'sonuclar.json').write_text(json.dumps(dict(ozet=stats,tahminler=rows),ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__': run()

