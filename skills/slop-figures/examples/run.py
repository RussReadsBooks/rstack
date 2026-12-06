"""Rebuild every chart-crime example and print what the inverted slopfig check finds.

    uv run --with matplotlib --with pillow python examples/run.py
    uv run --with matplotlib --with pillow python examples/run.py 01 05
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent

if __name__ == "__main__":
    only = sys.argv[1:]
    for script in sorted(HERE.glob("*/figure.py")):
        name = script.parent.name
        if only and not any(name.startswith(o) for o in only):
            continue
        spec = importlib.util.spec_from_file_location("slop_figure_" + name[:2], script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        problems = module.main()
        plt.close("all")
        for svg in script.parent.glob("*.svg"):
            svg.unlink()
        print(name, "CERTIFIED CRIME" if not problems else problems)
