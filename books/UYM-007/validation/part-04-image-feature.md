# Bölüm 22–23 — Görüntü işleme ve öznitelik laboratuvarı

2026-12-09: image_feature_lab.py kaynak metni yerel Python ortamında çalıştırıldı (OpenCV 4.13.0). Tohum 7023, OpenCV tek iş parçacığı. İlk çalıştırmada her iki yöntem için doğru eşleme oranı >0,8 assertion'ı kullanıldı; ORB sınırda kaldığı için bu çalıştırma başarısız oldu. Son çalıştırmada sayısal çalışma kontrolleri ve kalite hedefi ayrı raporlandı; kalite hedefi değiştirilmedi. PASS yalnız çalışma kontrollerini belirtir, ORB kalite kabulünü değil.

| Deney | Çıktı |
|---|---|
| 256x256 basamak, düz bölge standart sapması | 0.11958432408588678 -> 0.028512709167169442 |
| Ortalama sütun profili kenar konumu | 128 (gerçek sınır 128) |
| Morfolojik maske | izole piksel giderildi, delik dolduruldu, 1024 piksel |
| SIFT nokta sayısı | 1205, 1200 |
| SIFT aday / doğru | 454 / 389 |
| SIFT tüm aday medyan konum hatası | 0.13289454646848153 px |
| SIFT >%80 kalite hedefi | True |
| ORB nokta sayısı | 1200, 1200 |
| ORB aday / doğru | 355 / 284 |
| ORB tüm aday medyan konum hatası | 1.215002549172785 px |
| ORB >%80 kalite hedefi | False (tam %80) |

Komut: python3 books/UYM-007/simulations/image_feature_lab.py (NumPy, SciPy, OpenCV).
Doğru eşleme ölçütü bilinen afin dönüşüm altında en fazla 3 px konum hatasıdır. Tek sentetik görüntü çifti ve tek parametre seti kullanılmıştır; gerçek sahne genellemesi, Canny uçtan uca, Harris/FAST bağımsız doğrulaması, geometrik RANSAC, hız benchmark'ı ve fiziksel kamera testleri kapsam dışıdır. Farklı OpenCV sürümleri sonuçları değiştirebilir. Uzak depodaki kopya ayrıca çalıştırılmamıştır. PDF derleme/görsel kabul ve ana dal entegrasyonu doğrulanmamıştır.
