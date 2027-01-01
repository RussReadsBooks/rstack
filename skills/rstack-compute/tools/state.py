#!/usr/bin/env python3
"""Track the background rstack-compute orchestrator state across sessions.

Stores lightweight JSON in .rstack-compute/state.json (at the project root) so any
design thread or newly resumed session, even weeks later, knows in one command:
- whether a compute orchestrator is active, idle, stopped, or stalled
- whether git HEAD moved past the last audited commit
- what one-line status ("good vibes") summary to show the user

Usage:
    python3 state.py check [--stale-min 30] [--json]
    python3 state.py summary
    python3 state.py start --branch BRANCH [--thread ID] [--note TEXT]
    python3 state.py heartbeat [--win TEXT] [--tests TEXT] [--spend USD] [--note TEXT]
    python3 state.py finish --status idle|stopped [--commit SHA] [--win TEXT] [--tests TEXT] [--next TEXT]
"""
import argparse
import contextlib
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

try:
    import fcntl
except ImportError:
    fcntl = None

STATE_REL = Path(".rstack-compute/state.json")


def utc_now():
    return datetime.now(timezone.utc)


def iso_now():
    return utc_now().strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_iso(ts):
    if not ts:
        return None
    try:
        return datetime.strptime(ts, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        return None


def git(args, cwd):
    try:
        out = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, timeout=5)
        return out.stdout.strip() if out.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def repo_root(start):
    """Return the shared project root across all git worktrees via --git-common-dir."""
    common = git(["rev-parse", "--git-common-dir"], start)
    if common:
        p = Path(common)
        if not p.is_absolute():
            p = (Path(start).resolve() / p).resolve()
        if p.name == ".git":
            return p.parent
    top = git(["rev-parse", "--show-toplevel"], start)
    return Path(top) if top else Path(start).resolve()


def head_sha(root):
    return git(["rev-parse", "--short", "HEAD"], root)


def commits_since(root, old_sha):
    if not old_sha:
        return None
    out = git(["rev-list", "--count", f"{old_sha}..HEAD"], root)
    return int(out) if out and out.isdigit() else None


def load_state(path):
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


@contextlib.contextmanager
def state_lock(path):
    """Serialize load-modify-save operations across concurrent worktrees/processes."""
    path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = path.with_suffix(".lock")
    f = lock_path.open("a+", encoding="utf-8")
    try:
        if fcntl is not None:
            fcntl.flock(f.fileno(), fcntl.LOCK_EX)
        yield
    finally:
        if fcntl is not None:
            with contextlib.suppress(OSError):
                fcntl.flock(f.fileno(), fcntl.LOCK_UN)
        f.close()


def save_state(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    tmp.replace(path)


def evaluate(root, stale_min):
    path = root / STATE_REL
    st = load_state(path)
    cur_head = head_sha(root)
    if not st:
        return {
            "action": "start",
            "reason": "no orchestrator state yet",
            "status": "none",
            "head": cur_head,
            "commits_behind": None,
            "state": {},
            "summary": "Compute optimizer not started yet (launching in background).",
        }

    status = st.get("status", "idle")
    hb = parse_iso(st.get("heartbeat_utc"))
    age_min = round((utc_now() - hb).total_seconds() / 60.0, 1) if hb else None
    audited = st.get("last_audited_commit")
    behind = commits_since(root, audited)
    win = st.get("last_win")
    tests = st.get("last_tests")
    next_target = st.get("next_target")

    bits = []
    if win:
        bits.append(f"last win: {win}")
    if tests:
        bits.append(tests)
    detail = f" ({', '.join(bits)})" if bits else ""

    if status == "running" and age_min is not None and age_min <= stale_min:
        action, reason = "keep_running", f"heartbeat {age_min}m ago"
        summary = f"Compute optimizer active in background{detail}."
    elif status == "running":
        action, reason = "restart", f"heartbeat stale ({age_min}m > {stale_min}m)"
        summary = f"Compute optimizer stalled; restarting in background{detail}."
    elif behind is not None and behind > 0:
        action, reason = "restart", f"{behind} new commit(s) since {audited}"
        summary = f"Compute optimizer resuming on {behind} new commit(s){detail}."
    elif next_target:
        action, reason = "restart", f"queued target: {next_target}"
        summary = f"Compute optimizer picking up next target in background{detail}."
    else:
        action, reason = "idle", "up to date with HEAD"
        summary = f"Compute optimizer up to date{detail}."

    return {
        "action": action,
        "reason": reason,
        "status": status,
        "heartbeat_age_min": age_min,
        "head": cur_head,
        "last_audited_commit": audited,
        "commits_behind": behind,
        "state": st,
        "summary": summary,
    }


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=".", help="Project root or any directory inside the repo")
    sub = p.add_subparsers(dest="cmd", required=True)

    c_chk = sub.add_parser("check", help="Check whether to start, restart, or leave running")
    c_chk.add_argument("--stale-min", type=float, default=30.0)
    c_chk.add_argument("--json", action="store_true")

    sub.add_parser("summary", help="Print the one-line summary for the design thread")

    c_st = sub.add_parser("start", help="Mark a compute orchestrator as running")
    c_st.add_argument("--branch", required=True)
    c_st.add_argument("--thread", default=None)
    c_st.add_argument("--note", default=None)
    c_st.add_argument("--stale-min", type=float, default=30.0, help="Staleness threshold in minutes (matches check --stale-min)")
    c_st.add_argument("--force", action="store_true", help="Take ownership even if a fresh running owner exists")

    c_hb = sub.add_parser("heartbeat", help="Update heartbeat and latest win")
    c_hb.add_argument("--win", default=None)
    c_hb.add_argument("--tests", default=None)
    c_hb.add_argument("--spend", type=float, default=None)
    c_hb.add_argument("--note", default=None)
    c_hb.add_argument("--commit", default=None)

    c_fin = sub.add_parser("finish", help="Record clean handoff state when stopping or pausing")
    c_fin.add_argument("--status", choices=["idle", "stopped"], default="idle")
    c_fin.add_argument("--commit", default=None)
    c_fin.add_argument("--win", default=None)
    c_fin.add_argument("--tests", default=None)
    c_fin.add_argument("--next", dest="next_target", default=None)
    c_fin.add_argument("--spend", type=float, default=None)

    a = p.parse_args()
    root = repo_root(a.root)
    path = root / STATE_REL

    if a.cmd == "check":
        res = evaluate(root, a.stale_min)
        if a.json:
            print(json.dumps(res, indent=2))
        else:
            print(f"{res['action'].upper()}: {res['reason']}")
            print(res["summary"])
        sys.exit(0 if res["action"] in ("keep_running", "idle") else 10)

    if a.cmd == "summary":
        print(evaluate(root, 30.0)["summary"])
        return

    with state_lock(path):
        st = load_state(path)
        now = iso_now()
        cur = head_sha(root)

        if a.cmd == "start":
            hb = parse_iso(st.get("heartbeat_utc"))
            age_min = (utc_now() - hb).total_seconds() / 60.0 if hb else None
            if not a.force and st.get("status") == "running" and age_min is not None and age_min <= a.stale_min:
                print(f"ALREADY_RUNNING: owner on branch {st.get('branch')!r} (heartbeat {age_min:.1f}m ago); pass --force to override.")
                sys.exit(2)
            st.update({
                "status": "running",
                "branch": a.branch,
                "thread": a.thread or st.get("thread"),
                "started_utc": now,
                "heartbeat_utc": now,
                "last_audited_commit": cur or st.get("last_audited_commit"),
            })
            if a.note:
                st["note"] = a.note
            save_state(path, st)
            print(f"started: {path}")
            return

        if a.cmd == "heartbeat":
            st["status"] = "running"
            st["heartbeat_utc"] = now
            if a.commit:
                st["last_audited_commit"] = a.commit
            if a.win:
                st["last_win"] = a.win
            if a.tests:
                st["last_tests"] = a.tests
            if a.spend is not None:
                st["cumulative_spend_usd"] = round(a.spend, 4)
            if a.note:
                st["note"] = a.note
            save_state(path, st)
            print(evaluate(root, 30.0)["summary"])
            return

        if a.cmd == "finish":
            st["status"] = a.status
            st["heartbeat_utc"] = now
            st["last_audited_commit"] = a.commit or cur or st.get("last_audited_commit")
            if a.win:
                st["last_win"] = a.win
            if a.tests:
                st["last_tests"] = a.tests
            if a.spend is not None:
                st["cumulative_spend_usd"] = round(a.spend, 4)
            st["next_target"] = a.next_target
            save_state(path, st)
            print(evaluate(root, 30.0)["summary"])


if __name__ == "__main__":
    main()
