#!/usr/bin/env python3
"""Deterministic linter and pre-flight checker for rstack-compute projects.

Enforces the hard-won rules from CHECKLISTS.md in under a second so agents cannot
accidentally ship Modal fork() deadlocks, missing thread pins, polluted pyproject.toml,
hardcoded home paths, unseeded RNGs, or orphaned cloud apps.

Usage:
    python3 preflight.py [--root .] [--strict]
    python3 preflight.py --check-cpp native/kernel.cpp
    python3 preflight.py --check-orphans --prefix my-app
"""
import argparse
import ast
import json
import re
import subprocess
import sys
from pathlib import Path

SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".cache", "build", "dist", ".t3"}
HOME_PATH_RE = re.compile(r"""["'](/(?:Users|home)/[^/"'\s]+/[^"']*)["']""")
PYPROJECT_BANNED = ("modal", "pytest-xdist")


def iter_files(root, suffixes):
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts):
            continue
        if p.is_file() and p.suffix in suffixes:
            yield p


def check_pyproject(root, errors):
    pp = root / "pyproject.toml"
    if not pp.exists():
        return
    text = pp.read_text(encoding="utf-8", errors="ignore")
    for pkg in PYPROJECT_BANNED:
        if re.search(rf"""["']\s*{re.escape(pkg)}(?:[<>=!~\[; "']|$)""", text):
            errors.append(f"pyproject.toml: do not add {pkg!r} to project dependencies; invoke ephemerally via `uv run --with {pkg}`")


def check_runbook_and_state(root, warnings, errors):
    rb = root / "RSTACK-COMPUTE.md"
    if rb.exists():
        text = rb.read_text(encoding="utf-8", errors="ignore")
        for heading in ("Launch", "Current numbers", "Ranked next optimization targets"):
            if not re.search(rf"^##+\s+.*{re.escape(heading)}", text, re.M | re.I):
                warnings.append(f"RSTACK-COMPUTE.md: missing recommended section heading matching {heading!r}")
    st = root / ".rstack-compute" / "state.json"
    if st.exists():
        try:
            data = json.loads(st.read_text(encoding="utf-8"))
            if "status" not in data:
                errors.append(".rstack-compute/state.json: missing 'status' field")
        except json.JSONDecodeError as e:
            errors.append(f".rstack-compute/state.json: invalid JSON ({e})")


def check_python_file(path, root, errors, warnings):
    rel = path.relative_to(root)
    text = path.read_text(encoding="utf-8", errors="ignore")
    try:
        tree = ast.parse(text, filename=str(rel))
    except SyntaxError as e:
        errors.append(f"{rel}:{e.lineno}: Python syntax error ({e.msg})")
        return

    # Hardcoded home directory paths break git worktrees and other machines
    for lineno, line in enumerate(text.splitlines(), 1):
        if HOME_PATH_RE.search(line) and "noqa" not in line:
            errors.append(f"{rel}:{lineno}: hardcoded home path (use Path.cwd().resolve() or Path(__file__).resolve())")
        if re.search(r"""(?:^|[\s"'])-f(?:fast-math|finite-math-only)(?:[\s"']|$)""", line) and "noqa" not in line:
            errors.append(f"{rel}:{lineno}: blanket -ffast-math/-ffinite-math-only deletes isnan()/isinf() guards; use -fno-math-errno -fno-trapping-math (FMA stays on)")
        if re.search(r"""\bnp\.random\.(?:rand|randn|randint|uniform|normal)\s*\(""", line) and "noqa" not in line:
            warnings.append(f"{rel}:{lineno}: unseeded global np.random call breaks deterministic parity; use np.random.default_rng(seed)")
        if re.search(r"""\bwhile\b.*(?:time\.time|time\.perf_counter)\(\s*\)\s*-""", line) and "noqa" not in line:
            warnings.append(f"{rel}:{lineno}: wall-clock stopping condition makes search non-reproducible across machines; stop on evaluation count")

    if "ProcessPoolExecutor" in text:
        if '__name__ == "__main__"' not in text and "__name__ == '__main__'" not in text:
            errors.append(f"{rel}: uses ProcessPoolExecutor without `if __name__ == \"__main__\":` guard (causes spawn-bomb crash on macOS)")
        if "OMP_NUM_THREADS" not in text and "OPENBLAS_NUM_THREADS" not in text and "threadpool_limits" not in text:
            warnings.append(f"{rel}: ProcessPoolExecutor without OMP/OPENBLAS thread pin risks N*N local BLAS oversubscription")
        if "matplotlib" in text and "Agg" not in text:
            warnings.append(f"{rel}: ProcessPoolExecutor + matplotlib without matplotlib.use('Agg') can crash on macOS/headless workers")

    if "cache_key" in text and (".write_bytes(" in text or ".write_text(" in text) and "replace(" not in text:
        warnings.append(f"{rel}: writes cached results without atomic os.replace()/Path.replace() (breaks idempotency on crash)")

    uses_modal = False
    uses_torch = False
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name == "modal" or alias.name.startswith("modal."):
                    uses_modal = True
                if alias.name == "torch" or alias.name.startswith("torch."):
                    uses_torch = True
        elif isinstance(node, ast.ImportFrom) and node.module:
            if node.module == "modal" or node.module.startswith("modal."):
                uses_modal = True
            if node.module == "torch" or node.module.startswith("torch."):
                uses_torch = True

    if uses_modal:
        if re.search(r"""get_context\(\s*["']fork["']\s*\)""", text):
            errors.append(f"{rel}: fork() inside a Modal script deadlocks Modal heartbeat threads at scale; use CORES=1.0 or threads")
        if re.search(r"""multiprocessing\.Pool\(""", text):
            warnings.append(f"{rel}: multiprocessing.Pool inside Modal defaults to fork on Linux; avoid fork() in containers")
        if "OMP_NUM_THREADS" not in text and "threadpool_limits" not in text:
            warnings.append(f"{rel}: Modal script does not pin OMP_NUM_THREADS or threadpool_limits(1)")
        if "print(" in text and "flush=True" not in text and "PYTHONUNBUFFERED" not in text:
            warnings.append(f"{rel}: Modal script prints without flush=True or PYTHONUNBUFFERED=1 (hides live progress)")

        # Check @app.function calls for timeout and scaledown_window
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "function":
                kw = {k.arg for k in node.keywords if k.arg}
                if "timeout" not in kw:
                    warnings.append(f"{rel}:{node.lineno}: @app.function missing explicit timeout=")
                if "scaledown_window" not in kw:
                    warnings.append(f"{rel}:{node.lineno}: @app.function missing scaledown_window= (idle containers waste USD)")
                if "gpu" in kw and ".map(" in text and ".spawn(" not in text:
                    warnings.append(f"{rel}:{node.lineno}: GPU function paired with .map(); prefer detached .spawn() + manifest for runs >15m")
        # Advisory H100 right-sizing check on eval/inference functions
        if re.search(r"""gpu\s*=\s*["']H100["']""", text) and re.search(r"def\s+(?:eval|infer|benchmark|score)\w*\s*\(", text) and "noqa" not in text:
            warnings.append(f"{rel}: H100 assigned to eval/infer function; verify GPU util >=50% or switch to L40S/L4 (~47% cheaper at same wall speed)")

    if uses_torch:
        has_compile = "torch.compile" in text or "compile_for_cuda" in text
        if has_compile and "TORCHINDUCTOR_FX_GRAPH_CACHE" not in text:
            warnings.append(f"{rel}: uses torch.compile without TORCHINDUCTOR_FX_GRAPH_CACHE=1")
        if has_compile and re.search(r"\(\s*8\s*,\s*12\s*,\s*16\s*,\s*24", text):
            warnings.append(f"{rel}: fine CUDA-Graph bucket list (8, 12, 16, 24...) wastes GPU time recompiling; use coarse buckets (16, 32, 48, 64, 96, 128)")
        if "cuda" in text.lower() and "backward(" in text and "expandable_segments" not in text:
            warnings.append(f"{rel}: CUDA training script without PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True")
        # Never point Inductor/Triton tiny-file compile caches at a network FUSE volume (/vol, /mnt, /efs)
        if re.search(r"""(?:TORCHINDUCTOR_CACHE_DIR|TRITON_CACHE_DIR)[^,\n]*["'](?:/vol|/mnt|/efs|/nfs)""", text):
            errors.append(f"{rel}: Inductor/Triton cache pointed at network FUSE volume (causes disk-sleep GPU hangs); keep on local NVMe (/tmp)")
        # Detect .item() inside a for-loop (GPU-CPU sync stall)
        for node in ast.walk(tree):
            if isinstance(node, ast.For):
                for child in ast.walk(node):
                    if isinstance(child, ast.Call) and isinstance(child.func, ast.Attribute) and child.func.attr == "item":
                        warnings.append(f"{rel}:{child.lineno}: .item() inside for-loop causes GPU-CPU sync stall; fuse with torch.stack().tolist()")
                        break


def check_cpp_cross(files):
    if not files:
        return True
    ok = True
    for f in files:
        p = Path(f)
        if not p.exists():
            print(f"ERROR: C/C++ file not found: {f}")
            ok = False
            continue
        is_cpp = p.suffix in (".cpp", ".cc", ".cxx", ".hpp")
        compiler = "clang++" if is_cpp else "clang"
        std_flag = "-std=c++20" if is_cpp else "-std=c99"
        cmd = [compiler, std_flag, "-O3", "-Wall", "-Wextra", "-Werror", "-fsyntax-only", str(p)]
        if sys.platform == "darwin":
            cmd[3:3] = ["-arch", "x86_64", "-march=x86-64-v3"]
        res = subprocess.run(cmd, capture_output=True, text=True)
        if res.returncode != 0:
            print(f"FAIL cross-arch check ({f}):\n{res.stderr.strip()}")
            ok = False
        else:
            print(f"PASS cross-arch check: {f}")
    return ok


def check_orphans(prefix):
    try:
        res = subprocess.run(["modal", "app", "list"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as e:
        print(f"ERROR: could not run `modal app list`: {e}")
        return False
    if res.returncode != 0:
        print(f"ERROR: `modal app list` failed (exit {res.returncode}): {res.stderr.strip()}")
        return False
    hits = [ln for ln in res.stdout.splitlines() if prefix in ln and ("ephemeral" in ln or "deployed" in ln)]
    if hits:
        print(f"FAIL: active Modal apps matching {prefix!r}:\n" + "\n".join(hits))
        return False
    print(f"PASS: 0 active Modal apps matching {prefix!r}")
    return True


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=".", help="Project root to lint")
    p.add_argument("--strict", action="store_true", help="Treat warnings as errors")
    p.add_argument("--check-cpp", nargs="+", help="Run cross-arch x86-64-v3 -Werror syntax check on C/C++ files")
    p.add_argument("--check-orphans", action="store_true", help="Verify zero active Modal apps matching --prefix")
    p.add_argument("--prefix", default="", help="App name prefix for --check-orphans")
    args = p.parse_args()

    if args.check_cpp:
        sys.exit(0 if check_cpp_cross(args.check_cpp) else 1)
    if args.check_orphans:
        if not args.prefix:
            sys.exit("Provide --prefix <app-prefix> with --check-orphans")
        sys.exit(0 if check_orphans(args.prefix) else 1)

    root = Path(args.root).resolve()
    errors, warnings = [], []
    check_pyproject(root, errors)
    check_runbook_and_state(root, warnings, errors)
    py_count = 0
    for py in iter_files(root, {".py"}):
        py_count += 1
        check_python_file(py, root, errors, warnings)
    for sh in iter_files(root, {".sh", ".mk"}):
        rel = sh.relative_to(root)
        sh_text = sh.read_text(encoding="utf-8", errors="ignore")
        for lineno, line in enumerate(sh_text.splitlines(), 1):
            if re.search(r"""(?:^|[\s"'])-f(?:fast-math|finite-math-only)(?:[\s"']|$)""", line):
                errors.append(f"{rel}:{lineno}: blanket -ffast-math/-ffinite-math-only deletes isnan()/isinf() guards; use -fno-math-errno -fno-trapping-math")
            if re.search(r"\bln\s+-(?:s|sf|fs)\s+", line) and "noqa" not in line:
                warnings.append(f"{rel}:{lineno}: `ln -s` without `-n` nests symlinks inside existing directories; use `ln -sfn` (or `rm -rf` first)")
        if "flock" in sh_text and re.search(r"[^&]&\s*$", sh_text, re.M) and ">&-" not in sh_text and "flock -o" not in sh_text:
            warnings.append(f"{rel}: uses `flock` with backgrounded `&` child without closing lock FD (`exec 9>&-` or `flock -o`), which can hang rollouts")

    for w in warnings:
        print(f"WARN:  {w}")
    for e in errors:
        print(f"ERROR: {e}")

    failed = bool(errors) or (args.strict and bool(warnings))
    if not failed:
        print(f"PASS: preflight checked {py_count} Python files ({len(warnings)} warnings, 0 errors)")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
