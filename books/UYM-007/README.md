# UYM-007 — Algılama, Sensör Füzyonu ve Makine Görüsü

**Durum:** 1.0.0 birinci eğitim baskısı adayı; bütün bölümler yazılmıştır. Yayın durumu canlı kabul ve dağıtım kaydına bağlıdır.

- [Kitap planı](book-plan.md)
- [Bölüm 1](chapters/01-algilama-problemi.tex)
- [Bölüm 2](chapters/02-olcum-belirsizligi.tex)
- [Bölüm 3](chapters/03-ornekleme-ve-zaman.tex)
- [Bölüm 4](chapters/04-koordinatlar-ve-se3.tex)
- [Bölüm 5](chapters/05-kalibrasyon-ve-tanimlanabilirlik.tex)
- [Bölüm 6](chapters/06-enkoderler-ve-konum.tex)
- [Bölüm 7](chapters/07-mems-ve-imu.tex)
- [Bölüm 8](chapters/08-manyetometre-ve-barometre.tex)
- [Bölüm 9](chapters/09-gnss-ve-rtk.tex)
- [Bölüm 10](chapters/10-ultrason-tof-lidar.tex)
- [Bölüm 11](chapters/11-fmcw-radar.tex)
- [Bölüm 12](chapters/12-sonar-ve-sualti.tex)
- [Bölüm 13](chapters/13-bayes-ve-olabilirlik.tex)
- [Bölüm 14](chapters/14-en-kucuk-kareler-ve-robust.tex)
- [Bölüm 15](chapters/15-kalman-ve-bilgi-filtresi.tex)
- [Bölüm 16](chapters/16-ekf-ukf-ve-hata-durum.tex)
- [Bölüm 17](chapters/17-parcacik-filtreleri.tex)
- [Bölüm 18](chapters/18-veri-esleme-ve-hedef-izleme.tex)
- [Bölüm 19](chapters/19-faktor-grafikleri-ve-smoothing.tex)
- [Bölüm 20](chapters/20-optik-ve-kamera-modeli.tex)
- [Bölüm 21](chapters/21-kamera-kalibrasyonu-ve-rolling-shutter.tex)
- [Bölüm 22](chapters/22-goruntu-isleme-ve-morfoloji.tex)
- [Bölüm 23](chapters/23-oznitellikler-ve-esleme.tex)
- [Bölüm 24](chapters/24-epipolar-stereo-ve-ucgenleme.tex)
- [Bölüm 25](chapters/25-pnp-homografi-ve-poz.tex)
- [Bölüm 26](chapters/26-optik-akis-ve-gorsel-odometri.tex)
- [Bölüm 27](chapters/27-nokta-bulutlari-ve-yuzey.tex)
- [Bölüm 28](chapters/28-icp-ndt-ve-kayit.tex)
- [Bölüm 29](chapters/29-nesne-tespiti-segmentasyon-derinlik.tex)
- [Bölüm 30](chapters/30-ogrenmeli-kalibrasyon-ve-ood.tex)
- [Bölüm 31](chapters/31-erken-gec-ve-hibrit-fuzyon.tex)
- [Bölüm 32](chapters/32-kamera-lidar-gnss-ins.tex)
- [Bölüm 33](chapters/33-zaman-tampon-ve-replay.tex)
- [Bölüm 34](chapters/34-sensor-arizalari-ve-saglik.tex)
- [Bölüm 35](chapters/35-gomulu-algilama-ve-hesap.tex)
- [Bölüm 36](chapters/36-mobil-robot-fuzyon-laboratuvari.tex)
- [Bölüm 37](chapters/37-endustriyel-gorsel-metroloji.tex)
- [Bölüm 38](chapters/38-butunlesik-kara-deniz-algilama.tex)
- [Kısım I doğrulama kaydı](validation/part-01.md)
- [Doğrulama kaydı](validation/foundations.md)

Depo kökünden: `make build BOOK=UYM-007`. Ortak pdfLaTeX/biber altyapısı kullanılır.
Sayısal örnek denetimi: `python3 books/UYM-007/simulations/measurement_lab.py`.

Yeni laboratuvar: `python3 books/UYM-007/simulations/timing_geometry_calibration.py`.

Enkoder/IMU laboratuvarı: `python3 books/UYM-007/simulations/sensor_lab.py`. [Doğrulama kaydı](validation/part-02.md).

Çevresel sensör/GNSS laboratuvarı: `python3 books/UYM-007/simulations/environment_gnss_lab.py` (NumPy). [Doğrulama kaydı](validation/part-02-environment-gnss.md).

Aktif dalga sensörleri laboratuvarı: `python3 books/UYM-007/simulations/active_wave_lab.py` (NumPy). [Doğrulama kaydı](validation/part-02-active-wave.md).

Olasılıksal kestirim laboratuvarı: `python3 books/UYM-007/simulations/estimation_lab.py` (NumPy). [Doğrulama kaydı](validation/part-03-estimation.md).

Doğrusal olmayan kestirim laboratuvarı: `python3 books/UYM-007/simulations/nonlinear_particle_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-03-nonlinear-particle.md).

Veri eşleme ve smoothing laboratuvarı: `python3 books/UYM-007/simulations/tracking_smoothing_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-03-tracking-smoothing.md).

Kamera laboratuvarı: `python3 books/UYM-007/simulations/camera_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-04-camera.md).

Görüntü işleme ve öznitelik laboratuvarı: `python3 books/UYM-007/simulations/image_feature_lab.py` (NumPy, SciPy, OpenCV). [Doğrulama kaydı](validation/part-04-image-feature.md).

Çok görünüşlü geometri laboratuvarı: `python3 books/UYM-007/simulations/multiview_lab.py` (NumPy, OpenCV). [Doğrulama kaydı](validation/part-04-multiview.md).

Optik akış ve nokta bulutu laboratuvarı: `python3 books/UYM-007/simulations/flow_cloud_lab.py` (NumPy, SciPy, OpenCV). [Doğrulama kaydı](validation/part-04-05-flow-cloud.md).

Kayıt ve algılama ölçütleri laboratuvarı: `python3 books/UYM-007/simulations/registration_metrics_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-05-registration-metrics.md).

Güven kalibrasyonu ve korelasyonlu füzyon laboratuvarı: `python3 books/UYM-007/simulations/calibration_fusion_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-05-06-calibration-fusion.md).

Atalet entegrasyonu ve replay laboratuvarı: `python3 books/UYM-007/simulations/integration_replay_lab.py` (NumPy, SciPy). [Doğrulama kaydı](validation/part-06-integration-replay.md).

Sağlık ve hesap bütçesi laboratuvarı: `python3 books/UYM-007/simulations/health_compute_lab.py` (NumPy). [Doğrulama kaydı](validation/part-06-health-compute.md).

Robot ve metroloji laboratuvarı: `python3 books/UYM-007/simulations/integrated_robot_metrology_lab.py` (NumPy). [Doğrulama kaydı](validation/part-07-robot-metrology.md).

Bütünleşik politika laboratuvarı: `python3 books/UYM-007/simulations/system_acceptance_lab.py` (NumPy). [Doğrulama kaydı](validation/part-07-system-acceptance.md).

## Yayın denetimi

```sh
python -m pip install -r books/UYM-007/requirements-labs.txt
python books/UYM-007/validation/verify_release.py --report uym007-regression.json
make build BOOK=UYM-007
```

Denetim aracı kaynak bağlantıları ve 18 laboratuvarın çıkış durumunu kontrol eder; PDF/görsel kabul veya fiziksel güvenlik onayı vermez. Python 3.13.5, NumPy 2.3.5, SciPy 1.17.0, OpenCV 4.13.0 ile yeniden üretim kaydı: [yayın denetimi](validation/release-audit-0.19.0.md).
