# UYM-004 — Modern Gömülü Sistem Mimarisi

**Durum:** Aktif geliştirme; 30/30 bölüm taslağı; Kısım I–VI içerik yazımı tamamlandı. Nihai teknik, yapısal ve görsel kabul açık.

UYM-001'in sistem mimarisi, UYM-002'nin fiziksel modelleri ve UYM-003'ün kontrol/kestirim zinciri bu kitapta gerçek yürütme sözleşmelerine dönüşür. Final vaka 300 mm servo için MCU + Linux hibrit kontrol platformudur. C ve Rust kaynakları aşamalı eklenir.

[Kitap planı](book-plan.md) · [Kalite standardı](quality-standard.md) · [Ortak vaka](case-study/requirements.md) · [Manifest](chapters/manifest.yml)

Derleme: make BOOK=UYM-004 build. Host C testi: cc -std=c11 -Wall -Wextra -Werror -pedantic books/UYM-004/code/c/ch01_contract.c -o /tmp/uym004-contract && /tmp/uym004-contract

İkinci bölüm bütçe deneyi: `python3 books/UYM-004/simulations/python/ch02_budget.py`.

Platform seçim deneyi: `python3 books/UYM-004/simulations/python/ch03_selection.py`.

Asenkron komut tutma: `cc -std=c11 -Wall -Wextra -Werror -pedantic -fsanitize=undefined books/UYM-004/code/c/ch04_session.c -o /tmp/uym004-session && /tmp/uym004-session`.

Boot politikası: `python3 books/UYM-004/simulations/python/ch05_boot_policy.py`. ARM ELF ve taşma testi: `bash books/UYM-004/code/arm/build_ch06.sh` (Clang/lld/readelf).

Register C/Rust testleri: `code/c/ch07_registers.c`, `code/rust/ch07_registers.rs`. Zaman tabanı: `code/c/ch08_timer.c`, `simulations/python/ch08_phase.py` (kitap dizinine göre).

ADC/DAC/PWM/enkoder modeli ve CSV: `python3 books/UYM-004/simulations/python/ch09_interfaces.py`. Sonuçlar ideal modeldir, hedef donanım kabulü değildir.

DMA blok yaşı ve tampon devri deneyi: `python3 books/UYM-004/simulations/python/ch10_dma.py`.

C11 çerçeve sözleşmesi, 4096 kod taraması ve zaman sınırları: [Bölüm 11 deneyi](validation/ch11.md).

Rust sahiplik modeli ve derleme zamanı deneyleri: [Bölüm 12](validation/ch12.md).

Bare-metal çevrim ve hata kilidi: [Bölüm 13 deneyi](validation/ch13.md).

RTOS sabit öncelik ve engelleme taraması: [Bölüm 14 deneyi](validation/ch14.md).

C11/Rust SPSC ve öncelik mirası: [Bölüm 15 deneyleri](validation/ch15.md).

WCET, zaman izi ve kontrol gecikmesi: [Bölüm 16 deneyleri](validation/ch16.md).

Sensör kalibrasyonu ve zaman damgası: [Bölüm 17 deneyleri](validation/ch17.md).

Aktüatör PI ve anti-windup: [Bölüm 18 deneyleri](validation/ch18.md).

Q15, IIR ve Kalman: [Bölüm 19 deneyleri](validation/ch19.md).

Haberleşme, ikili mesaj ve COBS: [Bölüm 20 deneyleri](validation/ch20.md).

MCU–Linux hibrit yetki ve gözetim: [Bölüm 21 deneyleri](validation/ch21.md).

Watchdog ilerleme gözetimi ve duruş modeli: [Bölüm 22 deneyleri](validation/ch22.md).

Güç, reset ve enerji tutma: [Bölüm 23 deneyleri](validation/ch23.md).

A/B boot ve güç kesintisi: [Bölüm 24 deneyleri](validation/ch24.md).

Güven zinciri, anti-rollback ve HMAC: [Bölüm 25 deneyleri](validation/ch25.md).

Kalıcı konfigürasyon, şema ve aşınma: [Bölüm 26 deneyleri](validation/ch26.md).

Debug, trace ve belirsizlikli zaman kabulü: [Bölüm 27 deneyleri](validation/ch27.md).

Birim testi, host kapalı çevrim ve kanıt matrisi: [Bölüm 28 deneyleri](validation/ch28.md).

Kart entegrasyonu, metroloji ve üretim kabulü: [Bölüm 29 deneyleri](validation/ch29.md).

Uçtan uca servo tasarımı: [Bölüm 30 deneyleri](validation/ch30.md) · [Bütünleşik tasarım kaydı](case-study/final-design.md).

Nihai kaynak denetimi ve CI'dan bağımsız doğrulama: [Kabul kaydı](validation/final-review.md). Temiz bir Git checkout'u, Python 3 + PyYAML ve CI araç zinciri ile `python3 books/UYM-004/tools/verify_local.py` çalıştırılır. Çıktı varsayılan olarak `artifacts/UYM-004-<commit>/` dizinindedir; kaynak ağacına dokunmadan ayrık geçici worktree kullanır. `python3 books/UYM-004/tools/check_sources.py` yalnız statik kaynak denetimidir. PDF oluşması görsel kabul anlamına gelmez.

Rust veya TeX kurulu değilse kısmi host kabulü: `python3 books/UYM-004/tools/verify_host.py` (GCC, Clang, Python ve Git). Yalnız seçili deneyler: `python3 books/UYM-004/tools/verify_host.py --chapters 27 29`; yalnız Python: `--scope python`. Mevcut HEAD'in ayrık worktree'si kullanılır, kaynak hash'leri ve sonuçlar report.json'a yazılır. PASS_HOST_PARTIAL tam CI, Rust, PDF veya yayın kabulü değildir.
