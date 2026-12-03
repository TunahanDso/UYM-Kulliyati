# UYM-003 — Modern Kontrol Sistemleri ve Durum Kestirimi

**Durum:** Aktif geliştirme  
**İlerleme:** 13 / 28 bölüm tamamlandı; Bölüm 14–22 taslak ve doğrulama aşamasında  
**Hedef:** Klasik ve modern kontrolü, durum geri besleme ve durum kestirimini gerçek mekatronik sistemler üzerinden birleştirmek.

## Tamamlanan omurga

- Kısım I — Kontrol Düşüncesini Kurmak: Bölüm 1–4 tamamlandı.
- Kısım II — Klasik Kontrol Tasarımı: Bölüm 5–10 tamamlandı.
- Kısım III — Durum Uzayıyla Modern Kontrol: Bölüm 11–13 tamamlandı.
- Son tamamlanan bölüm: **Durum Geri Besleme ve Kutup Yerleştirme**.
- İnceleme aşamasında: Bölüm 14–22. Kısım IV içerik taslağı tamamlandı; son bölüm **Artırılmış Durum, Bozucu, Bias ve Doğrusal Olmayan Kestirime Giriş**.

## Çalışma ilkesi

- Her bölüm ayrı `.tex` dosyasıdır.
- Her teknik görselin kaynak dosyası repoda bulunur.
- Grafikler TikZ/PGFPlots veya yeniden üretilebilir Python betikleriyle üretilir.
- Üretilen veri dosyaları kaynak denklemlerden GitHub Actions sırasında yeniden oluşturulur.
- Her bölüm teknik doğrulama, görsel envanter ve editoryal kalite kapısından geçer.
- Kitabın final vakası UYM-002'de kurulan hassas servo eksen modelini kontrol ve kestirim tasarımına taşır.

Ayrıntılı mimari için [`book-plan.md`](book-plan.md), bölüm durumu için [`chapters/manifest.yml`](chapters/manifest.yml) dosyasına bakın.
