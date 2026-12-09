# Bölüm 27 doğrulama

V8 sanal zamanlı olay modeli; fiziksel robot, iş parçacığı, işletim sistemi zamanlayıcısı, ağ, bağımsız donanım watchdog'u veya WCET ölçümü değildir. 2R JSON üzerinden sentetik ölçüm ve yerçekimi telafili sınırlı PD komutları; robot bitkisi integre edilmez. Disable çıkışı sıfır tork güvenliği iddiası değildir. Altı senaryo iki kez yürütüldü, aynı izler doğrulandı. Ayrı ideal sabit öncelikli zamanlama hesabı. Node dosya katmanı ve PDF bekliyor.

```json
{
  "status": "PASS",
  "modes": {
    "baseline": {
      "trip": null,
      "refused": 0,
      "controlSkipped": 1,
      "miss": 0,
      "maxAge": 5,
      "maxTorque": [
        7.923565277378603,
        1.825824987425199
      ],
      "peakQueue": 2,
      "state": {
        "accepted": 200,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 99,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "enabledTicks": 986
    },
    "reorder": {
      "trip": null,
      "refused": 0,
      "controlSkipped": 1,
      "miss": 0,
      "maxAge": 5,
      "maxTorque": [
        7.923565277378603,
        1.825824987425199
      ],
      "peakQueue": 3,
      "state": {
        "accepted": 199,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 2
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 99,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "enabledTicks": 986
    },
    "invalid": {
      "trip": null,
      "refused": 0,
      "controlSkipped": 1,
      "miss": 0,
      "maxAge": 5,
      "maxTorque": [
        7.923565277378603,
        1.825824987425199
      ],
      "peakQueue": 6,
      "state": {
        "accepted": 200,
        "contract": 2,
        "nonfinite": 1,
        "future": 1,
        "stale": 0,
        "order": 0
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 99,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "enabledTicks": 986
    },
    "sensorLoss": {
      "trip": 330,
      "refused": 1,
      "controlSkipped": 15,
      "miss": 0,
      "maxAge": 15,
      "maxTorque": [
        7.923565277378603,
        1.2967830560891103
      ],
      "peakQueue": 2,
      "state": {
        "accepted": 170,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 85,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "enabledTicks": 315
    },
    "deadline": {
      "trip": 310,
      "refused": 1,
      "controlSkipped": 1,
      "miss": 8,
      "maxAge": 5,
      "maxTorque": [
        7.923565277378603,
        1.2902383790225609
      ],
      "peakQueue": 2,
      "state": {
        "accepted": 200,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 91,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "enabledTicks": 295
    },
    "commandDelay": {
      "trip": 310,
      "refused": 1,
      "controlSkipped": 1,
      "miss": 0,
      "maxAge": 5,
      "maxTorque": [
        7.923565277378603,
        1.2902383790225609
      ],
      "peakQueue": 5,
      "state": {
        "accepted": 200,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "plan": {
        "accepted": 21,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 0,
        "order": 0
      },
      "command": {
        "accepted": 89,
        "contract": 0,
        "nonfinite": 0,
        "future": 0,
        "stale": 10,
        "order": 0
      },
      "enabledTicks": 295
    }
  },
  "durationMs": 1000,
  "deterministicReplays": 6,
  "schedule": {
    "tasks": [
      {
        "name": "guard",
        "T": 2,
        "D": 2,
        "C": 0.3
      },
      {
        "name": "control",
        "T": 5,
        "D": 5,
        "C": 1.2
      },
      {
        "name": "estimator",
        "T": 10,
        "D": 10,
        "C": 2
      },
      {
        "name": "planner",
        "T": 50,
        "D": 50,
        "C": 8
      }
    ],
    "util": 0.7500000000000001,
    "rta": [
      {
        "R": 0.3,
        "pass": true,
        "seq": [
          0.3,
          0.3
        ]
      },
      {
        "R": 1.5,
        "pass": true,
        "seq": [
          1.2,
          1.5,
          1.5
        ]
      },
      {
        "R": 3.8,
        "pass": true,
        "seq": [
          2,
          3.5,
          3.8,
          3.8
        ]
      },
      {
        "R": 19.8,
        "pass": true,
        "seq": [
          8,
          13.6,
          17.7,
          19.5,
          19.8,
          19.8
        ]
      }
    ],
    "discrete": {
      "worst": [
        0.3,
        1.5,
        3.8,
        19.8
      ],
      "miss": 0
    },
    "overload": [
      {
        "R": 0.3,
        "pass": true,
        "seq": [
          0.3,
          0.3
        ]
      },
      {
        "R": 5.699999999999999,
        "pass": false,
        "seq": [
          4.8,
          5.699999999999999
        ]
      },
      {
        "R": 12.799999999999999,
        "pass": false,
        "seq": [
          2,
          7.1,
          12.799999999999999
        ]
      },
      {
        "R": 67.5,
        "pass": false,
        "seq": [
          8,
          20.799999999999997,
          41.3,
          67.5
        ]
      }
    ]
  },
  "rows": 1206
}
```
