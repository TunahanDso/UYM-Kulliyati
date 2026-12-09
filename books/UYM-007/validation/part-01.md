# Kısım I — Doğrulama durumu

Bölümler 1–5 ilk taslak aşamasındadır. Bu kayıt yayın kabulü değildir.
Yeni laboratuvar: simulations/timing_geometry_calibration.py.
Kapsam: aliasing eşdeğerliği, Butterworth filtre derecesi, kuantalama, saat regresyonu, dönüşüm ve ters dönüşüm, yaw türevi, doğrusal kalibrasyon, tekil deney reddi ve zaman-ofset ayrımı.
Sayısal laboratuvar gerçek donanım verisi içermez. PDF derlemesi, görsel kabul, tam SE(3) Jacobian ve kovaryans Monte Carlo testleri, fiziksel kalibrasyon ve hakem denetimi ayrı açık işlerdir.

## 2026-12-09 — Bağımsız sayısal kontrol

Eşdeğer Python hesapları çalıştırıldı: dokuz kontrol grubu geçti. 80/20 Hz aliasing için 101 örnek, Butterworth derece 6, ADC standart belirsizlik 0,0140954656 kPa, saat modeli 40 ppm ve 30 ms ofset, dünya noktası (3,4.5,0) m ve ters dönüşüm, yaw merkezî farkı, kazanç 1,021 / ofset 0,098 m / RSS 0,00019 m², tekil deney reddi, zaman ofseti 0,02 s ve öteleme 0,04 m doğrulandı. Depodaki Python dosyasının birebir çalıştırılması ve LaTeX PDF derlemesi henüz doğrulanmış değildir.
