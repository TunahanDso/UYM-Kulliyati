# UYM-006 / Bölüm 08 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 1000,
  "modelConfigurations": 3000,
  "metrics": {
    "linearFD": 1.714240138728229e-10,
    "angularFD": 2.8734548074282884e-10,
    "spaceToGeometric": 5.273559366969494e-16,
    "bodyToGeometric": 9.992007221626409e-16,
    "bodyAdjoint": 8.326672684688674e-16,
    "spaceDerivative": 5.702359695547443e-10,
    "geometricDerivative": 5.702359695547443e-10,
    "accelerationFD": 7.572272237021949e-8,
    "power": 1.3322676295501878e-15,
    "spaceTorque": 6.661338147750939e-16,
    "bodyTorque": 1.3322676295501878e-15,
    "toolShift": 1.1102230246251565e-16,
    "twoRAnalytic": 2.220446049250313e-16,
    "twoRDerivative": 2.498001805406602e-16,
    "scaraAnalytic": 2.220446049250313e-16
  },
  "reference": {
    "velocity": [
      -0.03,
      0.08000000000000002
    ],
    "torque": [
      -1,
      -3
    ],
    "power": 0.10000000000000003,
    "centripetal": [
      -0.7,
      0
    ]
  },
  "fdSweepCases": 60,
  "csvRows": 8
}
```

1000 tohumlu set, her sette 2R/SCARA/6R: 3000 model konfigürasyonu. 15 metrik. Merkezi fark 1e-6, ikinci konum farkı 1e-4 s. Toleranslar: ivme 1e-6 m/s², FD ve Jacobian türevi 1e-8 ilgili birim, diğerleri 1e-10 ilgili birim. Altı eksenli modellerde eksen ve orijinlerden elde edilen sütunlar FK merkezi farkı ve PoE ile kıyaslanır; güç ve tork dönüşümleri üç farklı temsil üzerinden kontrol edilir. Fiziksel test değil; PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
