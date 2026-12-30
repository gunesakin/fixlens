"""Elle bozulmuş fonksiyonlar. Her hata, doğru koddaki tek bir metin değişikliğidir: (doğrusu, bozuğu).

GELISTIRME ve SINAMA kümelerinde ortak fonksiyon yoktur. Bazı hatalar bilerek aracın kurallarının dışındadır.
"""
from dataclasses import dataclass
from typing import Callable


@dataclass
class Ornek:
    ad: str
    kod: str
    testler: list        # araca verilen testler
    uret: Callable       # gizli testler için rastgele girdi: Random -> argümanlar
    hatalar: list

    def bozuk(self, i):
        dogru, yanlis = self.hatalar[i]
        assert self.kod.count(dogru) == 1, (self.ad, dogru)
        return self.kod.replace(dogru, yanlis)


def _liste(r, enaz=0, alt=-9, ust=9):
    return [r.randint(alt, ust) for _ in range(r.randint(enaz, 8))]


def _metin(r, harfler, enc=7):
    return "".join(r.choice(harfler) for _ in range(r.randint(0, enc)))


SIRALAMA_TESTLERI = ["sirala([3, 1, 2]) == [1, 2, 3]", "sirala([]) == []", "sirala([1, 2]) == [1, 2]",
                     "sirala([5, 4, 3, 2, 1]) == [1, 2, 3, 4, 5]", "sirala([2, 2, 1]) == [1, 2, 2]"]

GELISTIRME = [
    Ornek("ara", """def ara(a, hedef):
    sol, sag = 0, len(a) - 1
    while sol <= sag:
        orta = (sol + sag) // 2
        if a[orta] == hedef:
            return orta
        if a[orta] < hedef:
            sol = orta + 1
        else:
            sag = orta - 1
    return -1
""", ["ara([5], 5) == 0", "ara([1, 3, 5, 7], 7) == 3", "ara([1, 3, 5, 7], 1) == 0", "ara([1, 3, 5, 7], 4) == -1",
          "ara([], 1) == -1", "ara([2, 4], 9) == -1"],
          lambda r: (sorted(set(_liste(r))), r.randint(-10, 10)),
          [("sol <= sag", "sol < sag"), ("sol = orta + 1", "sol = orta"), ("a[orta] < hedef", "a[orta] > hedef"),
           ("len(a) - 1", "len(a)")]),
    Ornek("en_buyuk", """def en_buyuk(a):
    m = a[0]
    for x in a:
        if x > m:
            m = x
    return m
""", ["en_buyuk([3, 1, 2]) == 3", "en_buyuk([1, 2, 3]) == 3", "en_buyuk([-5, -2, -9]) == -2", "en_buyuk([7]) == 7",
          "en_buyuk([2, 9, 4]) == 9"],
          lambda r: (_liste(r, 1),),
          [("m = a[0]", "m = 0"), ("x > m", "x < m"), ("m = x\n    return m", "m = x\n        return m")]),
    Ornek("asal", """def asal(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True
""", ["asal(0) == False", "asal(1) == False", "asal(2) == True", "asal(9) == False", "asal(25) == False",
          "asal(7) == True", "asal(12) == False"],
          lambda r: (r.randint(0, 200),),
          [("i * i <= n", "i * i < n"), ("n < 2", "n < 1"), ("n % i == 0", "n % i != 0"), ("i += 1", "i += 2")]),
    Ornek("ortalama", """def ortalama(a):
    if not a:
        return 0
    toplam = 0
    for x in a:
        toplam += x
    return toplam / len(a)
""", ["ortalama([2, 4]) == 3", "ortalama([1, 2]) == 1.5", "ortalama([]) == 0", "ortalama([5]) == 5",
          "ortalama([1, 2, 3, 4]) == 2.5"],
          lambda r: (_liste(r),),
          [("toplam / len(a)", "toplam // len(a)"), ("toplam += x", "toplam = x"),
           ("    if not a:\n        return 0\n", "")]),
    Ornek("kabarcik", """def sirala(a):
    a = list(a)
    n = len(a)
    for i in range(n):
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
    return a
""", SIRALAMA_TESTLERI, lambda r: (_liste(r),),
          [("range(n - 1 - i)", "range(n - i)"), ("a[j] > a[j + 1]", "a[j] < a[j + 1]"),
           ("a[j + 1] = a[j + 1], a[j]", "a[j + 1] = a[j + 1], a[i]")]),
    Ornek("fib", """def fib(n):
    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
""", ["fib(0) == 0", "fib(1) == 1", "fib(2) == 1", "fib(7) == 13", "fib(10) == 55"],
          lambda r: (r.randint(0, 40),),
          [("return a", "return b"), ("range(n)", "range(n - 1)"), ("a + b", "a + a")]),
    Ornek("ebob", """def ebob(a, b):
    while b:
        a, b = b, a % b
    return a
""", ["ebob(12, 18) == 6", "ebob(7, 5) == 1", "ebob(10, 0) == 10", "ebob(9, 27) == 9"],
          lambda r: (r.randint(1, 60), r.randint(0, 60)),
          [("a % b", "a // b"), ("return a", "return b"), ("a, b = b, a % b", "a, b = a % b, b")]),
    Ornek("palindrom", """def palindrom(s):
    i, j = 0, len(s) - 1
    while i < j:
        if s[i] != s[j]:
            return False
        i += 1
        j -= 1
    return True
""", ["palindrom('kayak') == True", "palindrom('abba') == True", "palindrom('ab') == False", "palindrom('a') == True",
          "palindrom('') == True", "palindrom('abca') == False"],
          lambda r: (_metin(r, "ab", 6),),
          [("j -= 1", "j += 1"), ("s[i] != s[j]", "s[i] == s[j]"), ("return True", "return False")]),
    Ornek("sesli", """def sesli(s):
    adet = 0
    for c in s:
        if c in "aeıioöuü":
            adet += 1
    return adet
""", ["sesli('merhaba') == 3", "sesli('ışık') == 2", "sesli('krk') == 0", "sesli('') == 0", "sesli('ütü') == 2"],
          lambda r: (_metin(r, "aeıioöuübcdk"),),
          [("adet = 0", "adet = 1"), ('c in "', 'c not in "'), ("aeıioöuü", "aeiou")]),
    Ornek("ikinci_buyuk", """def ikinci_buyuk(a):
    sirali = sorted(set(a))
    return sirali[-2] if len(sirali) > 1 else None
""", ["ikinci_buyuk([1, 2, 3]) == 2", "ikinci_buyuk([5, 5, 3]) == 3", "ikinci_buyuk([4]) == None",
          "ikinci_buyuk([2, 1]) == 1", "ikinci_buyuk([7, 7]) == None"],
          lambda r: (_liste(r, 0, 0, 5),),
          [("[-2]", "[-1]"), ("> 1", "> 2"), ("sorted(set(a))", "sorted(a)")]),
    Ornek("dondur", """def dondur(a, k):
    if not a:
        return []
    k = k % len(a)
    return a[-k:] + a[:-k]
""", ["dondur([1, 2, 3, 4], 1) == [4, 1, 2, 3]", "dondur([1, 2, 3], 5) == [2, 3, 1]", "dondur([], 2) == []",
          "dondur([1, 2], 0) == [1, 2]", "dondur([1, 2, 3], 2) == [2, 3, 1]"],
          lambda r: (_liste(r), r.randint(0, 20)),
          [("k % len(a)", "k // len(a)"), ("    k = k % len(a)\n", ""), ("a[-k:] + a[:-k]", "a[:-k] + a[-k:]")]),
    Ornek("en_sik", """def en_sik(a):
    sayac = {}
    for x in a:
        sayac[x] = sayac.get(x, 0) + 1
    en = None
    for x in sayac:
        if en is None or sayac[x] > sayac[en]:
            en = x
    return en
""", ["en_sik([1, 2, 2]) == 2", "en_sik([3]) == 3", "en_sik([]) == None", "en_sik([4, 4, 5, 5, 5]) == 5",
          "en_sik([1, 1, 2]) == 1"],
          lambda r: (_liste(r, 0, 0, 4),),
          [("> sayac[en]", "< sayac[en]"), ("en is None or", "en is None and"), ("+ 1", "- 1")]),
]

SINAMA = [
    Ornek("araya_ekle", """def sirala(a):
    a = list(a)
    for i in range(1, len(a)):
        x = a[i]
        j = i - 1
        while j >= 0 and a[j] > x:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = x
    return a
""", SIRALAMA_TESTLERI, lambda r: (_liste(r),),
          [("j >= 0", "j > 0"), ("a[j + 1] = x", "a[j] = x"), ("range(1, len(a))", "range(1, len(a) - 1)")]),
    Ornek("bolen_toplami", """def bolen_toplami(n):
    toplam = 0
    for i in range(1, n):
        if n % i == 0:
            toplam += i
    return toplam
""", ["bolen_toplami(6) == 6", "bolen_toplami(12) == 16", "bolen_toplami(7) == 1", "bolen_toplami(1) == 0",
          "bolen_toplami(28) == 28"],
          lambda r: (r.randint(1, 100),),
          [("range(1, n)", "range(1, n + 1)"), ("toplam += i", "toplam += 1"), ("range(1, n)", "range(2, n)")]),
    Ornek("dengeli", """def dengeli(s):
    derinlik = 0
    for c in s:
        if c == "(":
            derinlik += 1
        elif c == ")":
            derinlik -= 1
        if derinlik < 0:
            return False
    return derinlik == 0
""", ["dengeli('()') == True", "dengeli('(()') == False", "dengeli(')(') == False", "dengeli('') == True",
          "dengeli('(())()') == True", "dengeli('())') == False"],
          lambda r: (_metin(r, "()", 8),),
          [("derinlik < 0", "derinlik <= 0"), ("return derinlik == 0", "return True"),
           ("        if derinlik < 0:\n            return False\n", "")]),
    Ornek("birlestir", """def birlestir(x, y):
    sonuc, i, j = [], 0, 0
    while i < len(x) and j < len(y):
        if x[i] <= y[j]:
            sonuc.append(x[i])
            i += 1
        else:
            sonuc.append(y[j])
            j += 1
    return sonuc + x[i:] + y[j:]
""", ["birlestir([1, 3], [2, 4]) == [1, 2, 3, 4]", "birlestir([], [1]) == [1]", "birlestir([1], []) == [1]",
          "birlestir([5], [1, 2]) == [1, 2, 5]", "birlestir([1, 2], [5, 6]) == [1, 2, 5, 6]"],
          lambda r: (sorted(_liste(r)), sorted(_liste(r))),
          [("and", "or"), (" + y[j:]", ""), ("y[j:]", "y[i:]")]),
    Ornek("us", """def us(taban, n):
    sonuc = 1
    while n > 0:
        if n % 2 == 1:
            sonuc *= taban
        taban *= taban
        n //= 2
    return sonuc
""", ["us(2, 10) == 1024", "us(3, 0) == 1", "us(5, 1) == 5", "us(2, 5) == 32", "us(7, 3) == 343"],
          lambda r: (r.randint(-5, 9), r.randint(0, 15)),
          [("n > 0", "n > 1"), ("n % 2 == 1", "n % 2 == 0"), ("sonuc = 1", "sonuc = 0")]),
    Ornek("ortak_on_ek", """def ortak_on_ek(a, b):
    i = 0
    while i < len(a) and i < len(b) and a[i] == b[i]:
        i += 1
    return a[:i]
""", ["ortak_on_ek('kalem', 'kale') == 'kale'", "ortak_on_ek('kale', 'kalem') == 'kale'", "ortak_on_ek('a', 'b') == ''",
          "ortak_on_ek('', 'x') == ''", "ortak_on_ek('ev', 'ev') == 'ev'", "ortak_on_ek('araba', 'aras') == 'ara'"],
          lambda r: (_metin(r, "ab", 5), _metin(r, "ab", 5)),
          [("return a[:i]", "return a[:i + 1]"), ("i < len(b)", "i < len(a)"), ("a[i] == b[i]", "a[i] != b[i]")]),
    Ornek("en_cok_kar", """def en_cok_kar(fiyat):
    en_az = fiyat[0]
    kar = 0
    for x in fiyat:
        if x < en_az:
            en_az = x
        if x - en_az > kar:
            kar = x - en_az
    return kar
""", ["en_cok_kar([7, 1, 5, 3, 6, 4]) == 5", "en_cok_kar([5, 4, 3]) == 0", "en_cok_kar([2, 9]) == 7",
          "en_cok_kar([3]) == 0", "en_cok_kar([4, 1, 2]) == 1"],
          lambda r: (_liste(r, 1, 1, 20),),
          [("x < en_az", "x > en_az"), ("kar = 0", "kar = 1"), ("en_az = fiyat[0]", "en_az = 0")]),
]
