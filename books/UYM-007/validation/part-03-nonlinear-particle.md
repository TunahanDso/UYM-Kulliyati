# Bölüm 16–17 — Doğrusal olmayan kestirim ve parçacık deneyleri

2026-12-09. Yerel Python/NumPy/SciPy ortamında aşağıdaki laboratuvarın aynı hesap çekirdeği gerçekten çalıştırıldı. Bütün assertion kontrolleri geçti. Kaydedilen modül bu çekirdeği main() altında paketler; uzak depodaki dosya birebir ayrıca çalıştırılmadı.

| Kontrol | Gerçek sayısal sonuç |
|---|---|
| Menzil-yön Jacobianı, üç durum, merkezî fark | En büyük mutlak fark 1,7816065289721905e-10 |
| SO(3) tam sağ reset Jacobianı, düzeltme (0,2; -0,1; 0,3) rad | En büyük mutlak fark 4,5402903658953164e-11 |
| Kare dönüşümü için UT | Ortalama 1; varyans 2; çapraz kovaryans 0 |
| 160001 noktalı sayısal integral | İkinci moment 3,9773702972300695 m²; pozitif kip kütlesi 0,5000000000000003 |
| 20 koşu x 20000 başlangıç parçacığı, tohum 7017 | Ortalama ESS 1288,16350; pozitif kip kütlesi ortalama 0,496540412; minimum 0,461256079, maksimum 0,523783036 |
| Parçacık ikinci momenti | Ortalama 3,97516630 m²; min 3,96885639, max 3,98156635 |
| Systematic yeniden örnekleme | Ortalama 2069,45 farklı ata, min 2024, max 2145 |
| İkinci işaretli ölçüm | Tüm koşularda pozitif kip kütlesi >0,999; sayısal integral 0,9999999999998586 |

Komut: python3 books/UYM-007/simulations/nonlinear_particle_lab.py (NumPy, SciPy).
Deneyler sentetik ve sabit tohumludur. 400000 başlangıç parçacığı örneklenmiştir; bu sayı dinamik durum geçişi değildir. İki ölçüm ardışık statik durum üzerindedir; dinamik bootstrap filtre, tam EKF/UKF döngüsü, 15 boyutlu ESKF süreç Jacobianı, gerçek IMU, farklı parçacık sayıları ve zaman bütçesi henüz bu deneyle doğrulanmamıştır. Sayısal Jacobian sonuçları belirtilen test noktalarıyla sınırlıdır. LaTeX/biber derleme ve PDF görsel kabulü beklemektedir.
