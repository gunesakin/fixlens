import ast
import unittest

from onarici.adaylar import KURALLAR, adaylar
from onarici.calistir import calistir, testleri_ayikla
from onarici.onar import onar
from onarici.ornekler import GELISTIRME, SINAMA
from onarici.siralama import egit, puanla
from onarici.suphe import supheler

ARA = GELISTIRME[0]


class CalistirmaTesti(unittest.TestCase):
    def test_gecen_ve_kalan(self):
        s = calistir("def f(x):\n    return x + 1\n", ["f(1) == 2", "f(1) == 3", "f(0)", "f('a') == 1"])
        self.assertEqual([x.gecti for x in s], [True, False, True, False])
        self.assertIn("beklenen 3, gelen 2", s[1].hata)
        self.assertIn("TypeError", s[3].hata)

    def test_sonsuz_dongu_durur(self):
        self.assertIn("uzun", calistir("def f():\n    while True:\n        pass\n", ["f() == 1"])[0].hata)

    def test_buyuyen_sayi_durur(self):
        kod = "def f(x):\n    while True:\n        x *= x\n"
        self.assertIn("uzun", calistir(kod, ["f(3) == 1"])[0].hata)

    def test_calisan_satirlar(self):
        kod = "def f(x):\n    if x:\n        return 1\n    return 2\n"
        self.assertEqual([set(s.satirlar) for s in calistir(kod, ["f(1) == 1", "f(0) == 2"])], [{2, 3}, {2, 4}])

    def test_ayikla(self):
        self.assertEqual(testleri_ayikla("# not\n\nassert f(1) == 2\n f(2) == 3 "), ["f(1) == 2", "f(2) == 3"])
        with self.assertRaises(ValueError):
            calistir("x = 1", ["f(1 =="])


class SupheTesti(unittest.TestCase):
    def test_yalniz_kalan_testin_satiri_en_supheli(self):
        kod = "def f(x):\n    if x:\n        return 1\n    return 2\n"
        p = supheler(calistir(kod, ["f(1) == 9", "f(0) == 2"]))
        self.assertEqual((p[3], p[4]), (1.0, 0.0))
        self.assertAlmostEqual(p[2], 2 ** -0.5)


class AdayTesti(unittest.TestCase):
    def kodlar(self, kod):
        return {a.kod for a in adaylar(kod)}

    def test_hepsi_gecerli_ve_farkli(self):
        for o in GELISTIRME + SINAMA:
            liste = adaylar(o.kod)
            self.assertEqual(len({a.kod for a in liste}), len(liste))
            for a in liste:
                ast.parse(a.kod)
                self.assertIn(a.kural, KURALLAR)

    def test_oncelik_parantezle_korunur(self):
        self.assertIn("def f(a, b):\n    return (a + b) * 3\n", self.kodlar("def f(a, b):\n    return a * b * 3\n"))

    def test_yorum_ve_turkce_harf_korunur(self):
        self.assertIn("def f(ş):\n    return 'ğ' if ş <= 5 else ''  # çok\n",
                      self.kodlar("def f(ş):\n    return 'ğ' if ş < 5 else ''  # çok\n"))

    def test_girinti(self):
        self.assertIn("def f(a):\n    for x in a:\n        t = x\n    return t\n",
                      self.kodlar("def f(a):\n    for x in a:\n        t = x\n        return t\n"))


class OnarmaTesti(unittest.TestCase):
    def test_ikili_arama(self):
        r = onar(ARA.bozuk(0), ARA.testler, azami_oneri=1)
        self.assertEqual(r.oneriler[0].kod, ARA.kod)

    def test_dogru_koda_dokunmaz(self):
        self.assertEqual(onar(ARA.kod, ARA.testler).denenen, 0)

    def test_ornekler_tutarli(self):
        for o in GELISTIRME + SINAMA:
            self.assertTrue(all(s.gecti for s in calistir(o.kod, o.testler)), o.ad)
            for i in range(len(o.hatalar)):
                self.assertFalse(all(s.gecti for s in calistir(o.bozuk(i), o.testler)), (o.ad, i))

    def test_egitim_dogruyu_one_alir(self):
        w = egit([[({"a": 1.0}, True), ({"b": 1.0}, False)]] * 3)
        self.assertGreater(puanla(w, {"a": 1.0}), puanla(w, {"b": 1.0}))


if __name__ == "__main__":
    unittest.main()
