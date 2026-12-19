"""Kaydedilmiş ağırlıkları sabit sorularda yeniden değerlendirir; eğitim yapmaz."""
from pathlib import Path
import csv,hashlib,json,platform,sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'uygulama'))
import ag,app

def main():
    rows=[]; train=[]; labels=[]
    for line in (HERE/'veri.txt').read_text(encoding='utf-8-sig').splitlines():
        page,phrases,questions=line.split('|');page=int(page);labels.append(page)
        for phrase in phrases.split(';'):
            for template in ['{}','{} nedir','{} nasıl yorumlanır','{} hakkında bilgi verir misin']:
                train.append(template.format(phrase))
        for question in questions.split(';'):
            pred,score=ag.predict(question)
            rows.append(dict(soru=question,hedef=page,ag=pred,skor=score,
                             kural=next(iter(app.rank(question)),None),
                             birlesik=next(iter(app.route(question)),None)))
    metrics={}
    columns=sorted(set(labels)|{r[m] for r in rows for m in ['kural','ag','birlesik'] if r[m] is not None})+[None]
    for method in ['kural','ag','birlesik']:
        matrix=[[sum(r['hedef']==a and r[method]==b for r in rows) for b in columns] for a in labels]
        details=[]
        for page in labels:
            tp=sum(r['hedef']==page and r[method]==page for r in rows)
            fp=sum(r['hedef']!=page and r[method]==page for r in rows)
            fn=sum(r['hedef']==page and r[method]!=page for r in rows)
            precision=tp/(tp+fp) if tp+fp else 0
            recall=tp/(tp+fn) if tp+fn else 0
            f1=2*precision*recall/(precision+recall) if precision+recall else 0
            details.append(dict(sayfa=page,dogru=tp,precision=precision,recall=recall,f1=f1))
        metrics[method]=dict(dogru=sum(r[method]==r['hedef'] for r in rows),
             accuracy=sum(r[method]==r['hedef'] for r in rows)/len(rows),
             macro_f1=sum(x['f1'] for x in details)/len(details),
             cekimser=sum(r[method] is None for r in rows),
             siniflar=details,karisiklik_matrisi=matrix)
    params=sum(len(w)*len(w[0])+len(b) for w,b in ag.model['layers'])
    summary=dict(python=platform.python_version(),mimari=[len(ag.model['vocab'])]+[len(b) for _,b in ag.model['layers']],
                 parametre_sayisi=params,egitim=len(train),ozgun_egitim=len(train)//4,test=len(rows),
                 test_egitim_tam_metin_kesisimi=len(set(train)&{r['soru'] for r in rows}),
                 etiketler=labels,matris_sutunlari=columns,olcumler=metrics,tahminler=rows,
                 kaynak_sha256={name:hashlib.sha256((HERE/name).read_bytes()).hexdigest() for name in ['veri.txt','agirliklar.json']})
    (HERE/'dogrulama.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2),encoding='utf-8')
    with (HERE/'tahminler.csv').open('w',encoding='utf-8-sig',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
    print(json.dumps({k:v for k,v in summary.items() if k not in ['tahminler','olcumler']},ensure_ascii=False))
    print(json.dumps({k:{a:b for a,b in v.items() if a not in ['siniflar','karisiklik_matrisi']} for k,v in metrics.items()},ensure_ascii=False))

if __name__=='__main__':main()
