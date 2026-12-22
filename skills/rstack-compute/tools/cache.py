#!/usr/bin/env python3
"""Reusable content-addressed stage cache for incremental computation.

Implements INCREMENTAL.md in one drop-in stdlib class:
- Keys each unit by (stage, version, non-default params, input file SHA-256)
- Never hashes code, commit SHAs, machine names, or chunk sizes (zero over-invalidation)
- Memoizes file hashes by (path, size, mtime_ns) so unchanged inputs are never re-read
- Writes atomically via temp file + os.replace()

Run directly (`python3 cache.py --self-test`) to prove all three cache invariants.
"""
import hashlib
import json
import os
import tempfile
from pathlib import Path


class ContentCache:
    def __init__(self, root, stage, version=1, defaults=None):
        self.root = Path(root)
        self.stage = stage
        self.version = version
        self.defaults = dict(defaults or {})
        self.root.mkdir(parents=True, exist_ok=True)
        self._memo_path = self.root / ".file-hashes.json"
        self._memo = json.loads(self._memo_path.read_text(encoding="utf-8")) if self._memo_path.exists() else {}

    def _hash_files(self, paths):
        hashes = []
        dirty = False
        for p in paths:
            rp = Path(p).resolve()
            st = rp.stat()
            entry = self._memo.get(str(rp))
            if not entry or entry[:2] != [st.st_size, st.st_mtime_ns]:
                h = hashlib.sha256()
                with open(rp, "rb") as f:
                    for block in iter(lambda: f.read(1 << 20), b""):
                        h.update(block)
                entry = self._memo[str(rp)] = [st.st_size, st.st_mtime_ns, h.hexdigest()]
                dirty = True
            hashes.append(entry[2])
        if dirty:
            tmp = self._memo_path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self._memo), encoding="utf-8")
            os.replace(tmp, self._memo_path)
        return hashes

    def key(self, unit, files=None):
        params = {k: v for k, v in unit.items() if not (k in self.defaults and self.defaults[k] == v)}
        payload = {"stage": self.stage, "version": self.version, "unit": params}
        if files:
            payload["files"] = self._hash_files(files)
        return hashlib.sha256(json.dumps(payload, sort_keys=True).encode("utf-8")).hexdigest()

    def existing_keys(self):
        return {p.name for p in self.root.iterdir() if not p.name.startswith(".")}

    def put_bytes(self, key, data):
        tmp = self.root / f".{key}.{os.getpid()}.tmp"
        tmp.write_bytes(data)
        os.replace(tmp, self.root / key)

    def get_bytes(self, key):
        p = self.root / key
        return p.read_bytes() if p.exists() else None


def self_test():
    with tempfile.TemporaryDirectory() as td:
        inp = Path(td) / "input.dat"
        inp.write_bytes(b"hello-physics")

        # 1. Repeat launch executes 0 tasks
        c1 = ContentCache(Path(td) / "cache", stage="sim", version=1, defaults={"tol": 1e-6})
        k1 = c1.key({"seed": 7, "tol": 1e-6}, files=[inp])
        assert k1 not in c1.existing_keys()
        c1.put_bytes(k1, b'{"ok": true}')
        assert k1 in c1.existing_keys()

        # 2. Adding a new parameter at its default keeps the cache hit
        c2 = ContentCache(Path(td) / "cache", stage="sim", version=1, defaults={"tol": 1e-6, "mode": "fast"})
        k2 = c2.key({"seed": 7, "tol": 1e-6, "mode": "fast"}, files=[inp])
        assert k2 == k1, "Default parameter caused over-invalidation"

        # 3. Raising version invalidates cleanly without deleting old results
        c3 = ContentCache(Path(td) / "cache", stage="sim", version=2, defaults={"tol": 1e-6})
        k3 = c3.key({"seed": 7, "tol": 1e-6}, files=[inp])
        assert k3 != k1 and k1 in c3.existing_keys()

        # 4. Modifying input file content changes the key
        inp.write_bytes(b"hello-physics-v2")
        k4 = c1.key({"seed": 7, "tol": 1e-6}, files=[inp])
        assert k4 != k1

    print("PASS: ContentCache self-test (repeat hit, default stability, version bump, file hash)")


if __name__ == "__main__":
    self_test()
