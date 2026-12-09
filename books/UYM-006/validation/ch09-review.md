# UYM-006 / Bölüm 09 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 2000,
  "regularSixSamples": 2000,
  "metrics": {
    "svd2": 7.216449660063518e-16,
    "svdReconstruction": 1.9984014443252818e-15,
    "svdOrthogonal": 1.0019762797242038e-14,
    "yoshikawa": 8.326672684688674e-17,
    "rotationInvariance": 3.3306690738754696e-16,
    "forceDual": 1.539435245945242e-12,
    "ellipsoidMembership": 3.72080144472875e-12,
    "scaraDet": 6.938893903907228e-17,
    "sixDet": 6.938893903907228e-17,
    "sixSvdDet": 9.020562075079397e-17,
    "scalingPower": 2.220446049250313e-16
  },
  "ranks": {
    "regular": {
      "rank": 6,
      "minSigma": 0.10470422316402492,
      "absDet": 0.03494360826082649
    },
    "shoulder": {
      "rank": 5,
      "minSigma": 4.5073458305255726e-17,
      "absDet": 5.582447036685368e-18
    },
    "elbow": {
      "rank": 5,
      "minSigma": 1.9106343083783685e-17,
      "absDet": 1.759569159177802e-17
    },
    "wrist": {
      "rank": 5,
      "minSigma": 5.2819617761442514e-17,
      "absDet": 0
    },
    "combined": {
      "rank": 3,
      "minSigma": 1.4264086553941285e-33,
      "absDet": 0
    }
  },
  "optimalConditionDeg": 134.9008721559727,
  "optimalCondition": 1.0867995482326973,
  "maxManipulabilityDeg": 90,
  "workspaceSampleMin": 0.10000048558374784,
  "workspaceSampleMax": 0.6999999997464764,
  "selected": {
    "deg": 0.1,
    "sigmaMin": 0.0002750075148645749,
    "inverseNorm": 72.72528537937893,
    "dlsNorm": 0.00611076460606773,
    "scaledNorm": 1.08796759161862,
    "dlsError": 0.019998319493811766,
    "scaledError": 0.019700800736375767
  },
  "metricsRows": 181,
  "dampingRows": 181
}
```

2000 tohumlu set; 11 metrik. Eşik 1e-10; elipsoid ve kuvvet dualitesi için 1e-8. Rank eşiği 1e-9; 6R Jacobianı açısal satırlar için 1 rad/s, doğrusal satırlar için 1 m/s, eklem hızları için 1 rad/s referans ölçeğiyle yorumlanır. 181 ölçüt, 181 sönüm tarama noktası. İdeal anlık hız deneyidir; dinamik, fiziksel veya güvenlik kabulü değildir. PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
