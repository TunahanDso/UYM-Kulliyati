# ADR-007 — Güven kökü ve komut doğrulaması

Durum: öğretim politikası, hedef güvenli donanım seçimi açık.
Karar: her boot'ta imzalı kanonik manifest ve imge doğrulaması; güvenilir monoton güvenlik tabanı. Taban ancak yeni doğrulanmış imge sağlık onayı ve kalıcı confirmed commit sonrası ilerler. Aradaki kesinti boşluğu için korunan işlem günlüğü/atomik bağlama hedef gereksinimi. Ayrı HMAC-SHA-256 komut profili, 128 bit benzersiz oturum bağlamı, yön/domain, sıra ve 19900 µs nominal yaş. Çıplak CRC profiline doğrulanmamış fallback yok. Sıra dolmadan oturum yenile. Yerel sınırlar ve inhibit bağımsız.
Kısıt: test anahtarı üretim anahtarı değildir. Host policy boolean doğrulama kullanır; gerçek kripto, güvenli depolama, provisioning ve anahtar iptali açık.
Kanıt: validation/ch25.md.
