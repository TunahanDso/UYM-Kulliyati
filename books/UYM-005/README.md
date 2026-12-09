# UYM-005 — Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri

**Durum:** Geliştirme taslağı; 32 planlanan bölümden 32 yazılmış taslak (100%). Henüz yayın veya editoryal kabul yok.

## Derleme ve deney

```sh
cd books/UYM-005
latexmk -pdf -interaction=nonstopmode -halt-on-error main.tex
python simulations/python/ch01-energy.py
python simulations/python/ch02-ac-power.py
python simulations/python/ch03-magnetics.py
python simulations/python/ch04-actuator.py
python simulations/python/ch05-devices.py
python simulations/python/ch06-switching.py
python simulations/python/ch07-converters.py
python simulations/python/ch08-isolated.py
python simulations/python/ch09-rectifiers.py
python simulations/python/ch10-inverters.py
python simulations/python/ch11-control.py
python simulations/python/ch12-dc-machines.py
python simulations/python/ch13-windings.py
python simulations/python/ch14-induction.py
python simulations/python/ch15-synchronous.py
python simulations/python/ch16-pm.py
python simulations/python/ch17-reluctance-step-linear.py
python simulations/python/ch18-thermal.py
python simulations/python/ch19-transforms.py
python simulations/python/ch20-foc.py
python simulations/python/ch21-servo.py
python simulations/python/ch22-envelope.py
python simulations/python/ch23-rotor.py
python simulations/python/ch24-braking.py
python simulations/python/ch25-sizing.py
python simulations/python/ch26-measurement.py
python simulations/python/ch27-emc.py
python simulations/python/ch28-protection.py
python simulations/python/ch29-identification.py
python simulations/python/ch30-servo.py
python simulations/python/ch31-mission.py
python simulations/python/ch32-design-audit.py
```

Ortak UYM LaTeX altyapısı, kaynakça, vektörel kapak, teknik şekiller ve Python simülasyonu kullanılır. PLAN.md kapsamı; VALIDATION.md sayısal denetimleri içerir. CSV çıktıları betikle üretilir. Gerçek cihaz ölçümü değildir.

Bu dal kitap 4 ve Scholar yayın hattına dokunmaz. PDF derlemesi, görsel inceleme ve kaynak doğrulaması tamamlanmadan yayınlanmamalıdır.

## Bütünleşik tasarım dosyası

`design-dossier/` örnek gereksinim, arayüz, karar ve kanıt kayıtları sunar. Bunlar öğretim amaçlıdır; fiziksel kabul yerine geçmez. Yazım tamamlandı; son yayın denetimi tamamlanmadı.
