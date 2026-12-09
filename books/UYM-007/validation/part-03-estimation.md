# Bölüm 13–15 — Kestirim laboratuvarı

2026-12-09: estimation_lab.py ile aynı kaynak metni yerel Python/NumPy ortamında çalıştırıldı; tüm assertion kontrolleri geçti.

- İki koşullu bağımsız pozitif gözlem sonrası engel olasılığı: 0,8804878048780488.
- Gauss sonsal ortalama 1,6 m, varyans 0,2 m²: PASS.
- Aykırı değerli veri: sıradan ortalama 3,2 m, Huber 2,037500000000001 m: PASS.
- Konum-hız Joseph güncellemesi, analitik örnek: PASS.
- Toplu/sıralı KF durum farkı: 0; bilgi filtresi durum farkı: 1,7763568394002505e-15. Kovaryans eşdeğerliği: PASS.
- Monte Carlo: 5000 bağımsız koşu, 100 adım/koşu, dt=0,1 s, tohum 7015. 500000 durum geçişi. Son adım NIS ortalaması 1,0104914605869681 (beklenen 1); NEES ortalaması 1,986639953336591 (beklenen 2). Her iki ortalama beş standart hata toleransı içinde.
- Her adımda pozitif kovaryans özdeğeri kontrolü geçti (son minimum 0,0236949694287285, kullanılan sayısal durum ölçeğinde).

Komut: python3 books/UYM-007/simulations/estimation_lab.py (NumPy).
Monte Carlo doğru doğrusal Gauss modeli, bağımsız koşular ve yalnız son adım istatistiklerini kapsar. Gerçek sensör verisi, aykırı veri altında Kalman tutarlılığı, korelasyonlu ölçümlerin filtre uygulaması, tam karekök güncelleme ve PDF derleme/görsel kabul bu deneyle doğrulanmamıştır.
