# Bölüm 10–12 — Aktif dalga sensörleri doğrulaması

2026-12-09: active_wave_lab.py ile aynı kaynak metni Python/NumPy ortamında çalıştırıldı; tüm assertion kontrolleri geçti.

| Deney | Sonuç |
|---|---|
| Optik 1 ns zaman adımı | 0,149896229 m |
| 20 MHz faz belirsizlik periyodu | 7,49481145 m |
| LiDAR Jacobianı merkezî fark en büyük mutlak fark | 1,53934e-9 |
| 101 noktalı ideal düzlem, salt öteleme deskew | 0,2 m maksimum hata -> 0 m |
| 128 x 256 radar matrisi | FFT tepe (84,40), kaydırılmış Doppler ekseni |
| Radar hedefi | 5,99584916 m; 6,0834508523 m/s |
| İdeal CA-CFAR, K=32, 200000 bağımsız deneme, tohum 7011 | alpha=7,710008344; 209 yanlış alarm; Pfa=0,001045 |
| Sonar 80 ms, 1500 m/s | 60 m; 10 m/s hız hatası 0,4 m |
| Sonar 20 kHz bant | 0,0375 m ideal menzil ayrımı |
| İki tabaka kırılma açısı | 30,898147825 derece |
| DVL ideal hız | (0,8; -0,3; 0,1) m/s |
| DVL rütbesi | 4 ışında ve her tek ışın kaybında 3 |

Çalıştırma: python3 books/UYM-007/simulations/active_wave_lab.py (NumPy).
CFAR testi yalnız bağımsız üstel gürültü güç hücreleri için geçerlidir. FFT testi ayrılabilir bin merkezli hedef modelidir. Deskew testi gerçek hareket kestirimi, dönme veya dinamik hedef içermez. DVL testi gürültüsüz sabit geometriyi kapsar. Fiziksel RF, akustik ve optik sistem deneyleri yapılmamıştır. LaTeX/biber derleme ve PDF görsel kabulü beklemektedir.
