#!/usr/bin/env python3
"""End-to-end campaign regression: New Game to the fall of the Blue Rose, played through the keyboard (tests/e2e/README.md).

  python tests/e2e/campaign.py                 every scenario
  python tests/e2e/campaign.py full skip       only these scenarios
  python tests/e2e/campaign.py --list
  options: --shots DIR (screenshots), --report FILE (default build/e2e_campaign_latest.json)
"""
import argparse
import json
import sys
import time
from pathlib import Path

from game import ANCHOR, ROOT, Checks, Game, serve
from scenarios import SCENARIOS


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("scenario", nargs="*")
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--shots")
    ap.add_argument("--realtime", action="store_true", help="play at real speed on the page's own frame loop (a full run takes half an hour)")
    ap.add_argument("--report", default=str(ROOT / "build/e2e_campaign_latest.json"))
    a = ap.parse_args()
    Game.realtime = a.realtime
    if a.list:
        for k, f in SCENARIOS.items():
            print(f"{k:12} {(f.__doc__ or '').strip().splitlines()[0]}")
        return 0
    from playwright.sync_api import sync_playwright
    src = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8")
    assert src.count(ANCHOR) == 1, "hook anchor not found exactly once"
    src = src.replace(ANCHOR, ANCHOR + "\nwindow.__ev=(s)=>eval(s);\n")
    out, bad = {}, 0
    with serve(src) as srv, sync_playwright() as pw:
        for k in a.scenario or SCENARIOS:
            print(f"== {k}: {(SCENARIOS[k].__doc__ or '').strip().splitlines()[0]}", flush=True)
            d = None
            if a.shots:
                d = Path(a.shots) / k
                d.mkdir(parents=True, exist_ok=True)
            c, t0, g = Checks(), time.time(), Game(pw, srv.port, d)
            info = {}
            try:
                info = SCENARIOS[k](g, c) or {}
            except Exception as e:  # report and go on with the next scenario
                c.ok("the scenario runs to its end", False, str(e)[:1500])
            c.ok("no page or console errors", not g.errors, g.errors[:5])
            late = g.ev("[...AM.late]") if not g.page.is_closed() else []
            c.ok("no artwork is drawn before its room or cinematic asked for it", not late, late[:8])
            c.ok("every requested artwork file exists", not srv.misses, srv.misses[:5])
            g.close()
            n = sum(not r["ok"] for r in c.rows)
            bad += n
            out[k] = {"checks": c.rows, "seconds": round(time.time() - t0, 1), "info": info}
            print(f"   {len(c.rows) - n}/{len(c.rows)} pass, {out[k]['seconds']} s", flush=True)
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(out, indent=1, default=str))
    print("OK" if not bad else f"FAILED ({bad})")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
