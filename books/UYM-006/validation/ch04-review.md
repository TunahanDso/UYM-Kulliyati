# UYM-006 / Bölüm 04 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı fonksiyon kaynak metni Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyden elde edildi. Grafikte sıfır artıklar log ekseni için 1e-16 alt sınırına taşınır; ham değerler ayrı sütunlarda korunur.

```json
{
  "status": "PASS",
  "randomCases": 2000,
  "metrics": {
    "rotationRoundtrip": 1.3322676295501878e-15,
    "poseRoundtrip": 1.3322676295501878e-15,
    "jacobianInverse": 6.661338147750939e-16,
    "leftDerivative": 8.199595640334562e-10,
    "rightDerivative": 8.215503845526283e-10,
    "adjointComposition": 1.990676632095524e-15,
    "adjointInverse": 3.0947155648700327e-15,
    "expConjugacy": 2.1094237467877974e-15,
    "power": 2.6645352591003757e-15,
    "poe2R": 5.117875266520904e-16,
    "commutator": 0,
    "interpolationIncrement": 2.3314683517128287e-15
  },
  "integration": {
    "eulerOrthogonality": 0.07250642151351455,
    "expOrthogonality": 8.293945840415599e-14,
    "expReferenceError": 2.0650148258027912e-14
  },
  "endpointCases": 24,
  "integrationSteps": 1000,
  "csvRows": 101
}
```

2000 tohumlu örnek; 12 metrik. Diferansiyel metrikler merkezi fark ile ölçeklenmiş eleman farklarıdır, eşik 1e-8; diğer metrikler 1e-9. 24 uç durum, vida ekseni referans testi, 1000 integrasyon adımı. Fiziksel test değil; PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
