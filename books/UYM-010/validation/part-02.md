# Kısım II — Güvenilirlik mühendisliği

Bölüm 6–12 ilk taslakları yazıldı. Bu kayıt bölüm doğrulama dosyalarının durum özetidir; tam bütünleşik tekrar veya yayın kabulü değildir.

| Bölüm | Model / yöntem | Kayıtlı doğrulama |
|---|---|---|
| 6 | Sağkalım, hazard, yaşam süresi | Hesap çekirdeği, 200000 örnek |
| 7 | Yaşam süresi dağılımları | Yerel betik, 400000 dönüşüm |
| 8 | Sansür, KM, NA, MLE | Yerel betik, 300 öğe, 300 bootstrap |
| 9 | RBD ve k-out-of-n | Yerel betik, 32 kesin durum, 200000 örnek |
| 10 | CTMC ve yarı-Markov | Yerel CTMC betiği, 200000 yörünge |
| 11 | Bakım optimizasyonu | Yerel betik, 600000 politika-çevrimi |
| 12 | Ortak neden ve bağımlılık | Yerel betik, 900000 model değerlendirmesi, 13 kontrol |

Kısım bütünlüğü: Bölüm 6–8 tekil ömür ve veri, 9 sistem yapısı, 10 dinamik durum, 11 bakım ve 12 bağımlılık. Ortak tohumla üretilen model değerlendirmeleri bağımsız veri olarak toplanmamalıdır. Kayıtlı deneylerin hiçbiri saha kanıtı değildir.

Açık kapılar: bütün betiklerin depo üzerinden temiz ortamda yeniden yürütülmesi, kaynak bağlantıları ve sayısal tabloların bağımsız denetimi, tam LaTeX derleme ve görsel kontrol, bağımsız akademik inceleme ve yayın entegrasyonu. Kısım III'ün ilk bölümü: 13 — PHA ve HAZOP.
