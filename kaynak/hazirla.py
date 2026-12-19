"""Kullanıcının yasal erişimi olan yerel Bookey.pdf dosyasından metin çıkarır."""
from pathlib import Path
import json

def main():
    try:import fitz
    except ImportError:raise SystemExit('Önce: python -m pip install PyMuPDF')
    here=Path(__file__).resolve().parent
    source=here/'Bookey.pdf'
    if not source.exists():raise SystemExit('Yasal erişiminiz olan 189 sayfalık Bookey PDF dosyasını kaynak/Bookey.pdf konumuna koyun.')
    with fitz.open(source) as doc:
        if len(doc)!=189:raise SystemExit('Beklenen belge 189 sayfadır. Sayfa etiketleri başka sürümde eşleşmeyebilir.')
        pages=[p.get_text() for p in doc]
    (here/'pages.json').write_text(json.dumps(pages,ensure_ascii=False),encoding='utf-8')
    print('189 sayfanın metni yerel olarak hazırlandı. Sayfa 14/32/52 eşleşmelerini uygulamada kontrol edin.')

if __name__=='__main__':main()
