# UYM-006 / Bölüm 06 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı fonksiyonun çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 2000,
  "modelConfigurations": 6000,
  "metrics": {
    "classicPosition": 3.3782153020063144e-16,
    "classicRotation": 7.494005416219807e-16,
    "modifiedPosition": 3.3782153020063144e-16,
    "modifiedRotation": 7.494005416219807e-16,
    "spacePosition": 5.661474110111657e-16,
    "spaceRotation": 4.440892098500626e-16,
    "bodyPosition": 4.475452091311811e-16,
    "bodyRotation": 4.440892098500626e-16,
    "derivedPosition": 6.080941944488117e-16,
    "derivedRotation": 4.440892098500626e-16,
    "homeScrew": 1.068387954042656e-16,
    "homePose": 6.123233995736766e-17,
    "commonNormal": 9.566699561652819e-16
  },
  "negativeControls": {
    "missingToolDeg": 90,
    "scaraSignErrorMm": 240,
    "missingMdhEndMm": 299.99999999999994,
    "wrongMdhMinMm": 430.9415649038838,
    "wrongMdhMaxMm": 1619.3156013958796,
    "wrongMdhMaxOrientationDeg": 91.33754975746417
  },
  "csvRows": 181
}
```

2000 tohumlu örnek seti, her sette 2R/SCARA/6R olmak üzere 6000 model konfigürasyonu. 13 metrik, eşik 1e-10; konum metre, dönme matrisi eleman farkı boyutsuz. Ortak normal artıkları metre. Negatif testler yanlış MDH sırası, unutulan uç blok, takım yönelimi ve prizmatik işareti kapsar. Fiziksel test değil; PDF/biber, görsel ve bağımsız teknik kabul bekliyor.
