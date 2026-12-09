# UYM-006 / Bölüm 11 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 1200,
  "chainFrames": 4800,
  "metrics": {
    "transport": 2.0603888063185175e-8,
    "rigidVelocity": 3.405008179323866e-9,
    "rigidAcceleration": 5.625329068865205e-8,
    "relativeVelocity": 7.61872743787236e-9,
    "relativeAcceleration": 5.478553335921131e-8,
    "pointPower": 3.552713678800501e-15,
    "dualPower": 1.2434497875801753e-14,
    "dualComposition": 6.993523870246153e-15,
    "adDual": 5.329070518200751e-15,
    "adjointDerivative": 3.4029250650596226e-8,
    "wrenchDerivative": 1.7400416539617387e-7,
    "twistAxis": 8.15843973306311e-16,
    "wrenchAxis": 2.0175840826237853e-15,
    "chainTwist": 2.9419441514802533e-9,
    "chainDerivative": 1.0827658820184582e-7,
    "chainPhysicalAcceleration": 6.929752620225314e-8
  },
  "slider": {
    "velocity": [
      0.1,
      0.6000000000000001,
      0
    ],
    "centripetal": [
      -1.8000000000000003,
      0,
      0
    ],
    "coriolis": [
      0,
      0.6000000000000001,
      0
    ],
    "acceleration": [
      -1.8000000000000003,
      0.6000000000000001,
      0
    ]
  },
  "csvRows": 101
}
```

1200 tohumlu set, 16 metrik, dört eklemli R/P/R/R zincirde 4800 ara bağlantı örneği. Merkezi fark adımı 1e-4 s. Sonlu fark metrikleri 2e-6, cebirsel metrikler 1e-10 eşiklerine göre sınandı; fiziksel birimler her metrikte farklı olabilir. Dinamik atalet veya fiziksel sensör testi değildir. PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
