# Bölüm 24–25 — Çok görünüşlü geometri doğrulaması

2026-12-09: multiview_lab.py kaynak metni yerel Python/NumPy/OpenCV 4.13.0 ortamında çalıştırıldı. Tohum 7025; OpenCV tek iş parçacığı. Bütün assertion kontrolleri geçti. Uzak kopya ayrı çalıştırılmadı.

| Derinlik (m) | Teorik standart sapma (m) | Deneysel standart sapma (m) |
|---:|---:|---:|
| 2 | 0.00625 | 0.006242793483447209 |
| 5 | 0.0390625 | 0.039146489658808015 |
| 10 | 0.15625 | 0.15646032473946994 |
| 20 | 0.625 | 0.627559897828286 |

Her satır 100000 bağımsız disparite örneği, f=800 px, B=0.2 m, sigma_d=0.25 px. Birinci mertebe standart sapma tahmini ile gözlenen değer arasındaki bağıl fark <%3.

- 200 gürültüsüz nokta, genel iki kamera geometrisi: en büyük üçgenleme hatası 4.63273067657748e-14 m.
- Gerçek dönüşümden oluşturulan F ile epipolar cebirsel artık maksimum 8.326672684688674e-17 (F ölçeğine bağlı).
- PnP: 200 gözlem, 40 rastgele değiştirilmiş aykırı, 0.5 px Gauss gürültüsü, 160 RANSAC iç noktası; yanlış iç nokta 0.
- LM iyileştirme sonrası rotasyon hatası 0.030667981186845668 derece; t_CW parametresi hatası 0.0007319513299429596 m.

Komut: python3 books/UYM-007/simulations/multiview_lab.py (NumPy, OpenCV).
Sabit tek tohumlu ideal ve sentetik veri kullanılmıştır. Fundamental/essential matris kestirimi, homografi DLT uygulaması, saf dönme ve düzlemsel dejenerasyon deneyleri, SE(3) poz Jacobianı, yoğun stereo, gerçek kamera ve zamanlama deneyleri bu test kapsamında değildir. PDF derlemesi/görsel kabul ve ana dal entegrasyonu doğrulanmamıştır.
