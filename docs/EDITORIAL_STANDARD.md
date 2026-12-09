# UYM Editoryal Standardı — v2.0

Onay: 9 Aralık 2026. Kapsam: mevcut ve gelecekteki bütün UYM ciltleri, yazım dalları, önizlemeler ve nihai baskılar. İlk üç cilt karşılaştırma referansıdır, denetimden muaf değildir.

## Anlatım katmanları

Her temel konu üç katmanda kurulmalıdır:

1. **Fiziksel sezgi:** sistem ne yapıyor, enerji ve bilgi nasıl akıyor?
2. **Matematiksel yapı:** denklem hangi varsayımdan doğuyor?
3. **Mühendislik kararı:** model, tasarım veya kontrol kararı nasıl değişiyor?

## Bölüm omurgası

- Bölüm yetkinlikleri
- kavramsal sistem haritası
- temel tanımlar ve varsayımlar
- adım adım türetim
- fiziksel yorum
- çözümlü mühendislik örneği
- yanlış model / yaygın hata analizi
- gerçek sistem uygulaması
- doğrulama veya simülasyon
- bölüm özeti
- mühendislik kontrol listesi
- düşünme soruları
- uygulama çalışması

## Dil

- Türkçe ana anlatım; gerekli teknik İngilizce terim ilk kullanımda parantez içinde.
- Denklemde kullanılan her sembol tanımlanır ve birimi verilir.
- “Açıktır”, “kolayca görülür” gibi kanıtsız geçişler kullanılmaz.
- Modelin geçerlilik sınırı ve varsayımları açık yazılır.


## 2.0 — Derinlik ve pedagojik kabul

- Hız, bölüm sayısı ve yazım yüzdesi kalite yerine geçmez. Bir bölümün bitmesi için konunun önkoşulları, sezgisi, tanımları, varsayımları, türetimi, geçerlilik sınırı ve mühendislik kararı anlaşılır olmalıdır.
- Matematiksel ciltlerde ispatlar, ara adımlar, karşı örnekler ve sayısal koşullanma; donanım ciltlerinde fiziksel devreler, zamanlama, ölçüm, hata senaryoları ve tasarım kararları; yazılım ciltlerinde algoritma, çalıştırılabilir kod, karmaşıklık ve hata davranışı konuya uygun kapsamda verilir.
- Örnekler başlangıç, orta, ileri ve bütünleşik uygulama seviyelerini kapsar. Bölümün kapsamına göre birden çok çözümlü örnek, cevap kontrolü, alıştırma ve uygulama eklenir. Örnek verinin sentetik olduğu açıkça belirtilir.
- Grafik ve çizimler kavramları açıklamalı; birim, eksen, açıklama, kaynak, yeniden üretim yöntemi ve metin bağlantısı bulunmalıdır. Görsel sistem için VISUAL_SYSTEM.md uygulanır.
- Nicel sonuçlar bağımsız hesap, birim denetimi veya yeniden üretilebilir test ile doğrulanır. Çalıştırılmamış deney yapılmış gibi anlatılmaz. Fiziksel test, sayısal test ve standart uygunluğu birbirine karıştırılmaz.
- Kaynakça gerçek ve izlenebilir olmalıdır; kullanılan iddia ile kaynak ilişkilendirilir. Standartların doğrulanmamış normatif hükümleri veya erişilmeyen içerikleri kesinmiş gibi aktarılmaz.
- Ciltler arası notasyon ve terminoloji uyumu, önkoşul ve çapraz referanslar, indeks, sembol listesi, kapak ve ön/arka kısım kontrol edilir; PDF üzerinde kesilme, okunabilirlik, taşma ve boş sayfalar incelenir.
- Tekrar, şişirme, yapay sayfa doldurma ve başlık açıp yüzeysel geçme kabul edilmez. Eksik konular açık kayıtla tutulur.

## Karşılaştırmalı derinlik ölçümü

Her cilt için ham kaynak karakterleri, temizlenmiş anlatım sözcükleri, PDF sayfa sayısı, bölüm başına yoğunluk, türetimler, çözümlü örnekler, alıştırmalar, benzersiz teknik şekiller ve doğrulanabilir uygulamalar kaydedilir. LaTeX alt dosyaları özyinelemeli izlenir; yorumlar, şablonlar, tekrarlanan girdiler ve kod ayrı değerlendirilir. Ham uzunluk tek başına kalite puanı değildir. UYM-001/002/003 ile konuya ve bölüm tipine uygun kıyas yapılır; belirgin düşüş nedenleri açıklanır ve gerekli içerik genişletilir. Cilt toplamı kısa veya uzun diye tek başına başarısızlık/başarı kararı verilmez.

Esnek tasarım hedefleri (sayfa; zorunlu alt sınır değil):

| Cilt | Hedef |
|---|---:|
| UYM-004 | 500–750 |
| UYM-005 | 600–850 |
| UYM-006 | 600–900 |
| UYM-007 | 650–900 |
| UYM-008 | 600–900 |
| UYM-009 | 500–750 |
| UYM-010 | 450–700 |
| UYM-011 | 450–700 |
| UYM-012 | 450–700 |
| UYM-013 | 800–1200 |
| UYM-014 | 600–900 |

Diğer ciltlerin hedefi konu kapsamı ve öğrenme çıktılarıyla gerekçelendirilir. Hedefe ulaşmak yayın onayı değildir; gerekçeli daha kısa eser kabul edilebilir.

## Puanlama — 100 puan

| Boyut | Puan |
|---|---:|
| Teknik ve bilimsel doğruluk | 20 |
| Matematiksel derinlik | 15 |
| Pedagojik anlatım | 15 |
| Konu kapsamı ve bütünlüğü | 10 |
| Görsel ve grafik kalitesi | 10 |
| Çözümlü örnekler | 10 |
| Simülasyon ve deneyler | 10 |
| Akademik kaynaklar | 5 |
| Dizgi ve yayın kalitesi | 5 |

Her boyut için denetçi, incelenen kaynak revizyonu, bölüm/denklem/kanıt referansı, gerekçe, açık kusurlar ve puan kaydedilir. Ölçülmemiş boyut tam puan alamaz; uygulanmayan ölçütün pedagojik eşdeğeri gerekçelendirilir. Otomatik biçim denetimi akademik onay değildir.

- 0–69: kapsamlı yeniden çalışma.
- 70–79: taslak.
- 80–89: editoryal revizyon.
- 90–94: yayınlanabilir olgunluk, ancak UYM nihai referans baskısı için revizyon gerekir.
- 95–100: UYM referans eser hedefi; ancak bütün zorunlu kabul koşulları ayrıca geçilmelidir.

## Yayın kabul kapıları

Yazım, akademik/editoryal denetim ve yayın hazırlığı üç ayrı ilerleme ölçütüdür. Yazım %100 olması yayın onayı değildir. Önizleme açık biçimde taslak olarak etiketlenebilir; önceki yayımlanmış baskı yeni taslakla değiştirilmez.

Nihai baskı için:
1. Kapsam ve öğrenme çıktıları tamamlanmış, açık konu listesi kapatılmış olmalıdır.
2. Bilimsel ve matematiksel doğruluk, türetimler ve karşı örnekler denetlenmiş olmalıdır.
3. Derinlik kıyası ve bölüm bazlı revizyonlar tamamlanmış olmalıdır.
4. Hesaplar, simülasyonlar, örnek kod ve veri çıktıları doğrulanmış olmalıdır; fiziksel doğrulama iddiaları kanıtlanmalıdır.
5. Bağımsız derleme, PDF görsel incelemesi, kapak ve kaynakça kabulü tamamlanmalıdır.
6. 95/100 ve üzeri kanıtlı puan ile kritik/açık yayın engelleyici kusur bulunmadığı doğrulanmalı, incelenen kaynak commit SHA ve yayımlanan PDF özeti denetim kaydında tutulmalıdır.

Kritik hata (yanlış fizik/matematik, tehlikeli öneri, uydurma kaynak veya deney, eksik ana konu, başarısız derleme, yanıltıcı yayın durumu) puandan bağımsız yayın engelidir. Denetim eksikse durum "denetim bekliyor" kalır. Yeni kaynak değişikliği ilgili kabul kanıtlarını geçersiz kılar ve yeniden kontrol gerektirir. Önceden yayımlanan kitaplar yeni standarda göre denetlenir; sorunlar düzeltme listesi ve yeni baskıyla giderilir, önceki yayınlar sessizce silinmez.

## İlk uygulama sırası

UYM-004 ve UYM-007 dahil yazımı bitmiş/bitmeye yakın ciltleri önceliklendir; UYM-005/006 ve aktif yazımdaki UYM-008–014 için bölüm bazlı derinlik açığı kaydı tut. UYM-001–003 için geriye dönük denetim yap. Bu sıra yeni ciltleri standardın dışında bırakmaz. Tüm ciltlerde işleyiş katalogdan dinamik türetilir; numaraya özel kalıcı istisna yoktur.
