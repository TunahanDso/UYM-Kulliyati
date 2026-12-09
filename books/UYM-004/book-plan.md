# UYM-004 kitap planı

UYM-001–003 önkoşuldur. C ve Rust paralel öğretim dilleridir. ARM Cortex-M örnekleri, üreticiden bağımsız ilkelerden ayrılır. İleri FPGA ve Linux konuları UYM-030/031'e bırakılır.

## Kısım 1 — Gömülü Sistem Düşüncesi

1. Fiziksel Sistemden Gömülü Mimariye
2. İşlemci, Bellek ve Donanım Kaynakları
3. Mikrodenetleyici, MPU, SoC ve Platform Seçimi
4. Gereksinimler, Arayüzler ve Mimari Kararlar

## Kısım 2 — Donanıma Yakın Yürütme

5. Reset, Boot Zinciri ve Başlangıç Kodu
6. Bellek Haritası, Linker ve Çalışma Zamanı
7. Register, MMIO ve Donanım Soyutlama
8. Kesme, Timer ve Zaman Tabanı
9. ADC, DAC, PWM ve Enkoder Arabirimleri
10. DMA, Veri Yolları ve Bellek Tutarlılığı

## Kısım 3 — Firmware ve Eşzamanlılık

11. C ile Güvenilir Firmware Tasarımı
12. Rust ile Donanıma Yakın Güvenli Tasarım
13. Bare-Metal Döngüler ve Durum Makineleri
14. RTOS, Görevler ve Zamanlama
15. Eşzamanlılık, Atomiklik ve Öncelik Terslenmesi
16. Zaman Bütçesi, WCET ve Jitter

## Kısım 4 — Fiziksel Sistemle Bütünleşme

17. Sensör Sürücüleri, Kalibrasyon ve Zaman Damgası
18. Aktüatör Sürücüleri ve Kontrol Döngüsü
19. Gömülü Sayısal Hesap ve Durum Kestirimi
20. Haberleşme, Mesajlar ve Veri Sözleşmeleri
21. MCU–Linux Ayrımı ve Hibrit Sistemler

## Kısım 5 — Güvenilirlik ve Yaşam Döngüsü

22. Watchdog, Hata Yönetimi ve Güvenli Durumlar
23. Güç Yönetimi, Reset ve Brownout
24. Bootloader, Güncelleme ve Geri Dönüş
25. Gömülü Güvenlik ve Güven Zinciri
26. Konfigürasyon, Kalıcı Bellek ve Sürümleme

## Kısım 6 — Doğrulama ve Bütünleşik Vaka

27. Debug, Trace ve Ölçüm Mühendisliği
28. Birim Testi, SIL, PIL, HIL ve CI
29. Kart Üstü Entegrasyon, Üretim ve Kabul
30. Hibrit Servo Denetleyicisinin Uçtan Uca Tasarımı

Ortak vaka: 300 mm servo için MCU–Linux hibrit denetleyici. Gereksinim → kaynak bütçesi → sürücü → gerçek zaman → güvenlik → kabul. Her aşamada önceki gereksinim kimlikleri korunur.
