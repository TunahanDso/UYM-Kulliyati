# UYM kalite denetimi — uygulama kaydı

Standard: [v2.0](EDITORIAL_STANDARD.md). Tarih: 2026-12-09. Bu kayıt bir yayın onayı değildir.

## İlk örneklem

İlk bölümün ham LaTeX karakter sayısı (yuvarlanmış); UYM-003/004 alt dosyaları dahil, dış şekil kaynakları dahil değil. Bu ölçüm sözcük sayısı veya akademik puan değildir.

| Cilt | İlk bölüm (bin karakter) | Denetim önceliği |
|---|---:|---|
| 001 | 34,8 | Referans ve geriye dönük denetim |
| 002 | 29,9 | Matematik referansı ve geriye dönük denetim |
| 003 | 28,9 | Pedagoji referansı ve geriye dönük denetim |
| 004 | 12,0 | Yüksek: öğretici genişletme, kod ve donanım örnekleri |
| 005 | 23,4 | Yüksek: güç devreleri, dalga şekilleri, türetimler |
| 006 | 16,3 | Yüksek: geometrik sezgi, dinamik, çözümlü örnekler |
| 007 | 14,2 | Yüksek: optik, ölçüm, kestirim ve füzyon derinliği |
| 008 | 14,9 | Yazım içinde: karar, planlama, güvenlik |
| 009 | 14,0 | Yazım içinde: protokol ve fiziksel katman |
| 010 | 16,1 | Yazım içinde: risk, güvenilirlik, kanıt |
| 011 | 16,5 | Yazım içinde: semantik, modelleme, ikiz |
| 012 | 18,9 | Yazım içinde: üretim ve kabul uygulamaları |
| 013 | 15,5 | Yazım içinde: ispatlar ve karşı örnekler |
| 014 | 15,2 | Yazım içinde: dönüşümler ve sinyal geometrisi |

İlk üç cilt ortalaması yaklaşık 31,2 bin; 004–014 ortalaması yaklaşık 16,3 bin karakter. Bunlar kapsamlı denetim gereksinimini gösterir; doğrudan bilimsel kusur veya eksik konu kanıtı değildir. Nihai PDF sayfaları ve deneyler bu ilk örneklemde doğrulanmamıştır.

## Her cilt için kopyalanabilir denetim kaydı

- Cilt, sürüm, kaynak commit SHA, denetim tarihi, denetçi:
- Yazım ilerlemesi / denetim ilerlemesi / yayın hazırlığı (ayrı, kanıtlı):
- Nihai PDF sayfası, SHA-256, derleme komutu ve log:
- Bölüm başına temiz anlatım sözcükleri, formüller, türetimler, örnekler, şekiller, alıştırmalar:
- Kapsam haritası ve karşılaştırma referansı:

| Bölüm/konu | Kusur veya eksik derinlik | Öncelik | Düzeltme | Kanıt | Durum |
|---|---|---|---|---|---|
| | | | | | Denetim bekliyor |

| Puanlama boyutu | Azami | Puan | Kanıt ve gerekçe |
|---|---:|---:|---|
| Teknik doğruluk | 20 | — | |
| Matematiksel derinlik | 15 | — | |
| Pedagojik anlatım | 15 | — | |
| Kapsam | 10 | — | |
| Görsel kalite | 10 | — | |
| Örnekler | 10 | — | |
| Simülasyon ve deney | 10 | — | |
| Kaynaklar | 5 | — | |
| Dizgi | 5 | — | |

Kapılar: kapsam, bilimsel doğruluk, derinlik revizyonu, sayısal doğrulama, bağımsız PDF derleme/görsel kabul, nihai puan >=95 ve sıfır yayın engelleyici kusur. Her biri kanıtla kapatılır. Varsayılan karar: denetim bekliyor. Değişen kaynak için etkilenen kanıtlar yenilenir.
