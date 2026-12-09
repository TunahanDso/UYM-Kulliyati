# UYM-006 / Bölüm 01 — doğrulama kaydı

Tarih: 2026-12-09. Kapsam: ideal düzlemsel 2R eğitim modeli.

- Depodaki Python blob SHA-1: `b52840f33c170d814ab1a9b80c4324d179858c4e`. Yerel çalıştırılan kopyanın `git hash-object` sonucu aynı.
- `python3 simulations/python/ch01_planar.py`: PASS; 1000 deterministik tohumlu rastgele konfigürasyon; ileri/ters kinematik, erişilemez/sonlu olmayan hedefler, determinant özdeşliği, tekil pozlar ve sanal güç testi.
- Merkezi fark adımı: 1e-6 rad. En büyük analitik/sonlu fark Jacobian elemanı farkı: 1.321273090937325e-10 m/rad; eşik 1e-8 m/rad.
- Hedef (0.45,0.25) m için iki IK dalı: (-0.11363523415010714, 1.5082555649984053) ve (1.127832242934781, -1.5082555649984053) rad.
- CSV üretildi: 361 veri satırı + başlık, -180 ile 180 derece arası.
- Manifest: 31 planlı toplam bölüm, 1 draft, 30 planned; main.tex sadece yazılı bölümü içerir.

Bekleyen kapılar: LaTeX/biber derleme, PDF görsel incelemesi, tüm şekil kaynaklarının ayrıştırılması, bağımsız teknik/editoryal inceleme. Fiziksel test yok. Bölüm durumu draft kalır.
