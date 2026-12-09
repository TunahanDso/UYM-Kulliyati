# UYM-006 / Bölüm 02 — doğrulama kaydı

2026-12-09. Aynı `experiment` fonksiyonu JavaScript V8 ortamında çalıştırıldı; Node.js dosyasına aynı fonksiyonun kaynak metni aktarıldı. Node'a özgü dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı fonksiyonun çıktısı olarak depoya işlendi.

```json
{
  "status": "PASS",
  "fourbarCases": 1000,
  "lipschitzCases": 1000,
  "maxClosure": 5.551115123125783e-17,
  "maxVelocity": 0,
  "maxFD": 1.0658479654424013e-10,
  "maxLipschitzExcess": 0,
  "tcp": 0.3837722339831621,
  "linkClearance": -0.05999999999999994,
  "clear": {
    "minimum": 0.17158591777029814,
    "bound": 0.00640625,
    "state": "clear-in-ideal-model"
  },
  "collision": {
    "minimum": -0.059051142810151225,
    "bound": 0.006015625,
    "state": "collision"
  },
  "unknown": {
    "minimum": 0.08553615633514028,
    "bound": 0.385,
    "state": "unknown"
  },
  "csvRows": 5329
}
```

Eşikler: kapanma ve hız artığı 1e-12, merkezi fark Jacobian eleman farkı 1e-8. İdeal sıfır kalınlıklı çubuk ve durağan dairesel engel modeli. PDF derlemesi, görsel ve bağımsız teknik inceleme bekliyor; fiziksel test yok. Bölüm draft kalır.
