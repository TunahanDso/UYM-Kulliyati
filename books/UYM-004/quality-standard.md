# UYM-004 ek kalite kapıları

- Fiziksel sezgi, açık varsayımlar, birimler, türetim, tasarım kararı, karşı örnek, çözümlü sorular, uygulama ve bölüm özeti.
- Kaynak kod derlenebilir ve test edilebilir olmalı; C uyarıları hata sayılır. Rust eklendiğinde cargo test, fmt ve clippy kapıları eklenir.
- Sayısal sonuçlar bağımsız analitik hesap veya otomatik testle eşlenir. Grafikler kaynak veriyle yeniden üretilir.
- MCU, ABI, saat, derleyici ve bellek varsayımları açık; ölçülmüş WCET ile analitik bütçe farklıdır.
- Güvenlik iddialarında fiziksel koruma, hata algılama ve yazılım mantığı ayrılır. Host testi HIL veya sertifikasyon değildir.
- Planlanan bölümler PDF'ye boş sayfa olarak girmez. Manifestte draft → done geçişi teknik, yapısal ve görsel kabul gerektirir.
- CI: kaynak yapısı, bölüm sayısı, çözümlenmemiş atıf, kod, sayısal regresyon ve PDF.
- UYM-003 ortak stilini gereksiz değiştirme. Birincil teknik kaynakları ve sürümlerini belge.
