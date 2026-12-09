# Bölüm 15 — doğrulama

Ortak 2R JSON ile V8 üzerinde çalıştırıldı. İlk geliştirme denemesinde JavaScript üs işareti sözdizimi hatası giderildi. 2000 tohumlu durum, anlık enerji türevi, yay türevi, ideal dişli güç eşitliği, sürtünme ve sönüm pozitif kayıp kontrolleri; üç adımda RK4, ideal bağıl rezonans periyodu. Sınırlar uygulanmadı; motor parametreleri varsayımsal. Node dosya kabuğu, PDF ve fiziksel ölçüm doğrulanmadı.

```json
{
  "status": "PASS",
  "randomSets": 2000,
  "metrics": {
    "energyPower": 2.343752114608577e-8,
    "springGradient": 6.459544010795071e-10,
    "gearPower": 2.220446049250313e-16,
    "frictionMinPower": 8.208959591764796e-7,
    "damperMinPower": 2.8523679426913087e-9
  },
  "model": {
    "N": 20,
    "Jm": 0.00002,
    "R": 1.2,
    "L": 0.003,
    "kt": 0.06,
    "ke": 0.06,
    "k": 80,
    "d": 0.08,
    "gap": 0.004,
    "bm": 0.02,
    "Fc": 0.025,
    "Fs": 0.045,
    "vs": 0.08,
    "eps": 0.005,
    "bl": 0.015
  },
  "reflectedInertia": 0.008,
  "resonance": {
    "omega": 115.47005383792515,
    "frequency": 18.37762984739307,
    "period": 0.05441398092702653,
    "measured": 0.05441398092844128
  },
  "simulation": {
    "dt": 0.0001,
    "duration": 1,
    "steps": 10000,
    "maxBalance": 1.48457414417269e-9,
    "peakI": 0.4998049445533809,
    "peakLoadSpeed": 0.6077007134194543,
    "peakDeflection": 0.01132986373463507,
    "endDifference": 1.7495750159366862e-9,
    "coarseDifference": 1.5905868627331667e-8,
    "finerDt": 0.00005
  },
  "electricalTimeConstant": 0.0025,
  "rows": {
    "motion": 201,
    "friction": 401,
    "gap": 201
  }
}
```
