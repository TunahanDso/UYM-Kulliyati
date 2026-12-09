# ADR-008 — Kalıcı konfigürasyon yaşam döngüsü

Durum: öğretim modeli; hedef bellek ve yetkilendirme açık.
Karar: boot metadata dışında rezervden iki 8 KiB örnek bölge. 32 bayt kanonik LE zarf, CRC32 ve son marker. Generation önce zarf düzeyinde seçilir; en yeni semantik uyumsuzsa bakım, sessiz fallback yok. Şema 1 okunabilir ancak hareket için yetersiz; şema 2 yetkili kalibrasyon gerektirir. Aktivasyon hareketsiz bakım ve yeni snapshot; önceki hareket yetkisi geçersiz. Firmware trial eski confirmed konfigürasyonu değiştirmez; firmware/config transaction ayrı gereksinim.
Kısıt: fiziksel erase geometrisi, güvenilir yetki, journal/GC ve gerçek kalibrasyon açık. Güvenlik tabanı ayrı korunan depolama.
Kanıt: validation/ch26.md.
