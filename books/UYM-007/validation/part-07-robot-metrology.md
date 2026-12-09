# Bölüm 36–37 — Bütünleşik robot ve metroloji laboratuvarı

2026-12-09: integrated_robot_metrology_lab.py ile aynı sayısal kod yerel Python/NumPy ortamında OPENBLAS_NUM_THREADS=1 ile çalıştırıldı. Tohumlar 7036,7037. Tüm assertion kontrolleri geçti.

## Robot
500 bağımsız koşu, 600 adım, dt=.1 s; 200<=k<400 konum gözlemi kesintisi. Konum 1 Hz, dünya eksenleri hız gözlemi 10 Hz. Her yöntem için 300000 durum örneği, ancak zaman örnekleri bağımsız değildir.

| Mimari | Önce RMSE m | Kesinti RMSE m | Sonra RMSE m | Kesinti sonu sigma X m | %95 konum elipsi kapsamı | 4B NEES |
|---|---:|---:|---:|---:|---:|---:|
| Konum |0.55875942|4.89246751|0.58265486|6.3213931194292|0.948|3.95048349|
| Füzyon |0.28124938|0.25893244|0.22327328|0.22342114100787291|0.956|3.86985587|
| Hız |0.74534734|0.78697168|0.82184922|0.55457806518304|0.932|4.09234052|

## Metroloji
200000 sentetik bağımsız hata örneği, nominal 20 mm, ölçek .04 mm/px, u_scale=.00002, u_edge=.15 px, rho=.4, u_bias=.008 mm.
- Analitik u=0.014394443372357265 mm; deneysel u=0.014413027093082662 mm.
- U=0.02878888674471453 mm; deneysel kapsam .9544.
- 20.105 mm sabit sınır dışı gerçek genişlik, tolerans [19.9,20.1]: basit kabul .36368, korumalı kabul .00946, ret .04915, kararsız .94139.
- 25 tekrar, ortak ölçek ve bağımsız diğer bileşenler varsayımıyla analitik u=0.010212149626792589 mm.

Komut: python3 books/UYM-007/simulations/integrated_robot_metrology_lab.py.
Robot modeli doğrusal, bağımsız Gaussian dünya hızı ve konum gözlemidir; gerçek GNSS, enkoder, IMU, nonlinear sürüş ve bias doğrulaması değildir. Metroloji hata dağılımı sentetiktir; gerçek görüntü işleme, ölçüm izlenebilirliği, fiziksel referans ve genel üretim popülasyonu risk değerlendirmesi yapılmadı. Tek kesinti çizelgesi ve tek nominal genişlik hata modeli kullanıldı. Uzak kaynak ayrıca çalıştırılmadı. PDF derleme/görsel kabul ve ana dal entegrasyonu beklemektedir.
