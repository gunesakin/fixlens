"""Kodu testlerle çalıştırır ve her testte hangi satırların çalıştığını kaydeder."""
import ast
import contextlib
import io
import reprlib
import sys
from dataclasses import dataclass
from functools import lru_cache

DOSYA = "<onarilan>"
AZAMI_ADIM = 20_000      # test başına çalıştırılacak en fazla satır: sonsuz döngüleri durdurur
AZAMI_BOY = 100_000      # sayı (bit) veya liste boyu: bellek patlamasını durdurur


class SinirAsildi(BaseException):
    pass


@dataclass
class Sonuc:
    test: str
    gecti: bool
    satirlar: frozenset
    hata: str = ""


class _Iz:
    def __init__(self):
        self.satirlar = set()
        self.adim = 0

    def __call__(self, cerceve, olay, _):
        if cerceve.f_code.co_filename != DOSYA:
            return None
        if olay == "line":
            self.satirlar.add(cerceve.f_lineno)
            self.adim += 1
            if self.adim > AZAMI_ADIM or any(_buyuk(v) for v in cerceve.f_locals.values()):
                raise SinirAsildi
        return self


def _buyuk(v):
    if isinstance(v, int):
        return v.bit_length() > AZAMI_BOY
    return isinstance(v, (list, str, dict, set, tuple)) and len(v) > AZAMI_BOY


@lru_cache(4096)
def _derle(test):
    """`f(x) == y` biçimindeki testi iki yanına ayırır ki gelen değer gösterilebilsin."""
    try:
        d = ast.parse(test, mode="eval").body
    except SyntaxError:
        raise ValueError(f"Test anlaşılamadı: {test}") from None
    yanlar = [d.left, d.comparators[0]] if isinstance(d, ast.Compare) and len(d.ops) == 1 \
        and isinstance(d.ops[0], ast.Eq) else [d]
    return [compile(ast.Expression(y), "<test>", "eval") for y in yanlar]


def testleri_ayikla(metin):
    satirlar = (s.strip().removeprefix("assert ") for s in metin.splitlines())
    return [s for s in satirlar if s and not s.startswith("#")]


def _izle(is_, iz):
    """is_() çalışırken satırları izler. (değer, hata) döndürür."""
    eski = sys.gettrace()
    try:
        with contextlib.redirect_stdout(io.StringIO()):
            sys.settrace(iz)
            return is_(), ""
    except SinirAsildi:
        return None, "çok uzun sürdü (sonsuz döngü olabilir)"
    except (Exception, SystemExit) as e:
        return None, f"{type(e).__name__}: {e}"
    finally:
        sys.settrace(eski)


def calistir(kod, testler, ilk_hatada_dur=False):
    derli = compile(kod, DOSYA, "exec")
    parcalar = [(t, _derle(t)) for t in testler]
    alan = {"__name__": "onarilan"}
    _, hata = _izle(lambda: exec(derli, alan), _Iz())
    if hata:
        return [Sonuc(t, False, frozenset(), hata) for t in testler]
    sonuclar = []
    for test, yanlar in parcalar:
        iz = _Iz()
        degerler, hata = _izle(lambda: [eval(y, alan) for y in yanlar], iz)
        gecti = not hata and bool(degerler[0] == degerler[1] if len(yanlar) == 2 else degerler[0])
        if not gecti and not hata:
            hata = f"beklenen {reprlib.repr(degerler[1])}, gelen {reprlib.repr(degerler[0])}" if len(yanlar) == 2 \
                else "koşul sağlanmadı"
        sonuclar.append(Sonuc(test, gecti, frozenset(iz.satirlar), hata))
        if ilk_hatada_dur and not gecti:
            break
    return sonuclar
