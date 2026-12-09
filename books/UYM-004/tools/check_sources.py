#!/usr/bin/env python3
"""Static checks for the UYM-004 source graph (not a TeX parser)."""
from collections import Counter
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]

def audit(root):
    root = root.resolve()
    errors = []
    sources = {}
    active = set()

    def load(path):
        path = path.resolve()
        if not path.is_relative_to(root):
            errors.append(f"source escapes book root: {path}")
            return
        if path in active:
            errors.append(f"include cycle: {path.relative_to(root)}")
            return
        if path in sources:
            errors.append(f"repeated include: {path.relative_to(root)}")
            return
        try:
            content = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"cannot read {path}: {exc}")
            return
        name = path.relative_to(root).as_posix()
        sources[path] = content
        active.add(path)
        for inc in re.findall(r"\\input\{([^{}]+)\}", content):
            child = root / inc
            if child.suffix != ".tex":
                child = child.with_suffix(".tex")
            load(child)
        active.remove(path)

    load(root / "main.tex")
    main = sources.get(root / "main.tex", "")
    manifest = (root / "chapters/manifest.yml").read_text(encoding="utf-8")
    entries = re.findall(
        r'(?m)^  - number: (\d+)\s*\n    title: "([^"]+)"\s*\n    part: (\d+)\s*\n    status: (\w+)', manifest
    )
    expected = list(range(1, 31))
    if [int(x[0]) for x in entries] != expected:
        errors.append("chapter manifest is not 1..30")
    if any(x[3] not in {"draft", "done"} for x in entries):
        errors.append("complete draft contains non-authored chapters")
    chapter_inputs = re.findall(r"\\input\{chapters/(\d+)-[^}]+\}", main)
    if list(map(int, chapter_inputs)) != expected:
        errors.append("main chapter order differs from manifest")
    if len(re.findall(r"\\input\{parts/", main)) != 6:
        errors.append("expected six part inputs")
    bibliography = (root / "references.bib").read_text(encoding="utf-8")
    keys = re.findall(r"@\w+\s*\{\s*([^,\s]+)\s*,", bibliography)
    for key, count in Counter(keys).items():
        if count > 1:
            errors.append(f"duplicate bibliography key: {key}")

    labels = {}
    refs = []
    cites = []
    for path, content in sources.items():
        name = path.relative_to(root).as_posix()
        begins = Counter(re.findall(r"\\begin\{([^}]+)\}", content))
        ends = Counter(re.findall(r"\\end\{([^}]+)\}", content))
        if begins != ends:
            errors.append(f"environment imbalance: {name}: {begins - ends}/{ends - begins}")
        for label in re.findall(r"\\label\{([^}]+)\}", content):
            if label in labels:
                errors.append(f"duplicate label {label}: {labels[label]} / {name}")
            labels[label] = name
        for match in re.finditer(r"\\(?:ref|pageref|eqref|cref|Cref)\{([^}]+)\}", content):
            refs.extend((name, s.strip()) for s in match[1].split(","))
        for match in re.finditer(r"\\(?:cite|parencite|textcite|autocite)(?:\[[^\]]*\]){0,2}\{([^}]+)\}", content):
            cites.extend((name, s.strip()) for s in match[1].split(","))
        for asset in re.findall(r"(?:\\lstinputlisting(?:\[[^\]]*\])?|table\[[^\]]*\])\s*\{([^}]+)\}", content):
            if not (root / asset).is_file():
                errors.append(f"missing literal asset {asset}: {name}")
    for name, label in refs:
        if label not in labels:
            errors.append(f"unknown literal reference {label}: {name}")
    for name, key in cites:
        if key not in keys:
            errors.append(f"unknown citation {key}: {name}")

    figures = (root / "figures/manifest.yml").read_text(encoding="utf-8")
    records = re.findall(
        r"(?m)^  - id: (\S+)\s*\n    chapter: (\d+)\s*\n    source: (\S+)\s*\n    status: (\w+)", figures
    )
    ids = [r[0] for r in records]
    if len(ids) != len(set(ids)):
        errors.append("duplicate figure manifest ID")
    actual = {key: name for key, name in labels.items() if key.startswith("fig:")}
    for key, chapter, source, status in records:
        if actual.get(key) != source:
            errors.append(f"figure source mismatch {key}: {source} != {actual.get(key)}")
        if not source.startswith(f"chapters/ch{int(chapter):02d}/"):
            errors.append(f"figure chapter mismatch: {key}")
        if status not in {"draft", "done"}:
            errors.append(f"figure not authored: {key}")
    if set(ids) != set(actual):
        errors.append(f"figure manifest mismatch: missing={set(actual)-set(ids)}, extra={set(ids)-set(actual)}")
    print(f"Source graph: {len(sources)} TeX files, {len(chapter_inputs)} chapters, "
          f"{len(actual)} figure labels, {len(keys)} bibliography keys")
    if errors:
        for error in errors:
            print("ERROR:", error, file=sys.stderr)
        return 1
    print("Static source gate PASS (literal patterns only; final TeX and visual gates still required)")
    return 0

if __name__ == "__main__":
    sys.exit(audit(ROOT))
