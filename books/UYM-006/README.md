# UYM-006 — Modern Robotik: Kinematik, Dinamik ve Hareket

**Durum:** Aktif geliştirme; 1/31 bölüm taslağı (%3,23). Teknik ve görsel kabulü tamamlanan bölüm: 0/31.

[Kitap planı](book-plan.md) · [Bölüm manifesti](chapters/manifest.yml) · [Ortak vaka](case-study/requirements.md) · [Kalite kapıları](quality-standard.md) · [Bölüm 01 doğrulama kaydı](validation/ch01-review.md)

Derleme: `make BOOK=UYM-006 build`. İlk bölüm sayısal regresyonu: `python3 books/UYM-006/simulations/python/ch01_planar.py` — 1000 tohumlu örnek geçti; maksimum merkezi fark Jacobian hatası 1,33e-10 m/rad altında. PDF derlemesi, görsel kabul ve fiziksel donanım kabulü henüz doğrulanmadı.
