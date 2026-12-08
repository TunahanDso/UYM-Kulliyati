# Sahip işlemleri — G0/G1
Bu işlemler kullanıcı hesabı ve servis ayarları gerektirir. Şifre, service role, API token, SMTP key veya ödeme secret'ı sohbete/repoya yazılmaz.

1. Supabase dashboard'da ayrı UYM Scholar projesi oluştur. İlk aşamada test/staging projesi; üretim ayrıdır. Proje URL'si ve publishable key paylaşılabilir; DB şifresi ve secret key paylaşılmaz. Migration'ı incelemeden uygulama.
2. Cloudflare'da mevcut hesap altında ayrı private R2 bucket oluştur: uym-scholar-books-staging. r2.dev public access ve public custom domain kapalı kalsın. Üretim bucket ayrıca açılacak.
3. E-posta gönderen alan adı seç: mevcut sahip olduğun bir domainin alt alan adı veya ayrı UYM/Tunix domaini. Resend Domains ekranında DNS doğrulamasını tamamla; üniversitenin alan adından göndermeye çalışma. SMTP anahtarı yalnız Supabase dashboard'a girilir.
4. Migration kabulünden sonra Supabase Email confirmation açılır; diğer login sağlayıcıları ve anonymous sign-ins kapalı; Before User Created hook public.scholar_before_user_created olarak seçilir. Confirm signup şablonunda {{ .Token }} OTP kullanılır. SMTP, OTP TTL, rate limit ve CAPTCHA test edilir.
5. Kitap 001/002 arşiv PR'ı (#7) ve 003 onaylı dağıtım sürümü editoryal olarak gözden geçirilir; taslak 004 otomatik yayımlanmaz.
6. GitHub Actions ortamı ve R2 scoped yayın anahtarları daha sonraki yayın workflow'u hazırken tanımlanır. Üretim environment approval etkinleştirilir.

Şimdilik ödeme hesabı, Windows code signing ve ücretli paket alınması gerekmez. Ödeme aktivasyonu öncesi satıcı/tüzel kişilik, fatura, mesafeli satış, iade ve KVKK değerlendirmesi tamamlanmalı.
