"""Tarayıcı arayüzünün (Pyodide) çağırdığı işlevler: metin alır, JSON döndürür."""
import json

from .calistir import testleri_ayikla
from .onar import onar
from .ornekler import GELISTIRME, SINAMA

SECILENLER = [("İkili arama: son eleman bulunmuyor", "ara", 0), ("En büyük: negatif sayılarda yanlış", "en_buyuk", 0),
              ("En büyük: döngüden erken çıkış", "en_buyuk", 2), ("Asal: 9 asal çıkıyor", "asal", 0),
              ("Kabarcık sıralama: liste dışına taşma", "kabarcik", 0), ("Palindrom: indis hatası", "palindrom", 0),
              ("Üs alma: yanlış başlangıç", "us", 2), ("Ortak ön ek: bir harf fazla", "ortak_on_ek", 0),
              ("Sesli harf: aracın düzeltemediği bir hata", "sesli", 2)]


def ornekler():
    tumu = {o.ad: o for o in GELISTIRME + SINAMA}
    return json.dumps([{"ad": ad, "kod": tumu[k].bozuk(i), "testler": "\n".join(tumu[k].testler)}
                       for ad, k, i in SECILENLER])


def onar_json(kod, testler):
    liste = testleri_ayikla(testler)
    if not liste:
        return json.dumps({"hata": "En az bir test yaz, örneğin: f(2) == 4"})
    try:
        r = onar(kod, liste)
    except SyntaxError as e:
        return json.dumps({"hata": f"{e.lineno}. satırda yazım hatası: {e.msg}"})
    except ValueError as e:
        return json.dumps({"hata": str(e)})
    return json.dumps({
        "testler": [{"test": s.test, "gecti": s.gecti, "hata": s.hata} for s in r.testler],
        "puanlar": r.puanlar, "denenen": r.denenen, "aday": r.aday_sayisi,
        "oneriler": [{"kural": a.kural, "kod": a.kod} for a in r.oneriler]})
