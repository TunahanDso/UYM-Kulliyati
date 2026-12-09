# Bölüm 29 doğrulama

V8 çevrimdışı kapalı çevrim 2R referans deneyi. Ortak JSON, ideal computed torque, ZOH, RK4; ayrı ölçüm gecikmesi, yük/sürtünme sapması ve sensör kaybı. Kayıp senaryosu lease bitiminde simülasyonu keser, fiziksel duruşu simüle etmez. Gerçek üretim kontrol yazılımı, HIL, ağ, sürücü, çarpışma, donanım, Node dosya kabuğu ve PDF doğrulanmadı. Konum hedefi yalnız sentetik nominal kabul; hız sınırı gözlenen örnekler içindir.

```json
{
  "status": "PASS",
  "model": "UYM-006-2R-ideal-v1",
  "q0": [
    -0.6,
    1
  ],
  "qf": [
    -0.11363523415010712,
    1.5082555649984053
  ],
  "target": [
    0.45,
    0.25
  ],
  "duration": 2.5,
  "controlMs": 10,
  "physicsMs": 1,
  "nominal": {
    "finalError": 0.00011552393278038798,
    "peakError": 1.3066385957898259,
    "rmsMM": 0.6386933066536301,
    "peakSpeed": [
      0.36464021618492326,
      0.38585105074718945
    ],
    "peakTorque": [
      5.8935220131571295,
      1.1062098180787008
    ],
    "sat": 0,
    "updates": 401,
    "refusal": 0,
    "trip": null,
    "goalTime": 2.5,
    "finalState": [
      -0.11363551321544607,
      1.5082559691936552,
      0.0000014212921541095525,
      -0.0000022012499823181376
    ],
    "rows": 201
  },
  "delay": {
    "finalError": 0.0011707190210212023,
    "peakError": 16.41586398855114,
    "rmsMM": 8.317020070568272,
    "peakSpeed": [
      0.3641973325053614,
      0.41407859323248103
    ],
    "peakTorque": [
      5.872572466202221,
      1.1087521881824574
    ],
    "sat": 0,
    "updates": 401,
    "refusal": 0,
    "trip": null,
    "goalTime": 2.5,
    "finalState": [
      -0.11363816080133686,
      1.5082584885476584,
      0.000012503846584201598,
      -0.000012400953849105662
    ],
    "rows": 201
  },
  "mismatch": {
    "finalError": 65.35046608351418,
    "peakError": 167.36829262063685,
    "rmsMM": 111.51134680868319,
    "peakSpeed": [
      0.41592720898379754,
      0.8078554394048156
    ],
    "peakTorque": [
      7.355388823227002,
      1.687425148504519
    ],
    "sat": 0,
    "updates": 401,
    "refusal": 0,
    "trip": null,
    "goalTime": null,
    "finalState": [
      -0.18300956681058947,
      1.3909920202589157,
      -0.0042866536196232525,
      0.01573644173942389
    ],
    "rows": 201
  },
  "loss": {
    "finalError": 1.2609699635555172,
    "peakError": 1.2609699635555172,
    "rmsMM": 0.6200363045630892,
    "peakSpeed": [
      0.36464021618492326,
      0.38585105074718945
    ],
    "peakTorque": [
      5.8935220131571295,
      1.1062098180787008
    ],
    "sat": 0,
    "updates": 150,
    "refusal": 2,
    "trip": 1.51,
    "goalTime": null,
    "finalState": [
      -0.26536507207282267,
      1.3554152149262626,
      0.33393785187435066,
      0.3542582633264771
    ],
    "rows": 77
  },
  "convergence": {
    "coarseVsFine": 1.9585939483163124e-10,
    "baseVsFine": 1.1509012733897415e-11
  },
  "replay": true,
  "rows": 680
}
```
