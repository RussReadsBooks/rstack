#!/usr/bin/env python3
"""Single-command repo auditor, smell detector, and action-plan generator for rstack-compute.

Run this first in any compute repo. In under two seconds it:
1. Detects local hardware (cores, Apple Silicon / NVIDIA GPU, RAM) and installed tools
2. Checks orchestrator lifecycle state (state.py check) and static safety lint (preflight.py)
3. Scans source files for high-leverage optimization smells mapped to exact Pattern #s
4. Prints a numbered, copy-pasteable Action Plan so any agent knows what to run next

With --init, also scaffolds RSTACK-COMPUTE.md and .rstack-compute/ entries cleanly.

Usage:
    python3 doctor.py [--root .] [--init] [--json]
"""
import argparse
import json
import os
import platform
import re
import shutil
import subprocess
import sys
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TOOLS_DIR.parent
SKIP_DIRS = {".git", ".venv", "venv", "node_modules", "__pycache__", ".cache", "build", "dist", ".t3"}

SMELLS = [
    ("trig_in_python", re.compile(r"\bmath\.(?:sin|cos|atan2|acos|asin|tan)\("), "Pattern 1 (01-math-and-algorithms.md): replace hot trig with dot/cross products or cosine-space checks"),
    ("ode_solve_ivp", re.compile(r"\bsolve_ivp\("), "Pattern 3 (01-math-and-algorithms.md): add analytical steady-state fast path with ODE fallback"),
    ("dense_cholesky_or_inv", re.compile(r"\b(?:np\.linalg\.inv|scipy\.linalg\.inv|cho_factor)\("), "Pattern 4 (01-math-and-algorithms.md): check Rodgers dual Cholesky or Pattern 40 (scipy.sparse)"),
    ("python_gru_cell", re.compile(r"\b(?:GRUCell|LSTMCell)\("), "Pattern 20 (04-pytorch-and-gpu.md): replace Python RNN cell loop with fused cuDNN torch._VF.gru"),
    ("numpy_einsum", re.compile(r"\bnp\.einsum\("), "Pattern 9 (02-memory-and-layout.md) / Pattern 16: check zero-copy slices or BLAS dgemm/dsyrk"),
    ("csv_in_loop", re.compile(r"\b(?:csv\.reader|pd\.read_csv|np\.loadtxt)\("), "Pattern 45 (08-io-memory-and-testing.md): replace large CSV loads with Parquet/zstd or binary .npz"),
    ("torch_compile", re.compile(r"\btorch\.compile\("), "Pattern 19 & 24 (04-pytorch-and-gpu.md): enforce coarse CUDA-Graph buckets, 0 graph breaks, and /tmp NVMe cache"),
    ("modal_app", re.compile(r"\bmodal\.App\("), "Pattern 25-28 (05-cloud-and-verification.md): verify detached .spawn(), no fork(), scaledown_window=10, and 60s GPU liveness"),
]


def detect_hardware():
    cores = os.cpu_count() or 1
    arch = platform.machine()
    sys_name = platform.system()
    gpu = "none"
    if shutil.which("nvidia-smi"):
        try:
            out = subprocess.check_output(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"], text=True, timeout=5).strip()
            if out:
                gpu = out.splitlines()[0]
        except (OSError, subprocess.SubprocessError):
            pass
    elif sys_name == "Darwin" and arch == "arm64":
        gpu = "Apple Silicon Metal/MPS (FP32 only, no FP64)"
    tools = {t: bool(shutil.which(t)) for t in ("clang++", "g++", "uv", "pytest", "modal", "aws", "parallel")}
    return {"system": sys_name, "arch": arch, "cores": cores, "gpu": gpu, "tools": tools}


def scan_smells(root):
    hits = {}
    for p in root.rglob("*"):
        if any(part in SKIP_DIRS for part in p.parts) or not p.is_file() or p.suffix not in (".py", ".cpp", ".hpp", ".c"):
            continue
        text = p.read_text(encoding="utf-8", errors="ignore")
        rel = str(p.relative_to(root))
        for name, rx, advice in SMELLS:
            if rx.search(text):
                hits.setdefault(name, {"advice": advice, "files": []})["files"].append(rel)
    return hits


def run_subtool(script, args):
    res = subprocess.run([sys.executable, str(TOOLS_DIR / script), *args], capture_output=True, text=True)
    return res.returncode, (res.stdout + res.stderr).strip()


def init_workspace(root):
    created = []
    rb = root / "RSTACK-COMPUTE.md"
    tmpl = SKILL_DIR / "examples" / "RSTACK-COMPUTE.md"
    if not rb.exists() and tmpl.exists():
        rb.write_text(tmpl.read_text(encoding="utf-8"), encoding="utf-8")
        created.append("RSTACK-COMPUTE.md")
    (root / ".rstack-compute").mkdir(exist_ok=True)
    gi = root / ".gitignore"
    gi_text = gi.read_text(encoding="utf-8") if gi.exists() else ""
    additions = [line for line in (".rstack-compute/", ".cache/") if line not in gi_text]
    if additions:
        gi.write_text((gi_text.rstrip("\n") + "\n" if gi_text.strip() else "") + "\n".join(additions) + "\n", encoding="utf-8")
        created.append(".gitignore (added .rstack-compute/ and .cache/)")
    return created


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=".", help="Project root to audit")
    p.add_argument("--init", action="store_true", help="Scaffold RSTACK-COMPUTE.md and .rstack-compute/ if missing")
    p.add_argument("--json", action="store_true")
    a = p.parse_args()

    root = Path(a.root).resolve()
    created = init_workspace(root) if a.init else []
    hw = detect_hardware()
    st_rc, st_out = run_subtool("state.py", ["--root", str(root), "check"])
    pf_rc, pf_out = run_subtool("preflight.py", ["--root", str(root)])
    smells = scan_smells(root)

    plan = []
    if not (root / "RSTACK-COMPUTE.md").exists():
        plan.append(f"Scaffold runbook: python3 {TOOLS_DIR / 'doctor.py'} --root {root} --init")
    if st_rc == 10:
        plan.append(f"Start/restart Level 4 orchestrator in isolated worktree: python3 {TOOLS_DIR / 'state.py'} start --branch rstack-compute/opt")
    if pf_rc != 0:
        plan.append(f"Fix preflight ERRORs first: python3 {TOOLS_DIR / 'preflight.py'} --root {root}")
    plan.append(f"Profile 1 representative run: python3 {TOOLS_DIR / 'profile.py'} -- <script.py> [args]")
    plan.append(f"Price local vs cloud crossover: python3 {TOOLS_DIR / 'price.py'} --units <N> --unit-s <S> --local-cores {max(1, hw['cores'] - 2)}")
    for name, info in list(smells.items())[:5]:
        plan.append(f"Inspect {name} ({', '.join(info['files'][:3])}) -> {info['advice']}")
    plan.append(f"Prove speedup & auto-land: python3 {TOOLS_DIR / 'land.py'} --target main --msg \"...\" --win \"...\" --tier1 \"...\" --bench-a \"...\" --bench-b \"...\"")

    report = {
        "root": str(root),
        "created": created,
        "hardware": hw,
        "state_exit_code": st_rc,
        "state_output": st_out,
        "preflight_exit_code": pf_rc,
        "preflight_output": pf_out,
        "smells": smells,
        "action_plan": plan,
    }

    if a.json:
        print(json.dumps(report, indent=2))
        return

    print(f"=== rstack-compute doctor ({root.name}) ===")
    if created:
        print("Initialized: " + ", ".join(created))
    avail = ", ".join(k for k, v in hw["tools"].items() if v) or "none"
    print(f"Hardware: {hw['system']} {hw['arch']}, {hw['cores']} cores, GPU: {hw['gpu']}")
    print(f"Tools:    {avail}")
    print(f"State:    {st_out.splitlines()[0] if st_out else 'unknown'} (exit {st_rc})")
    print(f"Lint:     {pf_out.splitlines()[-1] if pf_out else 'unknown'} (exit {pf_rc})")
    if smells:
        print(f"Smells:   {len(smells)} high-leverage pattern match(es) found")
    print("\n=== Recommended Action Plan ===")
    for i, step in enumerate(plan, 1):
        print(f"  {i}. {step}")


if __name__ == "__main__":
    main()
