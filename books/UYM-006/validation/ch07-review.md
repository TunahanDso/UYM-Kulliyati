# UYM-006 / Bölüm 07 — doğrulama kaydı

Deney fonksiyonu V8 ortamında çalıştırıldı; aynı kaynak Node.js dosyasına aktarıldı. Node dosya yazma kabuğu ayrıca çalıştırılmadı. İlk deney sınırda kayan nokta nedeniyle dal birleştirme testinde başarısız oldu; kosinüsün ±1'e dört epsilon içinde yakınlığı için düzeltme uygulandı ve tüm deney yeniden çalıştırıldı. CSV aynı fonksiyonun çıktısıdır. Dört yöntem aynı 400 hedef/başlangıç çiftinde; 100 iterasyon, 0.5 rad adım sınırı, 1e-8 m başarı toleransı. Başarısız örnekler hata ortalamasına dahil. Genel 6R sayısal LM uygulanmadı; 6R kapalı form sınandı.

```json
{
  "status": "PASS",
  "analyticSets": 1500,
  "regularSixTargets": 1500,
  "sixCandidates": 12000,
  "metrics": {
    "twoR": 4.443059973708341e-16,
    "threeR": 2.021286199229721e-15,
    "scara": 2.021286199229721e-15,
    "sixPosition": 6.131407058289218e-16,
    "sixRotation": 7.164824289418448e-13
  },
  "numericPairs": 400,
  "tolerance": 1e-8,
  "iterationBudget": 100,
  "stats": {
    "newton": {
      "converged": 361,
      "stalled": 25,
      "max_iter": 14,
      "maxFinalError": 0.7961153871475874,
      "meanIterations": 13.7875,
      "meanFinalError": 0.04496238707507529
    },
    "pinv": {
      "converged": 361,
      "stalled": 25,
      "max_iter": 14,
      "maxFinalError": 0.7961153871475874,
      "meanIterations": 13.7875,
      "meanFinalError": 0.04496238707507531
    },
    "dls": {
      "converged": 394,
      "stalled": 0,
      "max_iter": 6,
      "maxFinalError": 0.00003414805473534255,
      "meanIterations": 16.3675,
      "meanFinalError": 2.0701250779905193e-7
    },
    "lm": {
      "converged": 400,
      "stalled": 0,
      "max_iter": 0,
      "maxFinalError": 9.564738812011891e-9,
      "meanIterations": 10.775,
      "meanFinalError": 8.595148759479982e-10
    }
  },
  "singular": {
    "newton": "stalled",
    "pinv": "stalled",
    "dls": "stalled",
    "lm": "stalled"
  },
  "restrictedStatus": "stalled",
  "curveStatuses": [
    "converged",
    "converged",
    "converged",
    "converged"
  ],
  "csvRows": 9
}
```

Fiziksel test değil; PDF/biber, görsel ve bağımsız teknik kabul bekliyor.

## 2026-12-09 yayın öncesi düzeltme

Eksen yakınlığı dalında önce 2R erişim kontrolü yapılıyor. .4 m aile, .8 m dış erişilemez, .05 m iç erişilemez negatif kontrolleri geçti. 1500 analitik set ve 400 sayısal çift tüm mevcut assert'lerle V8'de tekrar geçti; kayıtlı CSV içerik karşılaştırması eşleşti (uç boşluklar hariç). Eklem-limitli sürekli aile üretimi ve gerçek Node dosya katmanı hâlâ açık.
