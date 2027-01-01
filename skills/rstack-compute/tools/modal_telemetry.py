#!/usr/bin/env python3
"""Zero-dependency Modal billing attribution and 1 Hz NVML GPU-starvation telemetry.

Works both inside Linux CUDA containers (ctypes libnvidia-ml.so.1 with nvidia-smi
fallback) and on the local driver (queries Modal 1.7+ `modal billing report
--show-resources --json` for exact per-app USD by resource).

Usage:
    python3 modal_telemetry.py --billing --for today
    python3 modal_telemetry.py --watch spawn_manifest.json
    python3 modal_telemetry.py --self-test
"""
import argparse
import contextlib
import ctypes
import json
import shutil
import statistics
import subprocess
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path


class _NvmlUtilization(ctypes.Structure):
    _fields_ = [("gpu", ctypes.c_uint), ("memory", ctypes.c_uint)]


class GpuSampler:
    """Background 1 Hz GPU utilization sampler to detect GPU starvation."""

    def __init__(self, interval_s=1.0, device_index=0):
        self.interval_s = interval_s
        self.device_index = device_index
        self.samples = []
        self._stop = threading.Event()
        self._thread = None
        self._nvml = None
        self._handle = None

    def _init_nvml(self):
        try:
            lib = ctypes.CDLL("libnvidia-ml.so.1")
            if lib.nvmlInit_v2() != 0:
                return False
            handle = ctypes.c_void_p()
            if lib.nvmlDeviceGetHandleByIndex_v2(self.device_index, ctypes.byref(handle)) != 0:
                return False
            self._nvml, self._handle = lib, handle
            return True
        except OSError:
            return False

    def _read_util(self):
        if self._nvml is not None:
            u = _NvmlUtilization()
            if self._nvml.nvmlDeviceGetUtilizationRates(self._handle, ctypes.byref(u)) == 0:
                return float(u.gpu)
        if shutil.which("nvidia-smi"):
            try:
                out = subprocess.check_output(
                    ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
                    text=True, timeout=2,
                ).strip()
                if out:
                    return float(out.splitlines()[self.device_index].strip())
            except (OSError, ValueError, IndexError, subprocess.SubprocessError):
                pass
        return None

    def _loop(self):
        while not self._stop.is_set():
            v = self._read_util()
            if v is not None:
                self.samples.append(v)
            self._stop.wait(self.interval_s)

    def __enter__(self):
        self._init_nvml()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def __exit__(self, *_exc):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3)
        if self._nvml is not None:
            with contextlib.suppress(Exception):
                self._nvml.nvmlShutdown()

    def summary(self):
        if not self.samples:
            return {"samples": 0, "mean_gpu_util": None, "starved": False}
        mean_u = statistics.fmean(self.samples)
        med_u = statistics.median(self.samples)
        return {
            "samples": len(self.samples),
            "mean_gpu_util": round(mean_u, 1),
            "median_gpu_util": round(med_u, 1),
            "starved": mean_u < 50.0,
            "advice": "GPU starved (<50% util): check CPU thread count, H2D syncs, or downgrade H100 -> L40S/L4 for small-batch eval"
            if mean_u < 50.0 else "healthy GPU utilization",
        }


class PhaseTimer:
    """Track CPU-wait vs GPU-work time to prove whether a GPU is starved."""

    def __init__(self):
        self.totals = defaultdict(float)

    @contextlib.contextmanager
    def phase(self, kind):
        """kind should be 'cpu_wait' or 'gpu_work' (or a named sub-phase)."""
        t0 = time.perf_counter()
        try:
            yield
        finally:
            self.totals[kind] += time.perf_counter() - t0

    def summary(self):
        cpu = sum(v for k, v in self.totals.items() if k.startswith("cpu"))
        gpu = sum(v for k, v in self.totals.items() if k.startswith("gpu"))
        total = cpu + gpu
        cpu_share = (cpu / total) if total > 0 else 0.0
        return {
            "cpu_wait_s": round(cpu, 3),
            "gpu_work_s": round(gpu, 3),
            "cpu_wait_share": round(cpu_share, 3),
            "starved": cpu_share > 0.50 and total > 0,
        }


def parse_billing_json(raw_json):
    """Aggregate exact USD spend per app and resource from `modal billing report --show-resources --json`."""
    rows = json.loads(raw_json) if isinstance(raw_json, str) else raw_json
    by_app = defaultdict(lambda: {"total_usd": 0.0, "resources": defaultdict(float)})
    for r in rows:
        app = r.get("app_name") or r.get("app_id") or r.get("description") or "unknown"
        res = r.get("resource") or r.get("gpu") or "compute"
        cost = float(r.get("cost", r.get("cost_usd", 0.0)) or 0.0)
        by_app[app]["total_usd"] += cost
        by_app[app]["resources"][res] += cost
    return {
        app: {
            "total_usd": round(d["total_usd"], 4),
            "resources": {k: round(v, 4) for k, v in sorted(d["resources"].items())},
        }
        for app, d in sorted(by_app.items(), key=lambda kv: kv[1]["total_usd"], reverse=True)
    }


def fetch_modal_billing(period="today"):
    cmd = ["modal", "billing", "report", "--for", period, "--show-resources", "--json"]
    if not shutil.which("modal"):
        cmd = ["uv", "run", "--with", "modal", *cmd]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    if res.returncode != 0:
        sys.exit(f"Modal billing query failed: {res.stderr.strip()}")
    return parse_billing_json(res.stdout)


def watch_manifest(manifest_path, period="today"):
    """Check Modal app liveness from a spawn manifest JSON and print live billing spend."""
    data = json.loads(Path(manifest_path).read_text(encoding="utf-8"))
    app_id = data.get("app_id") or data.get("app_name") or ""
    if not app_id:
        sys.exit(f"ERROR: {manifest_path} missing 'app_id' or 'app_name'")
    cmd = ["modal", "app", "list"]
    if not shutil.which("modal"):
        cmd = ["uv", "run", "--with", "modal", *cmd]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    matches = [ln for ln in res.stdout.splitlines() if app_id in ln]
    live = any(("ephemeral" in ln or "deployed" in ln) for ln in matches)
    billing = fetch_modal_billing(period) if res.returncode == 0 else {}
    app_spend = billing.get(app_id) or next((v for k, v in billing.items() if app_id in k), None)
    out = {
        "app_id": app_id,
        "live": live,
        "app_list_matches": matches,
        "billing_today": app_spend,
    }
    print(json.dumps(out, indent=2))
    sys.exit(0 if live else 1)


def self_test():
    pt = PhaseTimer()
    with pt.phase("cpu_wait"):
        time.sleep(0.03)
    with pt.phase("gpu_work"):
        time.sleep(0.01)
    ps = pt.summary()
    assert ps["starved"] and ps["cpu_wait_share"] > 0.5

    sample_billing = [
        {"app_name": "eval-sweep", "resource": "L40S", "cost_usd": 1.24},
        {"app_name": "eval-sweep", "resource": "CPU", "cost_usd": 0.16},
        {"app_name": "train-wave", "resource": "H100", "cost_usd": 8.50},
    ]
    agg = parse_billing_json(sample_billing)
    assert agg["train-wave"]["total_usd"] == 8.5
    assert agg["eval-sweep"]["total_usd"] == 1.4
    print("PASS: modal_telemetry.py self-test (PhaseTimer starvation + Modal billing aggregation)")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--billing", action="store_true", help="Query live Modal billing report")
    p.add_argument("--for", dest="period", default="today", help="Modal billing period (e.g. today, yesterday, 7d)")
    p.add_argument("--watch", metavar="MANIFEST", help="Check app liveness and live spend from a spawn manifest JSON")
    p.add_argument("--self-test", action="store_true")
    a = p.parse_args()

    if a.self_test:
        self_test()
        return
    if a.watch:
        watch_manifest(a.watch, a.period)
        return
    if a.billing:
        print(json.dumps(fetch_modal_billing(a.period), indent=2))
        return
    p.print_help()


if __name__ == "__main__":
    main()
