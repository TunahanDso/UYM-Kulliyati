# Bölüm 38 — Politika SIL ve bütünleşik kabul

2026-12-09: system_acceptance_lab.py ile aynı kaynak metni yerel Python/NumPy ortamında çalıştırıldı. Tohum 7038. Bütün assertion kontrolleri geçti.

| Senaryo | Çıktı |
|---|---|
| Nominal | NORMAL, 2.0 m/s |
| Ana kaynak kayıp | DEGRADED, 0.6 m/s |
| İki kaynak kayıp | HOLD |
| Eski veri | HOLD |
| Saat reseti | HOLD |
| Tekrar veri | HOLD |
| Pozitif olmayan konservatif mesafe | HOLD |
| Mevcut hız sınırı aşmış | HOLD |
| NaN veri | HOLD |

50000 rastgele girdi: NORMAL 12537, DEGRADED 448, HOLD 37015. Hareket yetkisi verilen girdilerde ideal duruş eşitsizliğinin en büyük sayısal aşımı 8.881784197001252e-16 m, tolerans 1e-12 m. On temsili veri yaşı kaydı P95=0.20149999999999987 s, 9/10 zamanında (0.25 s sınırı). 10/10 zamanında çıktı iddiası geçmedi; bu kasıtlı karşı örnektir.

Komut: python3 books/UYM-007/simulations/system_acceptance_lab.py (NumPy).

Kapsam: salt politika fonksiyonu ve ideal durağan engel/sabit frenleme matematiği. Rastgele girdi oranları operasyonel risk değildir. HOLD bir aktüatör emri değildir. Kapalı çevrim fizik, gerçek fren, suüstü/sualtı manevrası, sensör sağlık doğruluğu, gerçek saat, hedef işlemci, HIL ve saha kabulü gerçekleştirilmedi. Uzak kaynak ayrı çalıştırılmadı. PDF derleme ve görsel yayın kabulü bekliyor.
