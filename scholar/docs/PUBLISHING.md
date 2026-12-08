# Yayın sözleşmesi v1
Bir yayın paketi, onaylı PDF'den oluşturulan manifest ve orijinal artifact'tan oluşur. Manifest client için lisans değildir. Sadece yayıncı servisi kabul eder; API release satırlarını ve katalog metadatasını ayrı yönetir.

`python scholar/publishing/manifest.py --book UYM-003 --version 1.0.0 --title "Modern Kontrol Sistemleri ve Durum Kestirimi" --pdf dist/UYM-003-latest.pdf --source-commit <40-hex> --output <path>`

Çıktı: schema_version, book_id, version, title, source_commit, artifact {key, sha256, bytes, media_type}. Anahtar `books/<book_id>/<version>/<sha256>.pdf`; zaman bilgisi yayın onayı sırasında sunucu tarafından atanır. Aynı giriş deterministik JSON verir. Başlık boş olamaz, book id 001–050, sürüm üç parçalı tamsayı, artifact PDF magic ve EOF kontrolü; bu kontroller PDF yapısal güvenliğini veya içerik kalitesini kanıtlamaz. Tam PDF parse, sayfa sayısı ve CI doğrulaması G1 yayın işinin kapısıdır.

Yayıncı key'i manifestten körü körüne almaz; tekrar türetir, hash/uzunluğu doğrular, değişmez artifact yükler. DB'de release oluşturulmadan erişim sağlanmaz; tekrar yayın aynı release ile aynı hash olmalı, farklı hash ise yeni sürüm ister. Bu modül ağ erişimi veya yayın yapmaz; gerçek üretim işinin deterministik paketleme adımıdır.
