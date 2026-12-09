# Bölüm 14 — doğrulama

GitHub ortak model JSON'u ile V8 üzerinde çalıştırılan deterministik deney. 300 set × 3 model, 900 konfigürasyon. Dünya COM Jacobianları üzerinden bağımsız kütle matrisi ve merkezi fark Lagrange referansı. RNEA, CRBA, ABA, Cholesky ve dış wrench sanal işi karşılaştırıldı. CSV kuramsal geçiş/ata çift sayılarıdır, süre ölçümü değildir. Karma SI normlar regresyon amaçlıdır. Node dosya kabuğu ve PDF derlemesi ayrı sınanmadı; donanım kabulü değildir.

```json
{
  "status": "PASS",
  "sets": 300,
  "cases": 900,
  "metrics": {
    "massWorld": 8.881784197001252e-16,
    "massRnea": 2.220446049250313e-16,
    "lagrange": 4.9971678554501676e-11,
    "abaRoundtrip": 4.57478980497249e-13,
    "abaCholesky": 3.3212034737760063e-13,
    "externalVirtualWork": 4.056494230840782e-15,
    "twoRClosed": 3.552713678800501e-15
  },
  "reference2R": [
    5.530080000000001,
    0.021600000000000265
  ],
  "reference6R": {
    "q": [
      0.2,
      -0.4,
      0.7,
      0.3,
      0.8,
      -0.2
    ],
    "dq": [
      0.1,
      0.2,
      -0.1,
      0.05,
      -0.2,
      0.15
    ],
    "ddq": [
      0.4,
      -0.2,
      0.3,
      0.1,
      -0.1,
      0.2
    ],
    "tau": [
      11.122884733435475,
      0.3756943792636467,
      -0.22515088322580984,
      0.0633394486087874,
      0.0038249312203263814,
      -0.00002861270561009922
    ]
  },
  "csvRows": 64,
  "models": [
    "2R",
    "6R",
    "branched R/P/R/R"
  ]
}
```
