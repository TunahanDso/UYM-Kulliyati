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
