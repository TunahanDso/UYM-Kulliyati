# Mimari ve güven sınırları

## ADR-001: Tek private monorepo
books/, shared/, dist/ mevcut editoryal düzeni korur. scholar/ içinde desktop/, api/, admin/, publishing/, supabase/, branding/ ve docs/ bileşenleri kendi testleriyle ilerler. Sadece onaylanmış kitap sürümü yayımlanır. Ürün kodu veya öğrenci makinesi GitHub PAT, deploy key veya kaynak arşivi almaz.

## ADR-002: Otorite sunucudadır
Supabase Auth şifre ve doğrulama kodlarını yönetir; Resend özel SMTP'dir. Kayıt öncesi Auth Hook tam @std.yildiz.edu.tr alan adını denetler. Her kitap erişiminde doğrulanmış güncel e-posta ve aktif üyelik DB'de tekrar kontrol edilir. E-posta erişimi aktif öğrenciliğin kesin kanıtı değildir. Öğrencinin şifresi e-postayla gönderilmez. İlk gerçek oturum e-posta + şifre, kullanıcı adı ayrı benzersiz profil alanıdır; kullanıcı adıyla oturum açma ancak enumeration ve rate-limit tasarımı tamamlanınca eklenir. Kimlik veya ödeme client metadata'sı yetki kaynağı değildir.

Worker, erişim tokenını Supabase Auth üzerinden doğrular ve kullanıcı JWT'siyle yetki sorgular. Özel R2 bucket'a yalnız backend/publisher ulaşır. Kitap GET yolu kullanıcı kontrollü ham R2 key kabul etmez; onaylı release kimliğinden key çözer. Range desteği ve Cache-Control: private, no-store zorunludur. İlk sürüm çevrimiçi erişimde Worker üzerinden akış; imzalı offline lisans, OS güvenli anahtar deposu ve cache şifreleme G3'te. DRM mutlak koruma değildir. Öğrenci notları ayrı, kullanıcıya bağlı kayıtlardır; erişim sona erse bile not dışa aktarımı tasarlanır.

## ADR-003: Değişmez yayınlar
Kitap kimliği UYM-NNN, sürüm kimliği semver, artifact SHA-256 ile bağlanır. Sürüm ve artifact değişmezdir. R2 staging upload + hash doğrulama + DB transaction ile görünür release pointer değiştirilir. Hatalı yayında önceki release'e rollback, dosya silmeden. Yayın başarısızsa aktif sürüm değişmez. Katalog kaynağı CATALOG.md; yayın kaynağı açıkça onaylanan PDF'dir, HEAD'deki taslak değil.

## ADR-004: Masaüstü ve veri
Tauri 2 capability allowlist, CSP, sistem anahtar deposu, Rust tarafında yetkili indirme; React/TS presentation, PDF.js izole worker; SQLite yerel not ve cache indexi. Kitap not çapasına release, bölüm stabil ID, sayfa, metin seçimi/çevre bağlamı ve normalize koordinat eklenir. Yeni sürümde emin olunmayan eşleme manuel çözüm ister. Çevrimdışı işlem idempotency ID ve revision ile senkronize edilir.

## Tehditler ve kapılar
- Alan adı benzerliği, doğrulanmamış veya değişmiş e-posta: hook + her istekte DB politikası.
- Üyelik atlatma, client-side ödeme sahteciliği: webhook doğrulama, replay koruması, server-only entitlement.
- Kitap URL paylaşımı: private bucket, yetkili akış, oran/cihaz sınırları ve ileride filigran.
- JWT ve refresh token sızıntısı: HTTPS, log redaction, OS keychain; JS localStorage yok.
- Yetki yükseltme: RLS, client'a entitlement yazma yok, ayrı admin yetkisi.
- Kitap bozulması: SHA-256, boyut, immutable release, rollback.
- Kişisel veri: asgari veri, silme/aktarım, saklama süresi ve KVKK değerlendirmesi; üretim öncesi hukuk ve mali süreç.
