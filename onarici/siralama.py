"""Adayların hangi sırayla deneneceğini belirler; hangi düzeltmelerin tuttuğunu örneklerden öğrenir.

Model: her adaya w·x puanı veren doğrusal bir sıralayıcı. Bir hatanın adayları arasında softmax alınır,
doğru düzeltmelerin toplam olasılığı büyütülür. Türev elle yazılmıştır, hazır kütüphane yoktur.
"""
import json
import math
from collections import defaultdict
from pathlib import Path

from .adaylar import KURALLAR

AGIRLIK = Path(__file__).with_name("agirliklar.json")


def aday_suphesi(aday, puanlar):
    return max((puanlar.get(s, 0.0) for s in range(aday.satir, aday.son + 1)), default=0.0)


def ozellikler(aday, puanlar):
    s = aday_suphesi(aday, puanlar)
    x = {f"kural={aday.kural}": 1.0, f"bağlam={aday.baglam}": 1.0, "şüphe": s}
    if s == max(puanlar.values()):
        x["en şüpheli"] = 1.0
    return x


def puanla(w, x):
    return sum(w.get(k, 0.0) * v for k, v in x.items())


def supheye_gore(liste, puanlar):
    return sorted(liste, key=lambda a: (-aday_suphesi(a, puanlar), KURALLAR.index(a.kural), a.satir))


def ogrenilmise_gore(liste, puanlar, w):
    return sorted(supheye_gore(liste, puanlar), key=lambda a: -puanla(w, ozellikler(a, puanlar)))


def egit(gruplar, tur=40, hiz=0.3, kuculme=0.002):
    """gruplar: her hata için [(özellikler, doğru mu)]"""
    w = defaultdict(float)
    gruplar = [g for g in gruplar if any(d for _, d in g)]
    for _ in range(tur):
        for g in gruplar:
            puan = [puanla(w, x) for x, _ in g]
            enb = max(puan)
            p = [math.exp(s - enb) for s in puan]
            toplam, dogru = sum(p), sum(a for a, (_, d) in zip(p, g) if d)
            for a, (x, d) in zip(p, g):
                egim = (a / dogru if d else 0.0) - a / toplam
                for k, v in x.items():
                    w[k] += hiz * egim * v
            for k in w:
                w[k] *= 1 - kuculme
    return dict(w)


def yukle():
    return json.loads(AGIRLIK.read_text(encoding="utf-8")) if AGIRLIK.exists() else None
