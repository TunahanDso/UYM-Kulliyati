# UYM Scholar
Tunix'in Yıldız Teknik Üniversitesi öğrencilerine yönelik bağımsız ücretli mühendislik kütüphanesi. Üniversitenin resmi ürünü değildir.

UYM Scholar, kitap kaynaklarıyla aynı private monorepo içinde yaşar. Kitaplar `books/`, uygulama ve servisler `scholar/` altında bağımsız yaşam döngülerine sahiptir. Kitap geliştirme dalları yayın değildir.

Başlangıç hedefi Windows, mimari hedef Tauri 2/Rust + React/TypeScript, PDF.js, SQLite, Supabase Auth/PostgreSQL, Cloudflare Workers/R2, Resend ve iyzico. Sürüm 1.0'a kadar gerçek bileşenler ve kabul testleri geliştirilecektir; sahte oturum, sahte ödeme veya açık kitap URL'si ürün yolu değildir.

- [Yol haritası](docs/ROADMAP.md)
- [Mimari ve güven sınırları](docs/ARCHITECTURE.md)
- [Kurulum ve sahip işlemleri](docs/OWNER-SETUP.md)
- [Yayın sözleşmesi](docs/PUBLISHING.md)
- [Kimlik/veri migration](supabase/migrations/202612080001_identity.sql)

Geliştirme: Python 3.11+ ile depo kökünden `python -m unittest discover -s scholar/publishing/tests -v`. SQL migration henüz canlı projeye uygulanmadı. Bu commit masaüstü uygulaması dağıtımı değildir.
