# KodHekimi

Testlerinden geçmeyen bir Python fonksiyonundaki hatayı bulup düzeltme öneren araç. Şüpheli satırları puanlar,
küçük değişiklikler dener ve bütün testleri geçirenleri gösterir. Hazır yapay zekâ modeli veya ek kütüphane kullanmaz.

**Kurmadan dene:** https://gunesakin.github.io/kod-hekimi/

![İkili aramadaki hata için öneri](gorseller/arayuz.png)

## Çalıştırma

Python 3.10 veya üstü yeterli.

```
python -m http.server                    # arayüz: http://localhost:8000
python -m onarici kod.py testler.txt     # komut satırı
python degerlendir.py                    # aşağıdaki ölçümler
python -m unittest                       # testler
```

`testler.txt` dosyasının her satırı bir testtir: `ara([5], 5) == 0`

Arayüz Python'u tarayıcının içinde (Pyodide) çalıştırır, yazılan kod başka yere gönderilmez. Komut satırı ise kodu ve
değiştirilmiş hallerini doğrudan bilgisayarda çalıştırır; güvenmediğiniz veya dosya silen, ağa bağlanan kodu vermeyin.

## Nasıl çalışıyor?

1. **Şüpheli satırlar:** Her testte hangi satırların çalıştığı kaydedilir. Kalan testlerde çok, geçenlerde az çalışan
   satır yüksek puan alır (Ochiai formülü).
2. **Adaylar:** Soyut sözdizim ağacı (AST) üzerinde 14 tür küçük değişiklik üretilir: `<` yerine `<=`, bir fazla veya
   eksik, yanlış değişken, ters koşul, yanlış başlangıç değeri, döngünün içinde kalmış `return` gibi.
3. **Öğrenen sıralama:** Hangi adayın önce deneneceğine, örneklerdeki doğru düzeltmelerden öğrenen küçük bir doğrusal
   model karar verir. Eğitimi ve türevi `onarici/siralama.py` içinde elle yazılmıştır.
4. **Deneme:** Her aday testlerden geçirilir. Sonsuz döngüye giren veya belleği şişiren aday durdurulur.

## Ölçümler

59 hata, 19 fonksiyona elle yerleştirildi. Bir düzeltme, araca gösterilmeyen 80 rastgele testte de doğru kodla aynı
sonucu verirse doğru sayılır.

| | Geliştirme (38 hata) | Sınama (21 hata) |
|---|---|---|
| Doğru düzeltilen | 32 | **16** |
| Testleri geçen ama yanlış düzeltme | 1 | 1 |
| Düzeltme bulunamayan | 5 | 4 |
| Hatalı satır en şüpheli 3 satır içinde | 28 / 36 | 9 / 20 |

Testleri geçiren ilk düzeltmeye kadar yapılan deneme (ortanca / ortalama):

| Sıralama | Geliştirme | Sınama |
|---|---|---|
| Satır sırasıyla | 10 / 19,6 | 14 / 28,9 |
| Yalnızca şüphe puanıyla | 7 / 11,8 | 20 / 30,1 |
| Öğrenen sıralama | **3 / 5,2** | **10 / 17,3** |

- Sınama kümesindeki fonksiyonlar eğitimde ve kural yazarken kullanılmadı. Geliştirme sütununda da model, denendiği
  fonksiyonu eğitimde görmedi.
- Öğrenmenin kazancı hızdadır: sınama kümesinde doğru düzeltme sayısı üç sıralamada da 16.
- Şüphe puanı tek başına sınama kümesinde işe yaramadı. Kısa fonksiyonlarda satırların çoğu her testte çalıştığı için
  puanlar birbirine çok yakın çıkıyor.
- Örnekler küçük ve ders kitabı tarzında, hataları da kuralları da aynı kişi yazdı. Sonuçlar gerçek projelerdeki
  başarıyı göstermez.

## Neleri yapamıyor?

- Yalnızca tek yerdeki küçük hataları düzeltir. Eksik satırı ekleyemez, algoritmayı baştan yazamaz.
- Testler neyi istiyorsa onu sağlar. Test azsa, testleri geçen ama yanlış bir düzeltme önerebilir.
- Hata bir metnin içindeyse (`"aeiou"` içinde eksik harf gibi) bulamaz.

## Yapı

- `onarici/calistir.py`: testleri çalıştırma, satır izleme, sınırlar
- `onarici/suphe.py`: şüpheli satır puanı
- `onarici/adaylar.py`: düzeltme adayları
- `onarici/siralama.py`: öğrenen sıralama
- `onarici/onar.py`: hepsini birleştiren akış
- `onarici/ornekler.py`, `degerlendir.py`: hatalı örnekler ve ölçüm
- `index.html`, `isci.js`: tarayıcı arayüzü
