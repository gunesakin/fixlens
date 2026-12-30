"""Komut satırı:  python -m onarici kod.py testler.txt

testler.txt'nin her satırı bir testtir, örneğin:  ara([5], 5) == 0
"""
import difflib
import sys

from .calistir import testleri_ayikla
from .onar import onar


def ana():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    kod, testler = (open(y, encoding="utf-8").read() for y in sys.argv[1:])
    try:
        r = onar(kod, testleri_ayikla(testler))
    except SyntaxError as e:
        raise SystemExit(f"{e.lineno}. satırda yazım hatası: {e.msg}")
    except ValueError as e:
        raise SystemExit(str(e))
    for s in r.testler:
        print(f"{'✓' if s.gecti else '✗'} {s.test}" + (f"   ({s.hata})" if s.hata else ""))
    if all(s.gecti for s in r.testler):
        print("\nBütün testler geçiyor, düzeltilecek bir şey yok.")
        return
    print("\nEn şüpheli satırlar:")
    satirlar = kod.splitlines()
    for no, p in sorted(r.puanlar.items(), key=lambda x: -x[1])[:3]:
        print(f"  {no:3} {p:.2f}  {satirlar[no - 1].strip()}")
    print(f"\n{r.denenen} / {r.aday_sayisi} düzeltme denendi.")
    for i, a in enumerate(r.oneriler, 1):
        print(f"\nÖneri {i} ({a.kural})")
        fark = difflib.unified_diff(satirlar, a.kod.splitlines(), lineterm="", n=0)
        print("\n".join("  " + x for x in list(fark)[2:]))
    if not r.oneriler:
        print("Testleri geçiren tek adımlık bir düzeltme bulunamadı.")
    else:
        print("\nTestleri geçmek doğru olmak demek değildir; öneriyi okumadan uygulama.")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    ana()
