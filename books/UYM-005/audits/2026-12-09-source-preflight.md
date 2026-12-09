# UYM-005 — Kaynak ön denetimi, 2026-12-09

Önceki sayısal regresyon temeli: 186553b741de7612f7748e991f8586d19c6c414d (32/32 betik PASS, kaynak blob kimlikleri eşleştirildi). Bu aşamada simülasyon betikleri değiştirilmedi.

## Doğrudan depo kaynaklarıyla yapılan tarama

- main.tex içindeki 32 bölüm girişinin tamamı bağlantı üzerinden okunabildi.
- Bölüm dosyalarında açık begin/end ortamlarının yığın eşleşmesinde hata görülmedi (yorumlar çıkarılarak yapılan ikinci tarama dahil).
- references.bib içinde 101 giriş anahtarı; yinelenen anahtar yok. Bölümlerde taranan doğrudan cite anahtarlarının tamamı bu listede bulundu. Bu, kaynakların bibliyografik gerçekliği veya iddiaları desteklediği anlamına gelmez.
- Bölüm kaynaklarında 42 benzersiz label ve üç açık ref/eqref/pageref/autoref/cref/Cref kullanımı tarandı; üç hedef tanımlı. Yeni sözlükte bir ek açık referans chap:clarke-park etiketine bağlandı. Metin içindeki elle yazılmış bölüm numaraları ve şekil dosyalarının iç etiketleri tam olarak denetlenmedi.
- Bölüm kaynaklarında 139 teknik şekil input çağrısı sayıldı. Her şeklin varlığı, tüm içeriği ve PDF görünümü bu aşamada doğrulanmadı.
- Regresyon JSON kaydıyla seçilmiş deney tabloları ve sonuçlar karşılaştırıldı; bütün basılı nicelikler ve türetimler için eksiksiz akademik denetim iddiası yoktur.

## Yapılan düzenlemeler

1. Bölüm 15: H atalet sabiti alıştırmasında 2 MW baz yerine 2 MVA görünür güç bazı. 6 MJ sonucu korunur.
2. Bölüm 5: iki yonga sıcaklığı sütununun birimi derece Celsius olarak açık yazıldı.
3. Bölüm 17: ilk şüphe ham CSV başlığı ve kodla giderildi; i=1,027027 A, v=1,243243 m/s. Metin ve tablo doğru, değişiklik gerekmedi.
4. frontmatter/symbols.tex: temel sembol, SI birimi, RMS/tepe, dq güç ölçeği, rotor elektriksel hız, enerji işareti ve kısaltma sözlüğü; main.tex'e eklendi.
5. tools/check-source.py: sabit isimli input/include grafiği, dosya varlığı, ortam eşleşmesi, tekrar eden label/bib anahtarı, tanımsız atıf ve 32 bölüm sayısı için statik ön denetim. Yerel yapay fikstürde bir pozitif ve altı olumsuz test (tanımsız cite, tanımsız ref, çift label, kapanmamış ortam, eksik input, döngüsel input) başarılı. Depodaki betik yerel test edilen blob ile eşleşti: 221d0fc86d366a34217e21f5b6b757823a76c59c.

Repo kökünden yeniden üretim:

```sh
cd books/UYM-005
python tools/check-source.py
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
```

Statik araç TeX makrolarını genişletmez, dinamik input çözmez, ortak stil dosyalarını derlemez ve bibliyografik doğruluk testi yapmaz. Tam depo klonu bu ortamda mevcut olmadığından araç bütün gerçek kaynak ağacına karşı henüz çalıştırılmadı. Tam LaTeX derlemesi, şekil ve sayfa incelemesi, kapsamlı kaynak doğrulaması, formül denetimi ve bağımsız editoryal kabul bekliyor. Ana dala birleştirme yapılmadı.
