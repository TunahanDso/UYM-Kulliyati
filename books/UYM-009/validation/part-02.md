# Kısım II — Bütünleştirme kontrolü

Sürüm 0.12.0; altı bölümün ilk taslağı mevcut. Yayın kabulü değildir.

| Bölüm | Doğrulama |
|---|---|
| 7 UART ve RS-485 | [ch07](ch07.md) |
| 8 SPI/I2C | [ch08](ch08.md) |
| 9 Klasik CAN | [ch09](ch09.md) |
| 10 CAN FD/CANopen/J1939 | [ch10](ch10.md) |
| 11 Modbus | [ch11](ch11.md) |
| 12 PROFIBUS/AS-i | [ch12](ch12.md) |

Ortak 1 ms dört eksen örneğinin mesaj sayısı, fiziksel katman ve servis bütçesi bölümler arasında değişir; bu nedenle sonuçlar doğrudan benchmark değildir. Bölüm 7 seri sorgu, Bölüm 9 klasik CAN, Bölüm 10 FD toplama, Bölüm 11 RTU taraması ve Bölüm 12 soyut DP çevrimi ayrı mimari varsayımları taşır. Kart içi SPI/I2C ölçüm aktarımı ağlı koordinasyon ile aynı katman değildir. Yerel kontrol, kaynak zaman damgası ve güvenli davranış tüm örneklerde korunmalıdır.

Açık: tüm laboratuvarların aynı commit üzerinde tekrar yürütülmesi, kod örneklerinin derlenmesi, tam PDF ve referans kontrolü, gerçek donanım/uygunluk, bağımsız akademik inceleme, main ve Scholar yayın kabulü.
