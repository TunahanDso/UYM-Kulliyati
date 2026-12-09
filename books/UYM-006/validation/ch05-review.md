# UYM-006 / Bölüm 05 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı fonksiyon Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır. Eğitim geometrileri üretici robot modeli değildir.

```json
{
  "status": "PASS",
  "randomCases": 2000,
  "metrics": {
    "planar2R": 4.996003610813204e-16,
    "planar3R": 9.159339953157541e-16,
    "intermediateFrames": 9.159339953157541e-16,
    "cartesianPPP": 0,
    "scara": 9.506284648352903e-16,
    "sixR": 5.828670879282072e-16,
    "wristCenter": 2.696588445847282e-16,
    "baseToolComposition": 9.742167503148516e-16,
    "toolInverse": 5.9787339602818175e-16,
    "lengthSensitivity": 1.8659232982089218e-16
  },
  "fixedReferenceCases": 6,
  "rejectedInputCases": 4,
  "workspaceRows": 1369,
  "rmin": 0.1,
  "rmax": 0.7000000000000002,
  "toolOffsetErrorMm": 70.71067811865476
}
```

2000 tohumlu örnek, 10 metrik; eşik 1e-10 (konum metre, dönme boyutsuz). Altı sabit referans, dört hatalı girdi reddi, motor/vida aktarımı ve çalışma uzayı sınırları. 1369 ızgara örneği, tekrarlı periyodik kenarlar dahil. Donanım ve kalibrasyon kabulü değildir. PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
