# UYM-006 / Bölüm 10 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. CSV aynı deneyin çıktısıdır.

```json
{
  "status": "PASS",
  "randomSets": 1000,
  "fourBarBranches": 2000,
  "metrics": {
    "fourClosure": 2.220446049250313e-16,
    "fourVelocity": 7.25669524470618e-11,
    "fourAcceleration": 2.629271245169207e-10,
    "fiveClosure": 2.582350176184633e-16,
    "fiveVelocity": 5.818223680620349e-11,
    "fivePower": 1.1102230246251565e-16,
    "deltaClosure": 1.6653345369377348e-16,
    "deltaFK": 2.4767088793141085e-16,
    "deltaVelocity": 6.667992547004786e-11,
    "stewartVelocity": 1.1888962037076567e-11,
    "stewartPower": 8.881784197001252e-16,
    "stewartFKLength": 6.840471837904317e-14,
    "stewartFKPosition": 3.8131583457317797e-14,
    "stewartFKRotation": 7.42045314083839e-14
  },
  "stewartLocalSolves": 200,
  "meanNewtonIterations": 3,
  "deltaSymmetricZ": [
    -0.25612496949731395,
    0.25612496949731395
  ],
  "csvRows": 361
}
```

1000 tohumlu set, 14 metrik; dört çubukta iki montaj dalı. Stewart 200 yakın başlangıçlı yerel Newton çözümü; global çözüm garantisi değildir. Toleranslar ivme 1e-6, hız 1e-7, Stewart poz/yönelim 1e-8, diğerleri 1e-9 (metrik kendi biriminde). Delta yönelim sabit eşdeğer kol modelidir. Gerçek mafsal limitleri, çarpışma, fiziksel rijitlik, PDF/biber ve bağımsız teknik/görsel kabul bekliyor.
