"""Koşullu analiz. Girdi app.norm ile sadeleştirilmiş metindir."""
import re
from decimal import Decimal

REGIONS = {
    "USD": "fed|abd|amerika", "TRY": "tcmb|turkiye", "EUR": "ecb|amb|euro bolgesi",
    "JPY": "boj|japonya", "GBP": "boe|ingiltere", "CAD": "kanada",
}
NAMES = dict(USD="dolar", TRY="TL", EUR="euro", JPY="yen", GBP="sterlin", CAD="Kanada doları")
PAIR = r'\b(usd|eur|gbp|cad|jpy|try)\s*/?\s*(usd|eur|gbp|cad|jpy|try)\b'

def surprise(s):
    s = re.sub(r"(%\s*[+-]?\d+(?:[.,]\d+)?)\s*(?:olarak )?aciklandi",r"gerceklesen \1",s)
    values = []
    for label in (r"beklenti(?:si)?|tahmin", r"gerceklesen|aciklanan|sonuc"):
        m = re.search(rf"\b(?:{label})\s*[:=]?\s*(%|yuzde)?\s*([+-]?\d+(?:[.,]\d+)?)\b", s)
        if not m:
            break
        values.append((bool(m[1]), Decimal(m[2].replace(',', '.'))))
    if len(values)==2 and values[0][0]==values[1][0]:
        diff = values[1][1]-values[0][1]
        unit = " yüzde puan" if values[0][0] else ""
        if not diff:
            return 0, "Sonuç beklentiyle aynı."
        amount = str(abs(diff)).replace('.', ',')
        return (1 if diff>0 else -1), f"Sonuç beklentinin {amount}{unit} "+("üzerinde." if diff>0 else "altında.")
    if re.search('beklent.*?(paralel|uyumlu|dogrultu)',s):
        return 0, "Başlıkta belirgin bir sürpriz yok."
    m = re.search(r'(?:beklenti|tahmin)\w*\s+(uzer|ustu|alt|as[tai])',s)
    if m:
        return (-1,"Sonuç beklentinin altında.") if m[1]=='alt' else (1,"Sonuç beklentiyi aşıyor.")
    return None, ""

def impact(code, direction, target):
    pair = re.search(PAIR,target)
    effects = [NAMES.get(code.upper(),"yerel para birimi")+(" güç kazanabilir" if direction>0 else " zayıflayabilir")]
    if pair and code in pair.groups():
        up = direction if code==pair[1] else -direction
        effects.append('/'.join(pair.groups()).upper()+(" yükselebilir" if up>0 else " gerileyebilir"))
    if code=="usd" and re.search(r'\b(altin|altini|altina|ons|xau)\b',target):
        effects.append("reel getiriler de "+("artarsa ons altın baskı görebilir" if direction>0 else "düşerse ons altın destek bulabilir"))
    return ", ".join(effects)+"."

def analyze(s, target=""):
    target = target or s
    regions = [k.lower() for k,v in REGIONS.items() if re.search(r'\b('+v+r')\b',s)]
    code = regions[0] if len(regions)==1 else ""
    data = re.search(r'enflasyon|tufe|ufe\b|issizlik|istihdam|perakende|buyume|gsyh|pmi|nfp',s)
    policy = re.search(r'faiz|sahin|guvercin|parasal sikilas',s)
    if not data and not policy:
        if re.search('petrol|brent',s):
            return ("Petrol pahalanırsa Türkiye’nin enerji ithalat faturası büyüyebilir. Ek döviz talebi USD/TRY üzerinde yukarı yönlü baskı yaratabilir. "
                    "Petrol ucuzlarsa bu baskı hafifler. Düşüş küresel durgunluktan kaynaklanıyorsa riskten kaçış TL açısından bu avantajı silebilir. Brent ile Türkiye’nin risk primini birlikte izle.")
        if re.search('jeopolitik|savas|ateskes|gerilim',s):
            return ("Gerilim artarsa güvenli liman talebi ons altını ve doları destekleyebilir. Enerji arzı da aksarsa ithalatçı ülkelerin paraları baskı görebilir. "
                    "Kalıcı ateşkes bu talebi azaltabilir. Petrol ve altının birlikte yükselmesi arz riskinin sürdüğüne işaret edebilir.")
        if 'tahvil' in s or re.search(r'\b(altin|altini|altina|ons|xau)\b',s):
            return ("ABD reel tahvil getirileri yükselirse faiz getirmeyen ons altının fırsat maliyeti artar ve fiyatı baskı görebilir. "
                    "Getiriler düşerse veya güvenli liman talebi güçlenirse altın destek bulabilir. Gram altında USD/TRY artışı ons kaybını telafi edebilir.")
        return ""
    direction, reason = surprise(s)
    check = "Kısa vadede iki yıllık tahvil getirisiyle kur aynı sinyali veriyor mu? Diğer ülkenin getirisi daha hızlı yükselirse ilk kur tepkisi tersine dönebilir."
    if data:
        if data[0]=='issizlik' and direction:
            direction *= -1
        if direction is None:
            reason = "Önceki döneme göre değişim tek başına sürprizi göstermez."
        high = "İşsizlik tahminden düşükse" if data[0]=='issizlik' else "Veri tahmini aşarsa"
        low = "İşsizlik tahminden yüksekse" if data[0]=='issizlik' else "Veri tahminin altında kalırsa"
        if data[0] in ('enflasyon','tufe','ufe'):
            check = "Çekirdek enflasyonu ve kısa vadeli getirileri izle. Merkez bankası tepki vermezse yüksek enflasyon reel getiriyi aşındırıp para birimini zayıflatabilir."
    else:
        if direction and re.search(r"indirim|dusus miktari",s):
            direction *= -1
            reason += " Daha büyük bir indirim daha gevşek politika anlamına gelir."
        high, low = "Beklenenden sıkı politika", "Beklenenden gevşek politika"
        if direction is None:
            if re.search('sabit|degistirmedi|korudu',s):
                reason = "Faizin sabit kalması, indirim bekleniyorsa sıkı, artış bekleniyorsa gevşek bir sonuçtur."
            elif not re.search('beklen|ihtimal|olasilik|mi\b|vazgec|yapmadi',s):
                down = re.search('indir|dusur|guvercin|gevse',s)
                up = re.search('artir|artis|yukselt|sahin|sikilas',s)
                if bool(up)!=bool(down):
                    direction = 1 if up else -1
                    reason = "Beklenenden büyük bir artış yerel tahvillerin göreli getirisini artırabilir." if direction>0 else "Beklenenden büyük bir indirim yerel tahvillerin göreli getirisini azaltabilir."
        if re.search('baskani|uyesi|acikladi|soyledi',s):
            reason = "Sözlü mesajın etkisi, diğer üyelerin de bu görüşü desteklemesine bağlı. "+reason
        check = "Karar önceden fiyatlandıysa tepki sınırlı kalabilir. Sonraki toplantıya ilişkin mesaj ve iki yıllık tahvil getirisi ilk hareketi tersine çevirebilir."
    if direction and data and data[0] in ('enflasyon','tufe','ufe'):
        reason += (" Fiyat baskısı sürerse faiz indirimi gecikebilir." if direction>0 else " Fiyat baskısının hafiflemesi faiz indirimini kolaylaştırabilir.")
    elif direction and data:
        reason += (" Güçlü talep faiz indirimi ihtiyacını azaltabilir." if direction>0 else " Ekonomide yavaşlama endişesi faiz indirimi beklentisini artırabilir.")
    if direction==0:
        check = "İlk tepki sınırlı kalabilir. Sonraki döneme ilişkin mesajlar ve geçmiş veri revizyonları yönü değiştirebilir."
    def scenario(sign):
        condition = (high if sign>0 else low) if not direction else ("Faiz beklentisi yükselirse" if sign>0 else "Faiz beklentisi düşerse")
        if not direction:
            condition += (", faiz beklentisi" if data else " faiz beklentisini")+(" yukarı" if sign>0 else " aşağı")+(" kayabilir" if data else " çekebilir")
        return condition+", "+impact(code,sign,target)
    return "\n".join(filter(None,[reason,scenario(direction or 1),scenario(-(direction or 1)) if not direction else "",check]))
