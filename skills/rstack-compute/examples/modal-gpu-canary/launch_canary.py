#!/usr/bin/env python3
"""Sanitized Modal GPU campaign launcher with detached .spawn() and speculative canary gate.

Pattern proven on multi-GPU RL and simulation campaigns:
1. Uploads shared assets once via Volume.batch_upload() (no duplicated RPC payloads).
2. Launches 2 fast canary workers + N main workers simultaneously inside one
   `app.run(detach=True)` so laptop sleep or DNS drops never cancel the fleet.
3. Persists a spawn manifest JSON (`app_id` and `call_id`s) immediately for recovery.
4. Awaits the canary workers first and runs a Tier 3 health audit gate.
5. On gate failure, cancels all main workers via `call.cancel(terminate_containers=True)`,
   saving 50 to 70% of GPU spend with zero critical-path delay on healthy runs.

Invoke ephemerally with uv (never add modal to pyproject.toml):
    uv run --with modal python launch_canary.py --dry-run
    uv run --with modal python launch_canary.py --max-budget-usd 15.0
"""
import argparse
import json
import sys
import time
from pathlib import Path

# ---- EDIT: campaign settings ---------------------------------------------------------------
APP_NAME = "example-gpu-campaign"
VOLUME_NAME = "example-gpu-checkpoints"
GPU_TYPE = ["L40S", "L4"]          # fallback order avoids capacity stalls
GPU_USD_PER_MIN = 0.0325           # update from modal.com/pricing
SCALEDOWN_WINDOW_S = 10
TIMEOUT_S = 7200                   # 2 hr headroom for long GPU workers
CANARY_STEPS = 50
MAIN_STEPS = 400
MAIN_WORKERS = 4
# --------------------------------------------------------------------------------------------


def health_audit(canary_results):
    """EDIT: Tier 3 post-run anomaly gate. Return (ok, reason)."""
    for r in canary_results:
        if r.get("nan_count", 0) > 0:
            return False, f"worker {r['role']} produced NaNs"
        if r.get("entropy", 1.0) < 0.05:
            return False, f"worker {r['role']} collapsed (entropy={r['entropy']:.3f})"
        if r.get("events", 0) == 0:
            return False, f"worker {r['role']} had zero active events (silent stall)"
    return True, "all canary health gates passed"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dry-run", action="store_true", help="Print projected cost and exit")
    p.add_argument("--max-budget-usd", type=float, default=20.0, help="Hard USD budget cap")
    args = p.parse_args()

    est_gpu_min = 2 * (CANARY_STEPS * 0.08) + MAIN_WORKERS * (MAIN_STEPS * 0.08)
    est_usd = est_gpu_min * GPU_USD_PER_MIN
    print(f"Plan: 2 canaries ({CANARY_STEPS} steps) + {MAIN_WORKERS} main ({MAIN_STEPS} steps) on {GPU_TYPE}")
    print(f"Projected: {est_gpu_min:.1f} GPU-min -> ${est_usd:.2f} (cap ${args.max_budget_usd:.2f})")
    if est_usd > args.max_budget_usd:
        sys.exit(f"Aborted: projected ${est_usd:.2f} exceeds --max-budget-usd ${args.max_budget_usd:.2f}")
    if args.dry_run:
        return

    import modal

    vol = modal.Volume.from_name(VOLUME_NAME, create_if_missing=True)
    image = (
        modal.Image.debian_slim(python_version="3.12")
        .pip_install("torch", "numpy")
        .env({
            "OMP_NUM_THREADS": "1",
            "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True",
            "TORCHINDUCTOR_FX_GRAPH_CACHE": "1",
        })
    )
    app = modal.App(APP_NAME)

    @app.function(
        image=image,
        gpu=GPU_TYPE,
        timeout=TIMEOUT_S,
        scaledown_window=SCALEDOWN_WINDOW_S,
        volumes={"/vol": vol},
    )
    def train_worker(role: str, steps: int):
        t0 = time.time()
        # EDIT: replace with real training loop writing checkpoints to /vol/<role>.pt
        time.sleep(1.0)
        vol.commit()
        return {
            "role": role,
            "steps": steps,
            "wall_s": round(time.time() - t0, 2),
            "nan_count": 0,
            "entropy": 0.42,
            "events": 12,
        }

    manifest_dir = Path.cwd().resolve() / ".rstack-compute"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifest_dir / f"spawn-{APP_NAME}.json"

    with app.run(detach=True):
        canaries = [train_worker.spawn(f"canary_{i}", CANARY_STEPS) for i in range(2)]
        mains = [train_worker.spawn(f"main_{i}", MAIN_STEPS) for i in range(MAIN_WORKERS)]
        manifest_path.write_text(json.dumps({
            "app_name": APP_NAME,
            "app_id": getattr(app, "app_id", None),
            "canary_call_ids": [c.object_id for c in canaries],
            "main_call_ids": [m.object_id for m in mains],
        }, indent=2))
        print(f"Spawned detached fleet (manifest: {manifest_path})", flush=True)

        try:
            canary_results = [c.get(timeout=TIMEOUT_S) for c in canaries]
            ok, reason = health_audit(canary_results)
        except BaseException:
            print(f"CANARY COLLECTION FAILED; cancelling {len(mains)} main workers...", flush=True)
            for h in (*canaries, *mains):
                try:
                    h.cancel(terminate_containers=True)
                except Exception:
                    pass
            raise
        if not ok:
            print(f"CANARY GATE FAILED: {reason}. Cancelling {len(mains)} main workers...", flush=True)
            for m in mains:
                m.cancel(terminate_containers=True)
            sys.exit(2)

        print(f"CANARY GATE PASSED: {reason}. Awaiting {len(mains)} main workers...", flush=True)
        main_results = [m.get(timeout=TIMEOUT_S) for m in mains]
        print(json.dumps({"canaries": canary_results, "mains": main_results}, indent=2))


if __name__ == "__main__":
    main()
