#!/usr/bin/env python3
from collections import Counter
from pathlib import Path
import re
import sys

root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")
files = sorted(root.rglob("*.tex"))
labels = []
errors = []

for path in files:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(
            f"{path}: invalid UTF-8 at byte {exc.start}: {exc.reason}"
        )
        continue

    begins = Counter(re.findall(r"\\begin\{([^}]+)\}", text))
    ends = Counter(re.findall(r"\\end\{([^}]+)\}", text))
    for env in sorted(set(begins) | set(ends)):
        if begins[env] != ends[env]:
            errors.append(f"{path}: environment {env}: {begins[env]} begin / {ends[env]} end")
    labels.extend((label, path) for label in re.findall(r"\\label\{([^}]+)\}", text))

counts = Counter(label for label, _ in labels)
for label, count in counts.items():
    if count > 1:
        locations = [str(path) for item, path in labels if item == label]
        errors.append(f"duplicate label {label}: {locations}")

if errors:
    print("\n".join(errors))
    sys.exit(1)

print(f"LaTeX structure OK: {len(files)} files, {len(labels)} labels.")
