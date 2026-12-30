"""Hepsini birleştirir: testleri çalıştır, şüpheli satırları bul, düzeltmeleri dene."""
from dataclasses import dataclass, field

from .adaylar import adaylar
from .calistir import calistir
from .siralama import aday_suphesi, ogrenilmise_gore, supheye_gore, yukle
from .suphe import supheler


@dataclass
class Rapor:
    testler: list                                 # özgün kodun test sonuçları
    puanlar: dict = field(default_factory=dict)   # satır -> şüphe
    oneriler: list = field(default_factory=list)  # tüm testleri geçiren adaylar
    denenen: int = 0
    aday_sayisi: int = 0


def onar(kod, testler, azami_oneri=3):
    rapor = Rapor(calistir(kod, testler))
    if all(s.gecti for s in rapor.testler):
        return rapor
    rapor.puanlar = supheler(rapor.testler)
    if not any(rapor.puanlar.values()):
        return rapor
    # Kalan testlerin hiç çalıştırmadığı satırı değiştirmek o testleri düzeltemez.
    liste = [a for a in adaylar(kod) if aday_suphesi(a, rapor.puanlar) > 0]
    w = yukle()
    liste = ogrenilmise_gore(liste, rapor.puanlar, w) if w else supheye_gore(liste, rapor.puanlar)
    rapor.aday_sayisi = len(liste)
    once_kalanlar = [s.test for s in sorted(rapor.testler, key=lambda s: s.gecti)]
    for a in liste:
        rapor.denenen += 1
        if all(s.gecti for s in calistir(a.kod, once_kalanlar, ilk_hatada_dur=True)):
            rapor.oneriler.append(a)
            if len(rapor.oneriler) == azami_oneri:
                break
    return rapor
