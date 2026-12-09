# UYM-006 — Kitap planı

Önkoşullar: UYM-001–005. İleri navigasyon/SLAM UYM-036, ileri planlama UYM-037, ileri kontrol UYM-033 ve uygulama aileleri UYM-043–050'ye ayrılır. Bu cilt bunların geometrik, dinamik ve hareket temellerini kurar.

## Kısım 1 — Robotik Sistem Düşüncesi

1. Robotik Sistem Problemini Kurmak
2. Konfigürasyon Uzayı, Serbestlik Derecesi ve Kısıtlar
3. Koordinat Sistemleri ve Rijit Cisim Dönüşümleri
4. SO(3), SE(3), Üstel Haritalar ve Lie Cebirleri

## Kısım 2 — Kinematik ve Geometrik Modelleme

5. Seri Robotlarda İleri Kinematik
6. Denavit–Hartenberg ve Üstel Çarpım Yöntemleri
7. Ters Kinematik: Analitik ve Sayısal Çözümler
8. Diferansiyel Kinematik ve Jacobian
9. Tekillikler, Manipüle Edilebilirlik ve Çalışma Uzayı
10. Kapalı Zincir ve Paralel Robot Kinematiği

## Kısım 3 — Robot Dinamiği ve Fiziksel Etkileşim

11. Hız, İvme, Twist ve Wrench
12. Rijit Cisimlerin Ataleti ve Enerjisi
13. Lagrange Yöntemi ile Robot Dinamiği
14. Newton–Euler ve Özyinelemeli Dinamik Algoritmalar
15. Sürtünme, Esneklik, Dişli Boşluğu ve Aktüatör Dinamiği
16. Temas, Çarpışma ve Kısıtlı Dinamik

## Kısım 4 — Hareket Üretimi ve Kontrol

17. Yol ve Yörünge: Zaman Ölçekleme
18. Polinomlar, S-Eğrileri ve Jerk Sınırları
19. Görev Uzayı ve Eklem Uzayı Kontrolü
20. Hesaplanmış Tork ve Model Tabanlı Kontrol
21. Kuvvet, Empedans ve Admitans Kontrolü
22. Artıklık, Çok Amaçlı Optimizasyon ve Kısıtlı Kontrol
23. Çarpışma Önleme ve Güvenli Hareketin Temelleri

## Kısım 5 — Robot Aileleri ve Gerçek Zamanlı Uygulama

24. Tekerlekli Robotlar ve Nonholonomik Kinematik
25. Bacaklı Robotların Kinematik ve Dinamik Temelleri
26. Uçan ve Yüzen Robotlarda Altı Serbestlik Dereceli Hareket
27. Robot Yazılım Mimarisi, Model Sözleşmeleri ve Gerçek Zaman
28. Kalibrasyon, Parametre Tanılama ve Hata Bütçesi
29. Simülasyon, SIL, HIL ve Fiziksel Doğrulama

## Kısım 6 — Bütünleşik Robot Tasarım Vakası

30. İki Eklemli Robotik Manipülatörün Uçtan Uca Tasarımı
31. Altı Eksenli Manipülatöre Ölçekleme ve Mühendislik Kabulü

Ortak vaka: yatay/dikey düzlem ayrımı açıkça belirtilen, iki döner eklemli eğitim manipülatörü; kinematik, yük, dinamik, tahrik, kontrol, kalibrasyon ve kabul adım adım geliştirilecek. Altı eksene geçişte konvansiyonlar ve veri sözleşmeleri korunacak. Gerçek ürün güvenlik kabulü bu eğitim modelinden ayrı tutulur.
