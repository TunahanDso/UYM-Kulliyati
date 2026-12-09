# Bölüm 25 doğrulama

V8 ortamında 2000 tohumlu set; iki eklemli düzlemsel bacak, dört nokta temasının normal kuvvetleri, sıfır centroidal moment için özel oransal yatay kuvvet dağıtımı, LIPM ve capture point. Fiziksel adım atma, yüzer taban tam dinamik kontrolü, sürtünmeli genel QP, darbe, aktüatör sınırları ve donanım doğrulanmadı. Node dosya katmanı ve PDF derlenmedi.

```json
{
  "status": "PASS",
  "sets": 2000,
  "metrics": {
    "ik": 1.4946834900704544e-16,
    "jacobian": 1.0806343994159036e-10,
    "power": 5.329070518200751e-15,
    "normalLoad": 3.1776437161565096e-14,
    "unilateral": 0,
    "centroidalMoment": 1.5388570723623973e-14,
    "friction": 0,
    "lipComposition": 1.3368855554576669e-15,
    "capture": 4.440892098500626e-16
  },
  "outsideRejected": 2000,
  "geometry": {
    "l1": 0.25,
    "l2": 0.25,
    "m": 12,
    "g": 9.81,
    "h": 0.35,
    "w": 5.294201680005346,
    "a": 0.28,
    "b": 0.18,
    "mu": 0.5
  },
  "capture": {
    "initial": [
      0,
      0.55
    ],
    "cp": 0.1038872398981681,
    "delay": 0.12,
    "cpDelayed": 0.19609716590226756,
    "final": {
      "fixed": [
        10.345794335143346,
        54.77548309156663
      ],
      "capture": [
        0.10336566145672776,
        0.0027613414609319875
      ],
      "delayed": [
        0.1949071795621462,
        0.006300027681056974
      ],
      "limited": [
        2.581107546676236,
        12.881060896412212
      ]
    }
  },
  "rows": {
    "capture": 201,
    "loads": 101
  }
}
```
