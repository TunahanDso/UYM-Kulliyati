# ADR-003 — Hibrit kontrol ve hareket yetkisi

Durum: öğretim tasarımı, hedef doğrulama açık.
Karar: MCU 20 kHz/1 kHz yerel kontrol; Linux 100 Hz üst referans. Ayrı fiziksel inhibit. IPC sınırlı, telemetri hızlı döngüyü bloke etmez. Boot/ready/active/fault; açık yetki ve iki taze kayıt gerekir. 19900 µs nominal komut yaşı, 30000 µs heartbeat alım yaşı. 100 µs saat hata payı varsayımı. Heartbeat komutu yenilemez. Timeout sonrası yeni paket kurtarma değildir. Reset ve yeni oturum gerekir.
Kısıt: güvenilir oturum tahsisi, tek sahipli sıralı olaylar, yakın modüler zaman; kriptografik yetki ve gerçek donanım ayrı.
Yeniden inceleme: fiziksel inhibit/duruş gereksinimi, gerçek saat ve tick bütçesi, ortak nedenli arızalar, hedef IPC, sürüm uyumu.
Kanıt: validation/ch21.md.
