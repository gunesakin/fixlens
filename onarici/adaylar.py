"""Düzeltme adayları: soyut sözdizim ağacındaki her uygun yere küçük bir değişiklik.

Değişiklik kaynak metnin yalnızca ilgili parçasına yazılır; yorumlar ve biçim korunur.
"""
import ast
import copy
from dataclasses import dataclass

# Şüphe puanı eşitse denenme sırası.
KURALLAR = ["sınır", "bir kaydır", "değişken", "yön", "aritmetik", "sabit", "mantık", "koşul ters", "atama",
            "başlangıç", "yer değiştir", "çağrı", "girinti", "satır sil"]

SINIR = {ast.Lt: ast.LtE, ast.LtE: ast.Lt, ast.Gt: ast.GtE, ast.GtE: ast.Gt}
YON = {ast.Lt: [ast.Gt, ast.GtE], ast.LtE: [ast.GtE, ast.Gt], ast.Gt: [ast.Lt, ast.LtE], ast.GtE: [ast.LtE, ast.Lt],
       ast.Eq: [ast.NotEq], ast.NotEq: [ast.Eq], ast.In: [ast.NotIn], ast.NotIn: [ast.In],
       ast.Is: [ast.IsNot], ast.IsNot: [ast.Is]}
ISLEM = {ast.Add: [ast.Sub, ast.Mult], ast.Sub: [ast.Add], ast.Mult: [ast.Add, ast.FloorDiv],
         ast.Div: [ast.FloorDiv], ast.FloorDiv: [ast.Div, ast.Mod], ast.Mod: [ast.FloorDiv], ast.Pow: [ast.Mult]}
CAGRI = {"min": "max", "max": "min", "any": "all", "all": "any"}
BASIT = (ast.Expr, ast.Assign, ast.AugAssign, ast.Break, ast.Continue)


@dataclass
class Aday:
    kural: str
    eski: str
    yeni: str
    satir: int      # değişen deyimin ilk ve son satırı
    son: int
    baglam: str     # deyimin türü: If, While, Return...
    kod: str


def _kopya(dugum, **alanlar):
    yeni = copy.copy(dugum)
    for ad, deger in alanlar.items():
        setattr(yeni, ad, deger)
    return yeni


def _tam(d):
    return isinstance(d, ast.Constant) and type(d.value) is int


def _ifadeler(deyim):
    """Deyimin kendi ifadeleri; içindeki alt deyimlere (gövdeye) girmez."""
    yigin = [c for c in ast.iter_child_nodes(deyim)]
    while yigin:
        d = yigin.pop()
        if isinstance(d, (ast.stmt, ast.JoinedStr, ast.ExceptHandler, ast.match_case)):
            continue
        yield d
        yigin.extend(ast.iter_child_nodes(d))


def _kaydirilabilir(d):
    """Bir fazla / bir eksik hatasının sık görüldüğü yerler: range, indis, dilim ve karşılaştırma."""
    if isinstance(d, ast.Call) and isinstance(d.func, ast.Name) and d.func.id == "range":
        yerler = d.args
    elif isinstance(d, ast.Subscript):
        yerler = [d.slice.lower, d.slice.upper] if isinstance(d.slice, ast.Slice) else [d.slice]
    elif isinstance(d, ast.Compare):
        yerler = [d.left, *d.comparators]
    else:
        return
    for y in yerler:
        if isinstance(y, (ast.Name, ast.Call, ast.BinOp)) and not (isinstance(y, ast.BinOp) and _tam(y.right)):
            yield y


def _ifade_degisimleri(d, deyim, adlar):
    if isinstance(d, ast.Compare):
        for i, op in enumerate(d.ops):
            for kural, yeniler in (("sınır", [SINIR[type(op)]] if type(op) in SINIR else []), ("yön", YON[type(op)])):
                for y in yeniler:
                    yield kural, d, _kopya(d, ops=[*d.ops[:i], y(), *d.ops[i + 1:]])
    if isinstance(d, ast.BinOp):
        for y in ISLEM.get(type(d.op), []):
            yield "aritmetik", d, _kopya(d, op=y())
        if isinstance(d.op, (ast.Add, ast.Sub)) and _tam(d.right) and d.right.value == 1:
            yield "bir kaydır", d, d.left
    for y in _kaydirilabilir(d) or ():
        for op in (ast.Sub, ast.Add):
            yield "bir kaydır", y, ast.BinOp(y, op(), ast.Constant(1))
    if isinstance(d, ast.BoolOp):
        yield "mantık", d, _kopya(d, op=ast.Or() if isinstance(d.op, ast.And) else ast.And())
        for i in range(len(d.values)):
            kalan = d.values[:i] + d.values[i + 1:]
            yield "mantık", d, kalan[0] if len(kalan) == 1 else _kopya(d, values=kalan)
    if isinstance(d, ast.UnaryOp) and isinstance(d.op, ast.Not):
        yield "koşul ters", d, d.operand
    if isinstance(d, ast.Constant):
        if isinstance(d.value, bool):
            yield "sabit", d, ast.Constant(not d.value)
        elif _tam(d):
            for v in (d.value + 1, d.value - 1):
                yield "sabit", d, ast.Constant(v)
    if isinstance(d, ast.Name) and isinstance(d.ctx, ast.Load) and d.id in adlar:
        for ad in sorted(adlar - {d.id}):
            yield "değişken", d, ast.Name(ad, ast.Load())
    if isinstance(d, ast.Call):
        if isinstance(d.func, ast.Name) and d.func.id in CAGRI:
            yield "çağrı", d.func, ast.Name(CAGRI[d.func.id], ast.Load())
        if len(d.args) == 2 and not d.keywords:
            yield "yer değiştir", d, _kopya(d, args=d.args[::-1])
    if isinstance(d, ast.Tuple) and isinstance(d.ctx, ast.Load) and len(d.elts) == 2:
        yield "yer değiştir", d, _kopya(d, elts=d.elts[::-1])


def _deyim_degisimleri(s, parametreler):
    if isinstance(s, (ast.If, ast.While)) and not isinstance(s.test, ast.Compare):
        yield "koşul ters", s.test, ast.UnaryOp(ast.Not(), s.test)
    if isinstance(s, ast.Assign) and isinstance(s.value, ast.Name):
        for op in (ast.Sub, ast.Add):
            yield "bir kaydır", s.value, ast.BinOp(s.value, op(), ast.Constant(1))
    if isinstance(s, ast.AugAssign):
        for y in ISLEM.get(type(s.op), []):
            yield "atama", s, _kopya(s, op=y())
    if isinstance(s, ast.Assign) and len(s.targets) == 1 and isinstance(s.targets[0], ast.Name):
        yield "atama", s, ast.AugAssign(s.targets[0], ast.Add(), s.value)
        if _tam(s.value):
            for p in parametreler:
                yield "başlangıç", s.value, ast.parse(f"{p}[0]", mode="eval").body
            for sonsuz in ('float("inf")', 'float("-inf")'):
                yield "başlangıç", s.value, ast.parse(sonsuz, mode="eval").body
    if isinstance(s, BASIT):
        yield "satır sil", s, ast.Pass()


class _Metin:
    """ast konumları UTF-8 bayt cinsindendir; Türkçe karakterlerde kaymamak için baytlarla çalışır."""

    def __init__(self, kaynak):
        self.bayt = kaynak.encode()
        self.bas = [0]
        for satir in self.bayt.splitlines(keepends=True):
            self.bas.append(self.bas[-1] + len(satir))

    def aralik(self, d):
        return self.bas[d.lineno - 1] + d.col_offset, self.bas[d.end_lineno - 1] + d.end_col_offset

    def parca(self, d):
        b, s = self.aralik(d)
        return self.bayt[b:s].decode()

    def yaz(self, d, metin):
        b, s = self.aralik(d)
        return (self.bayt[:b] + metin.encode() + self.bayt[s:]).decode()


def _uygula(metin, eski, yeni):
    """(yeni kod, yeni parça). Öncelik bozuluyorsa (a*b*c içinde a+b gibi) paranteze alır."""
    parca = ast.unparse(yeni)
    if isinstance(yeni, ast.Tuple) and not metin.parca(eski).startswith("("):
        parca = parca[1:-1]
    kod = metin.yaz(eski, parca)
    if isinstance(yeni, ast.expr) and not isinstance(yeni, ast.Tuple):
        parantezli = metin.yaz(eski, f"({parca})")
        if ast.dump(ast.parse(kod)) != ast.dump(ast.parse(parantezli)):
            return parantezli, f"({parca})"
    ast.parse(kod)
    return kod, parca


def _girinti(kaynak, dongu):
    """Döngünün içinde kalmış son satırı döngünün dışına alır (erken `return` hatası)."""
    son = dongu.body[-1]
    if dongu.orelse or len(dongu.body) < 2 or son.lineno == dongu.body[-2].end_lineno:
        return None
    satirlar = kaynak.splitlines(keepends=True)
    fark = son.col_offset - dongu.col_offset
    for i in range(son.lineno - 1, son.end_lineno):
        satirlar[i] = satirlar[i][fark:]
    return "".join(satirlar)


def adaylar(kaynak):
    agac = ast.parse(kaynak)
    metin = _Metin(kaynak)
    kapsam = {}
    for f in ast.walk(agac):     # dıştan içe: iç fonksiyonun kapsamı dıştakinin üstüne yazar
        if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)):
            p = [a.arg for a in f.args.posonlyargs + f.args.args + f.args.kwonlyargs]
            adlar = set(p) | {d.id for d in ast.walk(f) if isinstance(d, ast.Name) and isinstance(d.ctx, ast.Store)}
            for d in ast.walk(f):
                if isinstance(d, ast.stmt) and d is not f:
                    kapsam[d] = p, adlar
    gorulen, sonuc = {kaynak}, []

    def ekle(kural, eski, yeni, s, kod):
        if kod not in gorulen:
            gorulen.add(kod)
            govde = getattr(s, "body", None)
            son = max(s.lineno, govde[0].lineno - 1) if govde else s.end_lineno
            sonuc.append(Aday(kural, eski, yeni, s.lineno, son, type(s).__name__, kod))

    for s, (parametreler, adlar) in kapsam.items():
        if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            continue
        degisimler = list(_deyim_degisimleri(s, parametreler))
        for d in _ifadeler(s):
            degisimler += _ifade_degisimleri(d, s, adlar)
        for kural, eski, yeni in degisimler:
            try:
                kod, parca = _uygula(metin, eski, yeni)
            except SyntaxError:
                continue
            ekle(kural, metin.parca(eski), parca, s, kod)
        if isinstance(s, (ast.For, ast.While)) and (kod := _girinti(kaynak, s)):
            son = s.body[-1]
            ekle("girinti", metin.parca(son), metin.parca(son) + "  (döngünün dışında)", son, kod)
    return sonuc
