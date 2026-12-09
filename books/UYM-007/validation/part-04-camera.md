# Bölüm 20–21 — Kamera laboratuvarı

2026-12-09: camera_lab.py ile aynı kaynak metni yerel Python/NumPy/SciPy ortamında gerçekten çalıştırıldı. Tüm assertion kontrolleri geçti.

- Perspektif Jacobianı merkezî fark maksimum mutlak farkı: 2.5393092073500156e-08 piksel/m.
- Brown modelinin seçilen ışında sayısal ters dönüşüm hatası: 0.0 (kullanılan kayan nokta hassasiyetinde).
- 6 poz x 54 nokta = 324 nokta gözlemi; 648 piksel bileşeni; tohum 7021; gürültü standart sapması 0.15 px.
- Ortak kalibrasyon: 8 iç/distorsiyon parametresi ve 36 poz parametresi. Başlangıç pozları gerçek sentetik pozlardır; iç parametreler pertürbe edilmiştir.
- Piksel bileşeni RMSE: 0.1381459096091304 px; 5 fonksiyon değerlendirmesi (SciPy nfev, iterasyon sayısıyla karıştırılmamalı).
- Parametre sırası fx,fy,cx,cy,k1,k2,p1,p2. Gerçek: [800,810,640,360,-0.12,0.025,0.001,-0.002]. Kestirim: [796.464484204539,806.2451421413873,634.1998172419293,358.1663649910174,-0.13016202284420833,0.06007069933492206,0.0011687595927080117,-0.003328489345992099].
- Rolling shutter analitik uç satır kayması: 4.8 px.

Çalıştırma: python3 books/UYM-007/simulations/camera_lab.py (NumPy ve SciPy).
Bu deney Zhang homografi başlangıcını, Brown analitik Jacobianını, kamera-IMU zaman kalibrasyonunu, gerçek rolling shutter görüntü üretimini veya fiziksel optik/sensör performansını doğrulamaz. Kalibrasyon RMSE eğitim verisindeki piksel bileşeni başına artıktır; bağımsız test hatası değildir. Gerçek pozlarla başlatılması yakınsama deneyini kolaylaştırır. LaTeX/biber derleme, PDF görsel kabul ve ana dal entegrasyonu doğrulanmamıştır.
