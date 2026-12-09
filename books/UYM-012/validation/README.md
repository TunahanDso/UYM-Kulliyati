# Doğrulama kaydı

- Bölüm 1: örnekler varsayımsal; fiziksel deney veya sertifikasyon iddiası yok.
- Python sayım, maliyet ve sıfır başarısızlık hesapları için doğrulama betiği mevcut.
- LaTeX derleme, görsel taşma kontrolü ve bağımsız teknik inceleme bekliyor.
- Bölüm 2: hareket profili, tork, hata bütçesi ve kapasite hesapları için Python betiği ve öneri durumunda CSV gereksinim matrisi eklendi. Fiziksel test yok.
- Bölüm 3: TRL/MRL öğretim değerlendirmesi, karar kapısı matrisi, risk azaltma, bilgi değeri ve kapasite hesapları eklendi. Sentetik örneklerdir.
- Bölüm 4: ürün ailesi, mantıksal varyant kuralları, arayüz kayıtları, fiziksel ölçekleme ve maliyet modelleri eklendi. Euler yükü ve dikey eksen torku bağımsız Python hesabıyla kontrol edildi; gerçek ürün onayı değildir.
- Bölüm 5: DFM/DFA, frezeleme, takım sehimi, montaj grafiği ve proses maliyet analizi. Dört şekil ve iki CSV kaydı eklendi.
- Bölüm 6: geometrik toleranslar, geçmeler, kovaryans, Monte Carlo, tolerans tahsisi ve ölçüm belirsizliği. Beş şekil ve iki CSV kaydı eklendi.
- Bölüm 7: malzeme indisleri, braket taraması, yorulma, yüzey ve yaşam döngüsü maliyeti. Dört şekil ve iki CSV kaydı eklendi.
- Bölüm 8: PCB/PCBA, güç ve sinyal bütünlüğü, termal model, SMT/THT, test kapsaması, üretim verimi ve elektromekanik tolerans. Altı şekil ve iki CSV kaydı eklendi.
- Bölüm 9: kablo gerilim düşümü, EMC, IP koruması, conta toleransları, basınç ve yoğuşma, termal direnç ağı. Beş şekil ve iki CSV kaydı eklendi.
- Bölüm 10: gömülü yazılım mimarisi, gerçek zamanlı yanıt süresi, flash/RAM bütçesi, güvenli güncelleme ve soyut kurtarma modeli. Beş şekil ve iki CSV kaydı eklendi.
- Bölüm 11: BOM grafiği, MRP, maliyet ve as-built sorguları. Beş şekil, üç CSV ve bir Python uygulaması eklendi.
- Kitap planı: 28 bölüm; mevcut kaynak: 11 bölüm. Önizleme hazır olarak işaretlenmemiştir.

## Bölüm 2 — bağımsız sayısal kontrol (2026-12-09)

Python ile ayrı hesap: üçgen/trapez profil ve eşik, 48/56 N kuvvet, 0,08007/0,11269 N m toplam tork, korelasyonlu varyanslar, 567/635,04 iyi ürün/saat, 1,684923 s azami eksen süresi, 0,9212018 gerekli kullanılabilirlik. Kontroller geçti. Depodaki betiğin birebir çalıştırılması ve LaTeX derlemesi henüz doğrulanmadı.

## Bölüm 3 — bağımsız sayısal kontrol (2026-12-09)

Python ile ayrı hesaplar çalıştırıldı: risk maliyetleri 105000/84000 PB; EVPI 78000 PB, EVSI 49800 PB, net EVSI 29800 PB; Bayes art olasılıkları 0,913043/0,225806; sıfır başarısızlık örnek sayıları 299/149; kapasite 319,6/354,018 iyi ürün/vardiya; darboğaz hedefi 65,7463 s. Tüm bağımsız assertion kontrolleri geçti. Depodaki betiğin birebir yürütülmesi ve LaTeX derlemesi ayrıca bekliyor.

## Bölüm 5 — sayısal kontrol

Yerel Python betiği başarıyla çalıştı: 4774,648 dev/dak, 763,944 mm/dak ilerleme, 28,274 s ideal kesme, 7,639 cm³/dak kaldırma, 0,101859 kW net kesme gücü; 1,527887/12,22310 mikrometre sehim; DFA 0,053571/0,125; kritik yol 64 s; başabaş 2349,446254 iyi ürün, alıştırma 2668,936170 iyi ürün. Girdiler sentetiktir. LaTeX derlemesi ve fiziksel doğrulama henüz yapılmadı.

## Bölüm 6 — sayısal kontrol (2026-12-09)

Yerel Python çalıştırması başarılı. Git blob eşleşmesi: doğrulandı. Her model için 200000 örnek: bağımsız normal ortalama 0,2999984 mm, std 0,0372586 mm, uygunluk 0,99996; korelasyonlu normal ortalama 0,3000003 mm, std 0,0292319 mm, uygunluk 1,0; bağımsız düzgün model ortalama 0,2997588 mm, std 0,0645260 mm, uygunluk 0,98873. Analitik bağımsız normal uygunluk 0,9999430059. Kabul bandı 0,1607857931--0,4392142069 mm. Tüm assertion kontrolleri geçti. Sentetik modeller; gerçek üretim verisi veya uygunluk onayı değildir. Standartların resmî katalog açıklamaları kullanıldı, normatif tam metin incelemesi ve LaTeX derlemesi bekliyor.

## Bölüm 7 — bağımsız sayısal kontrol

Yerel Python ile üç adayın rijitlik ve dayanım boyutları hesaplandı; S/A/T için gerekli kenarlar 17,72664/23,41364/20,65166 mm ve kütleler 0,296008/0,177616/0,226723 kg. Üçü de 30 mm zarf içinde; rijitlik etkin kısıt. K_I=9,416385 MPa sqrt(m), iskonto edilmiş maliyetler 266,684329/274,605560 PB. Bunlar sentetik girdilerle bağımsız hesap kontrolüdür. Depodaki betiğin birebir çalıştırılması ve LaTeX derlemesi henüz doğrulanmadı.

## Bölüm 8 — sayısal doğrulama (2026-12-09)

Yerel Python betiği tüm assertion kontrollerinden geçti. Git blob eşleşmesi: doğrulandı (7459c311c52ea3d592afa9011c62e64737d63120). Bakır yol 24,57143 mOhm, 49,14286 mV, 98,28571 mW; via 1,167985 mOhm; PDN 62,36364 mV; termal 60 s 78,72539 C; 800 fırsatta 50 ppm/10 ppm için verim 0,9607884783/0,9920318752; kabul sonrası kusur olasılığı 0,001029654; iyi kart maliyeti 449,74619 PB; 99,5% hedef için 6,26566 ppm; muhafaza minimum boşluğu 0,45 mm. Sentetik modeldir. IPC kamuya açık kapsam bilgileri kullanıldı; normatif tam metin, fiziksel doğrulama ve LaTeX derleme bekliyor.

## Bölüm 9 — sayısal doğrulama (2026-12-09)

Yerel Python çalıştırması tüm assertion kontrollerinden geçti. Git blob eşleşmesi: doğrulandı (bb3af3f336063228b9cbd0bede5aa9bdf4ec42b9). Kablo 0,75 mm² için 0,660085 V ve 2,640340 W; minimum kesit 0,952046 mm² (yalnız gerilim bütçesi); nominal/minimum/maksimum sıkışma %21,6667/%16,0959/%26,9481; nominal/en kötü/öneri en kötü doluluk %79,1555/%89,4967/%82,7845; minimum kanal genişliği 3,895739 mm; ideal gaz basınç farkı 13825,6865 Pa, kapak kuvveti 414,7706 N; çiy noktası 23,92722 C; gövde/jonksiyon 54,28571/72,28571 C; ideal debi 3,58209 m³/saat. Girdiler sentetiktir. IEC ve NASA kamuya açık kapsam bilgileri ile Parker el kitabı tanıtımı kullanılmıştır; normatif tam metin kontrolü, fiziksel testler ve LaTeX derlemesi bekliyor.

## Bölüm 10 — sayısal ve soyut durum doğrulaması (2026-12-09)

Yerel Python betiği çalıştırıldı; assertion kontrolleri geçti. Git blob eşleşmesi: doğrulandı (806e7ce3339231aa9e494a6f5cd24ea3ce40a63d). CPU kullanım 0,58; yanıt süreleri 0,26/0,56/1,43/2,71 ms; flash marj 72 KiB ve RAM marj 56 KiB; ideal flash ömrü 1777,7778 gün; güncelleme 67,7056 s; bağımsız filo riski 0,6323046. Soyut güncelleme modelinde 22 sayılan kontrol başarılı. Model gerçek imza doğrulaması, flash atomikliği, güvenlik epoch'u veya donanım güvenliği kanıtı değildir. HIL, gerçek güç kesintisi testi ve LaTeX derlemesi bekliyor.

## Bölüm 11 — yerel Python doğrulaması (2026-12-09)

Yerel betik bütün assertion kontrollerinden geçti. GitHub betiği ile yerel Git blob eşleşmesi: doğrulandı. Ortak F 11 adet/eksen; 100 eksen ve 20 yedek F için 1120; çevrim, bilinmeyen öğe, sıfır miktar, yanlış birim reddedildi. Binom hizmet olasılığı 105 başlangıçta 0,7558616021; yüzde 95 hedefi için en az 108 başlangıç, olasılık 0,9704657126. MRP net ihtiyaç 20/50/390/210, teslim 100/100/400/300, stok 130/100/60/140. Malzeme 2229 PB, operasyon dahil 2539 PB. Lot L-17 sorgusu SN001/SN003. Veriler sentetik; gerçek ERP entegrasyonu, nihai LaTeX derlemesi ve fiziksel doğrulama bekliyor.
