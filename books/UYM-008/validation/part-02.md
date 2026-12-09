# Kısım II — İlk taslak teknik doğrulama kaydı

Bölümler 6–11 ana TeX girişine dahil edildi. Bu kayıt yayın kabulü değildir.

## Bölüm 11: toparlanma bütçesi ve yetki dönemi
Commit öncesinde bağımsız JavaScript çalıştırması gerçekleştirildi.
- 15251 zaman/enerji bütçesi çifti: artımlı algoritma ile kapalı form referansının tüm sonuçları eşleşti.
- Çevrim sayısı 0–4 için bütçe dağılımı: 7474, 2497, 2206, 1850, 1224.
- 46 s / 9 Wh: 2 çevrim; 35 s / 7.1 Wh gerektirir. Üç çevrim 48 s / 9.3 Wh gerektirdiği için reddedilir.
- 50 s / 9.5 Wh: 3 çevrim.
- 128 kimlik/koşul bileşimi: referans yalnız 1 bileşimi kabul etti.
- Dünya sürümü denetimi kaldırılan mutant 2 bileşimi kabul etti: bir ek geçersiz kabul, yani karşı örnek bulundu.

## Kısım II izlenebilirliği
- [Bölüm 6 — Görev seçimi ve rezerv](ch06.md)
- [Bölüm 7 — Sonlu yürütücü](ch07.md)
- [Bölüm 8 — BT ve kaynak devri](ch08.md)
- [Bölüm 9 — Sembolik planlama](ch09.md)
- [Bölüm 10 — Karar riski](ch10.md)
- Bölüm 11 — Bu kayıt.

Python dosyası eşdeğer testleri içerir; doğrudan Python yürütmesi ve LaTeX derlemesi yapılmadı. Fiziksel geri çekilme, kaynak devri, atomik etkinleştirme, gerçek zaman sınırları ve saha koşulları doğrulanmadı. Kısım II tamamlanmış ilk taslaktır; yayın öncesi tam derleme, kaynakça ve görsel denetim, tüm laboratuvarların doğrudan çalıştırılması ve teknik/editoryal inceleme gereklidir.
