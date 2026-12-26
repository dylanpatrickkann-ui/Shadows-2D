#!/usr/bin/env python3
"""Repeatable streaming / memory / frame-cost benchmark: Haven, Fang's Point, crowded rooms and the Act I level chain.

    python tests/perf/stream_bench.py out.json [--html page.html] [--profile desktop|mobile] [--only boot,haven,fangs,crowd,chain,leak]
    python tests/perf/stream_bench.py --compare before.json after.json

The page is served with a throttled network and its own disk cache (a fresh profile each run); requestAnimationFrame is
stubbed and stream_bench.js drives the engine's loop, so runs are comparable. Three kinds of numbers, never mixed:
  estimated   am_decoded_mb, baked_mb, tint_mb: the engine's own arithmetic (width x height x 4)
  measured    canvas_live_mb: backing store of every canvas still referenced after a garbage collection
              pss_mb: proportional set size of the whole Chrome process tree, from /proc (Linux)
              js_heap_mb: V8 heap after a garbage collection
  timed       *_ms: wall clock on this machine, software rendering. Compare runs on the same machine only.
"""
import argparse, json, os, shutil, sys, tempfile, time
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "regression")]
from proto_serve import PAGE_URL, serve  # noqa: E402
from harness import ANCHOR, COUNT_CANVASES as COUNT, HOOK, SEED  # noqa: E402

PROFILES = {
    "desktop": {"viewport": {"width": 1280, "height": 900}, "cpu": 1, "mbps": 100, "ms": 10, "mobile": False, "scale": 2},
    # mid-range phone: 4x slower CPU than this machine, 4G-class network, touch, a phone's viewport and pixel ratio
    "mobile": {"viewport": {"width": 915, "height": 412}, "cpu": 4, "mbps": 20, "ms": 60, "mobile": True, "scale": 2},
}
HAVEN = [("morning", ["brewer_living", "brewer_hallway", "haven_promenade", "haven_row", "haven_commercial", "haven_park", "haven_service"]),
         ("errand", ["market_row", "market_crossing", "service_yard", "diner_district", "diner", "steamworks_train", "steamworks_station",
                     "steamworks_entrance", "steamworks_hallway", "steamworks_balcony"])]
FANGS = ["fp_checkpoint", "fp_service_corridor", "fp_lower_dock", "fp_observation", "fp_exterior", "fp_open_sky", "fp_open_sea"]
CROWD = [("party", ["1,0", "2,0", "2,-1"]), ("aitest", ["ai_foundry", "ai_pen"]), ("littest", ["magick_lab"]), ("settest", ["set_ostet", "set_calais"])]
CHAIN = ["opening", "morning", "party", "errand", "arkham", "sneak", "study", "interlude", "infil", "awakening", "maintenance", "bay", "elift", "skybar", "fangs"]

def tree_pss(root_pid):
    """PSS (bytes) of a process and its descendants, by process type."""
    kids, out = {}, {}
    for d in Path("/proc").iterdir():
        if d.name.isdigit():
            try:
                kids.setdefault(int((d / "stat").read_text().rsplit(")", 1)[1].split()[1]), []).append(int(d.name))
            except (OSError, IndexError):
                pass
    todo = [root_pid]
    while todo:
        p = todo.pop()
        todo += kids.get(p, [])
        try:
            cmd = Path(f"/proc/{p}/cmdline").read_bytes().replace(b"\0", b" ").decode()
            kb = next(int(x.split()[1]) for x in Path(f"/proc/{p}/smaps_rollup").read_text().splitlines() if x.startswith("Pss:"))
        except (OSError, StopIteration):
            continue
        kind = next((k for k in ("renderer", "gpu-process", "utility", "zygote") if f"--type={k}" in cmd), "browser")
        out[kind] = out.get(kind, 0) + kb * 1024
    return out


class Bench:
    def __init__(self, pw, html, profile, init=""):
        self.P, self.tmp = PROFILES[profile], tempfile.mkdtemp(prefix="s2d_bench_")
        src = Path(html).read_text(encoding="utf-8")
        assert src.count(ANCHOR) == 1, "hook anchor not found"
        self.cm = serve(src.replace(ANCHOR, ANCHOR + HOOK)); self.srv = self.cm.__enter__()
        P = self.P
        # No page.route here: request interception switches Chrome's HTTP cache off, and re-entering a room depends on it.
        before = {int(d.name) for d in Path("/proc").iterdir() if d.name.isdigit()}
        self.ctx = pw.chromium.launch_persistent_context(self.tmp, executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
            headless=True, viewport=P["viewport"], has_touch=P["mobile"], is_mobile=P["mobile"], device_scale_factor=2.625 if P["mobile"] else 1,
            args=["--no-sandbox", "--js-flags=--expose-gc", "--disk-cache-size=2000000000", f"--host-resolver-rules=MAP study.test 127.0.0.1:{self.srv.port}, MAP * ~NOTFOUND"])
        self.pid = next(int(d.name) for d in Path("/proc").iterdir() if d.name.isdigit() and int(d.name) not in before and self.tmp.encode() in (d / "cmdline").read_bytes() and b"--type=" not in (d / "cmdline").read_bytes())
        self.page, self.errors = self.ctx.new_page(), []
        self.page.set_default_timeout(3_600_000)
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append(m.text[:300]) if m.type == "error" else None)
        self.cdp = self.ctx.new_cdp_session(self.page)
        self.cdp.send("Network.enable")
        self.cdp.send("Network.emulateNetworkConditions", {"offline": False, "latency": P["ms"], "downloadThroughput": P["mbps"] * 125000, "uploadThroughput": 1e6})
        if P["cpu"] > 1:
            self.cdp.send("Emulation.setCPUThrottlingRate", {"rate": P["cpu"]})
        self.page.add_init_script(SEED + COUNT + f"window.S2D_RENDER_SCALE={P['scale']};window.requestAnimationFrame=()=>0;window.S2D_ASSET_POLICY='{profile}';" + init)   # emulation does not look like a phone to the engine
        t = time.time()
        # "playable" is when the loading gate would open, polled from the moment the page starts to arrive: the page's load event
        # is no use here, it also waits for speculative prefetches
        self.page.goto(PAGE_URL, wait_until="commit")
        self.page.wait_for_function("typeof window.__ev==='function'&&window.__ev('!AM.blocking()')", polling=50)
        self.boot_s = round(time.time() - t, 2)
        self.page.wait_for_load_state("load")
        self.ev((HERE / "stream_bench.js").read_text(encoding="utf-8"))

    def ev(self, code):
        return self.page.evaluate("c=>window.__ev(c)", code)

    def mem(self):
        """Settle, collect garbage twice, then read estimated and measured memory."""
        self.ev("(async()=>{for(let i=0;i<3;i++){gc();await BENCH.sleep(60)}})()")
        m = self.ev("BENCH.mem()")
        m["js_heap_mb"] = round(self.ev("performance.memory.usedJSHeapSize") / 1e6, 1)
        pss = tree_pss(self.pid)
        return {**m, "pss_mb": round(sum(pss.values()) / 1e6), "pss_by_process": {k: round(v / 1e6) for k, v in pss.items()}}

    def close(self):
        self.ctx.close(); self.cm.__exit__(None, None, None); shutil.rmtree(self.tmp, ignore_errors=True)


def run(html, profile, only, init=""):
    from playwright.sync_api import sync_playwright
    out = {"profile": {"name": profile, **PROFILES[profile]}, "errors": []}
    J = json.dumps
    with sync_playwright() as pw:
        def session(name, fn):
            if name not in only:
                return
            b = Bench(pw, html, profile, init); t = time.time()
            try:
                out[name] = fn(b); out[name]["wall_s"] = round(time.time() - t, 1)
            finally:
                out["errors"] += b.errors[:5]; b.close()
            print(f"  {name}: {out[name]['wall_s']} s", flush=True)

        def boot(b):
            return {"playable_s": b.boot_s, "memory": b.mem()}

        def haven(b):
            r = {"visits": [], "after": {}}
            for lv, rooms in HAVEN:
                r["visits"] += b.ev(f"BENCH.level({J(lv)},{J(rooms)},{{hero:'evan'}})"); r["after"][lv] = b.mem()
            return r

        def fangs(b):
            r = {"visits": b.ev(f"BENCH.level('fangs',{J(FANGS)},{{hero:'evan'}})"), "after_rooms": b.mem()}
            r["cinematics"] = [b.ev(f"BENCH.cinematic({J(c)})") for c in b.ev("BENCH.owned('fangs_point').filter(id=>/^cine_fp/.test(id))")]
            r["after_cinematics"] = b.mem()
            return r

        def crowd(b):
            r = {"visits": []}
            for lv, rooms in CROWD:
                r["visits"] += b.ev(f"BENCH.level({J(lv)},{J(rooms)},{{hero:'evan',frames:90,dwell:200}})")
            b.ev("HERO='evan';arenaSetBoss('guardian');1")
            r["visits"] += b.ev("BENCH.level('bossarena',[],{hero:'evan',frames:90,dwell:200})")
            r["after"] = b.mem()
            return r

        def chain(b):
            r = {"levels": []}
            for lv in CHAIN:
                v = b.ev(f"BENCH.level({J(lv)},[],{{frames:20,dwell:800}})")[0]
                r["levels"].append({**v, **b.mem()})
            return r

        def leak(b):
            r = {"cycles": []}
            for i in range(8):
                b.ev("""(async()=>{HERO='evan';await BENCH.visit(()=>begin('fangs'),{frames:12,dwell:100});saveGame();
                  for(const k of ['fp_checkpoint','fp_service_corridor','fp_lower_dock','fp_checkpoint'])await BENCH.visit(()=>enter(k),{frames:12,dwell:50});
                  await BENCH.cinematic('cine_fp_wrench_throw',30);for(let j=0;j<3;j++){loadGame();await BENCH.settle();BENCH.quiet();for(let q=0;q<6;q++)BENCH.frame()}
                  HERO='evan';await BENCH.visit(()=>begin('errand'),{frames:12,dwell:100});for(const k of ['market_row','market_crossing','diner_district'])await BENCH.visit(()=>enter(k),{frames:12,dwell:50})})()""")
                r["cycles"].append(b.mem())
            return r
        for n, f in (("boot", boot), ("haven", haven), ("fangs", fangs), ("crowd", crowd), ("chain", chain), ("leak", leak)):
            session(n, f)
    return out


def rows(d):
    """Headline numbers of one result file: {label: value}."""
    o = {}
    if "boot" in d:
        o["boot: playable (s)"] = d["boot"]["playable_s"]; m = d["boot"]["memory"]
        o.update({"boot: downloaded (MB)": m["fetched_mb"], "boot: sprites+kits estimated (MB)": m["am_decoded_mb"], "boot: canvases measured (MB)": m["canvas_live_mb"], "boot: Chrome PSS (MB)": m["pss_mb"]})
    for k in ("haven", "fangs", "crowd"):
        if k not in d:
            continue
        v = d[k]["visits"]; n = len(v); avg = lambda f: round(sum(x[f] for x in v) / n, 1)
        rooms = [x for x in v if not x.get("start")]; starts = [x for x in v if x.get("start")]
        o[f"{k}: loading gate, level starts (ms, sum)"] = round(sum(x["gate_ms"] for x in starts)); o[f"{k}: loading gate, room changes (ms, sum)"] = round(sum(x["gate_ms"] for x in rooms))
        o[f"{k}: first frame (ms, mean)"] = avg("first_frame_ms"); o[f"{k}: first frame (ms, worst)"] = max(x["first_frame_ms"] for x in v)
        o[f"{k}: steady frame (ms, mean)"] = avg("frame_mean_ms"); o[f"{k}: steady frame (ms, worst room)"] = max(x["frame_mean_ms"] for x in v)
        o[f"{k}: peak estimated art (MB)"] = max(x["am_peak_mb"] for x in v); o[f"{k}: canvases (MB, max)"] = max(x["canvas_live_mb"] for x in v)
        last = d[k].get("after_cinematics") or d[k].get("after"); last = last.get("errand", last)
        o[f"{k}: canvases measured at end (MB)"] = last["canvas_live_mb"]; o[f"{k}: Chrome PSS at end (MB)"] = last["pss_mb"]
    if "fangs" in d:
        c = [x for x in d["fangs"]["cinematics"] if "error" not in x]
        o["fangs cinematics: frame (ms, mean)"] = round(sum(x["frame_mean_ms"] for x in c) / len(c), 1); o["fangs cinematics: worst frame (ms)"] = max(x["frame_worst_ms"] for x in c)
        o["fangs cinematics: loading waits (ms, sum)"] = round(sum(x["gate_ms"] for x in c)); o["fangs cinematics: peak estimated art (MB)"] = max(x["peak_decoded_mb"] for x in c)
    if "chain" in d:
        L = d["chain"]["levels"]
        o.update({"Act I chain: peak estimated art (MB)": max(x["am_peak_mb"] for x in L), "Act I chain: canvases at last level (MB)": L[-1]["canvas_live_mb"], "Act I chain: Chrome PSS, max (MB)": max(x["pss_mb"] for x in L),
                  "Act I chain: Chrome PSS at last level (MB)": L[-1]["pss_mb"], "Act I chain: level-start gates (ms, sum)": round(sum(x["gate_ms"] for x in L))})
    if "leak" in d:
        c = d["leak"]["cycles"]
        for f in ("canvas_live_mb", "js_heap_mb", "pss_mb"):
            o[f"leak: {f} cycle 2 -> 8"] = f"{c[1][f]} -> {c[-1][f]}"
    return o


def compare(a, b):
    A, B = rows(a), rows(b)
    print(f"{'':52s}{'before':>16s}{'after':>16s}{'change':>9s}")
    for k in A:
        x, y = A[k], B.get(k, "-")
        ch = f"{(y - x) / x * 100:+.0f}%" if isinstance(x, (int, float)) and isinstance(y, (int, float)) and x else ""
        print(f"{k:52s}{str(x):>16s}{str(y):>16s}{ch:>9s}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out", nargs="?"); ap.add_argument("--html", default=str(ROOT / "engine/prototype/index.html"))
    ap.add_argument("--profile", choices=PROFILES, default="desktop"); ap.add_argument("--only", default="boot,haven,fangs,crowd,chain,leak")
    ap.add_argument("--init", default="", help="JavaScript run before the page, e.g. window.S2D_ASSET_POLICY={...}")
    ap.add_argument("--compare", nargs=2, metavar=("BEFORE", "AFTER"))
    a = ap.parse_args()
    if a.compare:
        compare(*[json.loads(Path(p).read_text()) for p in a.compare]); sys.exit()
    res = run(a.html, a.profile, set(a.only.split(",")), a.init)
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True); Path(a.out).write_text(json.dumps(res, indent=1) + "\n")
    for k, v in rows(res).items():
        print(f"{k:52s}{v!s:>16s}")
    print("errors:", res["errors"])
