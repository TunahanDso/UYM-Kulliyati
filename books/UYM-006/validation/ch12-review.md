# UYM-006 / Bölüm 12 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 1500,
  "metrics": {
    "center": 7.691303007167849e-16,
    "steiner": 6.661338147750939e-16,
    "composite": 4.440892098500626e-16,
    "energy": 2.6645352591003757e-15,
    "momentum": 3.361176141438518e-15,
    "congruence": 1.9539925233402755e-14,
    "energyFrame": 7.993605777301127e-15,
    "momentumFrame": 7.129726148468585e-15,
    "physicalPower": 3.1086244689504383e-15,
    "twoREnergy": 8.326672684688674e-17,
    "twoRPotential": 2.6645352591003757e-15,
    "gravityGradient": 1.7444782191747214e-10,
    "payloadEnergy": 2.7755575615628914e-17,
    "energyDerivative": 1.1937473232137563e-10
  },
  "minEigen": 0.007003107931523188,
  "minSweep": 0.007003105620015137,
  "home": [
    [
      0.312,
      0.07200000000000001
    ],
    [
      0.07200000000000001,
      0.024
    ]
  ],
  "homeG": [
    6.670800000000001,
    1.1772
  ],
  "payloadGravity": [
    1.71675,
    0.73575
  ],
  "csvRows": 361,
  "physicalEdgeCases": 3
}
```

1500 tohumlu set, 14 metrik, her sette 8 pozitif noktasal kütle. Cebirsel eşik 1e-10, merkezi fark gradyan/enerji türevi 1e-7. 361 kütle matrisi tarama örneği. Fiziksel tutarlılık üç sınır örneğiyle sınandı; test amaçlı PSD kontrolü üretim kalibrasyon doğrulayıcısı değildir. Fiziksel ölçüm, dinamik zaman entegrasyonu, PDF/biber ve bağımsız teknik/görsel kabul bekliyor.
