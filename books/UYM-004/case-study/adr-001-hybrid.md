# ADR-001 — MCU + Linux tahsisi

Durum: eğitim tasarımı için kabul, gerçek kart seçimi bekliyor.
Bağlam: 20 kHz iç, 1 kHz dış kontrol; üst seviye görev ve telemetri.
Alternatif: tek MCU, büyük MCU, yalnız MPU, hibrit.
Karar: yerel zamanlı kontrol MCU; üst seviye Linux. Ch03 varsayımsal sert kapılar ve esneklik ağırlığı 0.4 ile seçim.
Sonuç: iki yazılım/güncelleme zinciri ve saat/mesaj sözleşmesi gerekir.
Yeniden inceleme: gerçek MCU zaman/IO bütçesi sağlanamazsa, tek MCU üst seviye hedefleri sağlayabilirse veya bağlantı riskleri kabul dışıysa.
Kanıt: ch03_selection.py; donanım kabulü yok.
