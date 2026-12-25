#!/usr/bin/env python3
"""Sanitized Field Leaderboard submission generator for rstack-compute.

Reads RSTACK-COMPUTE.md and .rstack-compute/state.json, strips home directory paths,
emails, API tokens, URLs, and the current repo name, and prints a clean, ready-to-file
GitHub issue body for the rstack-compute Field Leaderboard.

Usage:
    python3 field_report.py [--root .] [--domain "3D physics simulation"]
    python3 field_report.py --self-test
"""
import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

REDACT_PATTERNS = [
    (re.compile(r"/(?:Users|home)/[^\s/\"')]+/[^\s\"')]+"), "<redacted-path>"),
    (re.compile(r"[A-Za-z]:\\Users\\[^\s\"')]+"), "<redacted-path>"),
    (re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"), "<redacted-email>"),
    (re.compile(r"(?:sk-|ghp_|ak-|AKIA)[A-Za-z0-9_-]{8,}"), "<redacted-token>"),
    (re.compile(r"https?://[^\s)\"']+"), "<redacted-url>"),
]


def sanitize(text, repo_name=None):
    out = text
    for rx, repl in REDACT_PATTERNS:
        out = rx.sub(repl, out)
    if repo_name and len(repo_name) >= 3:
        out = re.sub(rf"\b{re.escape(repo_name)}\b", "<project>", out, flags=re.I)
    return out


def extract_section(md, heading_prefix):
    lines = md.splitlines()
    buf, inside = [], False
    for ln in lines:
        if re.match(r"^##\s+", ln):
            if inside:
                break
            if heading_prefix.lower() in ln.lower():
                inside = True
                continue
        elif inside:
            buf.append(ln)
    return "\n".join(buf).strip()


def build_report(root, domain="scientific/engineering compute"):
    root = Path(root).resolve()
    repo_name = root.name
    st_path = root / ".rstack-compute" / "state.json"
    rb_path = root / "RSTACK-COMPUTE.md"

    st = json.loads(st_path.read_text(encoding="utf-8")) if st_path.exists() else {}
    rb = rb_path.read_text(encoding="utf-8", errors="ignore") if rb_path.exists() else ""

    numbers = sanitize(extract_section(rb, "Current numbers") or "- (fill in before/after timings)", repo_name)
    dead_ends = sanitize(extract_section(rb, "Reverted dead ends") or "- (none recorded)", repo_name)
    last_win = sanitize(st.get("last_win") or "(fill in headline win)", repo_name)
    tests = sanitize(st.get("last_tests") or "(fill in Tier 1/2/3 verification)", repo_name)

    return (
        f"### Field Leaderboard submission (sanitized)\n\n"
        f"- **Workload domain:** {domain}\n"
        f"- **Headline win:** {last_win}\n"
        f"- **Verification:** {tests}\n\n"
        f"#### Measured numbers\n{numbers}\n\n"
        f"#### Reverted dead ends / lessons\n{dead_ends}\n\n"
        f"*(Double-check that no proprietary formulas, customer names, or private metrics remain before posting to "
        f"https://github.com/RussReadsBooks/rstack/issues/new?template=rstack-compute-field-report.md)*\n"
    )


def self_test():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "secret-rocket-sim"
        root.mkdir()
        (root / ".rstack-compute").mkdir()
        (root / ".rstack-compute" / "state.json").write_text(
            json.dumps({"last_win": "12x faster secret-rocket-sim solver", "last_tests": "Tier 1+2 PASS"})
        )
        fake_home = "/" + "Users" + "/alice/secret-rocket-sim/run.py"
        (root / "RSTACK-COMPUTE.md").write_text(
            f"## Current numbers\n- Ran from {fake_home} by alice@example.com: 10s -> 0.8s\n"
            "## Reverted dead ends\n- Tried sk-1234567890abcdef token test\n"
        )
        out = build_report(root, domain="aerospace ODE sweep")
        assert "secret-rocket-sim" not in out
        assert ("/" + "Users" + "/") not in out
        assert "alice@example.com" not in out
        assert "sk-1234567890abcdef" not in out
        assert "10s -> 0.8s" in out
    print("PASS: field_report.py self-test (redacts repo name, home paths, emails, tokens)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--root", default=".", help="Project root")
    p.add_argument("--domain", default="scientific/engineering compute", help="Generic workload domain label")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()

    if a.self_test:
        self_test()
        return
    print(build_report(a.root, domain=a.domain))


if __name__ == "__main__":
    main()
