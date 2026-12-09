# Bölüm 17 — doğrulama

Ortak 2R JSON ile V8 ortamında çalıştırıldı. 1500 tohumlu set, 6 regresyon metriği. Analitik küresel üst sınırlar yalnız belirtilen eğri, ideal dinamik model ve örnek limitler için geçerlidir. Düz yol profili hız/ivme kısıtlarıyla analitik; tork veya jerk optimizasyonu değildir. TOPP genel çözücüsü uygulanmadı. Node dosya kabuğu, PDF, fiziksel kabul ve çarpışma doğrulaması ayrıca bekliyor.

```json
{
  "status": "PASS",
  "randomSets": 1500,
  "metrics": {
    "pathDerivative": 8.491441837900298e-11,
    "velocity": 1.9080600558825321e-10,
    "acceleration": 2.849497986121396e-10,
    "jerk": 1.324599905100412e-9,
    "torqueAffine": 9.155133597044475e-16,
    "energyPower": 1.1842175434706448e-9
  },
  "durationBounds": {
    "velocity": 2.0085729338221294,
    "acceleration": 2.3863648984780226,
    "torque": 1.5459088759525652
  },
  "duration": 2.39,
  "continuousBounds": {
    "v": [
      0.7845188284518828,
      0.8404070852812257
    ],
    "acc": [
      1.0107495827972652,
      1.9939207747371452
    ],
    "jerk": [
      4.394986521675085,
      10.475532143864186
    ],
    "tau": [
      7.226912058394263,
      1.3273706185804794
    ]
  },
  "peak": {
    "v": [
      0.7845188284518828,
      0.6246327086394676
    ],
    "acc": [
      1.0107476619807076,
      1.0470893812406032
    ],
    "jerk": [
      4.394986521675084,
      4.708080518373141
    ],
    "tau": [
      6.204256890272129,
      1.203917745018707
    ]
  },
  "limits": {
    "v": [
      1,
      1
    ],
    "acc": [
      2,
      2
    ],
    "tau": [
      8,
      2
    ]
  },
  "straight": {
    "V": 1,
    "acc": 2,
    "ramp": 0.5,
    "cruise": 0.5,
    "duration": 1.5
  },
  "csvRows": {
    "curved": 201,
    "straight": 201
  }
}
```
