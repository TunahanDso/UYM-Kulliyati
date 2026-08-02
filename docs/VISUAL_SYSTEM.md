# UYM Görsel ve Şekil Sistemi

UYM görselleri süs değil, teknik anlatımın taşıyıcısıdır.

## Öncelik sırası

1. **TikZ:** sistem şeması, blok diyagramı, fiziksel geometri, akış
2. **PGFPlots:** zaman cevabı, Bode, Nyquist, kutup-sıfır, hata ve duyarlılık grafikleri
3. **Python:** sayısal veri, karmaşık analiz ve yeniden üretilebilir deney grafikleri
4. **SVG/PDF:** dışarıda hazırlanmış vektörel teknik çizimler
5. **PNG/JPEG:** yalnız fotoğraf veya vektörel olarak üretilemeyen içerik

## Her bölüm için görsel envanteri

Bölüm gerektirdiği ölçüde şunları içermelidir:

- açılış sistem haritası
- fiziksel düzenek veya enerji akışı
- matematiksel/geometrik sezgi çizimi
- parametre değişiminin nicel grafiği
- doğru ve yanlış yaklaşım karşılaştırması
- bütünleşik örnek şeması
- gerekiyorsa zamanlama, yazılım görevi veya deney düzeneği

## Dosya kuralı

- Kaynak: `figures/tikz/fig-chXX-konu.tex`
- Grafik betiği: `simulations/python/chXX-konu.py`
- Üretilen veri: `simulations/data/chXX-konu.csv`
- Üretilen çıktı: `figures/generated/fig-chXX-konu.pdf`

Her şeklin kaynak dosyası, açıklayıcı başlığı, etiketi ve üretim yöntemi repoda bulunmalıdır.
