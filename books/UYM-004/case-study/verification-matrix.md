# Ortak servo — gereksinim ve kanıt matrisi

| ID | Mevcut kaynak/host/analiz kanıtı | Açık hedef kabulü |
|---|---|---|
| EMB-001 | ch01,04,05,21,23,28 | Reset/gate, açık yetki, kart |
| EMB-002 | ch04,20,21,25,28 | Gerçek doğrulanmış IPC/oturum |
| EMB-003 | ch13,21,22,28 | Donanım latch, kalıcı hata ve yetkili kurtarma |
| EMB-004 | ch02,08,14,16,27 | WCET, IRQ ve gerçek faz |
| EMB-005 | ch02,06,10,24,26 | Nihai ELF/map/stack/DMA |
| EMB-006 | ch09,10,11,17,27 | Fiziksel örnekleme ve update |
| EMB-007 | ch05,23,24,25,26 | Gerçek flash, power cut, güvenilir transaction |
| EMB-008 | ch18,19,22 | Gerçek mekanik/ısıl/akım/duruş |

Her test: ID, kaynak hash, fixture/board, sürüm, clock/ölçüm, oracle, ham kanıt, PASS/FAIL/INCONCLUSIVE/INVALID/NOT RUN/BLOCKED. Bütün hedef kabulü açık. Host modeli ve statik çapraz derleme PIL/HIL değildir. Ürün kabulü yapılmadı.
