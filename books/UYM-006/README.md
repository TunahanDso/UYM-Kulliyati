# UYM-006 — Modern Robotik: Kinematik, Dinamik ve Hareket

**Durum:** Aktif geliştirme; 18/31 bölüm taslağı (%58,06); Kısım I, II ve III içerik taslakları tamamlandı (4/4, 6/6 ve 6/6). Teknik ve görsel kabulü tamamlanan bölüm: 0/31.

[Kitap planı](book-plan.md) · [Bölüm manifesti](chapters/manifest.yml) · [Ortak vaka](case-study/requirements.md) · [Kalite kapıları](quality-standard.md) · [Bölüm 01 doğrulama kaydı](validation/ch01-review.md) · [Bölüm 02 doğrulama kaydı](validation/ch02-review.md) · [Bölüm 03 doğrulama kaydı](validation/ch03-review.md) · [Bölüm 04 doğrulama kaydı](validation/ch04-review.md) · [Bölüm 05 doğrulama kaydı](validation/ch05-review.md) · [Bölüm 06 doğrulama kaydı](validation/ch06-review.md) · [Bölüm 07 doğrulama kaydı](validation/ch07-review.md) · [Bölüm 08 doğrulama kaydı](validation/ch08-review.md) · [Bölüm 09 doğrulama kaydı](validation/ch09-review.md) · [Bölüm 10 doğrulama kaydı](validation/ch10-review.md) · [Bölüm 11 doğrulama kaydı](validation/ch11-review.md) · [Bölüm 12 doğrulama kaydı](validation/ch12-review.md) · [Bölüm 13 doğrulama kaydı](validation/ch13-review.md) · [Bölüm 14 doğrulama kaydı](validation/ch14-review.md) · [Bölüm 15 doğrulama kaydı](validation/ch15-review.md) · [Bölüm 16 doğrulama kaydı](validation/ch16-review.md) · [Bölüm 17 doğrulama kaydı](validation/ch17-review.md) · [Bölüm 18 doğrulama kaydı](validation/ch18-review.md)

Derleme: `make BOOK=UYM-006 build`. İlk bölüm sayısal regresyonu: `python3 books/UYM-006/simulations/python/ch01_planar.py` — 1000 tohumlu örnek geçti; maksimum merkezi fark Jacobian hatası 1,33e-10 m/rad altında. PDF derlemesi, görsel kabul ve fiziksel donanım kabulü henüz doğrulanmadı.

Bölüm 02: `node books/UYM-006/simulations/javascript/ch02_constraints.cjs`. Aynı deney fonksiyonu V8 ortamında doğrulandı: 1000 dört çubuk ve 1000 Lipschitz örneği, 5329 konfigürasyon verisi; Node dosya yazma kabuğu ve PDF derlemesi ayrıca doğrulanmadı.

Bölüm 03: `node books/UYM-006/simulations/javascript/ch03_transforms.cjs`. V8 üzerinde 1500 tohumlu konfigürasyon ve 12 regresyon metriği (maksimum 2,50e-15); 182 Euler koşulluluk verisi. Node dosya yazma kabuğu ve PDF derlemesi ayrıca doğrulanmadı.

Bölüm 04: `node books/UYM-006/simulations/javascript/ch04_lie_groups.cjs`. V8 üzerinde 2000 tohumlu örnek, 12 regresyon metriği, 24 uç durum ve 1000 integrasyon adımı geçti. 101 CSV örneği. SO(3)/SE(3) geri dönüşleri, Jacobian, adjoint, güç ve üstel çarpım doğrulandı. PDF, Node dosya yazma kabuğu ve görsel kabul ayrıca doğrulanmadı.

Bölüm 05: `node books/UYM-006/simulations/javascript/ch05_serial_fk.cjs`. V8 üzerinde 2000 tohumlu örnek ve 10 metrik geçti; en büyük fark 9,75e-16 altında. 2R, 3R, PPP, SCARA ve 6R; 6 sabit referans, 4 geçersiz girdi, 1369 çalışma uzayı örneği. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 06: `node books/UYM-006/simulations/javascript/ch06_dh_poe.cjs`. V8 üzerinde 2000 tohumlu set (6000 model konfigürasyonu), 13 metrik ve negatif kontrol testleri geçti; 181 CSV örneği. Klasik DH, MDH, uzay/gövde PoE ve DH'den otomatik eksen çıkarımı fiziksel zincirle karşılaştırıldı. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 07: `node books/UYM-006/simulations/javascript/ch07_inverse_kinematics.cjs`. V8 üzerinde 1500 analitik set, 12000 düzenli 6R aday doğrulaması ve 400 ortak 2R hedef/başlangıç çifti (1600 sayısal çözücü çalıştırması). Newton/pinv 361, DLS 394, uyarlamalı LM 400 başarılı. Tam tekillikte dört yöntem de durdu; eksen üzeri 6R aile sınıflandırması ve genel 6R sayısal LM kapsam dışı. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 08: `node books/UYM-006/simulations/javascript/ch08_jacobians.cjs`. V8 üzerinde 1000 tohumlu set, 3000 model konfigürasyonu ve 15 metrik geçti. Geometrik/uzay/gövde Jacobianları, bağımsız FK sonlu farkı, Jacobian türevi, ivme, takım noktası ve sanal güç kontrol edildi. 60 konfigürasyonda sekiz sonlu fark adımı tarandı. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 09: `node books/UYM-006/simulations/javascript/ch09_manipulability.cjs`. V8 üzerinde 2000 tohumlu set, 11 metrik geçti. 2R kapalı form ve Jacobi SVD, 6R determinant faktörlemesi, hız/kuvvet dualitesi, beş rank örneği ve hız sınırı/sönüm taraması doğrulandı. İki CSV, toplam 362 veri noktası. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 10: `node books/UYM-006/simulations/javascript/ch10_parallel.cjs`. V8 üzerinde 1000 tohumlu set, 2000 dört çubuk dalı, 14 metrik ve 200 yakın başlangıçlı Stewart FK çözümü geçti. Beş çubuk, Delta küre kesişimi, hız/ivme ve güç eşdeğerliği sınandı. 361 tarama verisi. Genel global Stewart çözümü, fiziksel limitler, PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 11: `node books/UYM-006/simulations/javascript/ch11_twists_wrenches.cjs`. V8 üzerinde 1200 tohumlu set, 4800 ara bağlantı örneği ve 16 metrik geçti. Hareketli baz türevi, Coriolis, dual wrench, çapraz operatörler ve R/P/R/R gövde özyinelemesi sınandı. 101 dönen kızak örneği. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 12: `node books/UYM-006/simulations/javascript/ch12_inertia_energy.cjs`. V8 üzerinde 1500 tohumlu set ve 14 metrik geçti. Uzaysal atalet, momentum, enerji, Steiner, fiziksel tutarlılık, 2R kütle matrisi ve yerçekimi gradyanı sınandı. 361 tarama örneği ve `case-study/dynamic-model.json` ortak ideal parametre kaydı. PDF ve Node dosya yazma kabuğu ayrıca doğrulanmadı.

Bölüm 13: `node books/UYM-006/simulations/javascript/ch13_lagrange.cjs`. V8 üzerinde ortak JSON parametreleriyle 2000 tohumlu set ve 7 metrik geçti. Bağımsız Newton kuvvetleri, Christoffel, ileri/ters dinamik, enerji-güç, üç integratör, beş zaman adımı, fiziksel sarkaç ve zorlanmış/sönümlü iş bilançosu sınandı. 201 enerji örneği. İdeal simülasyonda fiziksel hız/eklem limitleri uygulanmadı; PDF ve Node dosya okuma/yazma kabuğu ayrıca doğrulanmadı.

Bölüm 14: `node books/UYM-006/simulations/javascript/ch14_recursive_dynamics.cjs`. Ortak JSON parametreleriyle V8'de 300 set, üç model, 900 konfigürasyon ve yedi metrik geçti. RNEA, CRBA, ABA, bağımsız dünya COM Lagrange hesabı, Cholesky ve dış wrench eşdeğerliği sınandı. 64 kuramsal sayaç örneği; süre benchmark'ı değil. PDF, Node dosya kabuğu ve fiziksel kabul ayrıca doğrulanmadı.

Bölüm 15: `node books/UYM-006/simulations/javascript/ch15_actuator.cjs`. Ortak 2R JSON ile V8 üzerinde 2000 rastgele durum, ideal dişli güç eşitliği, sürtünme/sönüm, boşluk yayı enerji gradyanı ve elektromekanik enerji bilançosu geçti. 1 s RK4 simülasyonu, 10.000 temel adım, üç adım karşılaştırması; 803 CSV örneği. Motor/aktarım parametreleri varsayımsal; tam statik tutunma, diş darbesi, FOC, sürücü/termal sınırlar uygulanmadı. Node dosya kabuğu, PDF ve fiziksel kabul doğrulanmadı.

Bölüm 16: `node books/UYM-006/simulations/javascript/ch16_contact.cjs`. V8 üzerinde ortak 2R JSON ile 2000 aday, 1992 düzenli konfigürasyon, 13 metrik; 1307 aktif ve 685 ayrılan normal temas, 405 yapışma ve 1435 kayma plastik darbesi. İki normal SPD LCP ve sönümsüz ceza RK4 deneyi. 302 CSV örneği. Genel çok temaslı sürtünmeli zaman adımlama, fiziksel kabul, PDF ve Node dosya katmanı doğrulanmadı.

Bölüm 17: `node books/UYM-006/simulations/javascript/ch17_time_scaling.cjs`. Ortak 2R JSON ile V8 üzerinde 1500 tohumlu set ve altı regresyon metriği geçti. Eğrisel yol için 2,39 s beşinci derece zaman yasası, hız/ivme/tork analitik üst sınırları; düz yol için yalnız hız/ivme sınırları altında 1,5 s trapez. 402 CSV örneği, altı teknik şekil. Eğitim ivme ve tork limitleri varsayımsal; genel TOPP, fiziksel takip, çarpışma, Node dosya katmanı ve PDF kabulü doğrulanmadı.

Bölüm 18: `node books/UYM-006/simulations/javascript/ch18_jerk_profiles.cjs`. V8 üzerinde 2000 tohumlu profil/spline seti ve dokuz metrik geçti; dört S-eğrisi rejimi, 1,7 s ortak 2R düz yolu, analitik tork sınırları, spline aşımı negatif kontrolü ve eşit süreli 200 frekans titreşim karşılaştırması. 903 CSV örneği, yedi şekil. İdeal model ve varsayımsal ivme/jerk/tork sınırları; genel çevrimiçi durumdan duruma çözücü, gerçek motor, çarpışma, PDF ve Node dosya katmanı doğrulanmadı.
