# UYM-007 — 0.19.0 yayın denetimi

Tarih: 2026-12-09. İncelenen kaynak commit'i: `070c4f61aeac1b5535e13e3567bb1926a4854be9`.

## Kaynak envanteri

38 bölüm, 465 section komutu, 68 figure ortamı, 14 table ortamı, 472232 JavaScript UTF-16 kaynak karakteri (düzenleme öncesi bölüm dosyaları toplamı; kelime veya sayfa sayısı değildir). 56 benzersiz BibLaTeX kaydı. 38 bölüm girdisinin tamamı mevcut. Bölüm 1–38'in tüm label/ref/eqref/autoref ve cite anahtarları ayrı gruplarda incelendi: eksik hedef, eksik atıf veya yinelenen anahtar görülmedi. Bu statik anahtar denetimi, kaynakların her birinin bibliyografik doğruluğunu veya TeX derlemesini doğrulamaz.

## Yerel regresyon

Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, OpenCV 4.13.0. OPENBLAS_NUM_THREADS=1 ve OMP_NUM_THREADS=1. 18 laboratuvarın yerel kaynak kopyaları depo ağacındaki Git blob SHA-1 değerleriyle bire bir eşleştirildi. Hepsi ayrı süreçte yeniden çalıştırıldı; çıkış kodları 0. Daha sonra verify_release.py --labs-only ile aynı 18 dosya tekrar çalıştırıldı; tümü PASS. Statik denetim fonksiyonu 38 bölümlü yapay fixture ve kasıtlı yinelenen label/eksik ref/eksik cite ile olumlu ve olumsuz test edildi. Tam checkout olmadığından yeni denetim aracının --static-only modu gerçek kitap dizininde henüz çalıştırılmadı; gerçek bölüm kaynakları ayrı GitHub sorgularıyla kontrol edildi.

| Laboratuvar | Git blob SHA-1 | Sonuç |
|---|---|---|
| measurement_lab.py | 4b2ae9b47405ef3cc27787ef8f54ef918ca40def | PASS |
| timing_geometry_calibration.py | 425058f26c55ce01c79912799d9fa914f229518c | PASS |
| sensor_lab.py | fb6e9ba8f7afbd7d91fb9c387825f66c0afbc327 | PASS |
| environment_gnss_lab.py | 9efc8fb119f5fc002996281dc8af457b3629cf28 | PASS |
| active_wave_lab.py | 4588fce6297a4eb6534e8438687044f4aadfac12 | PASS |
| estimation_lab.py | 111f2b232a54a83a557b4df8856a7b43533ce862 | PASS |
| nonlinear_particle_lab.py | 1ad73afcb25e9ac07a6553cacd4a35e4365e1be9 | PASS |
| tracking_smoothing_lab.py | 47b72424489aa2df9e5d92dfb67dfd6669b1e7b4 | PASS |
| camera_lab.py | c862e7709b5de7acff52b3f72478f4f1dcf0d875 | PASS |
| image_feature_lab.py | e95d67e23c0eaa92007290824aa18b109531ba80 | PASS |
| multiview_lab.py | 37f53e656cc15841602a37cdfe97cd799f2d1551 | PASS |
| flow_cloud_lab.py | 62af508acb9cadc72919d7568977699da21652f5 | PASS |
| registration_metrics_lab.py | 5c45c9d53fcb81b8ba43a077c91ff51e3ed9a210 | PASS |
| calibration_fusion_lab.py | 3d6e797e00e01885186e5a8567abef3bac7702d1 | PASS |
| integration_replay_lab.py | 90c74304d4bb25f3bfe95ea26e375c11dd0717ab | PASS |
| health_compute_lab.py | f6736c2e229576fa14331a0f1a5613f227390710 | PASS |
| integrated_robot_metrology_lab.py | e7128bff1133f2007275c53f272ca77fee10f064 | PASS |
| system_acceptance_lab.py | c7917afd094724a771944f689522815ed950df46 | PASS |

PASS, yalnız kodlanmış assertion'ların ve süreç çalışmasının başarı durumudur. Örneğin ORB 284/355=%80.0, katı >%80 kalite hedefini sağlamadı. Drop-new ve replace-old kuyruklarında 100 ms içinde tamamlanan yalnız 7/900 giriş vardı. Temsili yaş kontrolünde 9/10 kayıt zamanındaydı. Bu başarısız hedefler korunmuştur.

## Düzeltmeler

Bölüm 17 ve 31'de Gaussian konum önselinin ortalama ve varyans birimleri açıklandı. Bölüm 38'de doğrusal sürükleme kapalı formunun d1>0 koşulu ve sürüklemesiz limit eklendi. Lucas–Kanade kaynakça kaydı CMU Robotics Institute'un DARPA yayın kaydına bağlandı. Bu düzeltmeler tam matematiksel akran denetimi değildir.

## Açık yayın kapıları

- Tam formül, birim, sayısal örnek ve kaynak içeriği denetimi.
- Gerçek checkout üzerinde verify_release.py varsayılan modu.
- latexmk/pdfLaTeX/biber ile tam PDF derlemesi, hata/atıf/overflow günlükleri.
- PDF sayfa düzeni ve görsel kabul; sayfa sayısı henüz bilinmiyor.
- Yerel çalışma ortamı GitHub'a DNS erişimi kuramadı. GitHub Actions tetiklenmedi; ana dal ve Scholar yayını değiştirilmedi.
- Fiziksel/HIL saha kabulü bu kitabın sentetik deneyleriyle kanıtlanmış değildir.

Yayın durumu in_progress olarak korunur.
