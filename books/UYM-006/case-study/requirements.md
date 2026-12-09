# Ortak vaka — 2R eğitim manipülatörü

Başlangıç varsayımları; fiziksel ölçüm değildir.

| ID | Gereksinim | Doğrulama |
|---|---|---|
| ROB-GEO-01 | L1=0,40 m, L2=0,30 m; rijit düzlemsel 2R | İleri kinematik ve sınır pozları |
| ROB-FRM-01 | Sağ elli taban; +x sağa, +y yukarı, +z düzlem dışına; pozitif açı CCW | Çerçeve testleri |
| ROB-TRK-01 | Hedef (0,45; 0,25) m; ideal simülasyon konum hatası hedefi 2 mm | IK ve izleme testi |
| ROB-LIM-01 | Eğitim eklem sınırları [-π,π], hız 1 rad/s | Sınır testi |
| ROB-DYN-01 | Bölüm 12 ideal model: m1=1,2 kg, m2=0,8 kg; yüksüz, homojen ince çubuklar; [parametre kaydı](dynamic-model.json) | Dinamik model ve ölçüm planı |
| ROB-SAFE-01 | Erişim güvenlik değildir; temas ve durdurma ayrı doğrulanır | Risk ve fiziksel test planı |

Dinamik parametreler eğitim varsayımıdır. Fiziksel ölçüm, rotor/sürtünme/esneklik ve yük kabulü ayrıca yapılacaktır.
