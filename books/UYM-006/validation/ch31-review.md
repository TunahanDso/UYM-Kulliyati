# Bölüm 31 doğrulama

V8 üzerinde 500 tohumlu yapısal set, altı metrik; 7001 referans çevrim durumu. Dünya Newton–Euler ve bağımsız COM Jacobian kütle/enerji hesabı. Konservatif tork sertifikası ideal referans ve belirtilen model içindir; fiziksel kapasite, kapalı çevrim, çarpışma, motor/termal, Node dosya katmanı ve PDF doğrulanmadı. Aday kapasiteyi aşan üst sınır tek başına fizibil olmama ispatı değildir.

```json
{
  "status": "PASS",
  "sets": 500,
  "metrics": {
    "jacobian": 1.8210027167509348e-10,
    "determinant": 7.632783294297951e-17,
    "mass": 6.886211811239004e-15,
    "gravity": 3.3097942292605043e-9,
    "energy": 3.390799641067588e-9,
    "wristNull": 1.9232756431252217e-16
  },
  "model": {
    "offsets": [
      [
        0,
        0,
        0.25
      ],
      [
        0,
        0,
        0
      ],
      [
        0.4,
        0,
        0
      ],
      [
        0.3,
        0,
        0
      ],
      [
        0,
        0,
        0
      ],
      [
        0,
        0,
        0
      ]
    ],
    "axes": [
      [
        0,
        0,
        1
      ],
      [
        0,
        1,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        1,
        0,
        0
      ],
      [
        0,
        1,
        0
      ],
      [
        1,
        0,
        0
      ]
    ],
    "mass": [
      1.4,
      1.2,
      0.8,
      0.3,
      0.25,
      0.2
    ],
    "com": [
      [
        0,
        0,
        0.1
      ],
      [
        0.2,
        0,
        0
      ],
      [
        0.15,
        0,
        0
      ],
      [
        0.02,
        0,
        0
      ],
      [
        0,
        0.01,
        0
      ],
      [
        0.05,
        0,
        0
      ]
    ],
    "ic": [
      [
        0.004,
        0.005,
        0.006
      ],
      [
        0.002,
        0.0025,
        0.003
      ],
      [
        0.0013333333333333333,
        0.0016666666666666668,
        0.002
      ],
      [
        0.001,
        0.00125,
        0.0015
      ],
      [
        0.0008,
        0.001,
        0.0012000000000000001
      ],
      [
        0.0006666666666666666,
        0.0008333333333333334,
        0.001
      ]
    ],
    "g": [
      0,
      -9.81,
      0
    ],
    "tool": [
      0.1,
      0,
      0
    ],
    "payload": 0.15,
    "rotor": [
      0.008,
      0.008,
      0.005,
      0.002,
      0.002,
      0.001
    ],
    "cap": [
      20,
      8,
      5,
      2,
      2,
      1
    ],
    "qa": [
      0.2,
      -0.4,
      0.7,
      0.3,
      0.8,
      -0.2
    ],
    "qb": [
      0.6,
      -0.8,
      1.1,
      -0.2,
      0.45,
      0.5
    ],
    "T": 3
  },
  "startTCP": [
    0.6831401948155676,
    0.16010986489519402,
    0.23105140278763264
  ],
  "endTCP": [
    0.5320283928537289,
    0.3535100039650721,
    0.3809508086863004
  ],
  "vmax": [
    0.24999999999999997,
    0.25,
    0.25000000000000006,
    0.3125,
    0.21875000000000003,
    0.4375
  ],
  "amax": [
    0.25660011963983365,
    0.2566001196398337,
    0.2566001196398338,
    0.32075014954979214,
    0.22452510468485454,
    0.44905020936970896
  ],
  "peak": [
    11.991526111754846,
    2.965509660340101,
    0.7440973143842686,
    0.16305928428591512,
    0.12986783723577447,
    0.00044525790863059336
  ],
  "rms": [
    10.342899782390921,
    1.9066463222322905,
    0.5398795898522846,
    0.1329350494884059,
    0.08282408113790145,
    0.0002924381099780902
  ],
  "maxV": [
    0.24999999999999997,
    0.25,
    0.2500000000000001,
    0.3125,
    0.21875000000000003,
    0.4375
  ],
  "bound": [
    15.521750443923652,
    14.141968441530857,
    4.542927726271943,
    0.3821164911784313,
    0.31406776241965484,
    0.2831537686991342
  ],
  "reserveCapacity": [
    19.402188054904563,
    17.67746055191357,
    5.678659657839928,
    0.47764561397303906,
    0.39258470302456855,
    0.35394221087391775
  ],
  "sampleCapacityPass": [
    true,
    true,
    true,
    true,
    true,
    true
  ],
  "certificateCapacityPass": [
    true,
    false,
    true,
    true,
    true,
    true
  ],
  "detLower": 0.0190079440662808,
  "minDet": 0.026295489843102277,
  "rows": 351
}
```

## Yayın öncesi model sözleşmesi düzeltmesi

Kod artık `case-study/six-axis-design.json` dosyasını okur. Model kimliği, SI, eksen/geometri ve özel referans yolunun sertifika kapsamı, sonlu pozitif kütle/rotor/kapasite ve merkezî atalet üçgen koşulları denetlenir. Atalet normu için diyagonalin maksimumu kullanılır. V8 tekrarında 500 set ve 7001 durum, altı metrik aynı kaldı; 351 CSV satırı kayıtla eşleşti (uç boşluklar hariç). Beş negatif giriş (yanlış kimlik, eksen, süre, negatif kütle, geçersiz atalet) reddedildi. Gerçek Node dosya sistemi ve fiziksel doğrulama açık.
