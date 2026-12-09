# Bölüm 24 doğrulama

V8 üzerinde 2000 tohumlu yapısal set, sekiz metrik; ideal diferansiyel, Ackermann, omni ve Mecanum kinematiği. Odometri 20 s, takip 12 s; kalibrasyon sentetik ve gürültüsüz. Kayma senaryosu ayrı bitki; enkoder nominal model gerçek kaymayı gözlemlemez. Hız/ivme/tork güvenlik koruyucuları uygulanmadı. Node dosya kabuğu, PDF ve fiziksel kabul doğrulanmadı.

```json
{
  "status": "PASS",
  "sets": 2000,
  "metrics": {
    "diff": 6.661338147750939e-16,
    "composition": 4.965068306494546e-16,
    "ackermann": 1.1102230246251565e-16,
    "omni": 6.684427777288334e-16,
    "mecanum": 0,
    "power": 1.4210854715202004e-14,
    "mecanumResidual": 6.332226391259594e-14,
    "lyapunov": 6.938893903907228e-16
  },
  "geometry": {
    "r": 0.08,
    "B": 0.32,
    "L": 0.45,
    "W": 0.3,
    "k": 0.35,
    "R": 0.08,
    "rho": 0.22
  },
  "odometry": {
    "duration": 20,
    "ticks": 2048,
    "maxIdeal": 1.4217791915866692e-15,
    "maxEnc": 0.0001799955692875156,
    "maxMis": 0.7732181797185892,
    "finalTruth": [
      1.298872142568939,
      1.1568963853983925,
      6.8212990432810265
    ],
    "finalEncoder": [
      1.2989821500540395,
      1.156925808434364,
      6.820845573333477
    ],
    "finalMismatch": [
      0.6127167627611227,
      0.8063234282054182,
      6.845942959349151
    ],
    "finalMismatchError": 0.7705261861573787,
    "headingMismatch": 0.02464391606812466
  },
  "tracking": {
    "duration": 12,
    "rms": 0.07999118142687016,
    "peak": 0.19209372712298547,
    "peakWheel": 6.48322890226059,
    "finalError": 0.0028650067870108096,
    "finalHeading": 0.0051951602005502195
  },
  "calibration": {
    "radii": [
      0.07920000000000002,
      0.08159999999999998
    ],
    "base": 0.32499999999999984
  },
  "rows": {
    "odom": 201,
    "tracking": 121
  }
}
```
