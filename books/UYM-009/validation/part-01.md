# Kısım I — Bütünleştirme kontrolü

Sürüm 0.6.0, 2026-12-09. Altı bölüm ilk taslak statüsündedir. Yayın kabulü değildir.

| Bölüm | Konu | İzlenebilir kayıt |
|---|---|---|
| 1 | Ağlı kontrol | [ch01](ch01.md) |
| 2 | Bilgi ve kapasite | [ch02](ch02.md) |
| 3 | İletim hattı | [ch03](ch03.md) |
| 4 | EMC ve izolasyon | [ch04](ch04.md) |
| 5 | Çerçeveleme ve CRC | [ch05](ch05.md) |
| 6 | Zaman ve kayıp | [ch06](ch06.md) |

## Ortak vaka sözleşmesi
- 4 eksen, yerel akım/hız kontrolü ve örnek 1 ms ağlı koordinasyon çevrimi.
- 6.4 Mbit/s ilk soyut hat tahsisi, 288 kbit/s örnek uygulama yükü farklı katmanlardır.
- 40 m ve 120 ohm fiziksel hat eğitim modeli; belirli ürün veya standardın garanti edilen limitleri değildir.
- UYM-F1 eğitim protokolüdür; 1 Mbit/s yarı çift yönlü örnek bütçe 1 ms çevrim için yetersiz olabilir. Bölüm 6'daki 50 Mbit/s garantili hizmet farklı varsayımsal mimaridir, F1 seri hattının iyileşmiş hali değildir.
- 600 µs hedef; Bölüm 6'nın koşullu analitik bütçesi 540 µs. Saat belirsizliği ve gerçek hizmet sözleşmesi ayrı doğrulanır.

## Açık kabul kapıları
- Bütün bölüm laboratuvarlarının aynı commit üzerinde yeniden çalıştırılması.
- Rust/C# derleme ve karşılaştırma; gerçek cihaz/EMC testleri.
- Tam LaTeX derleme, kaynak ve çapraz referans kontrolü, sayfa görsel incelemesi, bağımsız teknik inceleme.
- Ana dala entegrasyon ve Scholar yayın kabulü.
