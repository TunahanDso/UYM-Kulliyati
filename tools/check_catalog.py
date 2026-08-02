#!/usr/bin/env python3
from pathlib import Path
import sys

root = Path(__file__).resolve().parents[1]
books = root / "books"
expected = [f"UYM-{i:03d}" for i in range(1, 51)]
missing = [name for name in expected if not (books / name / "book.yml").exists()]

if missing:
    print("Missing book metadata:", ", ".join(missing))
    sys.exit(1)

print("Catalog OK: 50 book directories and metadata files found.")
