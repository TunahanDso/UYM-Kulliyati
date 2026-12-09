# DK-32-01 — Görev hızları

- Temel sürüm: v1 (eğitim modeli).
- Alternatif A: nominal 0,58/0,98 m/s. En kötü 6280,193 s ve 126,0268 Wh; ret.
- Alternatif B: 0,50/1,40 m/s. En kötü 2435,897 s, 80,5237 Wh, 3,6958 A ve minimum 41,3348 V; sentetik aday.
- Gerekçe: B, 32 senaryo için dört sayısal sınırı sağlar.
- Enerji marjı: 4,4763 Wh. Gerçek manevra ve model hatası bilinmiyor.
- Kanıt: ch32-design-audit.py ve betikle üretilen ch32-trade.csv.
- Açık risk: gerçek akıntı, pervane haritası, SOC, termal ve dinamik kontrol, tek aktüatör kaybı.
- Yeniden açılma koşulu: gereksinim, model, araç, batarya veya ortam değişimi.
- Karar sahibi/onay: gerçek proje için atanacak; bağımsız inceleme bekliyor.
- Ürün veya görev izni: YOK.

## Yeni karar şablonu
Kimlik / tarih / temel sürüm / üst gereksinim / alternatifler / katı kısıtlar / performans ölçütleri / belirsizlik / kanıt / marj / reddedilen seçenek / risk / sahibi / onay / yeniden açılma koşulu.
