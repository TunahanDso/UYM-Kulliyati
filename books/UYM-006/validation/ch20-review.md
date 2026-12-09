# Bölüm 20 — doğrulama

Ortak JSON ile V8 ortamında 1500 rastgele yapısal set, üç kontrolör × üç senaryo ve bir yarım fizik adımı deneyi. Operasyonel uzay testi rank koşullu. Adaptif kontrol yalnız cebirsel enerji özdeşliği; çevrimiçi adaptif yörünge simülasyonu yapılmadı. Düşük tork limitleri negatif kontrolüdür, hız/konum güvenlik koruyucusu uygulanmadı. Kazançlar eşit bant genişliğiyle optimize edilmedi. PDF, Node dosya katmanı, fiziksel ve bağımsız kabul bekliyor.

```json
{
  "status": "PASS",
  "sets": 1500,
  "taskCases": 1343,
  "metrics": {
    "linearization": 4.37129080212195e-14,
    "regressor": 1.7763568394002505e-15,
    "payloadMass": 9.71445146547012e-17,
    "payloadGravity": 1.790180836524724e-15,
    "operationalAcceleration": 1.0262256911768316e-13,
    "nullTorque": 1.0658141036401503e-14,
    "adaptiveEnergy": 8.881784197001252e-15
  },
  "theta": [
    0.21600000000000003,
    0.04800000000000001,
    0.024,
    5.493600000000001,
    1.1772
  ],
  "settings": {
    "kp": [
      14,
      7
    ],
    "kd": [
      3,
      1.2
    ],
    "Kp": 64,
    "Kd": 16,
    "T": 2.39,
    "control": 0.005,
    "end": 5,
    "scenarios": [
      {
        "name": "nominal",
        "mp": 0,
        "d": false,
        "lim": [
          8,
          2
        ]
      },
      {
        "name": "payload_disturbance",
        "mp": 0.25,
        "d": true,
        "lim": [
          8,
          2
        ]
      },
      {
        "name": "low_limits",
        "mp": 0,
        "d": false,
        "lim": [
          4,
          1
        ]
      }
    ]
  },
  "runs": {
    "nominal": {
      "PD": {
        "jointRms": 0.016710631121252473,
        "tcpRms": 0.00913210481010486,
        "finalTcp": 1.2298521555637299e-8,
        "peakV": 0.8448081617905592,
        "peakT": [
          6.249197324403032,
          1.2108041751952912
        ],
        "maxQ": 1.24,
        "saturation": 0,
        "updates": 1000
      },
      "feedforwardPD": {
        "jointRms": 0.01046119571989165,
        "tcpRms": 0.001719024155518751,
        "finalTcp": 7.611610136542722e-11,
        "peakV": 0.7856064156385086,
        "peakT": [
          6.2070461532484105,
          1.20497819231657
        ],
        "maxQ": 1.24,
        "saturation": 0,
        "updates": 1000
      },
      "computedTorque": {
        "jointRms": 0.014253969496524008,
        "tcpRms": 0.0015443480147303524,
        "finalTcp": 2.5252944762539272e-12,
        "peakV": 0.7841934455545965,
        "peakT": [
          6.206743767115902,
          1.2040149654318324
        ],
        "maxQ": 1.24,
        "saturation": 0,
        "updates": 1000
      }
    },
    "payload_disturbance": {
      "PD": {
        "jointRms": 0.13285766982308067,
        "tcpRms": 0.08538988268450613,
        "finalTcp": 0.09155826911482291,
        "peakV": 0.8745756577548888,
        "peakT": [
          7.861414580880892,
          2
        ],
        "maxQ": 1.242711138778924,
        "saturation": 46,
        "updates": 1000
      },
      "feedforwardPD": {
        "jointRms": 0.14140057852424873,
        "tcpRms": 0.08721127402794485,
        "finalTcp": 0.09986070617336551,
        "peakV": 0.7940825473015379,
        "peakT": [
          7.829981229723954,
          2
        ],
        "maxQ": 1.24,
        "saturation": 41,
        "updates": 1000
      },
      "computedTorque": {
        "jointRms": 0.5695959815207928,
        "tcpRms": 0.13269527223028565,
        "finalTcp": 0.13168643588399448,
        "peakV": 3.1010743841200816,
        "peakT": [
          8,
          1.9590998961158108
        ],
        "maxQ": 1.24,
        "saturation": 399,
        "updates": 1000
      }
    },
    "low_limits": {
      "PD": {
        "jointRms": 0.8134208279319005,
        "tcpRms": 0.5227533433701347,
        "finalTcp": 0.6687188509558087,
        "peakV": 3.065000756113657,
        "peakT": [
          4,
          1
        ],
        "maxQ": 1.24,
        "saturation": 901,
        "updates": 1000
      },
      "feedforwardPD": {
        "jointRms": 0.8161919333299731,
        "tcpRms": 0.5261952288201781,
        "finalTcp": 0.6847612171128916,
        "peakV": 2.800076676323504,
        "peakT": [
          4,
          1
        ],
        "maxQ": 1.24,
        "saturation": 905,
        "updates": 1000
      },
      "computedTorque": {
        "jointRms": 0.8135902124360768,
        "tcpRms": 0.5138635122145403,
        "finalTcp": 0.6266932261692182,
        "peakV": 3.683615431161704,
        "peakT": [
          4,
          1
        ],
        "maxQ": 1.24,
        "saturation": 908,
        "updates": 1000
      }
    }
  },
  "convergence": 8.207746321181062e-13,
  "csvRows": 1503
}
```
