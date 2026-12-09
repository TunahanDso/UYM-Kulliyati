# Bölüm 26–27 — Optik akış ve nokta bulutu doğrulaması

2026-12-09: flow_cloud_lab.py kaynak metni yerel Python/NumPy/SciPy/OpenCV 4.13.0 ortamında çalıştırıldı. Tohum 7027, OpenCV tek iş parçacığı. Bütün assertion kontrolleri geçti.

| Deney | Sonuç |
|---|---|
| Piramit Lucas–Kanade, ileri-geri eşik 0.5 px | 400 / 400 nokta |
| Bilinen (7.3,-4.6) px ötelemeye göre medyan hata | 0.019222588661720965 px |
| Akış hata P95 | 0.04694983047850681 px |
| Global PCA normal hatası (işaretten bağımsız) | 0.007199720894023306 derece |
| Global saçılma özdeğerleri (m²) | 2.26490573e-05, 0.339864331, 0.378932213 |
| 100 yerel sorgu, k=50, normal hata medyanı | 1.0967307530872512 derece |
| Yerel normal hata P95 | 2.4496743741736298 derece |
| 0.1 m voxel centroid | 10000 -> 584 |
| En büyük nokta-centroid uzaklığı | 0.07947188228255828 m |
| Saf öteleme hareket alanı analitik | (-56,-22) px/s |
| Sayısal ileri fark | (-56.00000279,-22.00000111) px/s |

Komut: python3 books/UYM-007/simulations/flow_cloud_lab.py (NumPy, SciPy, OpenCV).
Sentetik tek görüntü çifti ve düzlemsel bulut kullanılmıştır. Yerel normal sonuçları açıklayıcı ölçümdür; ayrı kabul eşiği belirlenmemiştir. Tam görsel odometri, dönme Jacobianı, yoğun optik akış, gerçek sensör, çok yüzeyli voxel indirgeme, TSDF/occupancy uygulaması ve zaman/bellek benchmark'ı bu deneyle doğrulanmamıştır. LaTeX/biber derleme, PDF görsel kabul ve ana dal entegrasyonu henüz doğrulanmamıştır.
