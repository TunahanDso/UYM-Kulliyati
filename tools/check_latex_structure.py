#!/usr/bin/env python3
from collections import Counter
from pathlib import Path
import re
import sys

root = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")).resolve()
files = sorted(root.rglob("*.tex"))
labels = []
errors = []
checked_inputs = set()


def without_comments(text: str) -> str:
    """Remove ordinary LaTeX comments while preserving escaped percent signs."""
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", line) for line in text.splitlines())


def input_candidates(source: Path, target: str) -> list[Path]:
    raw = Path(target)
    variants = [raw] if raw.suffix else [raw, Path(f"{target}.tex")]
    candidates = []
    for variant in variants:
        candidates.append((root / variant).resolve())
        candidates.append((source.parent / variant).resolve())
    return candidates


for path in files:
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        errors.append(f"{path}: invalid UTF-8 at byte {exc.start}: {exc.reason}")
        continue

    clean_text = without_comments(text)
    begins = Counter(re.findall(r"\\begin\{([^}]+)\}", clean_text))
    ends = Counter(re.findall(r"\\end\{([^}]+)\}", clean_text))
    for env in sorted(set(begins) | set(ends)):
        if begins[env] != ends[env]:
            errors.append(f"{path}: environment {env}: {begins[env]} begin / {ends[env]} end")

    labels.extend((label, path) for label in re.findall(r"\\label\{([^}]+)\}", clean_text))

    for target in re.findall(r"\\(?:input|include)\{([^}]+)\}", clean_text):
        target = target.strip()
        if not target or any(marker in target for marker in ("\\", "#", "$")):
            continue
        key = (path, target)
        if key in checked_inputs:
            continue
        checked_inputs.add(key)
        candidates = input_candidates(path, target)
        if not any(candidate.is_file() for candidate in candidates):
            rel_source = path.relative_to(root)
            errors.append(f"{rel_source}: missing input '{target}'")

counts = Counter(label for label, _ in labels)
for label, count in counts.items():
    if count > 1:
        locations = [str(path.relative_to(root)) for item, path in labels if item == label]
        errors.append(f"duplicate label {label}: {locations}")

if errors:
    print("\n".join(errors))
    sys.exit(1)

print(
    f"LaTeX structure OK: {len(files)} files, {len(labels)} labels, "
    f"{len(checked_inputs)} input dependencies."
)
