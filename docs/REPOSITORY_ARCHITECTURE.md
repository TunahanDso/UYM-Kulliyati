# Depo Mimarisi

```text
UYM-Kulliyati/
├── books/                  # UYM-001 ... UYM-050
├── shared/                 # ortak LaTeX sınıfı, kutular, renkler ve makrolar
├── templates/              # yeni kitap ve bölüm şablonları
├── docs/                   # editoryal, görsel ve kalite standartları
├── tools/                  # statik kontroller ve üretim araçları
└── .github/workflows/      # otomatik derleme
```

Her aktif kitap aşağıdaki yapıya genişler:

```text
UYM-XXX/
├── main.tex
├── book.yml
├── references.bib
├── book-plan.md
├── frontmatter/
├── parts/
├── chapters/
├── figures/
│   ├── tikz/
│   ├── plots/
│   ├── diagrams/
│   └── generated/
├── simulations/
│   ├── python/
│   └── data/
├── code/
├── validation/
└── cover/
```
