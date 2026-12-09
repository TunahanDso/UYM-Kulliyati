# UYM-005 — Yeniden kullanılabilir tasarım dosyası

Eğitim taslağıdır; ürün, yayın, güvenlik veya saha kabulü değildir. Gerçek proje için her örnek değeri ve kanıtı güncelleyin.

- requirements.csv: üst gereksinim, eşik, ortam, yöntem, sorumlu, sürüm ve durum.
- interfaces.csv: fiziksel ve yazılım port sözleşmeleri.
- evidence.csv: gereksinim/test/sürüm ve gerçek kanıt bağlantıları.
- decisions.md: alternatif, gerekçe, marj, risk, yeniden açılma koşulu.
- Risk kayıtları, BOM/çizim, model ve kalibrasyon, test prosedürü, ham kayıtlar, bağımsız inceleme ve onay ayrıca proje bazında eklenmelidir.

Bölüm 32'nin sayısal çalışmasını yeniden üretmek için:
```sh
cd books/UYM-005
python simulations/python/ch32-design-audit.py
```

Gerçek kanıt oluşmadan bekleyen satırı PASS yapmayın. Bir örnek model PASS sonucu fiziksel test yerine kullanılamaz. Sürüm değişiminde etki analizi yapılır.
