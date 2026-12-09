#!/usr/bin/env python3
"""Run UYM-004 host C/Python evidence without Rust, TeX or Actions minutes."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
BOOK = Path('books/UYM-004')
WORKFLOW = Path('.github/workflows/build-uym-004.yml')


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()


def discover(workflow):
    c = sorted(set(re.findall(r'books/UYM-004/code/c/ch\d{2}_[\w]+\.c', workflow)))
    py = sorted(set(re.findall(r'books/UYM-004/simulations/python/ch\d{2}_[\w]+\.py', workflow)))
    if not c or not py:
        raise ValueError('missing C or Python inventory in workflow')
    return c, py


def chapter(path):
    return int(re.match(r'ch(\d{2})_', Path(path).name)[1])


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scope', choices=('c', 'python', 'both'), default='both')
    parser.add_argument('--chapters', nargs='+', type=int, choices=range(1, 31))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    required = ['git'] + (['gcc', 'clang'] if args.scope != 'python' else [])
    missing = [x for x in required if not shutil.which(x)]
    if missing:
        sys.exit('BLOCKED: missing ' + ', '.join(missing))
    sha = git(ROOT, 'rev-parse', 'HEAD')
    out = (args.output or ROOT / 'artifacts' / f'UYM-004-host-{sha[:12]}').resolve()
    out.mkdir(parents=True, exist_ok=False)
    report = {'commit': sha, 'scope': args.scope, 'chapters': args.chapters,
              'status': 'BLOCKED', 'rust': 'NOT_RUN', 'pdf': 'NOT_RUN', 'steps': []}
    with tempfile.TemporaryDirectory(prefix='uym004-host-') as temp:
        work = Path(temp) / 'checkout'
        binaries = Path(temp) / 'bin'
        binaries.mkdir()
        added = False
        try:
            subprocess.run(['git', 'worktree', 'add', '--detach', str(work), sha], cwd=ROOT, check=True)
            added = True
            c, py = discover((work / WORKFLOW).read_text(encoding='utf-8'))
            selected = lambda paths: [p for p in paths if not args.chapters or chapter(p) in args.chapters]
            c, py = selected(c), selected(py)
            report['inventory'] = {'c': c if args.scope != 'python' else [], 'python': py if args.scope != 'c' else []}
            if not any(report['inventory'].values()):
                raise ValueError('selection contains no experiments')

            def run(label, argv, expected=None, source=None):
                logfile = out / f'{len(report["steps"])+1:03d}-{label}.log'
                record = {'name': label, 'command': [str(x) for x in argv], 'log': logfile.name}
                if source:
                    record['source_sha256'] = digest(work / source)
                try:
                    p = subprocess.run(argv, cwd=work, capture_output=True, timeout=180)
                    logfile.write_bytes(p.stdout + b'\n--- stderr ---\n' + p.stderr)
                    record['returncode'] = p.returncode
                    record['status'] = 'PASS' if p.returncode == 0 else 'FAIL'
                    if expected is not None and p.returncode == 0:
                        record['expected_sha256'] = digest(expected)
                        record['actual_sha256'] = hashlib.sha256(p.stdout).hexdigest()
                        if p.stdout != expected.read_bytes():
                            record['status'] = 'FAIL'
                except (OSError, subprocess.TimeoutExpired) as exc:
                    logfile.write_text(str(exc), encoding='utf-8')
                    record['status'] = 'FAIL'
                report['steps'].append(record)
                print(label, record['status'], flush=True)
                return record['status'] == 'PASS'

            if args.scope != 'python':
                golden = {28: 'ch28_closed_loop.csv', 30: 'ch30_authority.csv'}
                for source in c:
                    for compiler in ('gcc', 'clang'):
                        name = f'{Path(source).stem}-{compiler}'
                        binary = binaries / name
                        flags = ['-std=c11', '-O2', '-Wall', '-Wextra', '-Werror', '-pedantic',
                                 '-fsanitize=undefined', '-fno-sanitize-recover=all']
                        if chapter(source) >= 11:
                            flags.append('-Wconversion')
                        if chapter(source) == 15:
                            flags.append('-pthread')
                        if run(name+'-compile', [compiler, *flags, source, '-o', str(binary)], source=source):
                            expected = work / BOOK / 'data' / golden[chapter(source)] if chapter(source) in golden else None
                            run(name+'-execute', [str(binary)], expected=expected)
            if args.scope != 'c':
                for source in py:
                    run(Path(source).stem, [sys.executable, source], source=source)
                # Compare all tracked changes, not just selected recent CSV files.
                run('tracked-data-regression', ['git', 'diff', '--exit-code', '--', str(BOOK)])
                untracked = git(work, 'ls-files', '--others', '--exclude-standard', '--', str(BOOK / 'data'), str(BOOK / 'simulations/data'))
                report['untracked_data'] = untracked.splitlines()
                if untracked:
                    report['steps'].append({'name': 'untracked-data-regression', 'status': 'FAIL'})
            report['status'] = 'PASS_HOST_PARTIAL' if all(s['status']=='PASS' for s in report['steps']) else 'FAIL'
        except (OSError, ValueError, subprocess.CalledProcessError) as exc:
            report['error'] = str(exc)
            print('BLOCKED:', exc, file=sys.stderr)
        finally:
            if added:
                cleanup = subprocess.run(['git', 'worktree', 'remove', '--force', str(work)], cwd=ROOT)
                if cleanup.returncode:
                    report['cleanup_warning'] = 'worktree cleanup failed'
            (out / 'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print(report['status'], out / 'report.json')
    return 0 if report['status']=='PASS_HOST_PARTIAL' else 1


if __name__ == '__main__':
    sys.exit(main())
