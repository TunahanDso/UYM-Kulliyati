# ADR-006 — A/B firmware ve kalıcı boot politikası

Durum: öğretim modeli; hedef flash ve bootloader seçimi açık.
Karar: 32 KiB boot, A/B 192 KiB, metadata 16 KiB, rezerv 80 KiB. Etkin imgeyi koru; doğrulanmış adayı pasif slota hazırla. Bağımsız iki erase birimi, CRC ve son commit marker; generation belirsizliğinde recovery. Tek deneme hakkı aday boot öncesi kalıcı tüketilir. Onay yalnız aynı deneme oturumu ve sağlık koşullarından sonra. Confirmed geçersizse recovery. Güncelleme/boot hareket kapalı; taze yetki ayrı.
Kısıt: gerçek flash granülü ve erase izolasyonu, slot link adresi, doğrulanmış imge, güvenilir onay, bootloader değişmez. CRC güven zinciri değildir; anti-rollback Bölüm 25.
Kanıt: validation/ch24.md.
