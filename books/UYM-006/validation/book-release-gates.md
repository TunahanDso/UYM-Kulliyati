# UYM-006 — Yayın öncesi denetim (2026-12-09)

İçerik: 31/31 taslak, 6/6 kısım. Nihai teknik ve görsel kabul: 0/31. Ana dal veya Scholar yayını onaylanmadı.

## Bu oturumda yürütülen kaynak denetimi

- main.tex ve manifest: 31 girdi, 31 draft.
- 31 bölümün ayrı ayrı GitHub blob içeriği okundu: toplam 696566 Unicode kaynak karakteri (JS string length), 193 figure ortamı, 672 display bracket açılışı. Her dosyada tam bir chapter komutu.
- Bölüm kaynaklarında begin/end yığın eşleşmesi ve başlık gerektiren tcolorbox imzaları tarandı: ihlal bulunmadı. Bölüm etiketleri farklı, bölüm cite anahtarları mevcut 13 bib kaydında tanımlı. Şekillerin kendi içi ve bütün bağımlılık dosyaları henüz tam taranmadı; bu TeX derleyicisi değildir.
- PR değişen dosya listelemesi yalnız eski/eksik bir görünüm verdi; son altı bölüm için güvenilir envanter olarak kullanılmadı, doğrudan dal kaynakları okundu.

## Sayısal tekrar

GitHub'dan ch02–ch31 arası 30 CJS dosyası yeniden okunup aynı içerikle V8 içinde çalıştırıldı: 30/30 PASS. require(node:fs), require(node:path) için bellek içi taklit, gerçek ortak JSON içeriği, stdout JSON ve CSV yazma hedefi/satır sayısı yakalandı. Gerçek Node dosya sistemi testi veya kayıtlı CSV ile hücre hücre karşılaştırma yapılmadı. Bölüm 01 Python kaynağı yerel Python ortamında çalıştırıldı: 1000 tohumlu durum PASS, maksimum FD 1.321273090937325e-10, 361 CSV veri satırı. Yerel kopyanın git blob özeti b52840f33c170d814ab1a9b80c4324d179858c4e.

## Açık kapılar

- [x] 31 bölüm kaynak envanteri
- [x] Bölüm ortam ve kutu imzası ön taraması
- [x] 30 CJS sayısal tekrar (V8, taklit dosya katmanı)
- [x] Python ch01 gerçek Python tekrar
- [ ] Gerçek Node/Python ile temiz dizinde tam tekrar ve CSV hücre karşılaştırması
- [ ] Şekil, CSV, etiket, atıf bağımlılıkları ve tüm kaynakların teknik incelemesi
- [ ] Bibliyografik veri doğrulaması ve atıf kapsamı
- [ ] Ortak model/kod/kitap tutarlılığı ve bilinen uç durumların incelemesi
- [ ] TeX temiz derleme, kaynakça döngüsü, gerçek sayfa sayısı
- [ ] Tüm sayfaların görsel incelemesi, taşma ve grafik kontrolleri
- [ ] Bölüm bazlı nihai teknik/görsel kabul; ancak sonra manifest done
- [ ] Nihai PDF, checksum, ana dal ve Scholar yayın doğrulaması

## Çalıştırma

Depo klonunda Python 3.10+, Node.js ve tam TeX ortamı (latexmk, pdflatex, biber ve stil paketleri) kurulu iken:

```bash
python books/UYM-006/validation/release_preflight.py --out uym006-review
```

Denetim geçici kopyada çalışır; depodaki CSV kaynaklarını değiştirmez. Çıktı dizini yeni/boş olmalıdır. CSV karşılaştırması sayısal hücreler için rel_tol=1e-9 ve abs_tol=1e-10 kullanır. Başarısız test veya derleme OPEN sonucuna yol açar. Makine PASS editoryal kabul değildir; PDF adı review olarak kalır. Bu betik henüz bütün depo üzerinde yürütülmedi: yerel ortamda TeX ve Node mevcut olsa da GitHub DNS/ağ erişimi yok ve bağlayıcı toplu kaynak arşivini yerel dosya sistemi olarak vermiyor.

Fiziksel robot, gerçek ürün SIL/PIL/HIL, termal/mekanik güvenlik ve gerçek duruş bu eğitim kitabı için yapılmış gibi gösterilmemelidir. Bölüm 29 model sapması/gecikme, Bölüm 30 kapasite rezervi ve Bölüm 31 ikinci/üçüncü eksen sertifika açıkları aynen korunur.

## İlk teknik düzeltme — Bölüm 07

6R eksen üstü erişim sınıflandırması düzeltildi. Erişilebilir .4 m ve iki erişilemez .8/.05 m hedefi test edildi. Bütün mevcut ch07 assert'leri tekrar geçti; yakınsama CSV'si uç boşluklar dışında birebir eşleşti. Bölüm metni ve review güncellendi. İlk envanter sayımı sonrasında ch07 kaynağı 16851'den 17191 karaktere çıktı; güncel toplam 696906 karakter. Şekil ve display bracket sayıları değişmedi. Genel aile çözücüsü hâlâ kapsam dışında.

## İkinci yayın öncesi denetim

- Bölüm 27 ve 28'in çağırdığı 15 TikZ dosyası doğrudan daldan okunarak varlığı doğrulandı. 29–31 için toplu bağımlılık taraması araç çağrı sınırı nedeniyle tamamlanmadı.
- 27–31 doğrulama raporlarının ana sayısal değerleri metindeki sonuçlarla karşılaştırıldı. 27–30'un 14 CSV'si ve 31'in 1 CSV'si V8'de depo kodundan yeniden üretildi; kayıtlı içerikle eşleşti (satır sonu ve son boşluk normalizasyonu). Gerçek Node dosya sistemi henüz doğrulanmadı.
- 7 seçilmiş TikZ kaynağı (27 rates/rta, 28 rank/geometry, 31 capacity/dynamics/chain) yerel pdfLaTeX ile ayrı 3 sayfalık article testinde derlendi, 3 sayfa görüntülendi. Ortak stilin tamamı yerine benzer paketler/renkler kullanıldı; bu tam kitap derlemesi değildir. Rank kontur taşması, kapasite lejant sembolleri ve konumu, 6R zincir etiketleri düzeltildi. Değişiklikler ayrı testte yeniden derlendi; üç sayfa üretildi, Overfull/Underfull/Warning satırı görülmedi. 31. bölümün revize görseli de görüntülendi. Önsöz taslak tamamlanma durumuna göre güncellendi.
- Ch31 JSON artık tek parametre kaynağıdır, özel analitik geometri ve yol kısıtları açıkça denetlenir. Altı metrik değişmedi, 351 CSV satırı eşleşti, beş geçersiz model reddedildi. Genel model sağlayıcı veya fiziksel kabul değildir.
- Yerel ortamda node, latexmk, pdflatex ve biber bulundu; git ls-remote GitHub DNS hatası verdi. Tam kitap PDF'si, tam bağımlılık denetimi, bütün CSV yeniden üretimi ve 31 bölüm nihai kabulü hâlâ açık. GitHub Actions ücretli çalıştırma talep edilmedi.
