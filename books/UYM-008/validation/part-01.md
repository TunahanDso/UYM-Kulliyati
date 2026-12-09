# Kısım I — İlk taslak bütünlük kaydı

Bölümler 1–5 kitap giriş noktasına dahil edildi. Bu kayıt editoryal veya yayın kabulü değildir.

## Bölüm 5: ortak grafik deneyi
Bağımsız JavaScript yürütmesi commit öncesinde gerçekten yapıldı. Beklenen dört senaryo, uygulanan kenarların geçerliliği, çözüm bulunamaması ve altı plan sözleşmesi kontrolü geçti.

| Mimari | Yol | Ret | Adım | Hedef |
|---|---|---:|---:|---|
| reactive | S-A-S-A-S-A-S-A-S-A-S-A-S (12 m) | 0 | 12 | Hayır |
| deliberative | S-A (1 m) | 1 | 2 | Hayır |
| hybrid | S-A-S-B-C-D-G (6 m) | 1 | 7 | Evet |
| oracle | S-B-C-D-G (4 m) | 0 | 4 | Evet |

Python betiği aynı beklenen sonuçları sınar. Python dosyası doğrudan çalıştırılmadı; LaTeX derlemesi, gerçek zaman ve fiziksel güvenlik testi açık.

## Kısım I izlenebilirlik
- Bölüm 1: [fiziksel duruş zarfı](ch01.md)
- Bölüm 2: [ODD ve tehlike kaydı](ch02.md)
- Bölüm 3: [karar teorisi ve bilgi değeri](ch03.md)
- Bölüm 4: [zamanlama ve veri yaşı](ch04.md)
- Bölüm 5: komut yetkisi, plan sözleşmesi ve mimari karşılaştırma (bu kayıt)

Yayın öncesinde tüm Python betiklerinin doğrudan yürütülmesi, ortak LaTeX sınıfıyla derleme, kaynakça ve çapraz referans kontrolü, grafiklerin görsel incelemesi ve bağımsız teknik/editoryal denetim gerekir. Bölüm sayısına dayalı ilerleme kalite kabulü değildir.
