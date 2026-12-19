# PARİTE - Derin Öğrenme Projesi

Türkçe bir soruyu İngilizce kaynak belgenin ilgili sayfasıyla eşleştiren,
iki gizli katmanlı çok katmanlı algılayıcı (MLP) uygulaması.

## Model ve ölçülen görev

- Mimari: **656 → 48 ReLU → 24 ReLU → 12 softmax**; 33.012 parametre.
- Girdi: L2 normalize edilmiş karakter üçlüsü özellikleri.
- Eğitim: 96 elle yazılmış ifadenin dört kalıpla çoğaltılmasından 384 girdi.
- Değerlendirme: aynı 12 sınıftan 36 elle yazılmış soru; sayfa top-1 doğruluğu.
- Mevcut ağırlıkların kontrolü: kural 24/36, sinir ağı 34/36, birleşik yöntem 32/36.
- Bu sonuç soru-cevap kalitesi, haber yönü, piyasa tahmini veya finansal getiri ölçmez.
- Kısa ve benzer terimler içeren sabit değerlendirme kümesi bağımsız kullanıcı testi değildir.

## GitHub içeriği ve kaynak belge

Depoda uygulama, eğitim/değerlendirme kodu, el ile hazırlanmış soru etiketleri,
kaydedilmiş ağırlıklar ve ölçüm çıktıları bulunur. Kaynak kitabın PDF'si,
tam metin pages.json, öğrenci numaralı teslim raporu ve gömülü Python dağıtımı
herkese açık depoda bulunmaz. Kaynak üzerindeki kullanım hakları ayrıca korunur.

Kaynak: Bookey'nin Brent Donnelly, *The Art of Currency Trading* için
hazırladığı 189 sayfalık İngilizce özet. Etiketler fiziksel PDF sayfa sırasıdır.
Yasal erişiminiz olan aynı belgeyi `kaynak/Bookey.pdf` olarak yerleştirin.
Metin dosyası yoksa:

```sh
python -m pip install -r requirements-source.txt
python kaynak/hazirla.py
```

## Uygulamayı çalıştırma

Python 3.12 önerilir. Yerel çıkarım yalnız standart Python kütüphanesi kullanır.
Kaynak dosyaları hazırlandıktan sonra proje kökünden:

```sh
python uygulama/app.py --offline --open
```

Adres: http://127.0.0.1:8791. `--offline` RSS yenileme iş parçacığını başlatmaz.
Yerel mod API anahtarı gerektirmez. İnternetli haber akışı için `--offline`
parametresini kaldırın. API anahtarı tanımlıysa uygulama isteğe bağlı üretken
yanıt yolunu kullanabilir; ücret ve harici veri iletimi oluşur. Depoda anahtar yoktur.

## Sonuçları yeniden kontrol etme

```sh
python model/degerlendir.py
python -m unittest discover -s uygulama -p test_app.py -v
```

İlk komut mevcut ağırlıkları değiştirmeden `model/dogrulama.json` ve
`model/tahminler.csv` üretir. Testler için kaynak PDF ve pages.json gereklidir.
Yerel teslim paketinde 17/17 test geçmiştir; canlı RSS veya gerçek ücretli API
başarısı bu testlerin kapsamına girmez.

## Yeniden eğitim (isteğe bağlı)

```sh
python -m pip install -r requirements-training.txt
python model/egit.py
python model/degerlendir.py
```

Eğitim mevcut ağırlıkları ve sonuclar.json dosyasını yeniden yazar.
Adam: 120 tam-küme güncellemesi, öğrenme oranı 0,01, tohum 42.
Test soruları eğitim sözlüğüne alınmaz; hiperparametreler için ayrı doğrulama
kümesi veya kör ileri kullanıcı testi bulunmaz.

## Dosyalar

- `uygulama/ag.py`: standart Python ile sinir ağı çıkarımı.
- `uygulama/app.py`: HTTP arayüzü, sayfa erişimi ve karma yönlendirme.
- `uygulama/piyasa.py`: ayrı, kural tabanlı piyasa senaryosu yorumları.
- `model/egit.py`: NumPy ile eğitim ve özgün değerlendirme.
- `model/degerlendir.py`: eğitim yapmadan bağımsız yeniden hesaplama aracı.
- `model/veri.txt`: eğitim ifadeleri ve sabit değerlendirme soruları.
- `model/agirliklar.json`: kaydedilmiş model ağırlıkları.

Bu proje özgün EMA 6/18 işlem stratejisinden ayrıdır; emir göndermez.
