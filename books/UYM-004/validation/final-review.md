# UYM-004 — Nihai kabul, tur 1

İncelenen kaynak: 9226bd82e1e5c7a6d1f644fbdba8f60676879dc0.

## Gerçekleştirilen kontroller
- 30 bölüm kök dosyası, 121 alt bölüm dosyası, 6 kısım; tüm alt dosyaların kaynak erişimi, begin/end sayıları ve basit cite anahtarları denetlendi. 87 figür etiketi, 63 benzersiz bibliyografya anahtarı. Alt dosyalarda tespit edilen begin/end farkı ve karşılıksız basit cite: 0. Bu tam TeX parser/derleme, kaynakların dış doğruluğu veya görsel kabul değildir.
- Ch30 C kaynak blob 52c71f1b38e9e35ee335e79665a8e7aee2a1194d, yerel GCC/Clang -O2 ve katı uyarı/UBSan ile başarı. 94 olay çıktısının her iki blob'u da bb622ea75a1f5393fd586127bb541d9aab35b7c1. Önceki Rust ve bütün kitap CI sonuçları son commit için yeniden çalıştırılmadı.
- Ch22 watchdog epoch/pencere ile ch30 özeti tutarlı; ch29 ideal 620 ms hareket ve 120 ms yerleşme ayrımı korunuyor. Ch21 ilk komut sınırı nominal 19900 µs olarak netleştirildi; ch28 CSV zaman semantiği, ch29 guard-band eşitlik koşulu, ch30 boot etiketi ve önsöz güncellendi. Gereksinim tablosundaki eski "ilerleyen bölümler" ifadeleri kanıt bağlantısına dönüştürüldü.

## Tekrarlanabilir kapılar
- tools/check_sources.py: literal include, manifest, etiket, kaynakça, referans, list/CSV yolu ve figür kaydı denetimi. CI'ya bağlandı; gerçek kitap checkout'unda çalışması bekleniyor.
- tools/verify_local.py: aynı CI run bloklarını temiz ayrık worktree'de yürütür, sistem paketi kurmaz, adım logları ve commit/PDF SHA256 kaydı üretir. PyYAML ve araç zinciri gerekir. Otomatik kapılar geçerse dahi görsel kabul NOT_RUN kalır.

## Açık kabul
- 27–30 güncel CI çalışma kaydı sorguda görünmedi; sebebi doğrulanmadı. Yerel ortam GitHub'a doğrudan ulaşamadı, Rust yok. Tüm kaynakların gerçek checkout'unda CI/local runner, 30 bölümlük PDF, kaynak URL/standart denetimi, çapraz referanslar ve bütün sayfalarda görsel inceleme açık.
- 30/30 draft, 0/30 done; fiziksel ürün kabulü tüm EMB-001–008 için açık. Manifest ve ana dal release öncesinde korunur. Scholar katalog ilerlemesi yayın değildir.

## Tur 2 — host deneyleri ve kısmi koşucu
İncelenen kaynak: 6f36bba1697fb2e77e5f6a915bcd72d9b13111df.
- Ch27 C blob ac24f39cf0166431de8a9090bce7ef0a7fd98cf8, GCC ve Clang -O2, -Wall -Wextra -Wconversion -Werror -pedantic, UBSan ve no-recover: PASS (1080/1132/467/93; 2772 kombinasyon/dil yürütmesi).
- Ch29 C blob 718068e60e3dac5910ec6f1910d58638b25aba5d, aynı iki derleyici ve seçenekler: PASS (725/360/184; 1269 ölçüm ve 1568 geçiş). Toplam iki derleyicide 11218 kombinasyon, ek sınır testleri dahil değil.
- Ayrı Python aralık hesabıyla yeniden oluşturulan CSV Git blob kimlikleri ch27 dfc6a73ec2f90076988dd2caa311fe990634ffd3, ch29 3258eb126df8df17c9815012f3f6bc92623362af; depodaki değerlerle birebir eşleşti.
- verify_host.py, geçici yerel Git fixture'ında gerçek hash-eşleşen C27/C29 dosyaları ve sentetik Python veri üreticisiyle 10 adım PASS_HOST_PARTIAL; değişen CSV ile negatif deney FAIL ve çıkış kodu 1. Gerçek kitabın tam checkout'unda tüm deneyler çalıştırılmadı. Rust ve PDF NOT_RUN.
- Tam devir varsayımı ch22/ch30 metninde belirginleştirildi, flash şemasında dar boot alanı BL kısaltmasıyla düzeltildi.
- Yerel TeX araçları mevcut; doğrudan GitHub ağ erişimi ve Rust derleyicisi yok. Nihai görsel kabul ve güncel CI açık.
