# Bölüm 30–31 — Güven kalibrasyonu ve korelasyonlu füzyon

2026-12-09: calibration_fusion_lab.py ile aynı kaynak metni yerel Python/NumPy/SciPy ortamında OPENBLAS_NUM_THREADS=1 ile çalıştırıldı. Tohum 7031. Tüm assertion kontrolleri geçti.

| Ölçüt | Önce | Sonra |
|---|---:|---:|
| Test NLL | 0.7272644625087725 | 0.5229499661575485 |
| Brier | 0.20040598214960947 | 0.17497721450419493 |
| Top-label ECE, 10 eşit genişlikli kutu | 0.1456131843940709 | 0.003116196031016029 |
| Doğruluk | 0.73774 | 0.73774 |

20000 kalibrasyon, bağımsız 50000 test örneği; sıcaklık 2.9871031105606445. Sentetik logit gerçek logitin üç katıdır. Test etiketlerinin ters çevrildiği uç concept shift kontrolü: NLL 1.3320594899569012, Brier 0.4723704343258981, ECE 0.472363803968984, doğruluk 0.26226.

| Füzyon ölçütü | Sonuç |
|---|---:|
| 200000 bağımsız koşu, ağırlıklar | [0.5,0.5] |
| Doğru teorik varyans | 0.9 |
| Deneysel varyans | 0.9015294610342858 |
| Yanlış bağımsız varyans | 0.5 |
| CI varyansı (eşit ağırlık) | 1.0 |
| Nominal %95 aralık, yanlış bağımsızlık kapsaması | 0.855825 |
| Doğru korelasyon kapsaması | 0.94936 |
| CI kapsaması | 0.960825 |
| Ortak önsel doğru ortalama/varyans | 2.0 / 0.5714285714285714 |
| Çift sayım ortalama/varyans | 1.75 / 0.5 |

Komut: python3 books/UYM-007/simulations/calibration_fusion_lab.py (NumPy, SciPy).
Sentetik Bernoulli ve Gaussian deneyleridir; gerçek ağ eğitimi, OOD dedektörü, conformal kapsama, vektör CI, dağıtık ağ, gerçek sensör, fiziksel kabul ve PDF derleme/görsel kabul bu deney kapsamına girmez. Uzak kopya ayrıca çalıştırılmadı. Ana dal entegrasyonu yapılmadı.
