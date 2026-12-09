"""UYM-007 release checks. No network or publishing operations."""
import argparse
import collections
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

EXPECTED_CHAPTERS = 38
LABS = (
    'measurement_lab.py', 'timing_geometry_calibration.py', 'sensor_lab.py',
    'environment_gnss_lab.py', 'active_wave_lab.py', 'estimation_lab.py',
    'nonlinear_particle_lab.py', 'tracking_smoothing_lab.py', 'camera_lab.py',
    'image_feature_lab.py', 'multiview_lab.py', 'flow_cloud_lab.py',
    'registration_metrics_lab.py', 'calibration_fusion_lab.py',
    'integration_replay_lab.py', 'health_compute_lab.py',
    'integrated_robot_metrology_lab.py', 'system_acceptance_lab.py',
)


def uncomment(s):
    # Project sources use ordinary TeX comments; not a general TeX parser.
    return re.sub(r'(?<!\\)%[^\n]*', '', s)


def audit(book):
    main = uncomment((book / 'main.tex').read_text(encoding='utf-8'))
    inputs = re.findall(r'\\input\{([^}]+)\}', main)
    paths = [book / (p if p.endswith('.tex') else p + '.tex') for p in inputs]
    chapters = [p for p in paths if p.parent == book / 'chapters']
    errors = []
    if len(chapters) != EXPECTED_CHAPTERS or len(set(chapters)) != EXPECTED_CHAPTERS:
        errors.append('chapter input count or uniqueness mismatch')
    if sorted(chapters) != chapters:
        errors.append('chapter input order mismatch')
    if set(chapters) != set((book / 'chapters').glob('*.tex')):
        errors.append('chapter files and main inputs differ')
    sources = [main]
    for p in paths:
        if not p.is_file():
            errors.append('missing input: ' + str(p))
            continue
        s = uncomment(p.read_text(encoding='utf-8'))
        sources.append(s)
        if p in chapters and len(re.findall(r'\\chapter\{', s)) != 1:
            errors.append('chapter heading mismatch: ' + p.name)
    source = '\n'.join(sources)
    labels = collections.Counter(re.findall(r'\\label\{([^}]+)\}', source))
    refs = re.findall(r'\\(?:ref|eqref|autoref|cref|Cref)\{([^}]+)\}', source)
    refs = {v.strip() for row in refs for v in row.split(',')}
    bib = (book / 'references.bib').read_text(encoding='utf-8')
    keys = collections.Counter(re.findall(r'@\w+\s*\{\s*([^,\s]+),', bib))
    cites = re.findall(r'\\(?:cite|parencite|textcite)\{([^}]+)\}', source)
    cites = {v.strip() for row in cites for v in row.split(',')}
    for title, values in [('duplicate labels', [k for k,v in labels.items() if v>1]),
                          ('unresolved references', sorted(refs-labels.keys())),
                          ('duplicate bib keys', [k for k,v in keys.items() if v>1]),
                          ('unresolved citations', sorted(cites-keys.keys()))]:
        if values:
            errors.append(title + ': ' + ', '.join(values))
    return {'chapters': len(chapters), 'labels': len(labels),
            'bibliography_entries': len(keys), 'errors': errors}


def run_labs(book):
    env = os.environ.copy()
    env.pop('PYTHONOPTIMIZE', None)
    env.update(OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1')
    results = []
    for name in LABS:
        p = book / 'simulations' / name
        if not p.is_file():
            results.append({'name': name, 'status': 'FAIL', 'error': 'missing file'})
            continue
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        try:
            run = subprocess.run([sys.executable, '-B', str(p)], cwd=book,
                                 env=env, capture_output=True, text=True,
                                 timeout=180, check=False)
            row = {'name': name, 'status': 'PASS' if run.returncode == 0 else 'FAIL',
                   'sha256': digest, 'returncode': run.returncode,
                   'stdout': run.stdout, 'stderr': run.stderr}
        except (OSError, subprocess.TimeoutExpired) as exc:
            row = {'name': name, 'status': 'FAIL', 'sha256': digest, 'error': str(exc)}
        results.append(row)
        print(row['status'], name, flush=True)
    return results


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--book', type=Path, default=Path(__file__).resolve().parents[1])
    ap.add_argument('--labs-only', action='store_true')
    ap.add_argument('--static-only', action='store_true')
    ap.add_argument('--report', type=Path)
    args = ap.parse_args()
    if args.labs_only and args.static_only:
        ap.error('choose at most one mode')
    if not __debug__:
        ap.error('do not use optimized Python')
    book = args.book.resolve()
    report = {'python': sys.version, 'book': str(book),
              'scope': 'source checks and lab exit status, not PDF or physical acceptance'}
    if not args.labs_only:
        report['static'] = audit(book)
    if not args.static_only:
        report['labs'] = run_labs(book)
    ok = not report.get('static', {}).get('errors') and all(
        r['status'] == 'PASS' for r in report.get('labs', []))
    report['status'] = 'PASS' if ok else 'FAIL'
    if args.report:
        args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k != 'labs'}, ensure_ascii=False, indent=2))
    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
