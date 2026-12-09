# Bölüm 26 doğrulama

V8 ortamında 2000 cebirsel set ve 1000 küçük kutu QP; 6 bileşenli gövde hızında sönümlü enerji deneyi ve tek eksenli akıntı deneyi. Durgun akışkan sabit diyagonal toplam atalet; nötr yüzebilirlik ve çakışık ağırlık/kaldırma merkezleri. Hız dinamiği deneyi tam poz simülasyonu değildir. Eğitim geometrileri ve kuvvet limitleri gerçek Hydronom donanımı değildir. Node dosya katmanı, PDF, rotor/itici dinamiği ve fiziksel kabul doğrulanmadı.

```json
{
  "status": "PASS",
  "sets": 2000,
  "allocationCases": 1000,
  "better": 945,
  "metrics": {
    "gyroPower": 3.552713678800501e-14,
    "dragViolation": 0,
    "allocationPower": 1.4210854715202004e-14,
    "quadRoundtrip": 4.5288390936029406e-15,
    "qpBounds": 0,
    "qpKKT": 3.552713678800501e-15,
    "qpVsClip": 0,
    "hydrostatic": 1.2337380006499643e-9
  },
  "geometry": {
    "a": 0.3,
    "b": 0.2,
    "inertia": [
      0.75,
      0.9,
      1.1,
      14,
      18,
      20
    ],
    "D": [
      0.16,
      0.2,
      0.25,
      3,
      5,
      6
    ],
    "Q": [
      0.08,
      0.1,
      0.12,
      4,
      6,
      7
    ],
    "B": [
      [
        0,
        0,
        0,
        0,
        0.2,
        -0.2,
        0.2,
        -0.2
      ],
      [
        0,
        0,
        0,
        0,
        -0.3,
        -0.3,
        0.3,
        0.3
      ],
      [
        -0.35355339059327373,
        0.35355339059327373,
        -0.35355339059327373,
        0.35355339059327373,
        0,
        0,
        0,
        0
      ],
      [
        0.7071067811865475,
        0.7071067811865475,
        0.7071067811865475,
        0.7071067811865475,
        0,
        0,
        0,
        0
      ],
      [
        -0.7071067811865475,
        0.7071067811865475,
        0.7071067811865475,
        -0.7071067811865475,
        0,
        0,
        0,
        0
      ],
      [
        0,
        0,
        0,
        0,
        1,
        1,
        1,
        1
      ]
    ],
    "quad": [
      [
        1,
        1,
        1,
        1
      ],
      [
        0,
        0.2,
        0,
        -0.2
      ],
      [
        -0.2,
        0,
        0.2,
        0
      ],
      [
        0.015,
        -0.015,
        0.015,
        -0.015
      ]
    ]
  },
  "hover": [
    3.9239999999999995,
    3.924000000000001,
    3.924000000000001,
    3.9240000000000004
  ],
  "allocation": {
    "desired": [
      4,
      -2,
      6,
      22,
      16,
      28
    ],
    "th": [
      -4.3331376289549315,
      8,
      8,
      8,
      8,
      8,
      8,
      3.2186753912812813
    ],
    "actual": [
      0.9562649217437438,
      -1.4343973826156156,
      4.3604226253705045,
      13.90657174722851,
      8.720845250741009,
      27.21867539128128
    ],
    "residual": [
      3.0437350782562564,
      -0.5656026173843844,
      1.6395773746294955,
      8.09342825277149,
      7.279154749258991,
      0.7813246087187196
    ]
  },
  "decay": {
    "E0": 6.450999999999999,
    "Efinal": 0.04545924041259427,
    "err": 4.350297899691213e-12,
    "inc": 0,
    "stepDifference": 4.836658720631302e-12
  },
  "surge": {
    "state": [
      13.367280540884542,
      1.0427939896998237,
      9.022447152492486,
      0.6928919783614147
    ],
    "terminalRelative": 0.6930004681646913,
    "terminalWorld": 1.0430004681646912
  },
  "rows": {
    "decay": 201,
    "surge": 151
  }
}
```
