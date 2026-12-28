"""Print each scene's start frame and each line's start frame, mirroring src/timeline.ts."""
import json
import math
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
vo = json.loads((ROOT / "src/vo.json").read_text())
src = (ROOT / "src/timeline.ts").read_text()
cur = 0
for name, scene, opts in re.findall(r'(\w+): timing\("(\d+)"(?:, \{(.*?)\})?\)', src):
    o = dict(lead=10, gap=7, tail=14)
    o.update({k: int(v) for k, v in re.findall(r"(lead|gap|tail): (\d+)", opts)})
    holds = {
        int(k): int(v)
        for k, v in re.findall(r"(\d+): (\d+)", (re.search(r"holds: \{(.*?)\}", opts) or [None, ""])[1])
    }
    t, starts = o["lead"], []
    for i, l in enumerate(vo[scene]):
        starts.append(cur + t)
        t += math.ceil(l["sec"] * 30)
        t += holds.get(i, 0) + (o["gap"] if i < len(vo[scene]) - 1 else o["tail"])
    print(f"{name:12s} start {cur:5d} ({cur/30:5.1f}s)  dur {t:4d} ({t/30:4.1f}s)  lines {starts}")
    cur += t
print(f"total {cur} frames ({cur / 30:.1f}s)")
