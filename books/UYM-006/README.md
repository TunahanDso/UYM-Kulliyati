# UYM-006 — Modern Robotik: Kinematik, Dinamik ve Hareket

**Durum:** Aktif geliştirme; 3/31 bölüm taslağı (%9,68). Teknik ve görsel kabulü tamamlanan bölüm: 0/31.

[Kitap planı](book-plan.md) · [Bölüm manifesti](chapters/manifest.yml) · [Ortak vaka](case-study/requirements.md) · [Kalite kapıları](quality-standard.md) · [Bölüm 01 doğrulama kaydı](validation/ch01-review.md) · [Bölüm 02 doğrulama kaydı](validation/ch02-review.md) · [Bölüm 03 doğrulama kaydı](validation/ch03-review.md)

Derleme: `make BOOK=UYM-006 build`. İlk bölüm sayısal regresyonu: `python3 books/UYM-006/simulations/python/ch01_planar.py` — 1000 tohumlu örnek geçti; maksimum merkezi fark Jacobian hatası 1,33e-10 m/rad altında. PDF derlemesi, görsel kabul ve fiziksel donanım kabulü henüz doğrulanmadı.

Bölüm 02: `node books/UYM-006/simulations/javascript/ch02_constraints.cjs`. Aynı deney fonksiyonu V8 ortamında doğrulandı: 1000 dört çubuk ve 1000 Lipschitz örneği, 5329 konfigürasyon verisi; Node dosya yazma kabuğu ve PDF derlemesi ayrıca doğrulanmadı.

Bölüm 03: `node books/UYM-006/simulations/javascript/ch03_transforms.cjs`. V8 üzerinde 1500 tohumlu konfigürasyon ve 12 regresyon metriği (maksimum 2,50e-15); 182 Euler koşulluluk verisi. Node dosya yazma kabuğu ve PDF derlemesi ayrıca doğrulanmadı.
