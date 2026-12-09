# İlk doğrulama — bölüm 01

2026-12-09. Yerel Python ortamında repodaki RK4 hesap çekirdeğinin aynı denklemleri ve adımları bağımsız olarak yürütüldü; dosyanın kendisi checkout edilip çalıştırılmadı. CSV dışa aktarma ve tam LaTeX derlemesi bu testin kapsamında değildir.

| Vaka | Son akım (A) | Son hız (rad/s) | Maksimum boyutsuz enerji artığı |
|---|---:|---:|---:|
| Nominal 0,5 ms | 13,367988 | 94,565217 | 2,62733e-6 |
| İnce 0,25 ms | 13,367988 | 94,565217 | 1,58912e-7 |
| Ters geri EMK işareti | 323,189284 | 1151,969666 | 7,72069 |
| R=0,5 ohm | 13,365925 | 81,205365 | 4,45532e-6 |

Kabul kontrolleri: nominal artık < 1e-3, ince adımda daha düşük artık, son akım ve hız farkları < 0,01 (kendi birimlerinde), yanlış modelde artık > 0,1 ve artan dirençte daha düşük son hız. Tümü yerel çekirdek testinde geçti. İki saniyelik sonuç kararlı durum sonucu değildir. Hatalı modelin büyük sayıları fiziksel motor tahmini değil, bilinçli model hatasıdır.

Bekleyen: repo betiğinin birebir CI çalışması, üretilen CSV ve PDF incelemesi, sayfa taşması kontrolü, bibliyografik ve bağımsız teknik inceleme. Donanım testi yapılmamıştır.
