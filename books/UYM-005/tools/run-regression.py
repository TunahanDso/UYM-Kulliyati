"""Run all 32 UYM-005 experiments and retain machine-readable evidence.
No physical acceptance or editorial release is implied.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import subprocess
import sys
import time


def git_blob(path):
    raw = path.read_bytes()
    return hashlib.sha1(f'blob {len(raw)}\0'.encode() + raw).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path('regression-results.json'))
    parser.add_argument('--baseline', required=True, help='Source commit ID; hashes below identify actual executed bytes.')
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    scripts = sorted((root / 'simulations' / 'python').glob('ch[0-9][0-9]-*.py'))
    numbers = [int(re.match(r'ch(\d\d)-', p.name)[1]) for p in scripts]
    if numbers != list(range(1, 33)):
        parser.error(f'Expected exactly one script for chapters 01–32; found {numbers}')
    env = dict(os.environ)
    env.pop('PYTHONOPTIMIZE', None)
    def execute(path):
        start = time.monotonic()
        row = {'path': str(path.relative_to(root)), 'git_blob_sha1': git_blob(path)}
        try:
            run = subprocess.run([sys.executable, '-E', str(path)], cwd=root, env=env,
                                 text=True, capture_output=True, timeout=300)
            row.update(exit_code=run.returncode, stdout=run.stdout, stderr=run.stderr)
        except subprocess.TimeoutExpired as exc:
            row.update(exit_code=-1, stdout=str(exc.stdout or ''), stderr='timeout')
        row['seconds'] = round(time.monotonic() - start, 3)
        row['pass'] = row['exit_code'] == 0 and 'PASS' in row['stdout']
        print(f"{path.name}: {'PASS' if row['pass'] else 'FAIL'} ({row['seconds']} s)", flush=True)
        return row
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(execute, scripts))
    report = {'baseline_claim': args.baseline, 'python': sys.version,
              'platform': platform.platform(), 'count': len(results),
              'passed': sum(r['pass'] for r in results), 'results': results}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"{report['passed']}/{report['count']} passed; {args.output}")
    return 0 if report['passed'] == 32 else 1


if __name__ == '__main__':
    raise SystemExit(main())
