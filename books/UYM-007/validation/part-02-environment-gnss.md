# Bölüm 8–9 — Sayısal doğrulama

2026-12-09: environment_gnss_lab.py kaynak metni yerel Python/NumPy ortamında çalıştırıldı, bütün assert kontrolleri geçti.

- Alan vektörü: [24.86304738, 2.61321158, 43.30127019] mikrotesla, norm ve deklinasyon doğrulandı.
- Bilinen matris/ofset ile sentetik manyetik düzeltme geri dönüşü: PASS. Elipsoid parametre uydurması bu testin kapsamında değil.
- İzotermal barometrik ileri/ters dönüşüm: 111.02222742879623 m; 100 Pa değişim 8.328240977243892 m.
- Altı sentetik uyduyla üç iterasyonda GNSS çözümü: konum hatası 4.7514e-9 m (yalnız ideal sayısal veri), saat 74.9999999972 m, PDOP 2.3344876701, GDOP 2.6981026628.
- Tek doğrultulu geometri rütbe testi ve DOP özdeşliği: PASS.
- GPS L1 dalga boyu 0.190293672798 m; 100 ns eşdeğeri 29.9792458 m.

Komut: python3 books/UYM-007/simulations/environment_gnss_lab.py (NumPy gerekir).
Gerçek uydu verisi, atmosfer, RF takibi, RTK ambiguity resolution, saha testi ve fiziksel kalibrasyon bu laboratuvarda doğrulanmamıştır. LaTeX derlemesi ve görsel kabul ayrı açık işlerdir.
