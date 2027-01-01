#!/usr/bin/env python3
"""Gate-enforced auto-landing helper for verified rstack-compute optimizations.

Runs all required verification gates before committing and fast-forward/merging
onto the target branch:
1. preflight.py (static safety lint)
2. Tier 1 fast invariant command (--tier1)
3. Tier 2 parity command (--tier2, optional)
4. Interleaved A/B benchmark (--bench-a / --bench-b, must return KEEP)

Only when every gate passes does it commit on the current branch, attempt to merge
onto --target (falling back cleanly with a one-line conflict note on conflict), and
update .rstack-compute/state.json via state.py.

Usage:
    python3 land.py --target main --msg "2.1x faster solver" --win "2.1x solver" \
      --tier1 "pytest tests/test_invariants.py -q" \
      --bench-a "./sim_before" --bench-b "./sim_after"
"""
import argparse
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent


def read_landing_mode():
    """Read `Landing mode: auto-merge | branch-only | draft-pr` from RSTACK-COMPUTE.md if set."""
    rb = Path("RSTACK-COMPUTE.md")
    if not rb.exists():
        return "auto-merge"
    m = re.search(r"Landing mode[\s*:]*`?(auto-merge|branch-only|draft-pr)\b", rb.read_text(encoding="utf-8", errors="ignore"), re.I)
    return m.group(1).lower() if m else "auto-merge"


def worktree_is_clean(cwd=None):
    st = subprocess.run(["git", "status", "--porcelain"], cwd=cwd, capture_output=True, text=True)
    mh = subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd, capture_output=True, text=True)
    return st.returncode == 0 and not st.stdout.strip() and mh.returncode != 0


def abort_if_merging(cwd=None):
    mh = subprocess.run(["git", "rev-parse", "-q", "--verify", "MERGE_HEAD"], cwd=cwd, capture_output=True, text=True)
    if mh.returncode == 0:
        run(["git", *(["-C", cwd] if cwd else []), "merge", "--abort"], check=False)


def log_dead_end(msg, reason):
    """Append a dated entry under `## Reverted dead ends` in RSTACK-COMPUTE.md."""
    rb = Path("RSTACK-COMPUTE.md")
    stamp = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    entry = f"- **{stamp}:** {msg} ({reason})\n"
    if not rb.exists():
        rb.write_text(f"# RSTACK-COMPUTE\n\n## Reverted dead ends\n{entry}", encoding="utf-8")
        return
    text = rb.read_text(encoding="utf-8")
    marker = "## Reverted dead ends"
    if marker in text:
        idx = text.index(marker) + len(marker)
        nl = text.find("\n", idx)
        pos = nl + 1 if nl != -1 else len(text)
        text = text[:pos] + entry + text[pos:]
    else:
        text = text.rstrip("\n") + f"\n\n{marker}\n{entry}"
    rb.write_text(text, encoding="utf-8")


def run(cmd, shell=False, check=True):
    res = subprocess.run(cmd, shell=shell, text=True)
    if check and res.returncode != 0:
        sys.exit(res.returncode)
    return res.returncode


def find_worktree_for_branch(branch):
    """Return the checkout path where `branch` is checked out, or None."""
    out = subprocess.check_output(["git", "worktree", "list", "--porcelain"], text=True)
    wt_path = None
    for line in out.splitlines():
        if line.startswith("worktree "):
            wt_path = line.split(" ", 1)[1].strip()
        elif line == f"branch refs/heads/{branch}" and wt_path:
            return wt_path
    return None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--target", default=None, help="Target branch to merge verified commit into (optional)")
    p.add_argument("--mode", choices=["auto-merge", "branch-only", "draft-pr"], default=None,
                   help="Landing mode (default: read from RSTACK-COMPUTE.md or auto-merge)")
    p.add_argument("--msg", required=True, help="Git commit message")
    p.add_argument("--win", required=True, help="Short win summary for state.py")
    p.add_argument("--tests", default="all gates PASS", help="Short test summary for state.py")
    p.add_argument("--tier1", required=True, help="Tier 1 fast invariant test command")
    p.add_argument("--tier2", default=None, help="Optional Tier 2 parity command")
    p.add_argument("--tier3", default=None, help="Optional Tier 3 post-run anomaly audit command")
    p.add_argument("--files", nargs="+", default=None, help="Explicit candidate file paths to stage/commit or revert")
    p.add_argument("--bench-a", default=None, help="Baseline command for interleaved A/B")
    p.add_argument("--bench-b", default=None, help="Candidate command for interleaved A/B")
    p.add_argument("--reps", type=int, default=3)
    p.add_argument("--skip-preflight", action="store_true")
    p.add_argument("--auto-revert", action="store_true", help="On A/B NOISE/REVERT, restore candidate edits from HEAD and log under Reverted dead ends")
    a = p.parse_args()

    if bool(a.bench_a) != bool(a.bench_b):
        sys.exit("ERROR: provide both --bench-a and --bench-b, or omit both.")

    if not a.skip_preflight:
        print("=== Gate 0: preflight.py ===", flush=True)
        run([sys.executable, str(TOOLS_DIR / "preflight.py")])

    print("=== Gate 1: Tier 1 internal invariants ===", flush=True)
    run(a.tier1, shell=True)

    if a.tier2:
        print("=== Gate 2: Tier 2 parity ===", flush=True)
        run(a.tier2, shell=True)

    if a.tier3:
        print("=== Gate 2b: Tier 3 anomaly audit ===", flush=True)
        run(a.tier3, shell=True)

    if a.bench_a and a.bench_b:
        print("=== Gate 3: Interleaved A/B benchmark (must return KEEP) ===", flush=True)
        rc = run([
            sys.executable, str(TOOLS_DIR / "ab_bench.py"),
            "--reps", str(a.reps), "--a", a.bench_a, "--b", a.bench_b,
        ], check=False)
        if rc not in (0, 1, 2):
            sys.exit(f"ABORTED: benchmark command failed with exit {rc} (not a measured NOISE/REVERT; no files reverted).")
        if rc != 0:
            verdict = "NOISE" if rc == 1 else "REVERT"
            if a.auto_revert:
                if a.files:
                    tracked, untracked = [], []
                    for f in a.files:
                        is_tr = subprocess.run(["git", "ls-files", "--error-unmatch", "--", f], capture_output=True).returncode == 0
                        (tracked if is_tr else untracked).append(f)
                    if tracked:
                        rrc = run(["git", "restore", "--source=HEAD", "--staged", "--worktree", "--", *tracked], check=False)
                        if rrc != 0:
                            sys.exit(f"ERROR ({verdict}): git restore failed (exit {rrc}); refusing to log false revert.")
                    for uf in untracked:
                        Path(uf).unlink(missing_ok=True)
                else:
                    rrc = run(["git", "restore", "--source=HEAD", "--staged", "--worktree", "--", "."], check=False)
                    if rrc != 0:
                        sys.exit(f"ERROR ({verdict}): git restore failed (exit {rrc}); refusing to log false revert.")
                log_dead_end(a.msg, f"ab_bench {verdict}")
                sys.exit(f"AUTO-REVERTED ({verdict}): restored candidate files from HEAD and logged in RSTACK-COMPUTE.md.")
            sys.exit(f"ABORTED ({verdict}): A/B benchmark did not return KEEP. Revert changes and log under Reverted dead ends.")

    ran_gates = ["Tier 1"] + (["Tier 2"] if a.tier2 else []) + (["Tier 3"] if a.tier3 else []) + (["A/B KEEP"] if a.bench_a else [])
    print(f"=== Gates passed ({', '.join(ran_gates)}): committing ===", flush=True)
    if a.files:
        run(["git", "add", "--", *a.files])
    else:
        run(["git", "add", "-A"])
    run(["git", "commit", "-m", a.msg])
    sha = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()

    mode = a.mode or read_landing_mode()
    note = None
    cur = subprocess.check_output(["git", "rev-parse", "--abbrev-ref", "HEAD"], text=True).strip()

    if mode == "branch-only":
        note = f"verified win committed on {cur} ({sha}); branch-only mode"
        print(f"=== {note} ===", flush=True)
    elif mode == "draft-pr":
        print(f"=== Pushing {cur} ({sha}) and opening/updating draft PR ===", flush=True)
        prc = run(["git", "push", "-u", "origin", cur], check=False)
        if prc == 0:
            base_args = ["--base", a.target] if a.target else []
            ghrc = run(["gh", "pr", "create", "--draft", "--title", a.msg, "--body", f"Verified by rstack-compute (`{a.win}`, {a.tests}).", *base_args], check=False)
            note = f"pushed {cur} ({sha}) for draft PR" if ghrc == 0 else f"pushed {cur} ({sha}); gh pr create exited {ghrc}"
        else:
            note = f"committed on {cur} ({sha}); push failed, open draft PR manually"
    elif a.target and cur != a.target:
        print(f"=== Merging {sha} from {cur} into {a.target} ===", flush=True)
        target_wt = find_worktree_for_branch(a.target)
        if target_wt:
            if not worktree_is_clean(target_wt):
                note = f"target worktree {a.target} is dirty or merging; left verified win on {cur} ({sha})"
                print(f"SKIPPED MERGE: {note}", flush=True)
            else:
                mrc = run(["git", "-C", target_wt, "merge", "--no-edit", sha], check=False)
                if mrc != 0:
                    abort_if_merging(target_wt)
                    note = f"merge conflict into {a.target}; left verified win on {cur} ({sha})"
                    print(f"CONFLICT: {note}", flush=True)
        else:
            if not worktree_is_clean():
                note = f"current worktree has uncommitted edits; left verified win on {cur} ({sha})"
                print(f"SKIPPED MERGE: {note}", flush=True)
            else:
                rc = run(["git", "checkout", a.target], check=False)
                if rc == 0:
                    mrc = run(["git", "merge", "--no-edit", sha], check=False)
                    if mrc != 0:
                        abort_if_merging()
                        note = f"merge conflict into {a.target}; left verified win on {cur} ({sha})"
                        print(f"CONFLICT: {note}", flush=True)
                    run(["git", "checkout", cur], check=False)

    hb = [sys.executable, str(TOOLS_DIR / "state.py"), "heartbeat", "--commit", sha, "--win", a.win, "--tests", a.tests]
    if note:
        hb += ["--note", note]
    run(hb)


if __name__ == "__main__":
    main()
