#!/usr/bin/env python3
"""Automated self-test suite for every shipped tool and runnable example in rstack-compute.

Run in ~5 seconds from anywhere:
    python3 skills/rstack-compute/tools/test_all.py
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
SKILL_DIR = TOOLS_DIR.parent


def run(cmd, expect_rc=0, cwd=None):
    res = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if res.returncode != expect_rc:
        sys.stderr.write(f"FAIL (got exit {res.returncode}, expected {expect_rc}): {' '.join(map(str, cmd))}\n")
        sys.stderr.write(res.stdout[-1500:] + "\n" + res.stderr[-1500:] + "\n")
        sys.exit(1)
    return res.stdout + res.stderr


def main():
    py = sys.executable

    # 1. Byte-compile every shipped Python script
    py_files = [
        SKILL_DIR / "guard.py",
        SKILL_DIR / "recipes" / "modal_driver.py",
        SKILL_DIR / "examples" / "local-c-accel" / "accel.py",
        SKILL_DIR / "examples" / "modal-gpu-canary" / "launch_canary.py",
        *sorted(TOOLS_DIR.glob("*.py")),
    ]
    run([py, "-m", "py_compile", *map(str, py_files)])
    print(f"PASS [1/9] py_compile ({len(py_files)} scripts)")

    # 2. cache.py self-test
    run([py, str(TOOLS_DIR / "cache.py")])
    print("PASS [2/9] cache.py self-test")

    # 3. telemetry.py, modal_telemetry.py, audit.py, & field_report.py self-tests
    run([py, str(TOOLS_DIR / "telemetry.py"), "--self-test"])
    run([py, str(TOOLS_DIR / "modal_telemetry.py"), "--self-test"])
    run([py, str(TOOLS_DIR / "audit.py"), "--self-test"])
    run([py, str(TOOLS_DIR / "field_report.py"), "--self-test"])
    print("PASS [3/9] telemetry, modal_telemetry, audit, & field_report self-tests")

    # 4. price.py crossover, cloud win, and local time-is-money burst pitch
    out_local = run([py, str(TOOLS_DIR / "price.py"), "--units", "8", "--unit-s", "60", "--local-cores", "14", "--cloud-workers", "8"])
    assert "Recommendation: LOCAL" in out_local
    out_cloud = run([py, str(TOOLS_DIR / "price.py"), "--units", "2000", "--unit-s", "25", "--local-cores", "12", "--cloud-workers", "200", "--cloud-unit-s", "65"])
    assert "Recommendation: CLOUD" in out_cloud
    out_pitch = run([py, str(TOOLS_DIR / "price.py"), "--units", "2000", "--unit-s", "25", "--local-cores", "12"])
    assert "TIME-IS-MONEY BURST" in out_pitch
    print("PASS [4/9] price.py local/cloud crossover & burst pitch")

    # 5. parity.py tolerance & Welch
    with tempfile.TemporaryDirectory() as td:
        p1, p2 = Path(td) / "ref.json", Path(td) / "cand.json"
        p1.write_text(json.dumps({"a": 1.0, "b": [2.0, 3.0]}))
        p2.write_text(json.dumps({"a": 1.0 + 1e-8, "b": [2.0, 3.0 - 1e-8]}))
        run([py, str(TOOLS_DIR / "parity.py"), "tolerance", str(p1), str(p2), "--rtol", "1e-6", "--atol", "1e-9"])
        run([py, str(TOOLS_DIR / "parity.py"), "welch", "--n1", "256", "--mean1", "0.175", "--std1", "0.38", "--n2", "256", "--mean2", "0.180", "--std2", "0.384"])
    print("PASS [5/9] parity.py tolerance & Welch z-test")

    # 6. ab_bench.py interleaved timing
    out_ab = run([py, str(TOOLS_DIR / "ab_bench.py"), "--reps", "2", "--warmup", "0", "--min-gain", "5.0",
                  "--a", f"{py} -c 'import time; time.sleep(0.05)'",
                  "--b", f"{py} -c 'import time; time.sleep(0.01)'"])
    assert "KEEP" in out_ab
    print("PASS [6/9] ab_bench.py interleaved KEEP")

    # 7. preflight.py clean examples + intentional failure catches + cross-arch C check
    run([py, str(TOOLS_DIR / "preflight.py"), "--root", str(SKILL_DIR / "examples"), "--strict"])
    run([py, str(TOOLS_DIR / "preflight.py"), "--check-cpp", str(SKILL_DIR / "examples" / "local-c-accel" / "kernel.c")])
    with tempfile.TemporaryDirectory() as td:
        (Path(td) / "bad.py").write_text('import modal, torch\nENV={"TORCHINDUCTOR_CACHE_DIR":"/vol/c"}\nFLAGS="-ffast-math"\n')
        (Path(td) / "pyproject.toml").write_text('dependencies = ["modal>=1.0"]\n')
        run([py, str(TOOLS_DIR / "preflight.py"), "--root", td], expect_rc=1)
    print("PASS [7/9] preflight.py lint & cross-arch C check")

    # 8. state.py + doctor.py + profile.py end-to-end in temp git repo
    with tempfile.TemporaryDirectory() as td:
        run(["git", "init", "-q"], cwd=td)
        run(["git", "config", "user.email", "t@example.com"], cwd=td)
        run(["git", "config", "user.name", "T"], cwd=td)
        (Path(td) / "sim.py").write_text("import math\ns = sum(math.sin(i * 0.01) for i in range(60000))\n")
        run(["git", "add", "sim.py"], cwd=td)
        run(["git", "commit", "-qm", "init"], cwd=td)
        out_doc = run([py, str(TOOLS_DIR / "doctor.py"), "--root", td, "--init", "--check-accounts"])
        assert "trig_in_python" in out_doc and "Accounts:" in out_doc and (Path(td) / "RSTACK-COMPUTE.md").exists()
        run([py, str(TOOLS_DIR / "state.py"), "--root", td, "start", "--branch", "rstack-compute/t"])
        run([py, str(TOOLS_DIR / "state.py"), "--root", td, "check"], expect_rc=0)
        out_prof = run([py, str(TOOLS_DIR / "profile.py"), "--top", "5", "--", str(Path(td) / "sim.py")])
        assert "Pattern 1" in out_prof
    print("PASS [8/9] doctor.py, state.py, and profile.py end-to-end")

    # 9. Runnable examples (local C99 accel + Modal canary dry-run)
    run([py, str(SKILL_DIR / "examples" / "local-c-accel" / "accel.py")])
    for lib in (SKILL_DIR / "examples" / "local-c-accel").glob("libkernel.*"):
        lib.unlink()
    run([py, str(SKILL_DIR / "examples" / "modal-gpu-canary" / "launch_canary.py"), "--dry-run"])
    print("PASS [9/9] runnable examples (C99 accel + Modal canary dry-run)")
    print("ALL 9 RSTACK-COMPUTE SELF-TESTS PASSED.")


if __name__ == "__main__":
    main()
