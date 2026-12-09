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

## Bölüm 02 — AC güç ve harmonikler

2026-12-09. Python betiğinin yerel kopyası çalıştırıldı; yorum satırları dışında aynı hesap ve CSV yazma kodu kullanıldı. Tüm assert kontrolleri geçti.

| Ölçüt | Sayısal sonuç |
|---|---:|
| Akım RMS | 11,180339887 A |
| Aktif güç | 415,692193817 W |
| Gerçek güç faktörü | 0,774596669 |
| Akım THD | 0,500000000 |
| Dengeli üç faz toplam güç | 798,129012128 W |
| Üç faz toplamında tepe-tepe artık dalgalanma | 1,364e-12 W |
| 31. harmoniğe kadar kare dalga THD | 0,466991038 |
| 7 kHz / 3 kHz alias örnek farkı | 6,101e-14 |

DC ve harmonik gerilimli güç kontrolü, Fourier izdüşümü, Parseval, üç faz ve alias kontrolleri başarılı. İki CSV üretildi: 4096 zaman örneği ve 15 harmonik satırı (başlıklar hariç). Yerel kopya çalışması GitHub Actions veya PDF derleme kabulü değildir; tam PDF derleme, görsel ve bağımsız teknik inceleme bekliyor.
