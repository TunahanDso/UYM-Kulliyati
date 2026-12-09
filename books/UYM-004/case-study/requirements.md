# Ortak vaka: hibrit servo denetleyicisi

UYM-002/003 kaynak hedefleri: 300 mm, 35 kg, 0.6 m/s, 5 m/s², 120 ms yerleşme, ±5 µm tekrarlanabilirlik. UYM-003 ölçekli ideal modelde hız sınırı ihlali görülmüştür; ürün kabulü değildir.

Varsayımlar (ölçüm değil): 168 MHz Cortex-M sınıfı örnek MCU, 128 KiB RAM ve 512 KiB flash bütçesi, 20 kHz iç akım ve 1 kHz dış kontrol, Linux üst seviye görev. Komut ömrü 20 ms, monoton 32 bit mikro-saniye sayacı, yarım aralık sözleşmesi. Gerçek kart/sürücü seçilmedi.

| ID | Gereksinim | Kanıt |
|---|---|---|
| EMB-001 | Açılışta hareket kapalı, açık yetki | ch01 host |
| EMB-002 | Yaşlı, gelecek, tekrar ve aralık dışı komut reddi | ch01 host |
| EMB-003 | Hata kilitlenir, otomatik yeniden başlama yok | ch01 host |
| EMB-004 | 50 µs iç ve 1 ms dış deadline | ch02 analitik bütçe; gerçek ölçüm bekliyor |
| EMB-005 | RAM/flash/stack/DMA bütçesi | ch02 analitik bütçe; örnek Slot A ELF ch06; nihai hedef map/stack açık |
| EMB-006 | Ölçüm ve uygulanan giriş zaman sözleşmesi | ch09/17/27/30 model ve iz; hedef ölçüm açık |
| EMB-007 | Güç kaybı ve güncelleme sonrası güvenli başlangıç | ch23–26 model/politika; gerçek flash ve güvenli işlem açık |
| EMB-008 | Fiziksel hız, ivme, tork, ısıl ve duruş sınırı | gerçek donanım kabulü |

Sıfır yazılım komutu güvenli fiziksel duruş garantisi değildir; bağımsız koruma gerekir.

Kısım I kararları: [ADR-001](adr-001-hybrid.md), [ADR-002](adr-002-command-lifetime.md). 100 Hz üst komut ve 1 kHz yerel tick ayrıldı. EMB-001–003 için ch04 host testleri eklendi; oturum belirteci kimlik doğrulama değildir.

Kısım II: EMB-001/007 için ch05 boot politika modeli; EMB-005 için ch06 Slot A, RAM, stack ve ELF statik yerleşim deneyi. Gerçek reset, flash sektörleri ve fiziksel inhibit açık.

Ch07: register erişim ve yan etki sözleşmesi (C/Rust host). Ch08: 1 MHz örnek zaman tabanı, mutlak faz ve missed release modeli; EMB-004/006 gerçek clock ve fiziksel ölçüm bekliyor.

Ch09: EMB-004/006 için ADC edinim ve etkin örnekleme zamanı, PWM preload/update, enkoder snapshot ve komut kimliği sözleşmesi. İdeal 20 kHz örneğinde 37 µs örnek–update süresi; 5 mm vida ve 4096 sayım/devir varsayımında 491520 sayım/s. Hedef kart, gerçek sinyal ve fiziksel kabul bekliyor.

Ch10: EMB-004/005/006 için blok yaşları, yarım tampon geri verme payı, satır hizası ve tetik–PWM ölçüm planı. [Sayısal doğrulama](../validation/ch10.md).

Ch11: EMB-004/006 için 29 µs örnek yaşı sınırı, beklenen çerçeve kimliği ve miliamper dönüşümü [C11 host deneyinde](../validation/ch11.md) doğrulanır. Altı mikrosaniye yürütme bütçesi ve kart kalibrasyonu hedef ölçümü bekler.

Ch12: EMB-004/006 için C11 ile aynı ADC/zaman sözleşmesi ve Rust sahiplik modeli. İki geçersiz devir örneği derleme testlerinde sınanır. Gerçek DMA tamamlanması ve kart zamanlaması ayrıca ölçülür.

Ch13: EMB-001/003/004/006 için hazır veri, hata ve son başlatma zamanı tek adımlı yürütme modelinde sınanır. [204 faz/olay vakası ve devir/kurtarma izleri](../validation/ch13.md).

Ch14: EMB-004/006 için tek çekirdek sabit öncelikli nominal yanıt süreleri ve 31 engelleme bütçesi [analitik regresyonu](../validation/ch14.md). Hedef RTOS portu ve fiziksel zaman kabulü açık.

Ch15: EMB-004/006 için SPSC sahiplik, FIFO/doluluk ve öncelik terslenmesi [host deneyleri](../validation/ch15.md). Gerçek atomik erişim, kritik bölge ve DMA kabulü açık.

Ch16: EMB-004/006 için 78608 modüler zaman izi kombinasyonu, 256 bütçe senaryosu ve ayrık kontrol gecikmesi [host deneyleri](../validation/ch16.md). Ölçüm tabanlı kart kabulü, gerçek WCET ve fiziksel etkinleşme açık.

Ch17: EMB-004/006 için kalibrasyon sürümü, akım/sıcaklık aralığı, 2 µs varsayımsal zaman hata payı ve C/Rust/Python [host deneyleri](../validation/ch17.md). Fiziksel kalibrasyon ve sensör saat eşleme kabulü açık.

Ch18: EMB-004/006/008 için signed duty, PI doygunluğu, 360015 durum/dil ve 240 örnekli ideal akım modeli [host deneyleri](../validation/ch18.md). Gerçek gate, motor, ısıl ve fiziksel koruma kabulü açık.

Ch19: EMB-004/005/006 için Q15/IIR aritmetik sınırları ve 201 örnekli konum-hız kestirim modeli [host deneyleri](../validation/ch19.md). Gerçek sensör/bitki, kestirim kalibrasyonu, hedef WCET ve RAM kabulü açık.

Ch20: EMB-002/004/006 için 24 bayt mesaj, CRC, sıra/oturum/yaş, COBS ve bant genişliği [host deneyleri](../validation/ch20.md). Kimlik doğrulama, gerçek hat, watchdog ve fiziksel kabul açık.

Ch21: EMB-001/002/003/004/006 için [ADR-003](adr-003-hybrid-authority.md), 20010 durum/dil ve 1000 gözetim fazı [host deneyleri](../validation/ch21.md). Fiziksel inhibit, duruş, güvenilir oturum tahsisi ve gerçek IPC kabulü açık.

Ch22: EMB-001/003/004/008 için [ADR-004](adr-004-watchdog-ownership.md), 25704 durum/dil ve 61 ideal duruş mesafesi [host deneyleri](../validation/ch22.md). Fiziksel fren, gerçek watchdog ve risk kabulü açık.

Ch23: EMB-001/003/007/008 için [ADR-005](adr-005-power-authority.md), 96016 durum/dil ve 19 hold-up noktası [host deneyleri](../validation/ch23.md). Hedef güç, reset, flash ve fiziksel inhibit kabulü açık.

Ch24: EMB-001/005/007 için [ADR-006](adr-006-ab-update.md), 128 bit değişimi/48 boot kararı/dil ve 90 kesinti modeli [host deneyleri](../validation/ch24.md). Gerçek flash, güven zinciri ve inhibit kabulü açık.

Ch25: EMB-001/002/003/007 için [ADR-007](adr-007-trust-chain.md), 4200 politika durumu/dil ve HMAC RFC4231/448 bit değişimi [host deneyleri](../validation/ch25.md). Donanımsal güven kökü, korunan atomik sayaç, provisioning ve fiziksel kabul açık.

Ch26: EMB-001/005/007/008 için [ADR-008](adr-008-config-lifecycle.md), 1200 semantik durum/dil, 99 prefix ve ideal aşınma [host deneyleri](../validation/ch26.md). Gerçek bellek, GC, transaction ve fiziksel kalibrasyon kabulü açık.

Ch27: EMB-004/006 için [ölçüm planı](measurement-plan.md), 2772 iz/dil ve belirsizlikli dört zaman kapısı [host deneyleri](../validation/ch27.md). Hedef zaman kalibrasyonu, mutlak faz, gerçek WCET ve fiziksel ölçüm açık.

Ch28: [gereksinim-doğrulama matrisi](verification-matrix.md), 576 tek adım/dil, 486 host kapalı çevrim satırı/dil ve bağımsız Python oracle [deneyi](../validation/ch28.md). Hedef PIL, HIL ve fiziksel kabul açık.

Ch29: [kademeli entegrasyon ve kabul planı](acceptance-plan.md), 1269 belirsizlikli karar/dil, 1568 aşama kanıtı/dil ve metroloji [host deneyleri](../validation/ch29.md). Tüm fiziksel kabul açık.

Ch30: [bütünleşik tasarım kaydı](final-design.md), 13 senaryo ve 94 olay [host deneyi](../validation/ch30.md). Tüm EMB-001–008 hedef kabulü açık; 30/30 içerik taslağı.
