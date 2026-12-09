# UYM-007 — İlk taslak doğrulama kaydı

- Sayısal örnekler sentetiktir. Gerçek sensör verisi kullanılmamıştır.
- measurement_lab.py: menzil Jacobianı, durma bütçesi, örnek varyansı, stereo türevi ve korelasyonlu füzyon için bağımsız yeniden üretilebilir kontroller.
- LaTeX/biber derlemesi, PDF görsel incelemesi ve dış teknik hakem kontrolü henüz yapılmadı.
- Planlanan 38 bölümden ilk ikisi taslak; kalite kapıları tamamlanmadan yayınlanmış kabul edilmemelidir.
- Kaynakça: JCGM 100:2008, Probabilistic Robotics, Multiple View Geometry in Computer Vision.

## 2026-12-09 — Bağımsız Python sayısal kontrolü

Depodaki laboratuvarın hesapları eşdeğer bağımsız Python koduyla yürütüldü. Menzil merkezî fark türevleri, durma mesafesi, ortalama, örnek varyansı ve stereo derinlik türevi testleri geçti. Sabit tohum 7002, her korelasyon durumu için 100.000 örnek:

| Korelasyon | Ağırlık | Analitik varyans (m²) | Deneysel varyans (m²) |
|---:|---:|---:|---:|
| 0 | 0,8 | 0,008000 | 0,008006 |
| 0,5 | 1,0 | 0,010000 | 0,010049 |

Her iki sonuç da yüzde 3 tolerans içinde. Depodaki dosyanın birebir çalıştırılması ve PDF derlemesi henüz doğrulanmadı.
