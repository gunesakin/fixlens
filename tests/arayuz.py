"""Arayüzü gerçek tarayıcıda dener (GitHub Actions'ta çalışır):  python tests/arayuz.py"""
import functools
import http.server
import threading

from playwright.sync_api import expect, sync_playwright


class Sessiz(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


sunucu = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Sessiz, directory="."))
threading.Thread(target=sunucu.serve_forever, daemon=True).start()

with sync_playwright() as p:
    sayfa = p.chromium.launch().new_page(viewport={"width": 1200, "height": 1000})
    hatalar = []
    sayfa.on("pageerror", lambda e: hatalar.append(str(e)))
    sayfa.goto(f"http://127.0.0.1:{sunucu.server_port}/")
    dugme, sonuc = sayfa.locator("#onar"), sayfa.locator("#sonuc")
    expect(dugme).to_be_enabled(timeout=60_000)

    dugme.click()
    expect(sonuc).to_contain_text("while sol <= sag:", timeout=30_000)
    sayfa.screenshot(path="arayuz.png")
    sonuc.get_by_role("button").first.click()
    expect(sonuc).to_contain_text("Bütün testler geçiyor", timeout=30_000)

    sayfa.fill("#kod", "def f(x)\n    return x")
    dugme.click()
    expect(sonuc).to_contain_text("1. satırda yazım hatası")
    sayfa.fill("#kod", "def f(x):\n    while x == x:\n        pass\n    return x\n")
    sayfa.fill("#testler", "f(1) == 1")
    dugme.click()
    expect(sonuc).to_contain_text("sonsuz döngü", timeout=30_000)

    for i in range(sayfa.locator("#ornek option").count()):
        sayfa.select_option("#ornek", index=i)
        dugme.click()
        expect(sonuc.locator("h2").nth(1)).to_have_text("Öneri bulunamadı" if i == 8 else "Öneriler", timeout=30_000)
    sayfa.set_viewport_size({"width": 375, "height": 800})
    assert sayfa.evaluate("document.documentElement.scrollWidth") <= 375, "telefonda yatay kayma var"
    assert not hatalar, hatalar
print("Arayüz testi geçti")
