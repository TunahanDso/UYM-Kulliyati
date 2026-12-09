# Bölüm 34–35 — Sağlık ve hesap bütçesi

2026-12-09: health_compute_lab.py ile aynı kaynak metni yerel Python/NumPy ortamında çalıştırıldı. Tohum 7035. Assertion kontrolleri geçti; deadline hedefi geçmedi.

- CUSUM: 3000 sağlıklı ve aynı gürültüyü paylaşan 3000 arızalı dizi, 200 örnek/dizi. Arıza indeksi 100, kayma +1.5, k=.5, h=8.
- Sağlıklı 200 örnek ufkunda alarm oranı 0.011333333333333334 (34/3000).
- Arıza öncesi alarm 15; koşullu tespit 2985/2985 = 1.0. Gecikme medyanı 7, P95 12 örnek indeks farkı.
- 100 x 0.1 s kovaryans öngörüsü: sigma_p = 5.571355310873647 m, analitik varyans 31.04 m².

| Kuyruk politikası | Tamamlanan | Düşen | Yaş P95 (s) | Maksimum (s) | Tamamlanan işte <=100ms |
|---|---:|---:|---:|---:|---:|
| Drop-new |757|143|0.3011169149815949|0.33095466560271447|0.009247027741083224|
| Replace-old |752|148|0.24418966245891693|0.2535564888183224|0.009308510638297872|

900 giriş, 30 Hz, 25–55 ms uniform servis süresi, tek non-preemptive işçi, 6 bekleyen iş kapasitesi. Her iki yöntemde 7/900 giriş 100 ms içinde tamamlanmıştır. Bu hedefin başarısızlığı korunmuştur; PASS yalnız assertion'ları gösterir. P95 azalışı gerçek donanım performansı veya kararlılık garantisi değildir.

Komut: python3 books/UYM-007/simulations/health_compute_lab.py (NumPy).
Sentetik bağımsız standart artıklar ve basit kovaryans modeli; gerçek filtre arızaları, izolasyon, durum makinesi, fiziksel güvenlik, gerçek işlemci, çok iş parçacığı, WCET, termal ve HIL testleri kapsam dışıdır. Uzak kopya ayrıca çalıştırılmamıştır. PDF derleme/görsel kabul ve ana dal entegrasyonu beklemektedir.
