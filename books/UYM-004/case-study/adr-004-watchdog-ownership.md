# ADR-004 — Watchdog servis sahipliği

Durum: öğretim modeli, donanım kabulü açık.
Karar: tek servis sahibi; 5 ms epoch, 100 iç / 5 dış / 1 sağlık ilerlemesi; deadline ve yerel koşul geçerli; örnek ortak saat toleransı altında 2500–7000 µs servis penceresi. Rapor yalnız bir kere tüketilir. Hata kilidi ve birikimli maske. İlk gözlem kök neden değildir. Reset fiziksel hareket yetkisi vermez.
Kısıt: doğru epoch ataması, tutarlı snapshot ve geçerli tamamlanma kanıtı, gerçek watchdog yazımı/zamanı, bağımsız inhibit. ACTIVE hatada servis yok; bakım modu ayrı tasarım.
Yeniden inceleme: watchdog clock toleransı, reset ağacı, fren ve yük riski, saha kaydı ve güvenli bakım.
Kanıt: validation/ch22.md.
