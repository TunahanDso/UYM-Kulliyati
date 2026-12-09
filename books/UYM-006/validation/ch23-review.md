# Bölüm 23 doğrulama

V8 üzerinde ortak 2R geometrisi ve ideal nokta robotu. Geometrik sertifika sabit dairesel engel, doğrusal eklem segmenti ve şişirilmiş yarıçap içindir. CBF örnekleri ideal hız takibi, fiziksel frenleme ve gerçek robot güvenlik kabulü değildir. Hareketli engel QP yalnız anlık rastgele örneklerdir. Node dosya kabuğu, PDF, fiziksel ve bağımsız kabul bekliyor.

```json
{
  "status": "PASS",
  "sets": 1800,
  "checks": 3580,
  "gradError": 1.615383685975901e-10,
  "lipViolation": 0,
  "classes": {
    "safe": 1429,
    "collision": 370,
    "unknown": 1
  },
  "qpSets": 1500,
  "qpViolation": 1.6653345369377348e-15,
  "qpInfeasible": 54,
  "arm": {
    "raw": {
      "minGap": -0.07999999999999988,
      "minTcp": 0.41999999999999993,
      "first": 0.58,
      "q": 0.7
    },
    "filtered": {
      "minGap": 4.055276556780285e-7,
      "minTcp": 0.4428537165065493,
      "first": null,
      "q": -0.4115190584032924
    }
  },
  "point": {
    "direct": {
      "minGap": 1.629559506777234e-8,
      "finalError": 0.800000016295595,
      "done": null
    },
    "via": {
      "minGap": 0.049792164435983444,
      "finalError": 0.000795347679354625,
      "done": 4.75
    }
  },
  "sampled": {
    "initial": 0.1,
    "alpha": 4,
    "step": 0.3,
    "next": -0.019999999999999997
  },
  "rows": {
    "arm": 151,
    "point": 121
  }
}
```
