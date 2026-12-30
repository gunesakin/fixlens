"""Şüpheli satır bulma: Ochiai puanı.

Kalan testlerde çok, geçen testlerde az çalışan satır daha şüphelidir:
puan = kalan(satır) / √(toplam kalan · (kalan(satır) + geçen(satır)))
"""
import math


def supheler(sonuclar):
    toplam = sum(not s.gecti for s in sonuclar)
    puan = {}
    for satir in set().union(*(s.satirlar for s in sonuclar)):
        kalan = sum(satir in s.satirlar for s in sonuclar if not s.gecti)
        gecen = sum(satir in s.satirlar for s in sonuclar if s.gecti)
        puan[satir] = kalan / math.sqrt(toplam * (kalan + gecen)) if kalan else 0.0
    return puan
