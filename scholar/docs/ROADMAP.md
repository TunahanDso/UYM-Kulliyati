# Ürün teslim planı
Her kapı bir öncekinin doğrulanmış sözleşmelerine dayanır; kullanılabilirlik, güvenlik, erişilebilirlik ve testler özellik kadar teslim şartıdır.

| Kapı | Kapsam | Çıkış kanıtı |
|---|---|---|
| G0 Temel | Monorepo, güven modeli, marka sistemi, yayın manifesti, kimlik şeması | CI, mimari inceleme, migration testi |
| G1 Kimlik ve yayın | Gerçek Supabase + SMTP, OTP, R2 özel bucket, onaylı PDF yayın işlemi, yetkili Worker API | YTÜ e-postası doğrulaması; diğer alan adı reddi; yetkisiz dosya 401/403; immutable sürüm |
| G2 Masaüstü | Tauri/Rust, React, Türkçe, tasarım tokenları, erişilebilir shell, gerçek oturum, katalog | Windows dev ve imzasız iç test build; klavye/dpi/resize testi |
| G3 Reader | PDF.js, outline, arama, zoom, sayfa/okuma konumu, offline cache, sürüm değişimi | Gerçek UYM PDF'leri, büyük kitap bellek ve performans testi |
| G4 Workspace | Not, yer imi, metin çapasını yeniden eşleme, planlayıcı, bildirimler, sync | Hesap izolasyonu, offline çatışma ve yeniden bağlanma testleri |
| G5 Ticari | Admin RBAC/MFA, iyzico checkout/webhook, entitlements, iade, KVKK, fatura | Sandbox ödeme ve tekrar/iptal testleri; canlı satıcı onayı |
| G6 Academy/Lab | Öğrenme yolları, sorular, bilgi kartları, kod ve deney ekleri, opt-in istatistik | İçerik doğrulaması; güvenli kod yürütme veya yalnız indirme |
| G7 Beta/1.0 | Tehdit modelini tekrar inceleme, yedek/restore, imzalı kurulum ve updater, destek | İmzalı Windows installer, kabul raporu, geri alma ve operasyon planı |

Durum: G0 ve G1 staging kabulü tamamlandı (son adım sahip onayı); G2 iç test masaüstü önizlemesi geliştirme dalında, Windows build ve manuel UI kabulü bekliyor. Hiçbir kapı yalnız dosya oluşturulmasıyla geçmiş sayılmaz. Kitap kapsamı 50 cilttir; yayımlanmamış ciltlerin PDF erişimi açılmaz. Başlangıç fiyatı önerisi 99 TL/ay veya 799 TL/yıl olup ticari aktivasyondan önce ayrıca kararlaştırılır.
