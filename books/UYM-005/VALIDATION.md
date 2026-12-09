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

## Bölüm 03 — doğrusal olmayan manyetik devre

2026-12-09. Python 3 yerel ortamında ch03-magnetics.py ile aynı kaynak metni çalıştırıldı, CSV üretildi. Tüm assert kontrolleri geçti. 3 hava aralığı × 401 akım noktası = 1203 veri satırı. Her noktada MMK kök artığı < 1e-9 A-sarım ve tek simetri farkı < 1e-12 T. Her aralıkta 15 A için parça integrali ile alan enerjisi 1e-12 göreli/mutlak tolerans içinde eşleşti.

| Aralık (mm) | Diz akımı (A) | B @ 15 A (T) | Enerji (J) |
|---:|---:|---:|---:|
| 0 | 0,954929659 | 1,376495559 | 0,079237796 |
| 0,5 | 5,729577951 | 1,310948152 | 0,183508038 |
| 1 | 10,504226244 | 1,251359599 | 0,278299167 |

Model sentetiktir; gerçek malzeme eğrisi, donanım doğrulaması veya ürün kabulü değildir. CSV betikle yeniden üretilir. Tam PDF derlemesi ve görsel kabul henüz yapılmadı.

## Bölüm 04 — elektromekanik enerji dönüşümü

Yerel Python 3 ortamında ch04-actuator.py kaynak metni çalıştırıldı ve 5001 satırlı nominal CSV üretildi (başlık hariç). Aynı kaynak Git dalına eklendi. 20 ve 10 mikro saniye adımlarında 5001 ve 10001 örnek, toplam 15002 örnek. 3 konum × 3 işaretli akım noktasında sabit akım eşenerjisi, sabit akı enerjisi ve hava aralığı basıncı analitik kuvvetle karşılaştırıldı; bütün assert kontrolleri geçti.

| Ölçüt | Sonuç |
|---|---:|
| Nominal maksimum enerji artığı | 1,2332193263537433e-11 J |
| İnce maksimum enerji artığı | 7,649764915756366e-13 J |
| Nominal tepe konum | 0,1440550004 mm |
| Nominal tepe akım | 0,7525399204 A |
| Nominal tepe kuvvet | 0,3463833548 N |
| Giriş enerjisi | 0,0880550923958312 J |
| Sargı kayıp enerjisi | 0,08802316092410187 J |
| Viskoz kayıp enerjisi | 0,000029254668411969685 J |
| Son depolanan enerji | 0,0000026768156495054303 J |

Bu sonuçlar ideal, tersinir, tek değişken aralıklı modelin sayısal tutarlılığını gösterir. Donanım testi, gerçek ürün kabulü, CI derlemesi veya PDF görsel incelemesi değildir.

## Bölüm 05 — elektrotermal aday karşılaştırması

2026-12-09. Yerel Python 3 ortamında ch05-devices.py çalıştırıldı. Betiğin aynı metni Git dalına eklendi. 5–100 kHz arasında 1 kHz adımla iki sentetik aday için 192 CSV veri satırı üretildi. Tüm assert kontrolleri ve geçersiz termal kazanç kontrolü geçti.

| f (kHz) | A kayıp (W) | A Tj (°C) | B kayıp (W) | B Tj (°C) |
|---:|---:|---:|---:|---:|
| 5 | 1,206103679 | 54,473244 | 1,808411958 | 61,700943 |
| 20 | 1,833193980 | 61,998328 | 1,999231422 | 63,990777 |
| 50 | 3,087374582 | 77,048495 | 2,380870349 | 68,570444 |
| 100 | 5,177675585 | 102,132107 | 3,016935227 | 76,203223 |

Kayıp kesişimi 25708,751104745053 Hz. G_A=0,0432; G_B=0,0567. Sabit nokta eşitliği, frekans ve ortam sıcaklığı artışında Tj artışı, daha iyi soğutmada Tj düşüşü ve G>=1 reddi doğrulandı. Bu sonuçlar sentetik sabit E_sw ve doğrusal R(T) modeliyle sınırlıdır; hiçbir ticari cihazın nitelendirilmesi değildir. PDF derlemesi, görsel inceleme ve bağımsız teknik kabul bekliyor.

## Bölüm 06 — kapı sürücü ve anahtarlama kayıp bütçesi

Yerel Python 3 ortamında ch06-switching.py kaynak metni çalıştırıldı. Aynı metin Git dalına eklendi. 20 dış kapı direnci × 29 ölü zaman noktası = 580 CSV veri satırı. Tüm assert kontrolleri geçti. Kısmi kayıp yalnız temsilî anahtarın gerilim rampası çakışma kaybı ve iki ölü zaman aralığı kaybından oluşur; tam yarım köprü kaybı değildir. Sentetik zamanlama koşulu negatif payda ihlal edilir; pozitif pay donanım güvenliği kanıtı değildir.

| Dış Rg (ohm), td=100 ns | Ramp kaybı (W) | Ölü zaman (W) | Kısmi toplam (W) | Pay (ns) |
|---:|---:|---:|---:|---:|
| 1 | 0,216 | 0,108 | 0,324 | 51 |
| 5 | 0,504 | 0,108 | 0,612 | 39 |
| 10 | 0,864 | 0,108 | 0,972 | 24 |
| 20 | 1,584 | 0,108 | 1,692 | -6 |

Bootstrap düşümü: 0,22454545454545452 V; ideal LC rezonansı: 59313545,28476475 Hz; parazitik endüktans enerjisi: 1,35e-6 J. Yük bütçesi ve LC bağıntısı doğrulandı. Gerçek dalga şekilleri, cihaz verileri, yüksek gerilimli test ve PDF görsel kabulü kapsam dışındadır.

## Bölüm 07 — ideal anahtarlamalı CCM/DCM dönüştürücüler

Yerel Python 3 ortamında ch07-converters.py kaynak metni çalıştırıldı (1500 periyot/koşul). Aynı kaynak metni Git dalına eklendi. Üç topoloji × iki yük × iki çözünürlük = 12 koşul; toplam 2.700.000 orta nokta integrasyon adımı. CSV 12 veri satırı. Son 20 periyot ölçüm penceresi. Analitik kazanç, akımın pozitif minimumu veya sıfır aralığı, ortalama giriş-çıkış güç dengesi ve çözünürlük karşılaştırması kontrolleri geçti.

| Topoloji | Yük (ohm) | Mod | Analitik M | Sayısal M (200 adım/periyot) |
|---|---:|---|---:|---:|
| Buck | 10 | CCM | 0,4 | 0,4000000573270511 |
| Buck | 200 | DCM | 0,8 | 0,8000489151351174 |
| Boost | 10 | CCM | 1,6666666667 | 1,6665178743317142 |
| Boost | 200 | DCM | 2,3574175621 | 2,3574178119562457 |
| Buck-boost | 10 | CCM | 0,6666666667 | 0,6665199570054589 |
| Buck-boost | 200 | DCM | 1,7888543820 | 1,7888596861741295 |

Maksimum göreli kazanç hatası: 0,00022036051418039548; maksimum göreli güç farkı: 0,000013736696850896735; maksimum çözünürlükler arası göreli kazanç farkı: 0,00000029608752694088025. Eşikler sırasıyla 0,015; 0,025; 0,005. DCM sıfır akım olayı başlangıç eğimiyle yaklaşık bölünür; başlangıç durumları analitik çalışma noktasına yakın seçilir. Fiziksel donanım, başlangıç geçicisi, gerçek kayıp ve kapalı çevrim kontrol kabulü değildir. PDF derlemesi ve görsel inceleme bu testin kapsamında değildir.

## Bölüm 08 — izole dönüştürücüler

2026-12-09. Yerel Python 3 ortamında ch08-isolated.py metni çalıştırıldı; aynı kaynak Git dalına eklendi. DAB 153 faz/gerilim oranı noktası, LLC 423 frekans/yük noktası; iki CSV toplam 576 veri satırı. DAB'ın ideal parça doğrusal integrasyonu analitik SPS güç denklemiyle ve port güç eşitliğiyle 1e-11 göreli / 1e-9 W mutlak toleransta eşleşti. Periyodiklik, işaret simetrisi, LLC seri rezonansında birim kazanç ve flyback yük dengesi assert kontrolleri geçti.

| DAB oranı | Faz (periyot) | Güç (W) | RMS (A) | Tepe (A) |
|---:|---:|---:|---:|---:|
| 0,8 | 0 | 0 | 0,692820323 | 1,2 |
| 0,8 | 0,1 | 73,728 | 2,115088651 | 3,12 |
| 1 | 0,1 | 92,16 | 2,234278407 | 2,4 |
| 1 | 0,25 | 144 | 4,898979486 | 6 |
| 1,2 | 0,25 | 172,8 | 5,411099703 | 7,2 |

Flyback: 1,2 A tepe, 4,32 W, 9,295160031 V, delta=0,387298335, akı salınımı 0,045 T. LLC: seri rezonans 112539,539520 Hz; yüksüz rezonans ölçeği 45944,074618 Hz. Bunlar ideal analitik ve sayısal modellerdir, gerçek ZVS, izolasyon, termal veya donanım kabulü değildir. PDF derlemesi, sayfa taşması ve bağımsız teknik inceleme bekliyor.

## Bölüm 09 — doğrultucular, PFC ve DC bara

2026-12-09. ch09-rectifiers.py metni yerel Python 3 ortamında çalıştırıldı ve aynı kaynak Git dalına eklendi. İdeal tek ve üç faz ortalama doğrultulmuş gerilim 12000 açı örneğinde 1e-7 göreli toleransla analitik ifadeye karşı doğrulandı. Sonlu kaynak dirençli kondansatörlü tek faz köprü 80 periyot boyunca 2000 ve 4000 adım/periyot çözünürlükte toplam 480000 orta nokta adımıyla çalıştırıldı. Son periyottan 4000 satırlı CSV üretildi.

| Ölçüt | İnce çözünürlük |
|---|---:|
| Tek faz ortalama (V) | 43,215183669194765 |
| Üç faz ortalama (V) | 112,27634066019921 |
| Bara ortalama (V) | 58,53300526909361 |
| Bara tepe-tepe (V) | 6,071393846982765 |
| Kaynak RMS (A) | 3,703312657455635 |
| PF | 0,7202944518283177 |
| THD (oran) | 0,9505751865624712 |
| Giriş (W) | 128,03882690644213 |
| Yük (W) | 114,32430230355605 |
| Seri direnç kaybı (W) | 13,714524638871119 |

Maksimum çözünürlük farkı (sekiz ölçüt, göreli): 7,2578400477207694e-6; eşik 0,005. Güç dengesi iki çözünürlükte 0,002 göreli toleransla geçti. İdeal PFC bara 78,90739145173873–81,07788585232146 V; 2,170494400582726 Vpp. 2 J rejenerasyon 80 V/2200 mikro F barayı 90,65418808958479 V'a yükseltti; enerji değişimi doğrulandı.

PFC sonucu analitik enerji modeli, kapalı çevrim PFC simülasyonu değil. Kaynak direnci toplu sentetik parametre. Donanım, gerçek şebeke, mevzuat uyumu, tam PDF ve bağımsız inceleme bu testin kapsamında değildir.

## Bölüm 10 — SVPWM vektör sentezi ve zamanlayıcı kuantalanması

2026-12-09. Yerel Python 3 ortamında ch10-inverters.py çalıştırıldı; aynı hesap kodu Git dalına eklendi. Dört genlik oranı × 720 açı = 2880 referans. Her referansta sektör bekleme süresi, merkezlenmiş duty eşdeğerliği, nominal yedi parçalı dizinin komşu durumları, süre toplamı, duty aralığı, vektör sentezi ve 2000 kademeli kuantalanma sınırı denetlendi. Aşırı modülasyon örneği (0,60 Vdc, 30 derece) reddedildi. 2880 satırlı CSV üretildi.

| Ölçüt | Sonuç |
|---|---:|
| Maksimum ideal vektör hatası | 2,9134418374455476e-14 V |
| Maksimum kuantalanmış vektör hatası | 0,015493846256939899 V |
| Kuantalanma üst sınırı | 0,024 V |
| Örnek T1/Ts | 0,4330127018922193 |
| Örnek T2/Ts | 0,4330127018922193 |
| Örnek T0/Ts | 0,1339745962155614 |
| Örnek da / db / dc | 0,9330127018922193 / 0,5 / 0,0669872981077807 |
| SPWM hat temel RMS sınırı | 29,393876913398135 V |
| SVPWM hat temel RMS sınırı | 33,94112549695428 V |

Çalıştırma çıktısı: PASS: dwell, duty equivalence, sequence adjacency, timer error and overmodulation rejection. Nominal yedi parçalı durum komşuluğu, sıfır süreli parçaların kaldırılmasından sonraki fiziksel geçişleri veya minimum darbeyi kanıtlamaz. Test periyot ortalama sentezidir, motor akımı veya geçici anahtarlama integrasyonu değildir. Donanım, sürücü gecikmesi, EMI, PDF derlemesi ve bağımsız akademik kabul bekliyor.

## Bölüm 11 — ortalama modeller ve sayısal PI

2026-12-09. ch11-control.py yerel Python 3 ortamında çalıştırıldı. Aynı kaynak Git dalına eklendi. İki boost ve üç senkron buck koşulunda toplam 72000 RK4 adımı; üç CSV dosyasında toplam 12803 veri satırı. İlk çalıştırmada diyotlu buck için pozitif akım kontrolü başarısız oldu. Doyumdan çıkışta ters akım oluştuğu için deney açıkça ideal ters akıma izin veren senkron buck ve iki yönlü ideal DC kaynak olarak tanımlandı. Modelin kapsamı değiştirilerek deney yeniden çalıştırıldı ve aşağıdaki kontroller geçti; diyotlu buck için kabul değildir.

| Ölçüt | Sonuç |
|---|---:|
| Boost ilk gerilim eğimi | -303,03030303029993 V/s |
| Boost minimum | 39,99579191872683 V |
| Boost son | 40,67796863075521 V |
| Boost adım inceltme farkı | 8,676041574062765e-8 V |
| Buck adım inceltme farkı | 4,117027268435436e-6 V |
| Buck AW maksimum mutlak integratör | 0,1218305889878968 |
| Buck AW olmadan maksimum mutlak integratör | 1,4515643276197496 |
| Buck AW minimum örneklenmiş akım | -5,275303587553362 A |
| Buck AW son gerilim | 11,999999228340286 V |

PASS: inverse response, equilibrium, refinement, saturation, anti-windup. Anti-windup doyum sonrası toparlanmayı hızlandırdı fakat örnekte hedef altı gerilim ve ters akım oluştu. Ortalama modeller anahtarlama dalgası, fiziksel kaynak kabulü, koruma, MCU zamanlaması ve donanım doğrulaması değildir. PDF derlemesi ve görsel kabul bekliyor.

## Bölüm 12 — fırçalı DC makine ve dört bölgeli enerji dengesi

2026-12-09. ch12-dc-machines.py yerel Python 3 ortamında çalıştırıldı; aynı metin çalışma dalına eklendi. Dört işaretli kararlı nokta × iki zaman çözünürlüğü (100 ve 50 mikro s), her koşul 3 s: 360000 RK4 adımı. İnce çözünürlükten 12004 CSV veri satırı (1 ms örnek aralığı). Elektrik portu, mil portu, bakır ve viskoz sürtünme enerjisi RK4 ara aşamalarıyla birlikte integre edildi.

| Bölge | V (V) | Yük (N m) | Elektrik giriş (W) | Mil çıkış (W) | Son akım (A) | Son hız (rad/s) |
|---|---:|---:|---:|---:|---:|---:|
| Q1 | 15,2 | 0,28 | 60,8 | 28 | 4,0000170379 | 99,9998875603 |
| Q2 | 8,8 | -0,68 | -35,2 | -68 | -3,9999833702 | 99,9998902537 |
| Q3 | -15,2 | -0,28 | 60,8 | 28 | -4,0000170379 | -99,9998875603 |
| Q4 | -8,8 | 0,68 | -35,2 | -68 | 3,9999833702 | -99,9998902537 |

En büyük mutlak enerji artığı tüm adımlarda 2,682100763706785e-9 J (eşik 1e-6 J); iki çözünürlük arasında 1 ms hizalı en büyük hız farkı 3,1070186423676205e-9 rad/s (eşik 1e-5). Her koşul son akım/hız hatası 0,001 A / 0,01 rad/s sınırlarında. PASS: equilibrium, signed power, energy conservation, refinement. Sentetik sabit akılı, ideal iki yönlü port modeli; fırça kaybı, nüve kaybı, PWM, gerçek termal davranış ve kapalı çevrim bölgeler arası geçiş yok. PDF derlemesi, görsel inceleme, gerçek cihaz ölçümü ve bağımsız akademik kabul bekliyor.

## Bölüm 13 — sargı faktörleri, döner MMK ve uzay harmonikleri

2026-12-09. ch13-windings.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. Q=24, p=2, m=3, q=2, elektriksel oluk açısı 30 derece. İki adım (5, 6 oluk), 10 tek harmonik (1–19), 24 zaman açısı, 360 elektriksel uzay örneği. Toplam 17280 uzay-zaman örneği, 480 karmaşık harmonik projeksiyon, 20 sargı faktörü satırı; iki CSV'de toplam 500 satır.

| h | kw (5 oluk, işaretli) | kw (6 oluk, işaretli) | MMK / temel (5) | MMK / temel (6) |
|---:|---:|---:|---:|---:|
| 1 | 0,933012701892 | 0,965925826289 | 1 | 1 |
| 5 | 0,066987298108 | 0,258819045103 | 0,014359353945 | 0,053589838486 |
| 7 | -0,066987298108 | 0,258819045103 | 0,010256681389 | 0,038278456062 |
| 11 | -0,933012701892 | 0,965925826289 | 0,090909090909 | 0,090909090909 |
| 13 | 0,933012701892 | -0,965925826289 | 0,076923076923 | 0,076923076923 |

Bobin kenarı fazörü ve analitik sargı faktörü karşılaştırması 1e-12 toleransında geçti. Fourier projeksiyonu maksimum karmaşık farkı 1,3628870859078257e-15 (eşik 1e-11). PASS: coil phasors, three-phase fundamental, harmonic directions and triplen cancellation. Bu, kesilmiş ideal Fourier serisinin tutarlılık testi; gerçek katman bağlantısı, FEM, doyum, oluk permeansı, rotor kaybı, akustik veya donanım kabulü değil. Ortak stil dosyası okunup gerekli kutu/matematik/grafik bileşenlerinin varlığı kontrol edildi; tam PDF derlemesi ve görsel kabul yapılmadı.

## Bölüm 14 — asenkron makine kararlı eşdeğer devresi

2026-12-09. ch14-induction.py kaynak metni yerel Python 3 ortamında çalıştırıldı; aynı hesap kodu çalışma dalına eklendi. 4 frekans × 2001 kayma noktası = 8004 veri satırı. Faz RMS, statora indirgenmiş parametreler, sabit R1/R2/Rc ve frekansla doğrusal ölçeklenen reaktanslar. Her noktada T devresi/Thévenin rotor akımı farkı <1e-10 A; işaretli güç bilançosu ve moment × rotor hızı eşitliği <1e-8 W. Pozitif ve negatif analitik ekstremumlarda komşu ±0,001 kayma örneğine göre büyüklük kontrolü geçti. Sıfır kaymada rotor admitansı sıfır kullanıldı.

| f (Hz) | V faz RMS | Pozitif devrilme kayması | Te (N m) |
|---:|---:|---:|---:|
| 10 | 9,6 | 0,6199405795983938 | 3,8859410796882092 |
| 25 | 24 | 0,4065186329797252 | 7,584938723031493 |
| 50 | 48 | 0,2339467380969884 | 10,237451420908512 |
| 75 | 48 | 0,16089152948330782 | 5,058320454348555 |

| s (50 Hz) | Pin (W) | Pconv (W) | Te (N m) |
|---:|---:|---:|---:|
| -0,05 | -857,6003083205876 | -1032,7108900483886 | -6,261373064229786 |
| 0 | 51,80559915537789 | 0 | 0 |
| 0,05 | 871,5937489938439 | 725,4527918218047 | 4,861448328347618 |
| 1 | 2094,292847563818 | 0 | 5,225979552951225 |
| 1,2 | 2024,6374159314312 | -141,62821267426625 | 4,50816602567594 |

En büyük mutlak güç artığı 2,7284841053187847e-12 W. PASS: Thevenin equivalence, signed power, torque power, breakdown extrema. CSV: ch14-induction-map.csv, 8004 veri satırı, betik tarafından yeniden üretilebilir. Dinamik akı modeli yalnız analitik giriş olarak yazıldı, bu deneyde entegre edilmedi. Doyum, rotor deri etkisi, mekanik kayıp, sıcaklık, gerçek V/f kontrol çevrimi ve fiziksel test yok. Tam PDF derlemesi ve bağımsız akademik inceleme bekliyor.

## Bölüm 15 — senkron makine, V eğrileri ve klasik rotor açı kararlılığı

2026-12-09. ch15-synchronous.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. 722 güç-açı noktası, 354 V eğrisi noktası, 3 birim PF analitik minimum kontrolü. İki eksen güç denklemi ile karmaşık fazör güç eşitliği 1e-12 pu toleransında geçti. Çıkık kutuplu örnek V=1, E=1,2, Xd=1,1, Xq=0,7 pu, delta=30 derece: P=0,7703962087751788 pu, Q=-0,09420605301437857 pu, I=0,7761347169916554 pu.

Ayrı klasik tek makine-sonsuz bara örneğinde H=3 s, f=50 Hz, Pm=0,8 pu, Pmax=1,5 pu; sönüm sıfır, arıza aktarımı sıfır, arıza sonrası aynı sinüs eğrisi. Arıza süresinde tam çözüm, temizleme sonrası 4 s RK4, 1 ve 0,5 ms zaman adımları. Toplam 24000 RK4 adımı ve 802 salınım örneği. Dört CSV toplam 1878 veri satırı.

| Ölçüt | Sonuç |
|---|---:|
| Başlangıç açı (derece) | 32,23095263550211 |
| İleri kararsız denge (derece) | 147,76904736449788 |
| Kritik açı (derece) | 76,72811026677961 |
| Kritik süre (s) | 0,19256418330710218 |
| Erken temizleme (s) | 0,15405134664568176 |
| Erken koşul tepe açı (rad) | 1,6751200483953745 |
| Geç temizleme (s) | 0,2310770199685226 |
| En büyük enerji fonksiyonu artığı | 6,302673965508099e-7 |
| En büyük açı inceltme farkı (rad) | 7,266663715199684e-8 |

İki çözünürlükte erken koşul ileri bariyeri aşmadı, geç koşul aştı. PASS: dq/phasor power, unity-PF minimum, equal-area classification, energy and refinement. Enerji fonksiyonu normalize güç-açı ölçeğinde, joule değil. Sönümsüz erken koşul asimptotik yerleşme göstermiyor. Geç koşulun büyük açı/hız sapmasında klasik yaklaşımın fiziksel geçerliliği kaybolur. Gerçek şebeke arızası, koruma açma ayarı, AVR dinamiği, alt geçici akım, fiziksel donanım, tam PDF derlemesi ve bağımsız akademik inceleme bu testin kapsamında değil.

## Bölüm 16 — PMSM dinamiği ve ideal BLDC moment dalgalanması

2026-12-09. ch16-pm.py yerel Python 3 ortamında çalıştırıldı, aynı kaynak çalışma dalına eklendi. Sentetik IPMSM: p=4, Rs=0,3 ohm, Ld=1,2 mH, Lq=2 mH, psi=0,045 Wb-sarım, J=0,008 kg m², B=0,001 N m s/rad. Sabit rotor dq gerilimi, başlangıç id=-3 A, iq=5 A, hız 60 rad/s, başlangıç yükü 1,362 Nm; 100 ms'de 0,35 Nm yük artışı. 0,6 s, 50 ve 25 mikro s adımlar; toplam 36000 RK4 adımı. Elektrik, bakır, viskoz ve mil enerjileri durumla birlikte entegre edildi.

| Ölçüt | Sonuç |
|---|---:|
| Başlangıç momenti (Nm) | 1,422 |
| Son id (A) | -1,6256277349687958 |
| Son iq (A) | 6,352124250493329 |
| Son hız (rad/s) | 55,34444992784772 |
| Son moment (Nm) | 1,7646392565495337 |
| Maksimum enerji artığı (J) | 1,049826892085548e-12 |
| Maksimum hız inceltme farkı (rad/s) | 1,0871303857129533e-12 |

Dalga biçimi deneyi: 3600 orta nokta açısı, 5 A tepe faz akımı. Ppm/Epk trapez-altı adım için 10 A, sinüs-sinüs için 7,5 A sabit. Sinüs-altı adım minimum 7,503775892407742, maksimum 8,6602507402643, ortalama 8,269934480979384 A; tepe-tepe/ortalama 0,13984087183718533. Analitik uç değerlerin tam örneklenmemesi nedeniyle örneklenmiş dalgalanma ideal sürekli açı oranından biraz düşüktür. Eşit tepe akım karşılaştırması eşit RMS akım/kayıp değildir. İki CSV toplam 4201 veri satırı.

PASS: dq equilibrium, load response, energy, refinement and ideal commutation. Model sabit dq gerilimli bitki, gerçek FOC kapalı çevrimi değil. BLDC akım referansları ideal ve süreksiz; komütasyon geçici akımı, gerçek Hall kodu, inverter, doyum, termal demanyetizasyon ve fiziksel donanım testi yok. Tam PDF derlemesi, görsel kabul ve bağımsız akademik inceleme bekliyor.

## Bölüm 17 — relüktans, adım motoru ve lineer aktüatör

2026-12-09. ch17-reluctance-step-linear.py yerel Python 3 ortamında çalıştırıldı; aynı hesap kodu çalışma dalına eklendi. SRM sentetik doygun tek faz haritası 4 akım × 361 açı = 1444 örnek. Koenerjinin akım ve mekanik açı türevleri merkezi sonlu farkla karşılaştırıldı; iki türev için 1e-8 mutlak eşik. Stepper ideal sabit genlikli akım vektörü, z=50, Th=0,5 Nm, J=2e-5 kg m², B=0,002, TL=0,1 Nm. Yük altında başlangıç dengesi; tek tam adım 80 ms'de veya 16 mikro-adım 5 ms aralıkla. Aynı son komut zamanı ancak farklı hareket profilleri. Voice-coil ideal sabit K=8 N/A, 12 V, R=2 ohm, L=3 mH, m=0,4 kg, b=5 N s/m, işaretli dış kuvvet 2 N. 50 ve 25 mikro s RK4 adımları. Toplam 64800 RK4 adımı, dört CSV toplam 2527 veri satırı.

| Ölçüt | Sonuç |
|---|---:|
| SRM moment türev maksimum farkı (Nm) | 7,32141014481158e-11 |
| SRM 10 A tepe momenti (Nm) | 0,6964101764848023 |
| Tam adım tepe mutlak elektriksel gecikme (rad) | 1,7721542475852274 |
| 16 mikro-adım tepe mutlak elektriksel gecikme (rad) | 0,3889330972693412 |
| Tam adım son mekanik açı (rad) | 0,02738155842548652 |
| Tam adım son hız (rad/s) | -0,006100501207815306 |
| Mikro-adım son mekanik açı (rad) | 0,02738783556465321 |
| Mikro-adım son hız (rad/s) | 4,366807970397598e-5 |
| Tam adım en büyük açı inceltme farkı (rad) | 1,3226121524378964e-8 |
| Mikro-adım en büyük açı inceltme farkı (rad) | 2,652104564605795e-9 |
| Lineer son akım (A) | 1,0270270270271742 |
| Lineer son hız (m/s) | 1,2432432432432081 |
| Lineer son konum (m) | 0,7321723886047429 |
| Lineer en büyük mutlak enerji artığı (J) | 1,572364183299868e-9 |
| Lineer en büyük hız inceltme farkı (m/s) | 5,817777232186572e-10 |

PASS: coenergy partial derivatives, stepper equilibrium, linear energy and convergence. Stepper son konum toleransı geçti ancak tam adımın son hızı sıfır olmadığından tam yerleşme kabulü değildir. SRM tek faz sentetik harita gerçek çok fazlı komütasyon veya FEM değil; stepper ideal akım, detent ve statik sürtünme yok; voice-coil sınırsız strok varsayımı gerçek donanım değildir. PDF derlemesi, görsel kabul, donanım doğrulaması ve bağımsız akademik inceleme bekliyor.

## Bölüm 18 — makine kayıpları ve iki düğümlü termal model

2026-12-09. ch18-thermal.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. 900 kararlı nokta ve iki geçici yük profili × iki zaman çözünürlüğü (0,5/0,25 s), 1800 s süre, 21600 RK4 adımı, üç CSV toplam 4502 veri satırı. Sentetik ampirik akım vekili I=Tshaft/0,3, elektromanyetik moment sabiti değil; yüksüz kayıp karşılayıcı akım, gerçek inverter ve fiziksel akım denetimi yok. Sabit hız 100 rad/s. Sabit 1,5 Nm veya 60 s periyotla 15 s 3 Nm, 45 s 0 Nm; eşit RMS akım vekili (5 A), farklı ortalama moment ve mekanik enerji.

| Ölçüt | Sonuç |
|---|---:|
| Kararlı 1,5 Nm / 100 rad/s sargı (°C) | 48,45897491027571 |
| Kararlı aynı nokta gövde (°C) | 42,31538494616542 |
| Kararlı sıcak bakır kaybı (W) | 10,23931660685047 |
| Örneklenmiş maksimum verim (2 Nm / 190 rad/s) | 0,8924180742224859 |
| Bu noktanın sargı sıcaklığı (°C) | 78,32409204324924 |
| Sabit yük tepe/son sargı (°C) | 46,94483237149953 |
| Aralıklı yük tepe sargı (°C) | 48,89893446073434 |
| Aralıklı yük son sargı (°C) | 45,22576808387964 |
| Sabit yük son gövde (°C) | 40,99275222039801 |
| Aralıklı yük son gövde (°C) | 40,99111495648582 |
| Maksimum termal enerji artığı (J) | 2,5647750589996576e-10 |
| Maksimum sargı sıcaklığı adım inceltme farkı (K) | 8,714806654097629e-11 |

PASS: thermal fixed point, map bounds, energy, convergence, instability guard. Termal geri besleme g>=1 olan sentetik 10 Nm noktası reddedildi. Haritada gerilim/akım/sıcaklık erişilebilirlik maskesi yok. 1800 s sonunda periyodik termal kararlı durum kabulü yapılmadı; rotor ve sıcak nokta ayrı modellenmedi. IEC 60034-2-1:2024 ve 60034-2-3:2024 kapsamı resmi katalogdan doğrulandı; tam standart uygunluk incelemesi değil. Tam PDF derlemesi, görsel kabul, donanım ölçümleri ve bağımsız akademik inceleme bekliyor.

## Bölüm 19 — Clarke/Park ve dq model tutarlılığı

2026-12-09. ch19-transforms.py yerel Python 3 ortamında çalıştırıldı, aynı kaynak çalışma dalına eklendi. Tohum 19; 10000 rastgele gerilim/akım çifti, sıfır sıra dahil ve rastgele açı. 720 sıra bileşeni örneği, 1001 bağımsız merkez fark akı türevi karşılaştırması (h=1e-7 s), 181 elektriksel açı ofseti. İki CSV toplam 901 veri satırı.

| Ölçüt | Maksimum mutlak fark |
|---|---:|
| Ters dönüşüm (A/V) | 4,263256414560601e-14 |
| Genlik değişmez güç (W) | 1,9895196601282805e-12 |
| Ortonormal güç (W) | 1,3642420526593924e-12 |
| Sıra bileşeni (A) | 2,6789522848988178e-15 |
| dq gerilim (V) | 1,0892584612065548e-9 |

+30 elektriksel derece kestirilen-gerçek açı hatası, kestirilen id=0, iq=5 A: gerçek id=-2,5 A, iq=4,330127018922194 A, IPMSM momenti 1,2210958193360588 Nm (ofsetsiz 1,35 Nm). PASS: inverse, power, sequences, rotating derivative and angle error. Test çift duyarlıklı matematiksel dönüşüm ve bağımsız sayısal türev içindir; dinamik bitki entegrasyonu, FOC, sabit nokta, MCU zamanlama, gerçek donanım ve tam PDF derlemesi doğrulanmadı.

## Bölüm 20 — örneklemeli akım kontrolü ve anti-windup

2026-12-09. ch20-foc.py yerel Python 3 ortamında çalıştırıldı ve aynı kaynak çalışma dalına eklendi. Sentetik IPMSM: Rs=0,3 ohm, Ld=1,2 mH, Lq=2 mH, psi=0,045 Wb-sarım; Ts=100 mikro s, wc=1000 rad/s, Kp=(1,2;2) V/A, Ki=300 V/(A s), Kaw=1000 1/s. Elektriksel hız 240/520/240 rad/s, gerilim sınırı 48/sqrt(3)/18/48/sqrt(3) V; orta stres aralığı 100–200 ms. q referansı 0/5/12/3 A, d referansı sıfır. İdeal dış hız portu, örnek içinde sabit dq gerilimi, kusursuz ölçüm. 3 konfigürasyon × 2 alt adım çözünürlüğü × 3000 kontrol örneği; 108000 RK4 alt adımı, 900 CSV veri satırı.

| Ölçüt | AW (FF+AW) | NoAW (FF) | NoFF (ikisi yok) |
|---|---:|---:|---:|
| Doymuş kontrol örneği | 1000 | 1708 | 1710 |
| 10–100 ms maksimum mutlak id (A) | 0,033737295062193 | 0,033737295062193 | 1,372353395019978 |
| 200–300 ms q hata mutlak integrali (A s) | 0,120719451463020 | 1,879680925548209 | 1,852567556401151 |
| 200–300 ms maksimum mutlak q hatası (A) | 13,69771840938615 | 31,23695040238911 | 31,24484561196589 |
| Son iq (A) | 2,999994787205628 | 3,339883605126022 | 3,098064800814043 |
| Ortak CSV örneklerinde maksimum inceltme farkı (A) | 1,617171507817261e-9 | 1,6812894410023205e-9 | 1,4061305453338946e-9 |

AW örnek tabanlı iki eksen 0,15 A bandına son kalıcı giriş: yaklaşık 32,2 ms (kayıt süresi içinde). Diğer koşullarda kayıt sonuna kadar ortak bant korunmadı. PASS: voltage bound, tracking, anti-windup comparison, decoupling and refinement. Gerilim sınırı gerçek akım sınırı değildir; stres senaryosunda büyük akımlar ve negatif iq oluşabilir. Dinamik mekanik hız, PWM, uygulama gecikmesi, bara enerjisi, akım/termal koruma, doyum, gerçek sensör, RFOC zaman alanı deneyi kapsam dışıdır. Kaynaklar imperix ve MathWorks açık web dokümantasyonu üzerinden incelendi. Tam PDF derlemesi, görsel kabul ve bağımsız akademik inceleme yapılmadı.

## Bölüm 21 — kaskat PMSM servo ve yörünge takibi

2026-12-09. ch21-servo.py yerel Python 3 ortamında çalıştırıldı; kaynak çalışma dalına eklendi. Bölüm 16 IPMSM parametreleri, J=0,008, B=0,002; 100 mikro saniye akım çevrimi, 1 ms hız/konum çevrimi, wc=1000 rad/s, hız doğal frekans hedefi 40 rad/s ve sönüm 0,9, Kpos=12 1/s. 8 A q referansı, 80 rad/s hız komutu, 48/sqrt(3) V gerilim normu sınırı. Akım ve hız PI'da geri hesaplama. 6 rad beşinci derece referans, 0,6 s normal ve 0,12 s stres. Dış yük +0,25 Nm 0,3–0,5 s. 1,4 s, 2/4 RK4 alt adım, 3 konfigürasyon × 2 çözünürlük = 252000 RK4 adımı; 3 CSV toplam 420 satır.

| Ölçüt | Geri besleme | İleri besleme | Hızlı stres |
|---|---:|---:|---:|
| Tepe konum hatası (rad) | 1,3860716766553152 | 0,011389879257751367 | 4,506929328330969 |
| Hata mutlak integrali (rad s) | 0,4999931910550861 | 0,002840978271535561 | 0,5917547680433736 |
| Son konum (gerçek eksi hedef, rad) | -7,236137713295676e-5 | 1,621258341799603e-6 | -6,82651016603586e-7 |
| Son hız (rad/s) | 0,0007694221594284168 | -1,7238921454946427e-5 | 7,25866262707226e-6 |
| Moment doyum örneği (1 ms) | 0 | 0 | 254 |
| Gerilim doyum örneği | 0 | 0 | 0 |
| Tepe örneklenmiş akım normu (A) | 2,4897324996179098 | 2,9092244221355625 | 8,002151248596991 |
| Maksimum ortak örnek inceltme farkı (kendi birimleri) | 8,028244735669432e-12 | 1,0169642905566434e-11 | 5,514396717032355e-10 |

İki kütleli açık bitki analitik antirezonans 63,245553203367585 rad/s (10,065842420897408 Hz), rezonans 103,27955589886444 rad/s (16,437451841639994 Hz); aktarımın sıfır ve kutup denetimi geçti. PASS: tracking, limits, feedforward, refinement, two-mass frequencies. Son konum ve hız kabulü kayıt sonuna ait; hızlı stres profili zamansal takipte başarısızdır. Gerçek akım referans sınırını hafif aşabilir. Rijit yük, ideal açı/ölçüm ve örnekte sabit dq gerilimi; esnek kapalı çevrim/notch deneyi, gerçek PWM, hesaplama gecikmesi, gözlemci dinamiği, DC bara ve donanım koruması dahil değil. Tam PDF derlemesi ve bağımsız akademik inceleme yapılmadı.

## Bölüm 22 — MTPA, alan zayıflatma ve MTPV kapasite zarfı

2026-12-09. ch22-envelope.py yerel Python 3 ortamında çalıştırıldı; aynı hesap kaynak kodu çalışma dalına eklendi. Sentetik IPMSM p=4, Ld=1,2 mH, Lq=2 mH, psi=0,045 Wb-sarım; 45 A tepe akım sınırı, 48/sqrt(3) V kararlı gerilim sınırı. Rs=0 ve 0,3 ohm, 0–1600 rad/s mekanik hız, 20 rad/s adım. 162 koşul, 9000 ve 18000 aralıkla iç içe iki d ızgarası; 4374324 d aday değerlendirmesi. q üst sınırı analitik gerilim ve akım eşitsizlikleriyle hesaplandı. Seçilmiş 12 koşulda 5000 bağımsız alan-uniform polar aday (toplam 60000, tohum 22); uygulanabilir rastgele aday ince ızgarayı 0,001 Nm'den fazla aşmadı. Bu rastgele sınama küresel optimum sertifikası değildir.

| Ölçüt | Sonuç |
|---|---:|
| Karakteristik akım (A) | 37,5 |
| Analitik MTPA id (A) | -20,72620371614901 |
| Analitik MTPA iq (A) | 39,942765045959085 |
| Analitik MTPA momenti (Nm) | 14,758283611987308 |
| Dirençsiz temel mekanik hız (rad/s) | 84,09811859072776 |
| 100 rad/s moment, Rs=0 / 0,3 (Nm) | 14,05175347 / 8,90141505 |
| 400 rad/s moment, Rs=0 / 0,3 (Nm) | 3,94201999 / 2,30921248 |
| 1600 rad/s moment, Rs=0 / 0,3 (Nm) | 0,97499885 / 0,57867874 |
| En büyük moment ızgara inceltme farkı (Nm) | 0,000771518387006509 |
| CSV satırı | 162 |

Gerilim ve akım toleransı 1e-9; inceltme farkı eşiği 0,003 Nm. Dirençsiz MTPA ve uygulanabilir MTPV analitik karşılaştırmaları geçti. 0,02 A/V etkin kısıt yakınlığı eşiğinde Rs=0 için I/IV/V örnekleri 5/8/68, Rs=0,3 için 3/1/77. PASS: current/voltage feasibility, nested grid, polar challenge, analytic MTPA/MTPV. Maksimum moment hesabı kararlı pozitif motor bölgesi; termal ve mekanik kısıt, demanyetizasyon, doyum, negatif moment, gerçek evirici, kapalı çevrim alan zayıflatma deneyi ve donanım ölçümü yok. 45 A ve yüksek hız değerleri ürün ayarı değildir. Tam PDF derlemesi ve bağımsız akademik inceleme bekliyor.

## Bölüm 23 — rotor kestirimi, EMK gözlemcisi, PLL ve anizotropi

2026-12-09. ch23-rotor.py yerel Python 3 ortamında çalıştırıldı; aynı hesap kaynak kodu çalışma dalına eklendi. Analitik sentetik SPMSM işaretleri: Rs=0,3 ohm, L=1,5 mH, psi=0,045 Wb-sarım; iq=3 A, id=0, başlangıç elektriksel açı 0,4 rad, sabit pozitif yön. Gerilim gürültüsü 0,08 V, akım gürültüsü 0,005 A (eksen başına Gaussian standart sapma), tohum 23. Ts=50 mikro s, gözlemci çift kutbu -2500 rad/s, PLL wn=100 rad/s, zeta=0,9. EMK normu >0,5 V iken PLL güncellenir. 0,8 s × 4 koşul = 64000 örnek; son 0,4 s üzerinde geçerli örnek oranı ve sarılmış RMS açı hatası.

| Elektriksel hız (rad/s) | Geçerli oran | RMS açı hatası (derece) |
|---:|---:|---:|
| 0 | 0 | Tanımsız |
| 5 | 0 | Tanımsız |
| 50 | 1 | 2,1449702957243884 |
| 200 | 1 | 8,581475430878049 |

İdeal ters endüktans matrisi: Ld=1,2 mH, Lq=2 mH, 361 açı. Modulo pi maksimum hata 8,881784197001252e-16 rad; N/S yönü belirlenmez. Beş CSV toplam 1001 satır. PASS: observer confidence gate, moving-angle tracking and modulo-pi saliency. Sonuçlar sentetik giriş/çıkış işaretleri, doğru parametreler ve sabit hız içindir; gerçek kapalı çevrim motor, negatif hız ve ivmelenme, bağımsız kilit tespiti, SMO/EKF zaman alanı testi, aktif HFI ve donanım ölçümü yoktur. 0,5 V kapısı örnek tasarım seçimidir, evrensel veya güvenlik eşiği değil. Tam PDF derlemesi, görsel ve bağımsız akademik kabul bekliyor.

## Bölüm 24 — rejeneratif frenleme ve DC bara enerji paylaşımı

2026-12-09. ch24-braking.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. J=0,1 kg m², başlangıç hız 100 rad/s, 50 rad/s² sabit yavaşlama, 2 s, 500 J kinetik enerji. C=20 mF, V0=48 V, sabit dönüşüm verimi 0,9; 4 ohm ortalama fren direnci modeli, 52 V etkinleşme eşiği, enerji geri besleme kazancı 100 1/s. İdeal alıcı gücü ve mekanik paylaşım; gerçek batarya/akım/fren dinamiği yok. Beş koşul × 200/100 mikro saniye adım, 150000 RK4 adımı; 5 CSV toplam 1005 veri satırı.

| Koşul | Tepe bara (V) | Alıcı terminali (J) | Direnç (J) | Mekanik fren (J) | Dönüşüm kaybı (J) | Bara enerji artışı (J) |
|---|---:|---:|---:|---:|---:|---:|
| 300 W + kıyıcı | 53,2774295066 | 404,0112501878 | 45,9887498122 | 0 | 50 | 0 |
| Kıyıcı, kabul yok | 56,0363552566 | 0 | 445,9774998125 | 0 | 50 | 4,0225001875 |
| 150 W + mekanik paylaşım | 48 | 250,0000001249 | 0 | 222,2222220833 | 27,7777777917 | 0 |
| Yalnız mekanik | 48 | 0 | 0 | 500 | 0 | 0 |
| Alıcısız karşı örnek | 217,4948275247 | 0 | 0 | 0 | 50 | 450 |

Maksimum mutlak enerji artığı 6,571099220309407e-11 J (eşik 1e-8 J). Maksimum ortak CSV gerilim inceltme farkı 4,706149481137345e-5 V (eşik 0,005 V). Alıcısız tepe analitik enerji hesabıyla uyuştu. İki kıyıcılı koşul örnek 60 V sınırının altında, mekanik paylaşım bara 48 V. PASS: energy closure, analytic unsunk peak, allocation, voltage refinement. Alıcısız sonuç korumasız matematiksel karşı örnek; gerçek donanım bu gerilime ulaşmadan arızalanabilir. Batarya terminal enerjisi kimyasal depolama enerjisi değildir. Sabit yavaşlama ideal kinematik profil, gerçek makine ve fren kapasitesi, akım dinamiği, anahtarlama, DC/DC kayıpları, BMS, direnç sıcaklığı ve donanım koruması kapsam dışı. Tam PDF derlemesi, görsel kabul ve bağımsız akademik inceleme bekliyor.

## Bölüm 25 — motor/redüktör eşleştirme ve görev çevrimi

2026-12-09. ch25-sizing.py yerel Python 3 ortamında çalıştırıldı; aynı hesap kaynak kodu çalışma dalına eklendi. Sentetik rijit eksen: Jl=0,08, Jm=0,001 kg m², Bl=0,02, Bm=0,0005, sabit dış moment 0,8 Nm; 2 rad ileri ve geri beşinci derece hareket (her biri 0,8 s), iki 0,4 s tutma; toplam 2,4 s. İleri/geri redüktör verimi 0,9/0,85, duruşta ileri moment bağıntısı varsayımı. PMSM id=0, Kt=0,27; sıcaklık bağımlı Rs ve tek düğümlü periyodik termal sabit nokta. 191 oran (1–20, adım 0,1) × 2 çözünürlük (4/2 ms), 343800 hücre örneği. 1391 CSV veri satırı. İdeal geri enerji alıcısı, yarı-kararlı gerilim, verilmiş kinematik yörünge.

| Ölçüt | Sonuç |
|---|---:|
| Ön elemeden geçen oran | 189 (1,2–20) |
| Örneklenen net terminal enerji minimumu | 7:1 |
| Minimum net enerji (J/çevrim) | 1,9487220983518205 |
| Bu noktada tepe dq akım (A) | 1,8394725838526074 |
| dq zaman RMS akım (A) | 0,8449234035832835 |
| Tepe yarı-kararlı gerilim (V) | 6,107989234750409 |
| Tepe motor hızı (rad/s) | 32,81208984503174 |
| Tepe yük momenti (Nm) | 2,2858372674841307 |
| Periyodik tepe termal düğüm (°C) | 25,938128534681173 |
| Bakır enerjisi (J) | 0,7738446634961512 |
| Redüktör kaybı (J) | 0,5391631491413739 |
| Maksimum net enerji inceltme farkı (J) | 1,049171828526596e-5 |
| İnce tarama maksimum çevrim enerji artığı (J) | 2,170486013142181e-14 |

PASS: gearbox passivity, periodic thermal closure, mechanical/electrical energy balance and refinement. Termal çevrim kapanış eşiği 1e-8 K; enerji artığı eşiği 1e-8 J; inceltme eşiği 0,02 J. Salt atalet optimumu sqrt(80), net enerji optimumu değildir. Örnek 7:1 optimumu gerçek ürün tavsiyesi değildir; sonlu ızgara, sabit verim, ideal elektrik portu, tek termal düğüm ve id=0 varsayımı. Gerçek katalog oranları, akım geçicileri, PWM, dinamik takip, redüktör ömrü/ısısı, rezonans, enerji alıcısı, belirsizlik ve donanım kabulü kapsam dışı. Tam PDF derlemesi ve bağımsız akademik inceleme bekliyor.

## Bölüm 26 — ölçüm kalibrasyonu, PWM penceresi ve gerçek zamanlı görevler

2026-12-09. ch26-measurement.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. 10 A faz tepe, 400 Hz elektriksel frekans; 3,3 V ideal 12 bit ADC, 5 mOhm şönt, kazanç 20; 12 mV ofset ve yüzde 1,5 kazanç hatası. İki şönt, B kanalı 0/2/5 mikro saniye kaymalı; kalibrasyonda gerçek parametreler biliniyor. 6 x 2000 açı örneği.

| Kanal kayması (us) | RMS kalibrasyonsuz (A) | RMS kalibre (A) | Maksimum kalibre (A) |
|---:|---:|---:|---:|
| 0 | 0,28301306873398524 | 0,0037908356123660574 | 0,00787915199431591 |
| 2 | 0,29364645945647994 | 0,04117230210750966 | 0,06412446895835093 |
| 5 | 0,3191802500517029 | 0,10271355869677583 | 0,15062233011858356 |

Tek şönt: 50 us periyot, simetrik yedi parçalı SVPWM, aktif yarım bekleme penceresi >=2 us. 601 açı x 5 modülasyon: m=0,1/0,3/0,6/0,9/1 için uygun örnek sayıları 0/291/447/499/509. Toplam 3005 geometri noktası. İki deney 7 CSV, 15005 satır.

Sabit öncelikli tek işlemci, bloklama/jitter yok; FOC (C,T,D)=(12,50,25), hız=(35,500,500), telemetri=(120,1000,1000) us. Analitik cevap süreleri 12/47/215 us; 10 ms, 1 us adımlı simülasyonda aynı maksimumlar, 0 kaçırılan son tarih. FOC C=27 us stres koşulunda kullanım 0,73, cevap süreleri 27/89/344 us, 200 son tarih ihlali. PASS: ADC calibration, skew, dwell eligibility, deadline analysis. PWM pencere deneyi geometrik uygunluk, gerçek rekonstrüksiyon testi değildir. Zamanlama modeli sentetik görev süreleri; MCU WCET, gerçek ADC/DMA gecikmesi, cache, ISR yükü, analog gürültü ve sabit nokta kabulü yok. Tam PDF derlemesi ve bağımsız akademik inceleme bekliyor.

## Bölüm 27 — toplu RLC geçicisi ve giriş filtresi sönümü

2026-12-09. ch27-emc.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. İdeal 48 V basamak, seri L=200 nH, C=2 nF, R=1/10/20 ohm. 2 us, RK4 0,2/0,1 ns; üç koşul ve iki çözünürlük toplam 90000 RK4 adımı. Tepe gerilim tüm entegrasyon noktalarında, enerji artığı her adımda değerlendirildi. 3 CSV 603 veri satırı.

| R (ohm) | İnce tepe (V) | Analitik tepe (V) | İnce enerji artığı (J) | Tepe inceltme farkı (V) |
|---:|---:|---:|---:|---:|
| 1 | 89,0144531684079 | 89,01445886432433 | 2,932851579868015e-17 | 0,0004045390192288778 |
| 10 | 55,82558712799951 | 55,82560967143587 | 6,003303662017491e-17 | 2,233093709946843e-9 |
| 20 | 47,999999999999446 | 48 | 1,5075195933700498e-16 | 2,7711166694643907e-13 |

Filtre: L=10 uH, C=10 uF, dirençli yük 10 ohm, seri R=0,05/1 ohm; 100 Hz–1 MHz 401 logaritmik frekans x 2 koşul, 802 veri satırı.

| Seri R (ohm) | Maksimum örnek kazancı (dB) | 100 kHz kazancı (dB) |
|---:|---:|---:|
| 0,05 | 16,480040785616325 | -31,70582073247923 |
| 1 | 0,15482130823068188 | -31,820354988734717 |

PASS: step peak, energy, refinement, DC gain and damping; toplam 1405 CSV satırı. Analitik tepe ve inceltme farkı eşikleri 0,001 V; enerji artığı eşiği 1e-8 J. Sentetik toplu RLC ve dirençli yüklü filtre; dağıtılmış motor kablosu, gerçek PWM, ortak mod akımı, sabit güçlü yük kararlılığı, LISN, ışıma, bağışıklık veya donanım testi değildir. IEC 61800-3:2022 kapsam bilgisi resmi IEC sayfasından, TI SLVA959B ve ADI filtre açıklaması açık dokümantasyondan kontrol edildi; standardın tam metni ve limitleri incelenmedi. Tam PDF derlemesi, görsel kabul ve bağımsız akademik inceleme bekliyor.

## Bölüm 28 — termal görev çevrimi ve soyut arıza gözetimi

2026-12-09. ch28-protection.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. İki düğüm: Ta=40 °C, Rj=0,5 K/W, Ra=2 K/W, Cj=2 J/K, Cs=20 J/K. 10 s çevrim, 2 s 30 W ve 8 s 4 W; 200 çevrim, RK4 20/10 ms, toplam 300000 entegrasyon adımı. Son çevrimde:

| Ölçüt | Sonuç |
|---|---:|
| Periyodik tepe yonga sıcaklığı (°C) | 71,37052181225124 |
| Başlangıç-son düğüm sıcaklığı maksimum farkı (K) | 0 (sayısal çözünürlükte) |
| Maksimum ısı bilançosu artığı (J) | 6,126560947450344e-8 |
| Tepe sıcaklık adım inceltme farkı (K) | 4,8796806595419184e-9 |

Kapanış ve enerji artığı eşiği 1e-7 (sırasıyla K/J), inceltme eşiği 1e-4 K. 100 sıcaklık CSV örneği. Üç durum ve yedi Boolean giriş için 384 geçiş; arıza halinde gate=false, FAULT'tan RUN'a doğrudan geçiş yok, sağlıklı + durmuş + reset + enable yok ile READY. Altı adımlık ek senaryoda trip, kalıcı enable, enable ile reset reddi, ayrı reset ve enable ile yeniden etkinleşme doğrulandı. İki CSV 484 satır. PASS. Soyut yazılım mantığı, fiziksel gate kesme, bağımsızlık, gerçek zamanlama, güvenli duruş veya sertifikasyon kanıtı değildir; yeni enable kenarı, güç çevrimi ve komut tazeliği ayrıca tasarlanmalıdır. IEC 61800-5-1:2022 ve 61800-5-2:2016+AMD1:2026 kapsam/sürüm bilgileri resmi IEC sayfasından kontrol edildi, normatif tam metin incelenmedi. Tam PDF derlemesi, donanım ve bağımsız akademik inceleme bekliyor.

## Bölüm 29 — integral regresyon ve bağımsız model tahmini

2026-12-09. ch29-identification.py yerel Python 3 ortamında çalıştırıldı, aynı kaynak çalışma dalına eklendi. Sentetik doğrusal DC motor R=0,8 ohm, L=0,004 H, K=0,12 Nm/A, J=0,015 kg m², B=0,003 Nm s/rad. 8 s çoklu sinüs tanılama, 4 s farklı gerilim/yük profili holdout; RK4 0,5 ms ve referans holdout için 0,25 ms; dört çalışmada 48000 adım. Eğitim 16001 örnek, 160 adet 50 ms pencere. Trapez integral, sütun ölçekli MGS QR; akım/hız Gaussian ölçüm gürültüsü 0,001 A/0,01 rad/s, tohum 29; gerilim/yük kesin. İki CSV 8006 satır.

| Parametre | Gürültüsüz | Gürültülü | Gürültülü bağıl hata |
|---|---:|---:|---:|
| R | 0.8000019832263956 | 0.8000020209121738 | 2.526140217229411e-6 |
| L | 0.003999727566864703 | 0.003999624599042769 | 9.385023930785774e-5 |
| K | 0.11999977507895443 | 0.11999916895036436 | 6.925413630343158e-6 |
| J | 0.014999758447392996 | 0.015002768681254445 | 0.00018457875029631587 |
| B | 0.0029999965212294355 | 0.0030028025306804034 | 0.000934176893467864 |

Holdout serbest tahmin RMSE: 0.0004174115492500712 A, 0.002674506245684719 rad/s. İnceltilmiş referansla ortak noktalarda iki değişkenin ayrı birimlerindeki farkların en büyük sayısal değeri 2.235729258615038e-6 (her iki değişken için 1e-4 ilgili birim eşiği). PASS: rank rejection, parameter recovery, independent holdout and step refinement. Bağıl hata eşiği gürültülü 0,05 ve gürültüsüz 0,002; holdout eşikleri 0,05 A/0,1 rad/s. Rütbe eksik regresyon reddedildi. Tek gürültü tohumu; regresör gürültüsü yanlılığı, model uyuşmazlığı, gerçek ölçüm, RLS uygulaması, hedef firmware, SIL/PIL/HIL ve fiziksel kabul testleri kapsam dışı. Tam PDF derlemesi ve akademik inceleme bekliyor.

## Bölüm 30 — bütünleşik vidalı servo ekseni

2026-12-09. ch30-servo.py yerel Python 3 ortamında çalıştırıldı; aynı kaynak çalışma dalına eklendi. 150 mm gidiş/dönüş, 0,6 s hareket + 0,2 s tutma, toplam 1,6 s; 20 mm/tur ideal rijit vida, Jr=0,0002 kg m², Br=0,0001 Nm s/rad, yük viskoz katsayısı 30 Ns/m. Sentetik SPMSM p=4, psi=0,025 Wb-sarım, R=0,3 ohm, Ld=Lq=1 mH; 8 A dq referans limiti. Nominal 20 kg, 48 V ve sabit 20 N; stres 25 kg, 36 V, 0,25–0,35 s ek 15 N. Aynı nominal konum/hız PD (70 rad/s, zeta=0,9) ve dq PI (500 Hz tasarım frekansı), 100 us kontrol örneği, radyal gerilim sınırı ve back-calculation. RK4 50/25 us alt adımları, dört koşul 192000 adım. Başlangıç akımı ön dengelenmiş. İki CSV 322 veri satırı; metrikler 100 us örneklerinde, CSV 10 ms. İnce çözüm:

| Ölçüt | Nominal | Stres |
|---|---:|---:|
| Tepe takip hatası (m) | 2.0481197193488086e-6 | 8.29054881216762e-5 |
| Son 10 ms tutma hata tepesi (m) | 5.294177178049206e-12 | 4.2926803778264855e-10 |
| Tepe dq akımı (A) | 2.639586597563804 | 2.900028162985701 |
| Tepe dq gerilimi (V) | 14.987047013376497 | 15.096167251863676 |
| Tepe motor hızı (rad/s) | 147.26325945436042 | 147.42657752992298 |
| Gerilim projeksiyonu örnek sayısı | 0 | 0 |
| Net terminal enerjisi (J) | 5.579073584732944 | 6.616362178281283 |
| Bakır (J) | 1.3072668192194417 | 1.648045638182221 |
| Viskoz (J) | 4.271806765527932 | 4.278502338204742 |
| Dış kuvvet işi (J) | 2.4257826486432604e-11 | 0.689814202354065 |
| Negatif terminal enerji büyüklüğü (J) | 6.526661072557552 | 7.445500120509701 |
| Pozitif terminal enerjisi (J) | 12.105734657290652 | 14.061862298790667 |
| Maksimum enerji artığı (J) | 1.3261316578281473e-11 | 1.3490658487243581e-11 |
| Tepe hata inceltme farkı (m) | 8.703089891283749e-15 | 1.952604744559494e-14 |

PASS: tracking, hold, current/voltage, energy closure, step refinement. Kabul: nominal tepe hata <100 um, stres <500 um, son 10 ms tutma <20 um, örneklenmiş akım normu <=8,2 A, komut gerilimi <=Vdc/sqrt(3), enerji artığı <1e-6 J, net enerji tutarlılığı <1e-8 J, inceltme <1e-7 m. Gerilim doyumu oluşmadı, anti-windup etkinliği bu deneyle doğrulanmadı. İdeal rijit vida, sabit R/L, sürekli dq gerilim tutma, ideal ölçüm, ideal iki yönlü sabit bara; gerçek PWM, enkoder, mekanik esneklik, vida verimi/ömrü, termal geçici, BMS ve güvenlik donanımı yok. Termal hesap yalnız analitik ortalama ön eleme. Fiziksel doğruluk, SIL/PIL/HIL, FAT/SAT, tam PDF derlemesi ve bağımsız akademik kabul bekliyor. THK ve Modern Robotics açık seçim/yörünge sayfaları kontrol edildi.

## Bölüm 31 — kara ve deniz görev enerjisi, çift itki tahsisi

2026-12-09. ch31-mission.py yerel Python 3 ortamında çalıştırıldı ve aynı hesap kaynağı çalışma dalına eklendi. Her bacak 1000 m, yardımcı yük 25 W, tahrik verimi 0,8, batarya sabit Voc=48 V, Rb=0,12 ohm, 20 Ah, %20 rezerv, 6 A örnek deşarj sınırı. 0,30–2,00 m/s, 0,01 m/s adım. Deniz: kuadratik direnç 12 Ns²/m², iki pervane kT=0,02 N/(tur/s)², kQ=0,0004 Nm/(tur/s)², akıntı 0/0,4/0,8 m/s. Kara: 40 kg, Crr=0,025, hava direnci katsayısı 0,6, eğim 0/0,04 rad. Negatif kara çekiş gücü mekanik fren; rejenerasyon yok.

| Koşul | Enerji-minimum hız (m/s) | Süre (s) | Kimyasal enerji (Wh) | Tepe akım (A) | Uygun aday |
|---|---:|---:|---:|---:|---:|
| Deniz 0 | 0,73 | 2739,72602739726 | 28,748172682806487 | 0,7869812271918277 | 170 |
| Deniz 0,4 | 0,91 | 2724,1430923514445 | 37,632291451427804 | 1,0360769471991311 | 159 |
| Deniz 0,8 | 1,30 | 2476,190476190476 | 66,87144645604909 | 2,025433234005333 | 118 |
| Kara düz | 2,00 | 1000 | 15,468474933002286 | 1,1601356199751713 | 171 |
| Kara eğim | 2,00 | 1000 | 16,69995271656506 | 1,983479633915153 | 171 |

Kara minimumları ızgara üst sınırında. Akıntısız analitik terminal optimum 0,7261328549977167 m/s; ızgara kimyasal minimum 0,73 m/s (fark <0,04 m/s). Pervane terminal katsayısı a=32,64838855621592 W/(m/s)^3. 793 görev CSV veri satırı; her bacak terminal güç artığı <1e-10 W, her görev enerji artığı <1e-7 J. Pervane itki denge ve mil güç pasifliği kontrolü. 1271 kuvvet-moment kombinasyonu (F -80..80 N, 4 N; M -30..30 Nm, 2 Nm), simetrik ±30 N kanal sınırı, 0,6 m açıklık; ortak ölçek tutarlılığı <1e-10. F=50 N, M=12 Nm için kanallar 30 ve 3,333333333333333 N, ölçek 2/3. PASS. Kodda left pozitif yaw katkılı fiziksel sağ kanaldır; right fiziksel sol, metinde eşleme açık. Sabit hız ve akıntı, ideal güç denge modeli, sentetik pervane katsayıları, sabit batarya parametreleri ve sonlu ızgara. Gerçek araç, motor/ESC haritası, BMS, sıcaklık, dinamik rota, tek aktüatör kaybı, hızlanma/dönüş, dalga ve gerçek deniz/zemin deneyleri kapsam dışı. PDF derlemesi, görsel kontrol, bağımsız akademik ve fiziksel kabul bekliyor.

## Bölüm 32 — dayanıklı görev seçimi ve kabul kanıtı denetimi

2026-12-09. ch32-design-audit.py yerel Python 3 ortamında çalıştırıldı; aynı hesap kaynağı çalışma dalına eklendi. 1000 m/bacak; bağımsız gidiş/dönüş su hızları 0,50–2,00 m/s. Kaba 0,05 ve ince 0,02 m/s ızgaraları. 32 sentetik senaryo: akıntı 0,4/0,8 m/s; direnç çarpanı 1/1,2; yardımcı güç 25/35 W; Voc 42/48 V; Rb 0,12/0,18 ohm. Kısıtlar: süre <=3000 s, kimyasal enerji <=85 Wh, akım <=6 A, gerilim >=40 V. Kaba 961 ve ince 5776 ham aday; nominal kabulden geçen 688 ve 4352; ince ızgarada 492 dayanıklı aday. 4352 CSV veri satırı.

| Ölçüt | Nominal optimum | Dayanıklı optimum |
|---|---:|---:|
| Gidiş/dönüş su hızı (m/s) | 0,58 / 0,98 | 0,50 / 1,40 |
| Nominal süre (s) | 2744.546094299789 | 2111.1111111111113 |
| Nominal enerji (Wh) | 35.674093671371025 | 41.01130469464742 |
| En uzun süre (s) | 6280.1932367149775 | 2435.897435897436 |
| En büyük enerji (Wh) | 126.02678283212612 | 80.52372672915288 |
| En büyük akım (A) | 1.8091107694197552 | 3.695810151216635 |
| En düşük gerilim (V) | 41.674360061504444 | 41.334754172781004 |
| 32 senaryo kabulü | Hayır | Evet |

Kaba ve ince dayanıklı optimum aynı çift. Her geçerli bacak güç artığı <1e-9 W; görev enerji artığı <1e-9 Wh. Üç kayıtlı soyut kanıt kapısında yalnız model kanıtı tüm kapıyı geçirmedi; tamamen yapay pozitif fikstür kabul edildi, 18 eksik/FAIL/PENDING/STALE/eski sürüm/çift kayıt mutasyonu reddedildi. PASS: corner feasibility, energy balance, grid comparison and evidence rejection. Bu kapı gerçek test kaydını doğrulamaz ve yayın/ürün güvenliği sertifikası değildir. Sonlu köşe taraması ve hız ızgarası, gerçek ortam veya sürekli belirsizlik garantisi değildir. Fiziksel araç, dinamik kontrol, SOC ve manevra, termal ve güvenlik kabulü kapsam dışı.

32/32 yazım taslağı oluşturuldu. Tam kitap derleme, yeniden üretim regresyonu, kaynakça ve şekil kontrolü, bağımsız akademik inceleme ve yayın onayı bekliyor.
