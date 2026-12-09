# UYM-007 — Akademik kapsam ve bölüm planı

Geliştirme baskısı 0.19.0. Hedef: ölçüm fiziğini, kestirimi ve makine görüsünü bütünleştiren bağımsız mühendislik kitabı. Bölümler tamamlandıkça gerçek kaynakları, deneyleri ve doğrulama kayıtları eklenir. Aşağıdaki plan bir yayın vaadi veya tamamlanmış içerik listesi değildir.

| Kısım | Bölüm | Kapsam | Durum |
|---|---:|---|---|
| I. Ölçüm ve bilgi | 1 | Algılama probleminin kurulması, gözlem, gözlenebilirlik, sistem sözleşmeleri | İlk taslak |
| I | 2 | Ölçüm belirsizliği, hata modelleri, korelasyon ve yayılım | İlk taslak |
| I | 3 | Örnekleme, kuantalama, aliasing, gecikme ve saat modelleri | İlk taslak |
| I | 4 | Koordinat çerçeveleri, SE(3), Lie cebiri ve kovaryans dönüşümü | İlk taslak |
| I | 5 | Kalibrasyon, deney tasarımı ve tanımlanabilirlik | İlk taslak |
| II. Fiziksel algılayıcılar | 6 | Enkoderler, takometreler ve konum ölçümü | İlk taslak |
| II | 7 | MEMS ivmeölçer, jiroskop ve IMU hata fiziği | İlk taslak |
| II | 8 | Manyetometre, barometre ve çevresel ölçümler | İlk taslak |
| II | 9 | GNSS gözlemleri, RTK, multipath ve bütünlük | İlk taslak |
| II | 10 | Ultrason, ToF, LiDAR ve tarama geometrisi | İlk taslak |
| II | 11 | FMCW radar, menzil-Doppler ve açısal kestirim | İlk taslak |
| II | 12 | Sonar, sualtı algılama ve akustik yayılım | İlk taslak |
| III. Olasılıksal kestirim | 13 | Bayes çıkarımı ve ölçüm olabilirliği | İlk taslak |
| III | 14 | En küçük kareler, ağırlıklandırma ve robust kayıp | İlk taslak |
| III | 15 | Kalman, bilgi filtresi ve sayısal kararlılık | İlk taslak |
| III | 16 | EKF, UKF ve hata-durum kestirimi | İlk taslak |
| III | 17 | Parçacık filtreleri ve çok kipli dağılımlar | İlk taslak |
| III | 18 | Veri eşleme, kapılama ve çoklu hedef izleme | İlk taslak |
| III | 19 | Faktör grafikleri, smoothing ve artımlı optimizasyon | İlk taslak |
| IV. Görü geometrisi | 20 | Optik, kamera modeli ve görüntü oluşumu | İlk taslak |
| IV | 21 | Kamera kalibrasyonu, distorsiyon ve rolling shutter | İlk taslak |
| IV | 22 | Görüntü işleme, filtreler, kenar ve morfoloji | İlk taslak |
| IV | 23 | Öznitelikler, betimleyiciler ve eşleme | İlk taslak |
| IV | 24 | Epipolar geometri, stereo ve üçgenleme | İlk taslak |
| IV | 25 | PnP, homografi, robust poz kestirimi | İlk taslak |
| IV | 26 | Optik akış ve görsel odometri | İlk taslak |
| V. Üç boyutlu ve öğrenmeli algılama | 27 | Nokta bulutları, voxel, normal ve yüzey temsilleri | İlk taslak |
| V | 28 | ICP, NDT, kayıt ve dejenerasyon | İlk taslak |
| V | 29 | Nesne tespiti, segmentasyon ve derinlik ağları | İlk taslak |
| V | 30 | Öğrenmeli algılamada kalibrasyon, OOD ve değerlendirme | İlk taslak |
| VI. Çoklu sensör mimarisi | 31 | Erken, geç ve hibrit füzyon; korelasyon ve çift sayım | İlk taslak |
| VI | 32 | Kamera-IMU, LiDAR-IMU ve GNSS-INS entegrasyonu | İlk taslak |
| VI | 33 | Zaman eşleme, tamponlama, gecikmiş veri ve deterministik replay | İlk taslak |
| VI | 34 | Sensör arızaları, sağlık izleme ve kontrollü bozulma | İlk taslak |
| VI | 35 | Gömülü algılama, bant genişliği ve hesaplama bütçesi | İlk taslak |
| VII. Bütünleşik laboratuvar | 36 | Mobil robot için çoklu sensör kestirim deneyleri | İlk taslak |
| VII | 37 | Endüstriyel görsel kalite kontrolü ve metrolojik kabul | İlk taslak |
| VII | 38 | Kara/deniz robotu algılama sistemi: veri, replay, SIL/HIL ve saha kabulü | İlk taslak |

Her bölümde ölçülebilir öğrenme hedefi, varsayım, birim kontrolü, fiziksel yorum, türetim, çözümlü örnek, karşı örnek, saha kararı, yeniden üretilebilir doğrulama ve uygulama çalışması aranır.

İlk yazım 38/38 bölüm tamamlandı; bütünsel kaynak, matematik, derleme ve görsel yayın kabulü ayrı aşamadır.

0.19.0: 38 bölümün kaynakça/çapraz referans anahtarları kontrol edildi, 18/18 laboratuvarın depo blob'larıyla eşleşen yerel kopyaları yeniden çalıştırıldı. Tam matematiksel inceleme, PDF derleme ve görsel kabul açık.
