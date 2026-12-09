# Bölüm 28 doğrulama

V8 üzerinde ortak 2R modeli; ayrı sentetik geometri ve dinamik regresyon, gürültüsüz doğrulama hedefleri, iki rank negatif kontrolü, korelasyonlu Monte Carlo. Fiziksel kalibrasyon, gerçek sensör, zaman hizalama ve fiziksel parametre kısıtlı optimizasyon yoktur. Node dosya katmanı ve PDF doğrulanmadı.

```json
{
  "status": "PASS",
  "geometry": {
    "training": 240,
    "validation": 160,
    "outlierPairs": 15,
    "truth": [
      0.40199999999999997,
      0.297,
      0.012000000000000002,
      -0.018000000000000002
    ],
    "clean": [
      0.40201283821186795,
      0.2969740454463964,
      0.01200641193628238,
      -0.017973140296761766
    ],
    "ols": [
      0.4020564499995597,
      0.29703602837509835,
      0.011402789628768227,
      -0.017789747055022877
    ],
    "robust": [
      0.402017188950542,
      0.29697482857746493,
      0.011959116969169334,
      -0.017983189836892236
    ],
    "rmseMM": [
      5.799856755223133,
      0.028647827082131438,
      0.29779814311242153,
      0.03269626815560181
    ],
    "exactError": 2.7769336489785436e-16,
    "fixedElbowRejected": true
  },
  "dynamic": {
    "training": 400,
    "validation": 200,
    "theta": [
      0.21600000000000003,
      0.024,
      0.56,
      0.12
    ],
    "estimate": [
      0.21679209811834496,
      0.023493065756255368,
      0.5601060392210937,
      0.11991762522557317
    ],
    "rmseNm": 0.0012351219428610896,
    "regError": 1.790180836524724e-15,
    "exactError": 5.662749647834299e-16,
    "staticRejected": true
  },
  "covariance": {
    "N": 30000,
    "pred": [
      [
        0.000001808893786896129,
        -0.000001110268928139388
      ],
      [
        -0.0000011102689281393883,
        0.0000013130105549173334
      ]
    ],
    "empirical": [
      [
        0.0000018038927130539182,
        -0.0000011122037015820399
      ],
      [
        -0.0000011122037015820399,
        0.0000013132084370057954
      ]
    ],
    "relativeError": 0.0020882059483435383
  },
  "rows": 360
}
```
