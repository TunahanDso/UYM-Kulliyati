# UYM-005 — Güç Elektroniği, Elektrik Makineleri ve Hareket Sistemleri

**Durum:** Geliştirme taslağı; 32 planlanan bölümden 32 yazılmış taslak (100%). 32/32 sayısal deney betiği 2026-12-09 tarihinde temel sürümle birebir eşleşerek regresyonu geçti. Henüz yayın veya editoryal kabul yok.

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

## Toplu regresyon

```sh
python tools/run-regression.py --baseline 186553b741de7612f7748e991f8586d19c6c414d --output regression-results.json
```

Bkz. [2026-12-09 regresyon kaydı](audits/2026-12-09-regression.md). Bu koşu PDF derlemesi veya akademik kabul değildir.

## Kaynak ön denetimi

`python tools/check-source.py` sabit LaTeX dosya ağacını ve kaynakça/etiket tutarlılığını denetler. [Ön denetim kaydı](audits/2026-12-09-source-preflight.md) tamamlanan ve bekleyen kontrolleri ayırır. Tam PDF derlemesi ve akademik yayın onayı bekliyor.
