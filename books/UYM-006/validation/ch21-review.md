# Bölüm 21 — doğrulama

V8: 1500 yapısal set, altı metrik; dört senaryo × üç skaler kontrol modeli. Admitans ideal konum/hız iç döngüsü varsayar, gerçek robot dinamiği değildir. 40 ms gecikme yalnız kuvvet ölçümünde; fiziksel komut sınırı uygulanmadı. 30 eşiği yalnız tanı sayacı, admitansta m/s², diğerlerinde N. 2R üzerinde yalnız cebirsel görev uzayı özdeşlikleri. Node dosya katmanı, PDF, gerçek donanım ve bağımsız kabul bekliyor.

```json
{
  "status": "PASS",
  "sets": 1500,
  "shaped": 1366,
  "metrics": {
    "powerDual": 8.881784197001252e-16,
    "projection": 0,
    "hybridPower": 8.881784197001252e-16,
    "shaping": 4.1628951903567287e-13,
    "storagePower": 7.105427357601002e-15,
    "contactPotential": 4.0603964635010925e-9
  },
  "settings": {
    "mass": 0.8,
    "impedanceK": 300,
    "impedanceD": 35,
    "reference": 0.03,
    "targetForce": 6,
    "forceKp": 0.6,
    "forceD": 35,
    "admittanceM": 0.8,
    "admittanceD": 50,
    "control": 0.005,
    "step": 0.0005,
    "end": 3
  },
  "scenarios": [
    {
      "id": "soft",
      "k": 300,
      "delay": 0
    },
    {
      "id": "medium",
      "k": 1500,
      "delay": 0
    },
    {
      "id": "stiff",
      "k": 6000,
      "delay": 0
    },
    {
      "id": "delayed",
      "k": 1500,
      "delay": 0.04
    }
  ],
  "reports": {
    "soft": {
      "impedance": {
        "peakForce": 4.5657828465591885,
        "finalForce": 4.500000000000014,
        "tailMean": 4.500000000000001,
        "rmsForce": 1.7651900311235742,
        "contactTime": 0.05,
        "maxV": 0.2713119259792861,
        "minX": -0.01,
        "maxX": 0.015219276155197296,
        "commandAbove30": 0,
        "maxEnergyIncrease": 0.0000018135351562698077
      },
      "force": {
        "peakForce": 6.002131027522949,
        "finalForce": 5.999999999999962,
        "tailMean": 5.999999999999996,
        "rmsForce": 1.0129732963538782,
        "contactTime": 0.056,
        "maxV": 0.25912803988208466,
        "minX": -0.01,
        "maxX": 0.020007103425076497,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      },
      "admittance": {
        "peakForce": 5.999999978875876,
        "finalForce": 5.999999978875876,
        "tailMean": 5.999999825877123,
        "rmsForce": 1.4411865110775504,
        "contactTime": 0.097,
        "maxV": 0.11993322170965157,
        "minX": -0.01,
        "maxX": 0.019999999929586253,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      }
    },
    "medium": {
      "impedance": {
        "peakForce": 10.148090088394712,
        "finalForce": 7.499999999999975,
        "tailMean": 7.499999999999998,
        "rmsForce": 1.740303076341592,
        "contactTime": 0.05,
        "maxV": 0.2713119259792861,
        "minX": -0.01,
        "maxX": 0.006765393392263141,
        "commandAbove30": 0,
        "maxEnergyIncrease": 0.0000018135351562698077
      },
      "force": {
        "peakForce": 8.874187145636425,
        "finalForce": 6.000000000000003,
        "tailMean": 6.000000000000001,
        "rmsForce": 0.9024910301281558,
        "contactTime": 0.056,
        "maxV": 0.2571822111166195,
        "minX": -0.01,
        "maxX": 0.005916124763757616,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      },
      "admittance": {
        "peakForce": 6.313524400192235,
        "finalForce": 5.999999999999961,
        "tailMean": 5.999999999999996,
        "rmsForce": 1.145283539555456,
        "contactTime": 0.097,
        "maxV": 0.11993322170965157,
        "minX": -0.01,
        "maxX": 0.0042090162667948235,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      }
    },
    "stiff": {
      "impedance": {
        "peakForce": 19.395614287884612,
        "finalForce": 8.571428571428568,
        "tailMean": 8.571428571428525,
        "rmsForce": 2.8642652264190187,
        "contactTime": 0.05,
        "maxV": 0.2713119259792861,
        "minX": -0.01,
        "maxX": 0.003232602381314102,
        "commandAbove30": 0,
        "maxEnergyIncrease": 0.000005045397691222364
      },
      "force": {
        "peakForce": 16.278260603420954,
        "finalForce": 5.999999999999999,
        "tailMean": 5.999999999999999,
        "rmsForce": 1.2129275063282237,
        "contactTime": 0.056,
        "maxV": 0.25668944088275375,
        "minX": -0.01,
        "maxX": 0.002713043433903492,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      },
      "admittance": {
        "peakForce": 10.589085174153261,
        "finalForce": 5.999999999999992,
        "tailMean": 5.999999999999999,
        "rmsForce": 1.1594444838736264,
        "contactTime": 0.097,
        "maxV": 0.11993322170965157,
        "minX": -0.01,
        "maxX": 0.0017648475290255436,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      }
    },
    "delayed": {
      "impedance": {
        "peakForce": 10.148090088394712,
        "finalForce": 7.499999999999975,
        "tailMean": 7.499999999999998,
        "rmsForce": 1.740303076341592,
        "contactTime": 0.05,
        "maxV": 0.2713119259792861,
        "minX": -0.01,
        "maxX": 0.006765393392263141,
        "commandAbove30": 0,
        "maxEnergyIncrease": 0.0000018135351562698077
      },
      "force": {
        "peakForce": 11.68897771805991,
        "finalForce": 5.99999885233327,
        "tailMean": 5.999999207961322,
        "rmsForce": 1.2229260170460536,
        "contactTime": 0.056,
        "maxV": 0.2571822111166195,
        "minX": -0.01,
        "maxX": 0.00779265181203994,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      },
      "admittance": {
        "peakForce": 12.618308466756023,
        "finalForce": 3.3693168720143265,
        "tailMean": 5.55288314049511,
        "rmsForce": 3.8977089473191846,
        "contactTime": 0.097,
        "maxV": 0.12391136424730406,
        "minX": -0.01,
        "maxX": 0.008412205644504015,
        "commandAbove30": 0,
        "maxEnergyIncrease": null
      }
    }
  },
  "refine": [
    3.2780852147139033e-16,
    1.123072302877432e-15,
    1.0663786427594705e-16
  ],
  "rows": 1204
}
```
