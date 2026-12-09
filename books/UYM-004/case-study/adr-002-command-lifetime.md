# ADR-002 — Asenkron kabul ve periyodik komut tutma

Durum: eğitim çekirdeği; host CI bekleniyor.
Karar: 100 Hz gönderim (P=10 ms), 1 kHz tick, 20 ms ömür; J=2, L=3, saat hata bütçesi 1 ms varsayımıyla 16 ms yaş üst hesabı. Yeni paket yalnız accept'te sıra kontrolü; tick mevcut komutu tutar. Geçersizlik ve hazır kaybı kilitli FAULT. İlk komut gelene kadar sıfır çıkış.
Sınırlar: seri çağrı, aynı saat alanı, modüler yarım aralık, güvenilir oturum tahsisi. Kriptografi, gerçek haberleşme ve fiziksel inhibit ayrı.
Yeniden inceleme: gerçek yaş 16 ms tasarım zarfını aşarsa veya risk analizi ömrü değiştirmeyi gerektirirse.
Kanıt: ch04_session.c; fiziksel duruş ve HIL açık.
