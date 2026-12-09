# UYM-007 — Algılama, Sensör Füzyonu ve Makine Görüsü

**Durum:** Geliştirme baskısı 0.2.0; 5/38 bölüm ilk taslak, yayın kabulü henüz yok.

- [Kitap planı](book-plan.md)
- [Bölüm 1](chapters/01-algilama-problemi.tex)
- [Bölüm 2](chapters/02-olcum-belirsizligi.tex)
- [Bölüm 3](chapters/03-ornekleme-ve-zaman.tex)
- [Bölüm 4](chapters/04-koordinatlar-ve-se3.tex)
- [Bölüm 5](chapters/05-kalibrasyon-ve-tanimlanabilirlik.tex)
- [Kısım I doğrulama kaydı](validation/part-01.md)
- [Doğrulama kaydı](validation/foundations.md)

Depo kökünden: `make build BOOK=UYM-007`. Ortak pdfLaTeX/biber altyapısı kullanılır.
Sayısal örnek denetimi: `python3 books/UYM-007/simulations/measurement_lab.py`.

Yeni laboratuvar: `python3 books/UYM-007/simulations/timing_geometry_calibration.py`.
