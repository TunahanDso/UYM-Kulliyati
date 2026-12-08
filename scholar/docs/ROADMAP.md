# UYM Scholar teslim planı — 2026-12-08

Durumlar: canlı kabul = sahibin gerçek uygulamada doğruladığı; CI = derleme/test; geliştirme = kaynak kod eklendi, kabul bekleniyor. Staging ürün değildir.

| Kapı | Durum | Kalan |
|---|---|---|
| G0 Temel | Staging kabul | Üretim ortamı, operasyon belgeleri |
| G1 Kimlik/yayın | OTP, öğrenci, profil, UYM-003 ve iptal canlı kabul | 001/002 kaynak aktarımı, tam PDF derleme, yayın onayı; 004–050 editoryal durum |
| G2 Masaüstü | Build #49 canlı; #71 dört tema, profil, dashboard CI | #74 Notebook canlı test; 0.2.0 katalog ve updater CI; DPI/resize/erişilebilirlik; şifre kurtarma |
| G3 Okuyucu | PDF.js, 322 sayfa, arama, outline, zoom, yer imi ve konum canlı | Esnek panel ve tek pin yeni sürüm canlı; çoklu pin, seçim vurgusu, çizim, performans, sürüm değişimi; çevrimdışı lisans modeli |
| G4 Workspace | Yerel notlar canlı; planner/timer CI; Notebook kaynak/CI adayı | Takvim, hatırlatma, formüller canlı; çoklu bloklar, etiket, istatistik, şifreleme, cloud sync ve hesap izolasyonu GUI |
| G5 Ticari | Başlamadı | Admin RBAC/MFA, iyzico sandbox, webhook idempotence, iade, KVKK, fatura |
| G6 Academy/Lab | Başlamadı | Öğrenme yolları, soru bankası, bilgi kartları, kod/deney ekleri |
| G7 Dağıtım | İmzasız iç test EXE; 0.2.0 updater kodu ve imzalı NSIS pipeline | Anahtar ve ayrı R2 dağıtım alanı, ilk kurulum, gerçek 0.2.0→0.2.1 yükseltme, hatalı imza reddi, Windows Authenticode, rollback ve destek |

## Öncelik sırası

1. 50 cilt kataloğu, ayrıntılar, yayın durumu ve UYM-001/002 yayın adayları; gerçek yayın erişimi yalnız sunucu yetkisiyle.
2. İmzalı güncelleme kanalı; uygulama üzerinden sürüm kontrolü/indirme/kurulum. İlk kurulum ayrı gereklidir.
3. Okuyucu + Notebook kabul ve UX iyileştirme.
4. Akademik çalışma alanı ve senkronizasyon (hesap ayrımı, veri taşınabilirliği, yedek).
5. Ticari üyelik ve yönetim, ardından Academy/Lab.
6. Üretim güvenliği, Windows imzası, yük testi, operasyon ve Beta.

Fiyat önerisi 99 TL/ay veya 799 TL/yıl, henüz onaylanmadı.
