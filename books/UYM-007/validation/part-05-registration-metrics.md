# Bölüm 28–29 — Kayıt ve öğrenmeli algılama ölçütleri

2026-12-09: registration_metrics_lab.py kaynak metni yerel Python/NumPy/SciPy ortamında çalıştırıldı. Sabit tohum 7029. Bütün assertion kontrolleri geçti; uzak kopya ayrı çalıştırılmadı.

| Deney | Gerçek çıktı |
|---|---|
| Nokta-nokta ICP, 1500 nokta, 1 mm bileşen gürültüsü | 5 iterasyon |
| Rotasyon hatası | 0.006406454940171021 derece |
| Öteleme hatası | 3.5025110040600077e-05 m |
| 500 noktalı ideal düzlem Jacobianı | rütbe 3 |
| Tekil değerler | 22.3919527, 13.2940872, 12.6198665, 1.00818309e-15, 0, 0 |
| Öğretici AP50 (101 recall örneği) | 0.8349834983498351, TP=[1,0,1,0] |
| Piksel doğruluğu (1000 örnek) | 0.952 |
| Sınıf IoU | 0.96774194, 0.51020408, 0.1 |
| mIoU | 0.525982005705508 |
| Ham ve referans ölçek hizalı AbsRel | 0.5 ve 0.0 |

Komut: python3 books/UYM-007/simulations/registration_metrics_lab.py (NumPy, SciPy).
ICP tam örtüşme, küçük dönüşüm ve tek sentetik koşuyla sınırlıdır. NDT/GICP, robust aykırı kayıt, gerçek LiDAR, point-to-plane optimizasyonu ve kayıt kovaryansı kapsam dışıdır. Düzlem rütbe testi analitik Jacobian matrisi içindir. AP örneği tam COCO protokolü değildir. Segmentasyon değerleri açıklayıcı karışıklık matrisi hesabıdır, gerçek ağ performansı değildir. Ağ eğitimi, çıkarım, OOD testi, PDF derleme/görsel kabul ve ana dal entegrasyonu doğrulanmamıştır.
