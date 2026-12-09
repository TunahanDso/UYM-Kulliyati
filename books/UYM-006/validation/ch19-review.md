# Bölüm 19 — doğrulama

V8 ortamında ortak JSON ile 1500 rastgele yapısal test; üç kontrolör, bozuculu/bozucusuz örneklemeli simülasyon ve yarım fizik adımı karşılaştırması. Tork doygunluğu uygulanır; eklem hız/konum ve çarpışma koruyucuları uygulanmaz. Lyapunov testleri sürekli, doygunluksuz sabit hedef içindir. Kazançlar eğitim seçimi; eşit bant genişlikli optimizasyon değildir. Node dosya kabuğu, PDF, gerçek donanım ve bağımsız kabul doğrulanmadı.

```json
{
  "status": "PASS",
  "sets": 1500,
  "structural": {
    "lyapunov": 3.048322749776844e-8,
    "taskLyapunov": 3.186821206924151e-8,
    "virtual": 8.881784197001252e-16,
    "dlsResidual": 9.936979626012246e-15
  },
  "settings": {
    "kp": [
      14,
      7
    ],
    "kd": [
      3,
      1.2
    ],
    "ki": [
      8,
      4
    ],
    "lim": [
      8,
      2
    ],
    "dt": 0.001,
    "controlDt": 0.005,
    "T": 2.39,
    "duration": 5,
    "taskKp": 110,
    "taskKd": 24,
    "antiWindupTime": 0.15
  },
  "disturbed": {
    "jointPD": {
      "jointRms": 0.021429229768961125,
      "tcpRms": 0.011051569355934222,
      "finalJoint": 2.7966865457860984e-8,
      "finalTcp": 1.868312795177512e-8,
      "peakSpeed": [
        0.8835848187900847,
        0.6396766406458565
      ],
      "peakTorque": [
        6.284351954908002,
        1.3066156341184247
      ],
      "saturation": 0,
      "updates": 1000
    },
    "PID": {
      "jointRms": 0.022282751860836232,
      "tcpRms": 0.011635461917291857,
      "finalJoint": 0.0029125128134195166,
      "finalTcp": 0.0013230180384982801,
      "peakSpeed": [
        0.8873510478007067,
        0.648160348437504
      ],
      "peakTorque": [
        6.291724087918517,
        1.302124834105058
      ],
      "saturation": 0,
      "updates": 1000
    },
    "taskPD": {
      "jointRms": 0.061935281995795476,
      "tcpRms": 0.00841559698890484,
      "finalJoint": 2.605129184711561e-8,
      "finalTcp": 7.0725531976168295e-9,
      "peakSpeed": [
        0.9534392680525463,
        0.4800201288506215
      ],
      "peakTorque": [
        6.338246826544161,
        1.3006111128031155
      ],
      "saturation": 0,
      "updates": 1000
    }
  },
  "nominal": {
    "jointPD": {
      "jointRms": 0.01671063112125247,
      "tcpRms": 0.00913210481010486,
      "finalJoint": 1.8459242899478542e-8,
      "finalTcp": 1.2298521581815087e-8,
      "peakSpeed": [
        0.8448081617905592,
        0.6396766406458565
      ],
      "peakTorque": [
        6.249197324403032,
        1.2108041751952914
      ],
      "saturation": 0,
      "updates": 1000
    },
    "PID": {
      "jointRms": 0.01743158868725463,
      "tcpRms": 0.009522923150473069,
      "finalJoint": 0.0009276730891448678,
      "finalTcp": 0.0006139966288440685,
      "peakSpeed": [
        0.8507882394029292,
        0.648160348437504
      ],
      "peakTorque": [
        6.258755964544337,
        1.211694783849435
      ],
      "saturation": 0,
      "updates": 1000
    },
    "taskPD": {
      "jointRms": 0.03165911545651536,
      "tcpRms": 0.0036003097425550547,
      "finalJoint": 6.349970765145891e-9,
      "finalTcp": 1.7283364707218334e-9,
      "peakSpeed": [
        0.8379531069789451,
        0.4800201288506215
      ],
      "peakTorque": [
        6.2358886864312275,
        1.2098610313577356
      ],
      "saturation": 0,
      "updates": 1000
    }
  },
  "convergence": [
    1.4168569882489535e-15,
    8.375901635722002e-14,
    1.2085699723243771e-15
  ],
  "discrete": {
    "rhoAt10ms": 0.9699484522385713,
    "rhoAt400ms": 1.7486253353280445,
    "maxStableStep": 0.3333333333333333
  },
  "rows": 501
}
```
