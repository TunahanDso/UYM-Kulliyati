# UYM-010 — İşlevsel Güvenlik, Güvenilirlik ve Sistem Doğrulama

**Durum:** 0.19.0 geliştirme baskısı; 19/40 bölüm ilk taslak. Yayın kabulü, LaTeX derlemesi ve bağımsız teknik inceleme henüz tamamlanmadı.

- [Akademik kapsam](book-plan.md)
- [Bölüm 1 — Güvenlik problemini kurmak](chapters/01-guvenlik-problemi.tex)
- [Sayısal laboratuvar](simulations/python/ch01-safety.py)
- [Doğrulama kaydı](validation/ch01.md)

Depo kökünden: make build BOOK=UYM-010.
Laboratuvar: python3 books/UYM-010/simulations/python/ch01-safety.py.

Tüm sayısal örnekler eğitim amaçlıdır; gerçek ürünün uygunluk veya sertifikasyon kanıtı değildir.

- [Bölüm 2 — Sistem sınırı, bağlam, tehlike ve kayıp](chapters/02-sistem-siniri-baglam.tex)
- [Bölüm 2 laboratuvarı](simulations/python/ch02-context.py): python3 books/UYM-010/simulations/python/ch02-context.py
- [Bölüm 2 doğrulama kaydı](validation/ch02.md)

- [Bölüm 3 — Risk modelleri, belirsizlik ve kabul ölçütleri](chapters/03-risk-belirsizlik-kabul.tex)
- [Bölüm 3 laboratuvarı](simulations/python/ch03-risk.py)
- [Bölüm 3 doğrulama kaydı](validation/ch03.md)

- [Bölüm 4 — Arıza, hata, başarısızlık ve ortak neden](chapters/04-ariza-hata-ortak-neden.tex)
- [Bölüm 4 laboratuvarı](simulations/python/ch04-faults.py)
- [Bölüm 4 doğrulama kaydı](validation/ch04.md)

- [Bölüm 5 — Güvenlik yaşam döngüsü ve gereksinim türetimi](chapters/05-yasam-dongusu-gereksinim.tex)
- [Bölüm 5 laboratuvarı](simulations/python/ch05-lifecycle.py)
- [Makinece okunabilir gereksinim kaydı](validation/ch05-requirements.json)
- [Bölüm 5 doğrulama kaydı](validation/ch05.md)
- [Kısım I teknik kontrol kaydı](validation/part-01.md)

- [Bölüm 6 — Yaşam süresi ve sağkalım fonksiyonları](chapters/06-yasam-suresi-sagkalim.tex)
- [Bölüm 6 laboratuvarı](simulations/python/ch06-survival.py)
- [Bölüm 6 doğrulama kaydı](validation/ch06.md)

- [Bölüm 7 — Üstel, Weibull ve diğer yaşam süresi dağılımları](chapters/07-yasam-suresi-dagilimlari.tex)
- [Bölüm 7 laboratuvarı](simulations/python/ch07-distributions.py)
- [Bölüm 7 doğrulama kaydı](validation/ch07.md)

- [Bölüm 8 — Sansürlü veri, kestirim ve güven aralıkları](chapters/08-sansurlu-veri-kestirim.tex)
- [Bölüm 8 laboratuvarı](simulations/python/ch08-censoring.py)
- [Bölüm 8 doğrulama kaydı](validation/ch08.md)

- [Bölüm 9 — Seri, paralel ve k-out-of-n sistemler](chapters/09-sistem-guvenilirligi.tex)
- [Bölüm 9 laboratuvarı](simulations/python/ch09-systems.py)
- [Bölüm 9 doğrulama kaydı](validation/ch09.md)

- [Bölüm 10 — Markov ve yarı-Markov modelleri](chapters/10-markov-yari-markov.tex)
- [Bölüm 10 laboratuvarı](simulations/python/ch10-markov.py)
- [Bölüm 10 doğrulama kaydı](validation/ch10.md)

- [Bölüm 11 — Bakım yapılabilirlik, kullanılabilirlik ve onarım](chapters/11-bakim-kullanilabilirlik-onarim.tex)
- [Bölüm 11 laboratuvarı](simulations/python/ch11-maintenance.py)
- [Bölüm 11 doğrulama kaydı](validation/ch11.md)

- [Bölüm 12 — Ortak nedenli arızalar ve bağımlılıklar](chapters/12-ortak-neden-bagimlilik.tex)
- [Bölüm 12 laboratuvarı](simulations/python/ch12-dependence.py)
- [Bölüm 12 doğrulama kaydı](validation/ch12.md)
- [Kısım II teknik kontrol kaydı](validation/part-02.md)

- [Bölüm 13 — PHA ve HAZOP](chapters/13-pha-hazop.tex)
- [Bölüm 13 analiz kayıtları](validation/ch13-hazard-register.json)
- [Bölüm 13 laboratuvarı](simulations/python/ch13-hazop.py)
- [Bölüm 13 doğrulama kaydı](validation/ch13.md)

- [Bölüm 14 — FMEA ve FMECA](chapters/14-fmea-fmeca.tex)
- [FMEA veri tabanı](validation/ch14-fmea.json)
- [Bölüm 14 laboratuvarı](simulations/python/ch14-fmea.py)
- [Bölüm 14 doğrulama kaydı](validation/ch14.md)

- [Bölüm 15 — Hata ağacı analizi](chapters/15-hata-agaci.tex)
- [FTA modeli](validation/ch15-fault-tree.json)
- [Bölüm 15 laboratuvarı](simulations/python/ch15-fta.py)
- [Bölüm 15 doğrulama kaydı](validation/ch15.md)

- [Bölüm 16 — ETA, Bow-tie ve bariyerler](chapters/16-olay-agaci-bowtie.tex)
- [Bölüm 16 laboratuvarı](simulations/python/ch16-eta.py)
- [Bölüm 16 model kaydı](validation/ch16-event-tree.json)
- [Bölüm 16 doğrulama kaydı](validation/ch16.md)

- [Bölüm 17 — STPA ve sistem etkileşimleri](chapters/17-stpa-sistem-etkilesimleri.tex)
- [STPA analiz kaydı](validation/ch17-stpa.json)
- [Bölüm 17 laboratuvarı](simulations/python/ch17-stpa.py)
- [Bölüm 17 doğrulama kaydı](validation/ch17.md)

- [Bölüm 18 — İnsan faktörleri ve organizasyonel riskler](chapters/18-insan-faktorleri-organizasyon.tex)
- [Bölüm 18 laboratuvarı](simulations/python/ch18-human-factors.py)
- [İnsan faktörleri kaydı](validation/ch18-human-factors.json)
- [Doğrulama](validation/ch18.md)
- [Kısım III teknik kontrol kaydı](validation/part-03.md)

- [Bölüm 19 — Güvenli durum ve kontrollü bozunma](chapters/19-guvenli-durum-bozunma.tex)
- [Güvenli zarf modeli](validation/ch19-safe-envelope.json)
- [Laboratuvar](simulations/python/ch19-envelope.py)
- [Doğrulama](validation/ch19.md)
