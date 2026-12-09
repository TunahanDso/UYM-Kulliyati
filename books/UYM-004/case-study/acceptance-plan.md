# Ortak servo — entegrasyon ve kabul planı

Durum: plan; tüm fiziksel aşamalar NOT RUN.
0 enerjisiz tasarım/PCB; 1 mantık güç/reset; 2 I/O/clock; 3 HIL ve kontrollü düşük enerji; 4 mekanik/yük; 5 üretim kabulü. Her geçişte önceki kanıt, test kimliği, fixture, geçerli PASS ve yetkili inceleme. Kimlik değişiminde kanıt yeniden değerlendirilir. Model bütün zinciri sıfırlar; gerçek etki analizi ayrı.
EMB-001–008: verification-matrix.md ve measurement-plan.md. Fiziksel inhibit, güç/reset, gerçek zaman, flash ve güven zinciri, yük ve duruş ayrı.
Konum: önerilen 25/150/275 mm, 2 yön, 10 tekrar, 2 yük, 2 sıcaklık = 240 kayıt; referans cihaz kalibrasyonu, fixture ve ham iz. 120 ms yerleşme başlangıcı öneri olarak planlanan hareket sonu; bant ve gözlem penceresi onay bekliyor. ±5 µm tekrarlanabilirlik hedefinin kesin istatistiksel tanımı açık; örnek ±5 µm doğruluk kapısı ayrı.
Üretim: seri no, revizyon, BOM/lot, imge hash, kalibrasyon ID, fixture/operatör, ham test, rework, yetkili serbest bırakma. Anahtarlar loglanmaz. Gerçek ürün ve standart uygunluğu iddiası yok.
