#!/usr/bin/env python3
"""Cinematic frame-cost profile. Builds nothing: run `python tools/build_prototype.py` first.

Usage: python tests/perf/run_perf.py [out.json] [--html page.html] [--breakdown]      (S2D_RENDER_SCALE=1|2, default 2 = the shipped canvas)

Reuses the regression harness page setup (served artwork, every asset pinned, seeded Math.random) and evaluates
tests/perf/cine_perf.js. Numbers are headless software-raster milliseconds: compare runs on the same machine only.
"""
import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tests" / "regression"))
os.environ.setdefault("S2D_RENDER_SCALE", "2")
import harness  # noqa: E402

HTML = ROOT / "engine" / "prototype" / "index.html"
if "--html" in sys.argv:
    i = sys.argv.index("--html"); HTML = Path(sys.argv[i + 1]); del sys.argv[i:i + 2]

harness.HERE = HERE  # probes are read from tests/perf
if "--breakdown" in sys.argv:
    r = harness.run_probes(HTML, [os.environ.get("S2D_PERF_PROBE","di_cost.js")])
    print(json.dumps(r["probes"][os.environ.get("S2D_PERF_PROBE","di_cost.js")], indent=1), r["page_errors"][:3])
    sys.exit(0)
res = harness.run_probes(HTML, ["cine_perf.js"])
data = res["probes"]["cine_perf.js"]
out = Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else ROOT / "build" / "reports" / "cine_perf.json"
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text(json.dumps({"page_errors": res["page_errors"], **(data if isinstance(data, dict) else {"result": data})}, indent=1))
if isinstance(data, dict) and "cinematics" in data:
    print(f"{'cinematic':28} {'step ms':>16} {'draw JS ms':>18} {'frame ms':>9}  frames")
    for k, v in data["cinematics"].items():
        if "error" in v:
            print(f"{k:28} ERROR {v['error']}")
            continue
        print(f"{k:28} {v['step']['mean']:7.3f} p95 {v['step']['p95']:6.3f} {v['draw']['mean']:7.3f} p95 {v['draw']['p95']:7.3f} {v['frame']:9.2f}  {v['frames']}")
    print("gameplay draw (same rooms):", {k: v["mean"] for k, v in data["gameplay"].items() if v})
else:
    print(json.dumps(data)[:2000])
print("page errors:", res["page_errors"][:5])
print("written", out)
