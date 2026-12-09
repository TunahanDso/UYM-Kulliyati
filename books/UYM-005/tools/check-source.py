"""Static UYM-005 source preflight, not a TeX compiler or scholarly review."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys


def check(root):
    root = root.resolve()
    errors, seen, active, labels, refs, cites = [], set(), set(), [], [], []
    counts = Counter()

    def visit(path):
        path = path.resolve()
        if not path.is_relative_to(root):
            errors.append(f'outside book: {path}'); return
        name = str(path.relative_to(root))
        if path in active:
            errors.append(f'cyclic input: {name}'); return
        if path in seen:
            errors.append(f'repeated input: {name}'); return
        if not path.is_file():
            errors.append(f'missing input: {name}'); return
        seen.add(path); active.add(path)
        counts['tex_files'] += 1
        s = re.sub(r'(?<!\\)%[^\n]*', '', path.read_text(encoding='utf-8'))
        stack = []
        for m in re.finditer(r'\\(begin|end)\{([^{}]+)\}', s):
            op, env = m.groups()
            if op == 'begin': stack.append(env)
            elif not stack or stack.pop() != env:
                errors.append(f'{name}: mismatched end {env}')
        if stack: errors.append(f'{name}: unclosed environments {stack}')
        labels.extend(re.findall(r'\\label\{([^{}]+)\}', s))
        for dest, pattern in [(refs, r'\\(?:ref|eqref|pageref|autoref|cref|Cref)\{([^{}]+)\}'),
                              (cites, r'\\(?:cite|parencite|textcite|autocite)(?:\[[^\]]*\]){0,2}\{([^{}]+)\}')]:
            for m in re.finditer(pattern, s):
                dest.extend((name, k.strip()) for k in m[1].split(','))
        for m in re.finditer(r'\\(?:input|include)\{([^{}]+)\}', s):
            raw = m[1]
            child = root / (raw if raw.endswith('.tex') else raw + '.tex')
            if raw.startswith('chapters/'): counts['chapter_inputs'] += 1
            if raw.startswith('figures/'): counts['figure_inputs'] += 1
            visit(child)
        active.remove(path)

    visit(root / 'main.tex')
    bib = root / 'references.bib'
    keys = []
    if bib.is_file():
        keys = re.findall(r'@\w+\s*\{\s*([^,\s{}]+)\s*,', bib.read_text(encoding='utf-8'))
    else: errors.append('missing references.bib')
    for kind, values in [('label', labels), ('bib key', keys)]:
        errors.extend(f'duplicate {kind}: {k}' for k, n in Counter(values).items() if n > 1)
    for name, k in refs:
        if k not in labels: errors.append(f'{name}: undefined label {k}')
    for name, k in cites:
        if k not in keys: errors.append(f'{name}: undefined citation {k}')
    if counts['chapter_inputs'] != 32:
        errors.append(f"expected 32 chapters, found {counts['chapter_inputs']}")
    counts.update(labels=len(labels), reference_uses=len(refs), citation_uses=len(cites), bibliography_keys=len(keys))
    return {'counts': dict(counts), 'errors': errors, 'pass': not errors}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    report = check(args.root)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report['pass'] else 1


if __name__ == '__main__':
    sys.exit(main())
