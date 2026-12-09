# Ortak servo — ölçüm kanıtı planı

- EMB-004/006: timer trigger, ADC sample, DMA ready, kontrol start/finish, fiziksel PWM update; ortak saat ve olay kimliği.
- Ham kayıt: firmware commit/hash, board revizyonu, build ayarı, clock, kalibrasyon, sıcaklık/yük, probe/örnekleme, trace şeması, boot/oturum, kayıp sayısı.
- 16 bayt örnek kayıt; sınırlı ve bloklamayan taşıma. Eksik/yanlış iz INVALID. Belirsizlikli PASS/FAIL/INCONCLUSIVE; dört kapı tüm faz kabulü değildir.
- EMB-001/003/007/008: fiziksel gate, reset, güç ve mekanik duruş ayrı ölçülür; güvenli enerjili test koşulları.
- Hedef ölçüm yapılmadı; ch27 host modelidir.
