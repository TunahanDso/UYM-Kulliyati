# Kısım II — Enkoder ve IMU deneyleri

2026-12-09: sensor_lab.py kaynak metni yerel Python ortamında çalıştırıldı; tüm assert kontrolleri geçti.
Komut: python3 books/UYM-007/simulations/sensor_lab.py

- Quadrature ileri/geri yön ve geçersiz geçiş: başarılı.
- 16 bit sayaç ileri/geri taşma: başarılı.
- Açısal çözünürlük, kenar hızı: başarılı.
- Düz hareket, yerinde dönüş ve sabit eğrilik odometrisi: başarılı.
- MEMS düşük frekans yer değiştirmesi ve ENBW gürültü hesabı: başarılı.
- 10000 entegrasyon adımı, dt=1 ms; tilt biası 0,1 derece/s, 10 s: doğrusal yaklaşım 2,8526388515 m, sinüs tabanlı sayısal entegrasyon 2,8525954179 m. Fark yaklaşık 0,0434 mm.
- Beyaz gürültü, tohum 7007, 65536 örnek. Allan sapması (m=1,4,16,64): 0,9986425083; 0,5007913052; 0,2486300082; 0,1234676639. Kuramsal 1/karekök(m) değerleriyle yüzde 10 tolerans içinde. Sabit bias ekleme değişmezliği testi geçti.

Deneyler sentetik; mekanik montaj, EMC, fiziksel IMU kalibrasyonu ve saha kabulü yerine geçmez. LaTeX/biber derlemesi ve PDF görsel kabulü henüz yapılmadı. Bölümler 6–7 ilk taslak.
