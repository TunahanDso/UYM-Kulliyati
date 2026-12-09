# Bölüm 32–33 — Atalet entegrasyonu ve gecikmiş veri

2026-12-09: integration_replay_lab.py ile aynı kaynak metni yerel Python/NumPy/SciPy ortamında OPENBLAS_NUM_THREADS=1 ile çalıştırıldı. İlk çalıştırmada SciPy Rotation.apply, broadcast_to salt okunur dizisini kabul etmedi; açık copy() ile düzeltildi ve tamamı yeniden çalıştırıldı. Bütün assertion kontrolleri geçti.

| Deney | Çıktı |
|---|---|
| Kaldıraç kolu hızı (m/s) | [1.20371459, 0.71286434, -0.00323549] |
| Hız sonlu fark maksimum bileşen farkı | 1.0009646533859495e-07 m/s |
| 201 örnek saf dönme, ham max sapma | 1.2230305566075688 m |
| İdeal deskew sonrası max sapma | 3.688882027804963e-15 m |
| Replay 400 koşu x 150 durum | 60000 durum örneği |
| Tek ortak gecikme çizelgesi ortalaması | 0.36333333333333334 s |
| Geliş anında güncelleme RMSE | 0.7360068166016797 m |
| Fiziksel zaman replay RMSE | 0.14360296543319684 m |
| Tüm veri geldiğinde kronolojik referansla max fark | 0.0 m (aynı aritmetik) |
| Son kovaryans | 0.00882782218537319 m² |
| Karıştırılmış/yinelenen ölçüm indeksleri | tekilleştirme sonrası aynı sonuç |

Komut: python3 books/UYM-007/simulations/integration_replay_lab.py (NumPy, SciPy).
Sentetik ideal deskew ve skaler bilinen hız filtresi; tam VIO/LIO/GNSS-INS, önintegrasyon kovaryansı, sınırlı tampon, snapshot rollback, gerçek ağ, saat kayması ve paralel replay doğrulanmamıştır. 400 yörünge tek ortak gecikme çizelgesine koşulludur. Tam geçmiş yeniden işleme, gerçek zamanlı maliyet iddiası değildir. Uzak dosya ayrıca çalıştırılmadı. PDF derleme, görsel kabul ve ana dal entegrasyonu beklemektedir.
