"""Rebuild every example figure and print what the check finds. Run it after any change to deslopfig.

    python examples/run.py          # every figure
    python examples/run.py 07 12    # only figures 07 and 12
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
        spec = importlib.util.spec_from_file_location("figure_" + name[:2], script)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        problems = module.main()
        plt.close("all")
        for svg in script.parent.glob("*.svg"):
            svg.unlink()  # the PNG is the model; the SVG only adds a timestamp that changes on every run
        print(name, "clean" if not problems else problems)
