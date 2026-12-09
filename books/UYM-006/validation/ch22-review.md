# Bölüm 22 doğrulama

V8 ortamında ortak 2R JSON ve 0.15 m üçüncü ideal bağlantı ile 3R kinematik deney. Kutu QP 27 etkin küme, 2R ivme QP en fazla iki bağımsız etkin satır taraması; tam görev fizibil değilse ağırlıklı QP geri dönüşü. Genel HQP, gerçek zaman, fiziksel güvenlik ve çarpışma kabulü değildir. Node dosya katmanı ve PDF derlenmedi.

```json
{
  "status": "PASS",
  "attempted": 1800,
  "accepted": 1799,
  "exact": 950,
  "infeasible": 849,
  "clipSuboptimal": 1179,
  "accCases": 1799,
  "metrics": {
    "jacobian": 9.381749907891347e-11,
    "nullTask": 2.5673907444456745e-16,
    "strictTask": 2.809215289030219e-15,
    "strictBounds": 2.220446049250313e-16,
    "boxBounds": 0,
    "boxKKT": 1.249000902703301e-16,
    "boxVsClip": 0,
    "accelFeas": 0,
    "accelKKT": 0
  },
  "tracking": {
    "clip": {
      "rms": 0.006511445802088107,
      "peak": 0.012659673193554417,
      "final": 0.0026238554448150876,
      "q": [
        0.008051982421252886,
        1.1167799681662247,
        0.4873868358258432
      ],
      "postureNorm": 1.2185270860570123,
      "fallback": 0,
      "violation": 0,
      "taskResidual": 0.05584322270803837
    },
    "weighted": {
      "rms": 0.0036394483854590444,
      "peak": 0.0057155436680528336,
      "final": 0.0026235993999411213,
      "q": [
        0.008034240019736842,
        1.1168528282135104,
        0.48723804932903364
      ],
      "postureNorm": 1.2185342447445513,
      "fallback": 0,
      "violation": 0,
      "taskResidual": 0.02732116378528332
    },
    "priority": {
      "rms": 0.00010383732603453931,
      "peak": 0.00020243969359353547,
      "final": 0.0000010703299245568006,
      "q": [
        0.002599655787368984,
        1.1267012666674419,
        0.48857643197782114
      ],
      "postureNorm": 1.2280754994724101,
      "fallback": 0,
      "violation": 0,
      "taskResidual": 2.0122792321330962e-16
    }
  },
  "start": [
    0.7011273095731249,
    0.30210862814113426
  ],
  "target": [
    0.5211273095731248,
    0.42210862814113426
  ],
  "rows": 201
}
```
