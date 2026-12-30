// Python'u (Pyodide) ayrı bir iş parçacığında çalıştırır; takılırsa sayfa onu durdurabilir.
importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");

const DOSYALAR = ["__init__.py", "adaylar.py", "agirliklar.json", "calistir.py", "onar.py", "ornekler.py",
                  "siralama.py", "suphe.py", "web.py"];

const hazir = (async () => {
  const py = await loadPyodide();
  py.FS.mkdir("onarici");
  await Promise.all(DOSYALAR.map(async (ad) => {
    const y = await fetch("onarici/" + ad);
    if (!y.ok) throw new Error(ad + " yüklenemedi");
    py.FS.writeFile("onarici/" + ad, await y.text());
  }));
  return py.pyimport("onarici.web");
})();

hazir.then((web) => postMessage({ ornekler: JSON.parse(web.ornekler()) }),
           (e) => postMessage({ yuklenemedi: String(e.message || e) }));

onmessage = async ({ data }) => {
  const web = await hazir;
  try {
    postMessage({ sonuc: JSON.parse(web.onar_json(data.kod, data.testler)) });
  } catch (e) {
    postMessage({ sonuc: { hata: "Bu kod çözümlenemedi: " + String(e.message).trim().split("\n").pop() } });
  }
};
