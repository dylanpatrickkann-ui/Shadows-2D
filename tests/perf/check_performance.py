#!/usr/bin/env python3
"""Performance regression test (pass / fail): every campaign level against tests/perf/budgets.json, plus a leak loop.

    python tests/perf/check_performance.py            # about 3 minutes; ./shadows test --full runs it too

Checks memory, downloads and leaks, which do not depend on the speed of the machine. Times are measured by
stream_bench.py instead (compare two runs on one machine). Both the desktop and the mobile policy are toured. New campaign
levels are picked up from content/campaigns/book_one.campaign.json by themselves.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import stream_bench as SB  # noqa: E402

B = json.loads((HERE / "budgets.json").read_text(encoding="utf-8"))
HTML = Path(sys.argv[sys.argv.index("--html") + 1]) if "--html" in sys.argv else SB.ROOT / "engine/prototype/index.html"   # another build, e.g. an older one
# canvases are counted after a garbage collection (stream_bench.py "measured"): without one the figure held garbage and moved by 100 MB from run to run
TOUR = """(async()=>{const L=LEVELS[%s];HERO=L.hero||(L.party||[HERO])[0];begin(%s);BENCH.quiet();await BENCH.settle();const o={peak:0,canvases:0,rooms:0};
 for(const k of Object.keys(ROOMS)){enter(k);BENCH.quiet();await BENCH.settle();for(let i=0;i<4;i++)BENCH.frame();await BENCH.sleep(120);o.rooms++;o.peak=Math.max(o.peak,AM.decoded());for(let i=0;i<2;i++){gc();await BENCH.sleep(30)}o.canvases=Math.max(o.canvases,window.__canvases().bytes)}
 return{...o,late:[...AM.late],missing:[...AM.missing.keys()]}})()"""
LOOP = """(async()=>{HERO='evan';begin('fangs');BENCH.quiet();await BENCH.settle();saveGame();for(const k of['fp_checkpoint','fp_service_corridor','fp_lower_dock']){enter(k);BENCH.quiet();await BENCH.settle();for(let i=0;i<6;i++)BENCH.frame()}
 await BENCH.cinematic('cine_fp_wrench_throw',12);for(let j=0;j<3;j++){loadGame();BENCH.quiet();await BENCH.settle();for(let i=0;i<4;i++)BENCH.frame()}
 HERO='evan';begin('errand');BENCH.quiet();await BENCH.settle();enter('market_row');BENCH.quiet();await BENCH.settle();for(let i=0;i<6;i++)BENCH.frame();while(AM.active||AM.queue.length)await BENCH.sleep(20)})()"""


def main():
    from playwright.sync_api import sync_playwright
    bad = 0

    def ok(name, value, limit):
        nonlocal bad
        good = value <= limit
        bad += not good
        print(f"  {'PASS' if good else 'FAIL'}  {name}: {value} (limit {limit})", flush=True)

    ok("page size (bytes)", HTML.stat().st_size, B["page_bytes"])
    campaign = json.loads((SB.ROOT / "content/campaigns/book_one.campaign.json").read_text(encoding="utf-8"))["levels"]
    if "--levels" in sys.argv:   # levels outside the campaign list, by id prefix: --levels act2_
        pre = sys.argv[sys.argv.index("--levels") + 1]
        campaign = sorted(p.name for p in (SB.ROOT / "content/levels").iterdir() if p.name.startswith(pre))
    SB.PROFILES["desktop"].update(mbps=2000, ms=0, scale=1)   # loads as fast as they come: only bytes are judged here
    SB.PROFILES["mobile"].update(mbps=2000, ms=0, cpu=1, scale=1)
    with sync_playwright() as pw:
        for policy, limit in (("desktop", B["level_estimated_art_mb"]), ("mobile", B["mobile_level_estimated_art_mb"])):
            b = SB.Bench(pw, HTML, policy, f"window.S2D_ASSET_POLICY='{policy}';")
            try:
                if policy == "desktop":
                    m = b.mem()
                    ok("boot: downloaded before a level starts (MB)", m["fetched_mb"], B["boot_download_mb"])
                    ok("boot: live canvases, measured (MB)", m["canvas_live_mb"], B["boot_canvases_mb"])
                late, missing = set(), set()
                for lid in campaign:
                    key = b.ev(f"LEVEL_BY_ID[{json.dumps(lid)}]")
                    r = b.ev(TOUR % (json.dumps(key), json.dumps(key)))
                    late |= set(r["late"]); missing |= set(r["missing"])
                    ok(f"{policy} {lid}: art at its peak over {r['rooms']} rooms, estimated (MB)", round(r["peak"] / 1e6), limit)
                    if policy == "desktop":
                        ok(f"{policy} {lid}: live canvases, measured (MB)", round(r["canvases"] / 1e6), B["level_live_canvases_mb"])
                ok(f"{policy}: artwork drawn before it was requested {sorted(late)[:5] or ''}", len(late), B["late_artwork"])
                ok(f"{policy}: missing artwork {sorted(missing)[:5] or ''}", len(missing), B["missing_artwork"])
                if policy == "desktop":
                    rows = []
                    for _ in range(B["leak_cycles"]):
                        b.ev(LOOP); rows.append(b.mem())
                    a, z = rows[1], rows[-1]
                    ok("leak loop: live canvases, growth (MB)", round(z["canvas_live_mb"] - a["canvas_live_mb"], 1), B["leak_canvases_mb"])
                    ok("leak loop: script heap, growth (MB)", round(z["js_heap_mb"] - a["js_heap_mb"], 1), B["leak_js_heap_mb"])
                    if a["pss_by_process"].get("browser"):   # Linux only. Caught fetch().blob(), whose bytes Chrome never gave back
                        ok("leak loop: browser process, growth (MB)", z["pss_by_process"]["browser"] - a["pss_by_process"]["browser"], B["leak_browser_process_mb"])
            finally:
                b.close()
    print("OK" if not bad else f"FAILED ({bad})")
    return bool(bad)


if __name__ == "__main__":
    sys.exit(main())
