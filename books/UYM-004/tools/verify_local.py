#!/usr/bin/env python3
"""Run the existing UYM-004 CI command blocks locally in a detached worktree."""
from pathlib import Path
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[3]
WORKFLOW = ".github/workflows/build-uym-004.yml"

def command(args, cwd=ROOT):
    return subprocess.check_output(args, cwd=cwd, text=True).strip()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="new output directory (must not exist)")
    args = parser.parse_args()
    try:
        import yaml
    except ImportError:
        sys.exit("BLOCKED: PyYAML is required (install in your Python environment).")
    required = ["git", "bash", "python3", "gcc", "cc", "clang", "ld.lld", "readelf",
                "rustc", "cargo", "timeout", "diff", "make", "latexmk", "pdflatex", "biber"]
    missing = [name for name in required if not shutil.which(name)]
    if missing:
        sys.exit("BLOCKED: missing tools: " + ", ".join(missing))
    if command(["git", "status", "--porcelain", "--untracked-files=no"]):
        sys.exit("BLOCKED: tracked changes present; commit or use a clean checkout.")
    sha = command(["git", "rev-parse", "HEAD"])
    out = (args.output or (ROOT / "artifacts" / f"UYM-004-{sha[:12]}")).resolve()
    out.mkdir(parents=True, exist_ok=False)
    result = {"commit": sha, "status": "BLOCKED", "steps": [], "visual_acceptance": "NOT_RUN"}
    with tempfile.TemporaryDirectory(prefix="uym004-local-") as tmp:
        work = Path(tmp) / "checkout"
        bins = Path(tmp) / "binaries"
        bins.mkdir()
        added = False
        try:
            subprocess.run(["git", "worktree", "add", "--detach", str(work), sha], cwd=ROOT, check=True)
            added = True
            steps = yaml.safe_load((work / WORKFLOW).read_text(encoding="utf-8"))["jobs"]["build"]["steps"]
            excluded = {"Install TeX and tools"}
            executed = 0
            for step in steps:
                if "run" not in step:
                    if "uses" not in step:
                        raise RuntimeError("unsupported workflow step")
                    continue
                name = step["name"]
                if name in excluded:
                    continue
                if any(k in step for k in ("if", "env", "shell", "continue-on-error", "timeout-minutes")):
                    raise RuntimeError(f"unsupported workflow semantics: {name}")
                # Preserve the workflow commands while isolating fixed binary paths.
                script = step["run"].replace("/tmp/uym004", str(bins / "uym004"))
                if "sudo " in script:
                    if name != "Cross compile Cortex-M4 and verify ELF":
                        raise RuntimeError(f"unexpected system install command: {name}")
                    # Tools were checked above; never execute package installation.
                    script = "bash books/UYM-004/code/arm/build_ch06.sh"
                wd = work / step.get("working-directory", ".")
                if not wd.resolve().is_relative_to(work.resolve()):
                    raise RuntimeError(f"working directory outside checkout: {name}")
                executed += 1
                logfile = out / f"{executed:02d}.log"
                print(f"[{executed:02d}] {name}", flush=True)
                start = time.monotonic()
                with logfile.open("w", encoding="utf-8") as log:
                    proc = subprocess.run(["bash", "-e", "-o", "pipefail", "-c", script],
                                          cwd=wd, stdout=log, stderr=subprocess.STDOUT)
                result["steps"].append({"name": name, "returncode": proc.returncode,
                                        "seconds": round(time.monotonic()-start, 3), "log": logfile.name})
                if proc.returncode:
                    result["status"] = "FAIL"
                    raise RuntimeError(f"{name} failed; see {logfile}")
            if executed < 20:
                raise RuntimeError("unexpectedly short workflow; no release evidence")
            pdf = work / "books/UYM-004/main.pdf"
            if not pdf.is_file() or pdf.stat().st_size == 0:
                raise RuntimeError("PDF missing")
            target = out / "UYM-004-draft.pdf"
            shutil.copy2(pdf, target)
            result["pdf_sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
            result["status"] = "PASS_AUTOMATED"
        except (OSError, RuntimeError, subprocess.CalledProcessError) as exc:
            result["error"] = str(exc)
            print(f"{result['status']}: {exc}", file=sys.stderr)
        finally:
            if added:
                cleanup = subprocess.run(["git", "worktree", "remove", "--force", str(work)], cwd=ROOT)
                if cleanup.returncode:
                    result["cleanup_warning"] = "worktree removal failed; inspect git worktree list"
            (out / "report.json").write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n", encoding="utf-8")
    print(f"{result['status']}: {out / 'report.json'}")
    return 0 if result["status"] == "PASS_AUTOMATED" else 1

if __name__ == "__main__":
    sys.exit(main())
