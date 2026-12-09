# ADR-005 — Güç ve reset yetkisi

Durum: öğretim modeli; gerçek güç ağacı seçilmedi.
Karar: güç kaybı/reset bütün geçici izinleri iptal eder. OFF/QUALIFY/READY/ARMED; örnek 5 ms kesintisiz PG, yerel self-test, yeni oturum ve açık yetki. ARMED yalnız güç katmanı izni; ADR-003 komut/heartbeat koşulları ve bağımsız fiziksel inhibit ayrıca gerekir. Erken uyarıda doğrulanmamış kalıcı yazım başlatılmaz.
Varsayım: her PG düşüşü algılanır, yakın modüler zaman, tek sahipli olaylar, güvenilir yeni oturum onayı.
Yeniden inceleme: hedef supervisor toleransı, güç sıralaması, minimum çalışma/flash gerilimi, reset alanı, fiziksel gate ve hold-up.
Kanıt: validation/ch23.md.
