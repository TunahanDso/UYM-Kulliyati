# UYM-006 / Bölüm 13 — doğrulama kaydı

Deney fonksiyonu GitHub'dan okunan ortak JSON parametreleriyle V8 ortamında çalıştırıldı. Aynı kaynak Node.js dosyasına aktarıldı; Node dosya okuma/yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır. 2000 tohumlu örnek, 7 metrik; sonlu fark eşikleri 1e-7, cebirsel eşikler 1e-10. İdeal serbest ve zorlanmış deneylerde eklem/hız limitleri uygulanmadı. Son durum normu karışık SI bileşenlerin sayısal normudur. RK4 referansı analitik kesin çözüm değildir. Enerji grafiğinde sıfırlar 1e-15 J alt çizim sınırına taşınır.

```json
{
  "status": "PASS",
  "randomSets": 2000,
  "metrics": {
    "newton": 2.6737711109153337e-15,
    "roundtrip": 4.277342229041104e-14,
    "christoffel": 4.482497706348454e-12,
    "antisymmetry": 8.403250317812194e-12,
    "energyPower": 1.4865602082636542e-9,
    "potentialGradient": 1.8329473054764754e-10,
    "externalPower": 1.7763568394002505e-15
  },
  "refTau": [
    5.530080000000001,
    0.021600000000000074
  ],
  "freeDt": 0.01,
  "freeEnergyMax": [
    0.5029970570525037,
    0.02104049869400093,
    1.7800924911881566e-7
  ],
  "freePeakSpeed": [
    8.977065687863957,
    3.662576775562072,
    3.672266877185025
  ],
  "forcedDt": 0.005,
  "forcedBalanceMax": 1.4477909704435632e-9,
  "forcedFinalWork": -0.14027536437241814,
  "refDt": 0.000125,
  "convergence": [
    {
      "dt": 0.02,
      "errors": [
        18.297013753041014,
        0.0352504679626394,
        0.0007614668725601771
      ],
      "energy": [
        2.237346309214451,
        0.043125606184501564,
        0.00000488302121670614
      ]
    },
    {
      "dt": 0.01,
      "errors": [
        0.8030029505191385,
        0.019882612040949304,
        0.00004234501767741394
      ],
      "energy": [
        0.5029970570525037,
        0.02104049869400093,
        1.7800924911881566e-7
      ]
    },
    {
      "dt": 0.005,
      "errors": [
        1.0543703827589517,
        0.01265151613624905,
        0.000002472899522670072
      ],
      "energy": [
        0.1908802100861937,
        0.010384669882278708,
        7.36097849340922e-9
      ]
    },
    {
      "dt": 0.0025,
      "errors": [
        0.6230233981838519,
        0.00715072525356324,
        1.4899296634948008e-7
      ],
      "energy": [
        0.0852352338383584,
        0.005159319084401481,
        3.4281466554375584e-10
      ]
    },
    {
      "dt": 0.00125,
      "errors": [
        0.3157299183595609,
        0.00379418709107537,
        9.135449238398865e-9
      ],
      "energy": [
        0.040510752670462225,
        0.0025715810092981073,
        1.7781331962396507e-11
      ]
    }
  ],
  "observedOrders": [
    0.759023499713174,
    0.8231488074035657,
    4.052887491471112
  ],
  "pendulum": {
    "smallAnglePeriod": 1.035928379436524,
    "measuredPeriod": 1.035934854043429
  },
  "energyRows": 201,
  "convergenceRows": 5
}
```

Fiziksel test, gerçek zaman kabulü, PDF/biber ve bağımsız teknik/görsel kabul değildir.
