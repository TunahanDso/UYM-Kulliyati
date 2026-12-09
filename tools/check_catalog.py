#!/usr/bin/env python3
import json
import re
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
books = root / "books"
plan = json.loads((root / "engineering-plan.json").read_text(encoding="utf-8"))
original = {f"UYM-{i:03d}" for i in range(1, plan["original_books"] + 1)}
active = original | {row["book_id"] for row in plan["books"]}
retired = {row["book_id"] for row in plan["retired_books"]}
catalog = re.findall(r"^\| \[(UYM-\d{3})\]\(books/\1/\)", (root / "CATALOG.md").read_text(encoding="utf-8"), re.M)
actual = {p.name for p in books.iterdir() if p.is_dir() and re.fullmatch(r"UYM-\d{3}", p.name)}
errors = []
if len(active) != plan["total_books"] or len(active) != len(catalog) or set(catalog) != active:
    errors.append("Active catalog and engineering plan disagree")
if active & retired or any(row["department"] in plan["excluded_departments"] for row in plan["books"]):
    errors.append("Retired book or excluded department in active plan")
if actual != active:
    errors.append(f"Book directories differ: missing={sorted(active - actual)}, unexpected={sorted(actual - active)}")
missing = sorted(name for name in active if not (books / name / "book.yml").is_file())
if missing:
    errors.append(f"Missing metadata: {missing}")
if errors:
    print("\n".join(errors))
    sys.exit(1)
print(f"Catalog OK: {len(active)} active book directories; {len(retired)} retired codes.")
