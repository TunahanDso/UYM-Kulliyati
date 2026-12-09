# Doğrulama kaydı

- Bölüm 1: örnekler varsayımsal; fiziksel deney veya sertifikasyon iddiası yok.
- Python sayım, maliyet ve sıfır başarısızlık hesapları için doğrulama betiği mevcut.
- LaTeX derleme, görsel taşma kontrolü ve bağımsız teknik inceleme bekliyor.
- Bölüm 2: hareket profili, tork, hata bütçesi ve kapasite hesapları için Python betiği ve öneri durumunda CSV gereksinim matrisi eklendi. Fiziksel test yok.
- Bölüm 3: TRL/MRL öğretim değerlendirmesi, karar kapısı matrisi, risk azaltma, bilgi değeri ve kapasite hesapları eklendi. Sentetik örneklerdir.
- Bölüm 4: ürün ailesi, mantıksal varyant kuralları, arayüz kayıtları, fiziksel ölçekleme ve maliyet modelleri eklendi. Euler yükü ve dikey eksen torku bağımsız Python hesabıyla kontrol edildi; gerçek ürün onayı değildir.
- Bölüm 5: DFM/DFA, frezeleme, takım sehimi, montaj grafiği ve proses maliyet analizi. Dört şekil ve iki CSV kaydı eklendi.
- Kitap planı: 28 bölüm; mevcut kaynak: 5 bölüm. Önizleme hazır olarak işaretlenmemiştir.

## Bölüm 2 — bağımsız sayısal kontrol (2026-12-09)

Python ile ayrı hesap: üçgen/trapez profil ve eşik, 48/56 N kuvvet, 0,08007/0,11269 N m toplam tork, korelasyonlu varyanslar, 567/635,04 iyi ürün/saat, 1,684923 s azami eksen süresi, 0,9212018 gerekli kullanılabilirlik. Kontroller geçti. Depodaki betiğin birebir çalıştırılması ve LaTeX derlemesi henüz doğrulanmadı.

## Bölüm 3 — bağımsız sayısal kontrol (2026-12-09)

Python ile ayrı hesaplar çalıştırıldı: risk maliyetleri 105000/84000 PB; EVPI 78000 PB, EVSI 49800 PB, net EVSI 29800 PB; Bayes art olasılıkları 0,913043/0,225806; sıfır başarısızlık örnek sayıları 299/149; kapasite 319,6/354,018 iyi ürün/vardiya; darboğaz hedefi 65,7463 s. Tüm bağımsız assertion kontrolleri geçti. Depodaki betiğin birebir yürütülmesi ve LaTeX derlemesi ayrıca bekliyor.

## Bölüm 5 — sayısal kontrol

Yerel Python betiği başarıyla çalıştı: 4774,648 dev/dak, 763,944 mm/dak ilerleme, 28,274 s ideal kesme, 7,639 cm³/dak kaldırma, 0,101859 kW net kesme gücü; 1,527887/12,22310 mikrometre sehim; DFA 0,053571/0,125; kritik yol 64 s; başabaş 2349,446254 iyi ürün, alıştırma 2668,936170 iyi ürün. Girdiler sentetiktir. LaTeX derlemesi ve fiziksel doğrulama henüz yapılmadı.
