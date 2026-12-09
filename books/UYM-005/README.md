# UYM-005 — Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri

**Durum:** Geliştirme taslağı; 32 planlanan bölümden 1 yazılmış taslak (3,125%). Henüz yayın veya editoryal kabul yok.

## Derleme ve deney

```sh
cd books/UYM-005
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
python simulations/python/ch01-energy.py
```

Ortak UYM LaTeX altyapısı, kaynakça, vektörel kapak, teknik şekiller ve Python simülasyonu kullanılır. PLAN.md kapsamı; VALIDATION.md ilk sayısal denetimi içerir. CSV çıktıları betikle üretilir. Gerçek cihaz ölçümü değildir.

Bu dal kitap 4 ve Scholar yayın hattına dokunmaz. PDF derlemesi, görsel inceleme ve kaynak doğrulaması tamamlanmadan yayınlanmamalıdır.
