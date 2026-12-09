# Hibrit servo — bütünleşik tasarım kaydı

## Referans
300 mm, 35 kg, 0.6 m/s, 5 m/s²; 120 ms yerleşme ve ±5 µm tekrarlanabilirlik tanımı onay bekliyor. 48 V, 168 MHz, 128 KiB RAM / 512 KiB flash varsayım. MCU 20 kHz/1 kHz, Linux 100 Hz. Flash: 32 boot + 192 A + 192 B + 16 boot metadata + 16 config + 64 rezerv. Slot A/B gerçek link/erase açık.

## Karar zinciri
ADR-001–008, requirements.md, measurement-plan.md, verification-matrix.md, acceptance-plan.md. Ch30 üst yetki modeli yeni proof/arm/command/heartbeat/clear olayları ile birleştirir; fiziksel gate veya üretim firmware'i değildir. Sıra MAX reddi iki uçta ortaklaştırılmalı. Hata kilidi gerçek resetten sonra korunan kayıt/donanım gerektirir.

## Açık tasarım borcu
- Gerçek motor, vida, encoder, sürücü, MCU, Linux modülü, supervisor, gate ve BOM.
- 20 ms komut kabulü vs fiziksel çıkış; 21.2 ms üst varsayım, 20 ms fiziksel şartı varsa 18.7 ms eşik örneği veya başka bağımsız yol.
- HMAC/IPC ve RTOS gerçek WCET, mutlak ADC/PWM faz, clock eşleme.
- A/B flash, ECC, güvenilir imza, korunan sayaç ve firmware/config/floor transaction.
- Fiziksel latch ve yetkili recovery, kalibrasyon, fren, ısıl/EMC ve mekanik kabul.
- PIL/HIL, hedef trace ve seri üretim fixture. Tüm fiziksel kabul NOT RUN.

## Kitap kabulü
30/30 içerik taslağı, teknik/yapısal/görsel nihai kabul henüz açık. CI ve PDF artifact kimliği commit ile eşlenmeli; Scholar katalog ilerlemesi yayın kanıtı değildir.
