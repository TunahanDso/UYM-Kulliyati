# UYM-006 / Bölüm 03 — doğrulama kaydı

2026-12-09. Deney fonksiyonu V8 ortamında çalıştırıldı; aynı fonksiyon kaynak metni Node.js deney dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyden elde edilmiştir.

```json
{
  "status": "PASS",
  "randomCases": 1500,
  "metrics": {
    "orthogonality": 1.5543122344752192e-15,
    "determinant": 1.3322676295501878e-15,
    "vectorNorm": 1.3322676295501878e-15,
    "rodriguesQuaternion": 1.1102230246251565e-15,
    "matrixRoundtrip": 1.4432899320127035e-15,
    "quaternionComposition": 1.887379141862766e-15,
    "transformRoundtrip": 2.499851492298633e-15,
    "transformComposition": 8.95090418262362e-16,
    "planar2R": 2.220446049250313e-16,
    "eulerRoundtrip": 2.220446049250313e-16,
    "slerpNorm": 3.3306690738754696e-16,
    "slerpEndpoint": 8.881784197001252e-16
  },
  "camera": [
    0.38,
    0.35,
    0.5
  ],
  "calibrationErrorMm": 4.363323129985823,
  "timeBoundMm": 14,
  "conditioningRows": 182
}
```

Tüm rastgele regresyon metrikleri için eşik 1e-10. Ek testler: sıfıra ve pi'ye yakın dönmeler, yansıma ve hatalı quaternion reddi, Euler tekilliği, SLERP işaret seçimi, kamera zinciri. İdeal model, fiziksel kalibrasyon testi değildir. LaTeX/biber, görsel ve bağımsız teknik kabul bekliyor; durum draft.
