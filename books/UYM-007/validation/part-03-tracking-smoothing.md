# Bölüm 18–19 — Veri eşleme ve smoothing doğrulaması

2026-12-09: tracking_smoothing_lab.py kaynak metni yerel Python ortamında çalıştırıldı (NumPy 2.3.5, SciPy 1.17.0). Tüm assertion kontrolleri geçti.

| Deney | Gerçek çıktı |
|---|---|
| Kapılı küresel atama | sıfır tabanlı sütunlar [1,0], maliyet 3.1 |
| JPDA ortak olay sayısı | 7 |
| JPDA iz 1 (kaçırma, tespit 1, tespit 2) | 0.06483790523690774, 0.7980049875311721, 0.1371571072319202 |
| JPDA iz 2 | 0.06483790523690773, 0.14962593516209477, 0.7855361596009975 |
| 100000 Gauss yeniliği, nominal %99 kapı | 0.98974 |
| 2000 bağımsız koşu x 40 zaman durumu, tohum 7019 | 80000 durum örneği |
| RTS ve toplu çözüm ortalama maks. mutlak farkı | 5.329070518200751e-15 m |
| Kovaryans köşegenlerinin maks. mutlak farkı | 8.326672684688674e-17 m² |
| İleri Kalman RMSE | 0.5427407688652994 m |
| Geri RTS RMSE | 0.43167819654348805 m |
| Schur marjinalizasyonu | 28 korunan durum, ortalama ve tam kovaryans eşdeğerliği PASS |
| Önsel ve ölçümsüz göreli fark zinciri | 40 durum, rütbe 39 |

Komut: python3 books/UYM-007/simulations/tracking_smoothing_lab.py (NumPy ve SciPy).
Deneyler sentetik; JPDA yalnız küçük ortak olay sayımıdır, uçtan uca çoklu hedef izleyicisi değildir. Kapı deneyi doğru Gauss yenilik varsayımına dayanır. Smoothing ve filtreleme farklı bilgi ufkuna sahiptir. Tam doğrusal olmayan SLAM, MHT, iSAM2, saha verisi, gecikme ve bellek benchmark'ı doğrulanmamıştır. LaTeX/biber derlemesi, görsel kabul ve ana dala entegrasyon henüz doğrulanmamıştır.
