# UYM-005 — Tam sayısal regresyon denetimi

Tarih: 2026-12-09. Temel commit: `186553b741de7612f7748e991f8586d19c6c414d`. Python 3.13.5, Linux x86_64. Her betiğin yerel Git blob SHA-1 kimliği, temel commit'teki GitHub kaynağıyla karşılaştırıldı; 32/32 eşleşti. İlk çalışmada yerel 16, 22, 23 kopyalarında biçim farkları vardı; GitHub içeriğiyle birebir eşleştirilip yeniden çalıştırıldı. İlk 11 kaynak bağlantıdan alınarak yerelde birebir oluşturuldu. Tüm betikler tek araçla dört paralel işte çalıştırıldı; 32/32 sıfır çıkış kodu ve PASS işareti verdi. Seri araç denemesi oturum zaman sınırına takılmıştı; paralel koşu tamamlandı.

| Bölüm | Çalıştırılan Git blob SHA-1 | Çıkış kodu | Süre (s) | Sonuç |
|---|---|---:|---:|---|
| 01 | `f8d680dea0731513678115c99846f51bc6abb4b1` | 0 | 2.119 | PASS |
| 02 | `3f84bcc5119bf8f783a343fe64c223ff2d9b37d2` | 0 | 1.666 | PASS |
| 03 | `18990eae54a5f94bde1a516caa94e9b24b5c49a1` | 0 | 1.815 | PASS |
| 04 | `f1dde0c053608ad5e9a53bbd3cfc16012c9035ff` | 0 | 1.784 | PASS |
| 05 | `0c35281ae6122b56adce240efcb5419e5e634b79` | 0 | 1.169 | PASS |
| 06 | `e8dc75a6c2ca382d4f4c5a59a493c484694d73a4` | 0 | 1.147 | PASS |
| 07 | `7b554fa75dbaafab94fa45d455216ddad559498d` | 0 | 3.546 | PASS |
| 08 | `d51747ba6df896db48aef3b6cbaeebc55583352b` | 0 | 1.134 | PASS |
| 09 | `306b5525337da0e2290a889324123ae9c9b921c8` | 0 | 2.128 | PASS |
| 10 | `2e300f1047dbfc76bf6da15a9dd79b2e047473f8` | 0 | 1.263 | PASS |
| 11 | `b2b41f40001af748bc263d5b628ae696609e16e1` | 0 | 2.083 | PASS |
| 12 | `1b2244d5ab095fa2ab58030a2f3fde3d28b27e30` | 0 | 4.538 | PASS |
| 13 | `aa67cb23cef86c01a082b77b313c8060e0c11711` | 0 | 1.647 | PASS |
| 14 | `7576f52de219fb16ff7934ccabe75007f31e9d50` | 0 | 1.210 | PASS |
| 15 | `35a798808b082726a8a734a25def48b9ecfe2af3` | 0 | 1.280 | PASS |
| 16 | `53adfb99eb6dc40013c8399e867d2e5acecfe8c8` | 0 | 1.745 | PASS |
| 17 | `d3043ebb34ccd3805a19802e4a6aa9e098332375` | 0 | 1.813 | PASS |
| 18 | `03772fa58af2b1662fd01255573cec94c06ccf1d` | 0 | 1.586 | PASS |
| 19 | `0df98e9cca217709199f34f47d8cba43a5bbe2fb` | 0 | 1.288 | PASS |
| 20 | `9505b5a0911ef9119d5d185a069a77f3c40662fb` | 0 | 1.409 | PASS |
| 21 | `21973b9e7cb2c20d82ed8a58de61d6be8a44c19e` | 0 | 3.472 | PASS |
| 22 | `fc599f3d07ff1cdbe80e9ef07dc596a943f870ae` | 0 | 4.651 | PASS |
| 23 | `37987f98edec010cc092fd7299f6c834c0fa1e50` | 0 | 1.416 | PASS |
| 24 | `3b38fcf2de151af1fa24f13de1532e1d761f3aa1` | 0 | 1.900 | PASS |
| 25 | `5d85bfc773857b2285501c7a7dc54974d7e58da7` | 0 | 2.592 | PASS |
| 26 | `168463bcb6d3893a445646183d024ff65ac58300` | 0 | 1.278 | PASS |
| 27 | `754b6c6d3d0c76009626dbb0b31e3829b35be23d` | 0 | 1.787 | PASS |
| 28 | `3ab7393584c6bac950630e9bea650f1063345c1d` | 0 | 2.475 | PASS |
| 29 | `a0a1af947d32003ecdd7d3995e01b9f68b4eeda0` | 0 | 2.101 | PASS |
| 30 | `fac1c17befba02d240e338cc16411bed8857e5e7` | 0 | 3.600 | PASS |
| 31 | `2dfef89d95f3ff20042951647f88aa3c1b9b2c7e` | 0 | 1.225 | PASS |
| 32 | `e0cce213a3e7e40ad4dd79a5debe73552d55c3a7` | 0 | 1.599 | PASS |

Çalıştırıcı blob SHA-1: `c08ca7968fed9573e5b178a2c9d97a4863590ff1`. Kullanıcıya verilen tam JSON raporunun SHA-256: `55c351a05f4d2d6688fc10dcbdd72c96cc42b88c1b2f4dacaee5e65f8fe4cdbc`. JSON tüm stdout/stderr ve dosya kimliklerini taşır. Bu Markdown kaydı koşu özetidir.

Yeniden üretim (Windows PowerShell veya kabuk, repo kökünden):

```sh
cd books/UYM-005
python tools/run-regression.py --baseline 186553b741de7612f7748e991f8586d19c6c414d --output regression-results.json
```

Baseline parametresi beyan niteliğindedir; çalıştırıcı gerçek dosya kimliğini raporlar, GitHub'dan otomatik karşılaştırmaz. Farklı commit üzerinde çalıştırıldığında ilgili kimlik yazılmalı ve blob'lar karşılaştırılmalıdır. Ortam değişkenleri ile assert kontrollerinin kapatılması engellenir; her betik için 300 s süre sınırı vardır. Çıktılar sentetik model kabulüdür; matematiksel türetimlerin bağımsız doğruluğu veya kitapta basılan tüm sayıların/şekillerin otomatik karşılaştırılması değildir.

## Yayın kapısı

- Yazım: 32/32.
- Sayısal regresyon: 32/32, belirtilen kaynak sürümü.
- Tam LaTeX/PDF derleme: bekliyor. Bu çalışma ortamında doğrudan GitHub klonlama DNS/ağ engeline takıldı; tam LaTeX kaynak ağacı yerelde yoktu.
- Kaynakça doğrulama, matematik ve çapraz referans denetimi, sembol sözlüğü, sayfa/şekil incelemesi: bekliyor.
- Bağımsız akademik inceleme ve yayın onayı: bekliyor.
- Ana dala birleştirme: yapılmadı.
