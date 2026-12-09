# Bölüm 16 — doğrulama

Ortak 2R JSON ile V8 ortamında çalıştırıldı. Normal Jacobian normu 0.03 altındaki örnekler dışlandı; sürtünmeli darbe için ayrıca iki satır determinantının mutlak değeri 0.015 üstü koşulu kullanıldı. KKT, Schur, tek normal tamamlayıcılık, sürtünmesiz restitüsyon, plastik tek temas sürtünmeli darbe ve iki normal SPD LCP testleri. Sonlu fark eşiği 1e-7, diğer artıklar 1e-8. Top düşme olayları analitik; ceza deneyi bağımsız sıfır yerçekimli sönümsüz skaler RK4. Çok temaslı sürtünmeli genel çözücü, Node dosya kabuğu, PDF ve fiziksel kabul doğrulanmadı.

```json
{
  "status": "PASS",
  "attemptedSets": 2000,
  "acceptedSets": 1992,
  "metrics": {
    "kktAgreement": 3.0120643251374653e-13,
    "constraintAcceleration": 3.490263633665336e-14,
    "dynamicResidual": 1.4273168140722167e-14,
    "jdotvFD": 2.789968256422526e-11,
    "normalComplementarity": 7.055301178429945e-13,
    "impulseMomentum": 4.440892098500626e-16,
    "restitution": 2.498001805406602e-16,
    "impactEnergy": 1.4432899320127035e-15,
    "frictionConeViolation": 0,
    "frictionNormalResidual": 4.751752898599938e-16,
    "frictionEnergyIncrease": 0,
    "frictionSlipSignViolation": 1.5938946566343667e-15,
    "multiComplementarity": 1.3124329856055792e-16
  },
  "active": 1307,
  "separated": 685,
  "stick": 405,
  "slide": 1435,
  "multiActive": 292,
  "ball": {
    "mass": 0.5,
    "height": 0.2,
    "e": 0.6,
    "events": [
      {
        "impact": 1,
        "time": 0.2019275109384609,
        "pre": -1.9809088823063015,
        "post": 1.1885453293837809,
        "loss": 0.6278400000000002
      },
      {
        "impact": 2,
        "time": 0.444240524064614,
        "pre": -1.1885453293837809,
        "post": 0.7131271976302686,
        "loss": 0.22602240000000004
      },
      {
        "impact": 3,
        "time": 0.5896283319403058,
        "pre": -0.7131271976302686,
        "post": 0.4278763185781611,
        "loss": 0.08136806400000002
      },
      {
        "impact": 4,
        "time": 0.676861016665721,
        "pre": -0.4278763185781611,
        "post": 0.25672579114689664,
        "loss": 0.029292503040000004
      }
    ]
  },
  "penalty": {
    "mass": 0.5,
    "kp": 2000,
    "vin": 0.4,
    "contactDuration": 0.04967294132898051,
    "peakPenetration": 0.006324555320336738,
    "peakForce": 12.649110640673475,
    "maxEnergyError": 5.759281940243e-16,
    "exitVelocity": -0.3999999999999972,
    "dt": 0.00004967294132898051
  },
  "csvRows": {
    "restitution": 101,
    "penalty": 201
  }
}
```
