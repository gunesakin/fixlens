"""Aracı elle bozulmuş örneklerde ölçer:  python degerlendir.py [--kaydet]

Bir düzeltme, araca gösterilmeyen rastgele testlerde de doğru kodla aynı sonucu verirse "doğru" sayılır.
Öğrenen sıralama, denendiği fonksiyonu eğitimde hiç görmez. --kaydet, ağırlıkları tüm örneklerle değil
yalnızca geliştirme kümesiyle eğitip onarici/agirliklar.json dosyasına yazar.
"""
import json
import random
import statistics
import sys

from onarici.adaylar import adaylar
from onarici.calistir import calistir
from onarici.ornekler import GELISTIRME, SINAMA
from onarici.siralama import AGIRLIK, aday_suphesi, egit, ogrenilmise_gore, ozellikler, supheye_gore
from onarici.suphe import supheler

GIZLI_TEST = 80


def gizli_testler(o):
    alan = {}
    exec(o.kod, alan)
    f = next(v for k, v in alan.items() if callable(v) and k != "__builtins__")
    r = random.Random(o.ad)
    girdiler = [o.uret(r) for _ in range(GIZLI_TEST)]
    return [f"{f.__name__}(*{g!r}) == {f(*g)!r}" for g in girdiler]


def gecer(kod, testler):
    return all(s.gecti for s in calistir(kod, testler, ilk_hatada_dur=True))


class Vaka:
    def __init__(self, o, i, gizli):
        self.grup, self.ad = o.ad, f"{o.ad}: {o.hatalar[i][0].strip()!r} → {o.hatalar[i][1].strip()!r}"
        kod = o.bozuk(i)
        sonuc = calistir(kod, o.testler)
        assert not all(s.gecti for s in sonuc), f"testler hatayı yakalamıyor: {self.ad}"
        self.puanlar = supheler(sonuc)
        self.tumu = adaylar(kod)
        self.liste = [a for a in self.tumu if aday_suphesi(a, self.puanlar) > 0]
        once_kalan = [s.test for s in sorted(sonuc, key=lambda s: s.gecti)]
        self.gecen = {id(a) for a in self.tumu if gecer(a.kod, once_kalan)}
        self.dogru = {id(a) for a in self.tumu if id(a) in self.gecen and gecer(a.kod, gizli)}
        # Hatalı satırın sırası; eşit puanlılar aleyhimize sayılır. Silinen satırların yeri yoktur.
        eski, yeni = o.kod.splitlines(), kod.splitlines()
        self.sira = None
        if len(eski) == len(yeni):
            no = next(k for k, (a, b) in enumerate(zip(eski, yeni), 1) if a != b)
            self.sira = sum(p >= self.puanlar.get(no, 0) for p in self.puanlar.values())
        self.egitim = [(ozellikler(a, self.puanlar), id(a) in self.dogru) for a in self.liste]

    def dene(self, sirali):
        """(kaçıncı denemede testler geçti, o düzeltme doğru mu)"""
        for n, a in enumerate(sirali, 1):
            if id(a) in self.gecen:
                return n, id(a) in self.dogru
        return None, False


def ozet(baslik, vakalar, siralayici):
    sonuc = [v.dene(siralayici(v)) for v in vakalar]
    dogru = sum(d for _, d in sonuc)
    kandiran = sum(n is not None and not d for n, d in sonuc)
    deneme = [n for n, _ in sonuc if n]
    print(f"  {baslik:22} doğru {dogru:2}/{len(vakalar)}   testleri kandıran {kandiran:2}   bulunamadı "
          f"{len(vakalar) - dogru - kandiran:2}   deneme: ortanca {statistics.median(deneme):5g}, "
          f"ortalama {statistics.mean(deneme):5.1f}")
    return sonuc


def ana():
    kumeler = {}
    for ad, kume in (("Geliştirme", GELISTIRME), ("Sınama", SINAMA)):
        kumeler[ad] = []
        for o in kume:
            gizli = gizli_testler(o)
            assert gecer(o.kod, o.testler + gizli), o.ad
            kumeler[ad] += [Vaka(o, i, gizli) for i in range(len(o.hatalar))]
    gelistirme = kumeler["Geliştirme"]
    tam = egit([v.egitim for v in gelistirme])
    capraz = {g: egit([v.egitim for v in gelistirme if v.grup != g]) for g in {v.grup for v in gelistirme}}

    for ad, vakalar in kumeler.items():
        sirali = [v.sira for v in vakalar if v.sira]
        print(f"\n{ad} kümesi: {len(vakalar)} hata, hata başına ortalama "
              f"{statistics.mean(len(v.tumu) for v in vakalar):.0f} aday")
        print(f"  Hatalı satır ilk 1'de {sum(s <= 1 for s in sirali)}/{len(sirali)}, ilk 3'te "
              f"{sum(s <= 3 for s in sirali)}/{len(sirali)}")
        ozet("satır sırasıyla", vakalar, lambda v: sorted(v.tumu, key=lambda a: a.satir))
        ozet("şüpheye göre", vakalar, lambda v: supheye_gore(v.liste, v.puanlar))
        sonuc = ozet("öğrenen sıralama", vakalar,
                     lambda v: ogrenilmise_gore(v.liste, v.puanlar, capraz.get(v.grup, tam)))
        for v, (n, d) in zip(vakalar, sonuc):
            if not d:
                print(f"    {'kandırdı  ' if n else 'bulunamadı'} {v.ad}" + ("  (doğrusu adaylarda var)" if v.dogru else ""))
    if "--kaydet" in sys.argv:
        AGIRLIK.write_text(json.dumps({k: round(x, 3) for k, x in sorted(tam.items())}, ensure_ascii=False, indent=1)
                           + "\n", encoding="utf-8")
        print("\nAGIRLIKLAR " + json.dumps(json.loads(AGIRLIK.read_text(encoding="utf-8")), ensure_ascii=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ana()
