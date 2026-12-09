# Bölüm 18 — doğrulama

Ortak 2R JSON ile V8 üzerinde çalıştırıldı. 2000 tohumlu dört rejim, dokuz regresyon metriği, doğal kübik spline ve polinom uç koşulları. 2R düz yol için analitik ideal tork sınırları, eşit süreli titreşim spektrumu karşılaştırması (sönümsüz skaler model). Genel çevrimiçi durumdan duruma jerk optimizasyonu, gerçek aktüatör ve çarpışma kabulü değildir. Node dosya kabuğu ve PDF ayrı doğrulanmadı.

```json
{
  "status": "PASS",
  "sets": 2000,
  "metrics": {
    "endpoint": 5.329359630937608e-15,
    "speedViolation": 4.440892098500626e-16,
    "accViolation": 4.440892098500626e-16,
    "monotonicViolation": 5.329070518200751e-15,
    "phaseContinuity": 4.440892098500626e-16,
    "splineKnot": 5.329070518200751e-15,
    "splineC2": 7.327471962526033e-15,
    "splineNatural": 4.440892098500626e-16,
    "polynomialEndpoint": 0
  },
  "modes": {
    "speed-only": 380,
    "accel-only": 548,
    "jerk-only": 752,
    "speed-accel": 320
  },
  "reference": {
    "tj": 0.2,
    "ta": 0.3,
    "tv": 0.30000000000000004,
    "T": 1.7,
    "phaseTimes": [
      0,
      0.2,
      0.5,
      0.7,
      1,
      1.2,
      1.5,
      1.7
    ],
    "vmax": [
      1,
      0.6
    ],
    "amax": [
      2,
      1.2
    ],
    "jmax": [
      10,
      6
    ],
    "tauBound": [
      7.456080000000001,
      1.3980000000000001
    ],
    "peak": [
      6.204256890272129,
      1.208202303407899
    ]
  },
  "splineOvershoot": 0.15000000000000013,
  "vibration": {
    "frequency": 18.37762984739307,
    "trapezoid": 0.00023161328471768493,
    "sCurve": 0.000022935243410238305,
    "better": 177,
    "worse": 23
  },
  "csvRows": {
    "motion": 201,
    "polynomials": 201,
    "spline": 301,
    "vibration": 200
  }
}
```
