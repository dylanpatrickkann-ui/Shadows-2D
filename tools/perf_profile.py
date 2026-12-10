#!/usr/bin/env python3
"""Phase 7B asset and runtime profiler (headless Chrome, the real page, unpinned asset manager).

    ./shadows profile assets                    # boot + every registered asset: scope, size, dimensions, estimates
    ./shadows profile level <level key|id>      # one level, every room, cold then warm cache
    ./shadows profile campaign                  # the Book One levels in order (+ the Level 1 Skyrail/Steamworks chain)
    ./shadows profile compare <a.json> <b.json> # before / after
    ./shadows profile baseline <p.json> --out L  # record a summary in design/infrastructure/perf_baseline.json (committed)
    options: --out NAME  --frames N  --cold-only  --json  --trim (opt-in frame trim)  --rs2 (render scale 2)

Writes build/reports/perf/<name>.json (machine readable) and <name>.md (human readable).

What is measured, and what is NOT:
  * frame update / render times are real CPU milliseconds of the engine's step() and draw() inside loop(), driven at a
    synthetic 60 Hz faster than real time (headless, software rendering: absolute numbers are this machine's, not a
    player's); percentiles and long frames (> 16.7 / 33.3 ms) are over those frames;
  * transition latency is the real time the loading gate stays closed after enter() / begin();
  * "estimated decoded" texture memory is the asset manager's own count (w x h x 4 per image, per cut frame canvas):
    an ESTIMATE, never a measured GPU allocation;
  * "browser process RSS" is the resident memory of the Chrome process tree (psutil), which includes the GPU and
    renderer processes and everything else Chrome holds: measured, but not attributable to textures;
  * "JS heap" is performance.memory.usedJSHeapSize (Chrome only).
Cold cache = a fresh browser profile with the HTTP cache disabled; warm = the same profile run again with the cache on.
"""
import json
import os
import platform
import statistics
import sys
import time
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
OUT = ROOT / "build/reports/perf"
PROBE = ROOT / "tests/perf/profile_run.js"
ANCHOR = "reset();draw();requestAnimationFrame(loop);"
HOOK = "\nwindow.__ev=(s)=>eval(s);\n"
SEED = "(()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();"
# Book One play order of the built levels (engine keys), with the hero each starts as
CAMPAIGN = [["party", "alex"], ["errand", "evan"], ["arkham", "evan"], ["sneak", "alex"], ["study", "evan"], ["interlude", "rose"],
            ["infil", "rose"], ["awakening", "evan"], ["bay", "emera"]]
LEVEL_KEYS = {"prologue_party": "party", "level1_errand": "errand", "level3_arkham_park": "arkham", "level4_sneaking_out": "sneak",
              "level5_the_study": "study", "interlude_01_blue_rose": "interlude", "level6_infiltration": "infil",
              "hospital_awakening": "awakening", "emera_drone_bay": "bay", "test_utilities": "utiltest", "test_enemy_ai": "aitest"}


def _pct(xs, p):
    if not xs:
        return None
    xs = sorted(xs)
    k = (len(xs) - 1) * p / 100
    f = int(k)
    return round(xs[f] + (xs[min(f + 1, len(xs) - 1)] - xs[f]) * (k - f), 3)


def _tree_rss(udir):
    """Summed RSS of every Chrome process started with this profile directory (browser, renderer, GPU, utility)."""
    try:
        import psutil
        tot = 0
        for p in psutil.process_iter(["cmdline"]):
            cl = " ".join(p.info.get("cmdline") or [])
            if udir in cl or ("--type=" in cl and any(udir in " ".join(q.cmdline()) for q in p.parents()[:3])):
                try:
                    tot += p.memory_info().rss
                except psutil.Error:
                    pass
        return tot or None
    except Exception:
        return None


def run(cfg, cold=True, warm=True, html=ROOT / "engine/prototype/index.html", init=""):
    """One browser profile: a cold run (cache disabled), then optionally a warm run (cache enabled, same profile)."""
    from playwright.sync_api import sync_playwright
    from proto_serve import PAGE_URL, serve
    import tempfile
    src = Path(html).read_text(encoding="utf-8")
    if src.count(ANCHOR) != 1:
        raise SystemExit("hook anchor not found in the page")
    src = src.replace(ANCHOR, ANCHOR + HOOK)
    code = PROBE.read_text(encoding="utf-8").replace("__CFG__", json.dumps(cfg))
    exe = os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium")
    results = {}
    with serve(src) as srv, sync_playwright() as pw, tempfile.TemporaryDirectory(prefix="s2d_prof_") as udir:
        # no page.route(): Playwright routing disables the HTTP cache, so other hosts are refused by the resolver instead
        ctx = pw.chromium.launch_persistent_context(udir, executable_path=exe, headless=True,
                                                    args=["--no-sandbox", "--enable-precise-memory-info",
                                                          f"--host-resolver-rules=MAP study.test 127.0.0.1:{srv.port}, MAP * ~NOTFOUND"])
        version = ctx.browser.version if ctx.browser else None
        for label in [x for x, on in (("cold", cold), ("warm", warm)) if on]:
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.add_init_script(SEED)
            page.add_init_script("window.S2D_RENDER_SCALE=1;window.requestAnimationFrame=()=>0;" + (init or ""))
            cdp = ctx.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": label == "cold"})
            net = {"requests": 0, "bytes": 0, "from_cache": 0, "by_url": {}}
            meta = {}

            def on_resp(ev):
                r = ev["response"]
                meta[ev["requestId"]] = r["url"]
                if r.get("fromDiskCache") or r.get("fromMemoryCache"):
                    net["from_cache"] += 1

            def on_done(ev):
                net["requests"] += 1
                net["bytes"] += int(ev.get("encodedDataLength") or 0)
                u = meta.get(ev["requestId"], "")
                if "/art/" in u:
                    k = u.split("study.test/", 1)[-1]
                    net["by_url"][k] = net["by_url"].get(k, 0) + 1
            cdp.on("Network.responseReceived", on_resp)
            cdp.on("Network.loadingFinished", on_done)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            t = time.time()
            page.goto(PAGE_URL, timeout=120_000)
            page.wait_for_function("typeof window.__ev==='function'")
            page_load_s = round(time.time() - t, 3)
            rss0 = _tree_rss(udir)
            res = page.evaluate("c=>window.__ev(c)", code)
            rss1 = _tree_rss(udir)
            res["page_load_s"] = page_load_s
            res["network"] = {k: v for k, v in net.items() if k != "by_url"}
            res["network"]["duplicate_fetches"] = {k: n for k, n in net["by_url"].items() if n > 1}
            res["browser_rss"] = {"after_load": rss0, "end": rss1}
            res["page_errors"] = errors
            results[label] = res
            page.close() if label == "cold" and warm else None
        ctx.close()
    env = {"browser": version, "chrome": exe, "headless": True, "platform": platform.platform(), "cpus": os.cpu_count(),
           "python": platform.python_version(), "render_scale": 1, "gpu": "none (headless; software rasterisation)",
           "method": "engine loop() driven at synthetic 60 Hz faster than real time; network and decode are real; see tools/perf_profile.py"}
    return {"format": "shadows2d.perf_profile/1", "when": time.strftime("%Y-%m-%dT%H:%M:%S"), "config": cfg, "environment": env, "runs": results}


def summarize(run_):
    """Aggregate one run (cold or warm) into the numbers the reports and budgets use."""
    fr = [f for f in run_.get("frames", []) if f["k"] != "loading"]
    allt = [f["all"] for f in fr]
    by = {}
    for f in fr:
        b = by.setdefault(f["k"], {"frames": 0, "update": [], "render": []})
        b["frames"] += 1
        b["update"].append(f["u"])
        b["render"].append(f["r"])
    rows = run_.get("am", {}).get("rows", [])
    tr_room = [t for t in run_.get("transitions", []) if t["kind"] == "room"]
    tr_level = [t for t in run_.get("transitions", []) if t["kind"] == "level"]
    stats = run_.get("am", {}).get("stats", {})
    s = {
        "frames": len(allt), "frame_ms": {"p50": _pct(allt, 50), "p95": _pct(allt, 95), "p99": _pct(allt, 99), "max": max(allt) if allt else None,
                                           "mean": round(statistics.fmean(allt), 3) if allt else None},
        "update_ms_p95": _pct([f["u"] for f in fr], 95), "render_ms_p95": _pct([f["r"] for f in fr], 95),
        "long_frames_16ms": sum(1 for x in allt if x > 1000 / 60), "long_frames_33ms": sum(1 for x in allt if x > 1000 / 30),
        "stall_frames": sum(1 for f in run_.get("frames", []) if f["k"] == "loading"),
        "by_state": {k: {"frames": v["frames"], "update_p95": _pct(v["update"], 95), "render_p95": _pct(v["render"], 95)} for k, v in by.items()},
        "room_transition_ms": {"p50": _pct([t["ms"] for t in tr_room], 50), "p95": _pct([t["ms"] for t in tr_room], 95), "max": max([t["ms"] for t in tr_room], default=None),
                               "count": len(tr_room), "ready_on_entry": sum(1 for t in tr_room if t.get("ready_on_entry"))},
        "level_transition_ms": {t["level"]: t["ms"] for t in tr_level},
        "boot_settle_ms": run_.get("env", {}).get("boot_settle_ms"), "page_load_s": run_.get("page_load_s"),
        "peak_est_decoded_mb": round((run_.get("am", {}).get("peak_decoded") or 0) / 1e6, 1),
        "end_est_decoded_mb": round(sum(r["est_decoded_bytes"] for r in rows) / 1e6, 1),
        "fetch": {"requests": run_.get("network", {}).get("requests"), "mb": round((run_.get("network", {}).get("bytes") or 0) / 1e6, 1),
                  "from_cache": run_.get("network", {}).get("from_cache"), "duplicate_fetch_files": len(run_.get("network", {}).get("duplicate_fetches") or {})},
        "am": {k: stats.get(k) for k in ("requested", "fetched", "hits", "misses", "dedup", "reloads", "released", "protected", "errors")},
        "asset_load_ms_p95": _pct([r["load_ms"] for r in rows if r["loads"]], 95), "asset_decode_ms_p95": _pct([r["decode_ms"] for r in rows if r["loads"]], 95),
        "js_heap_mb": round((run_.get("env", {}).get("heap_end") or 0) / 1e6, 1) or None,
        "browser_rss_mb": round((run_.get("browser_rss", {}).get("end") or 0) / 1e6, 1) or None,
        "recovery": run_.get("recovery"),
        "levels": [{"level": L["level"], "gate_ms": L.get("gate_ms"), "est_decoded_after_start_mb": round(L.get("decoded_after_start", 0) / 1e6, 1),
                    "est_decoded_end_mb": round(L.get("decoded_end", 0) / 1e6, 1), "released": L.get("released")} for L in run_.get("levels", []) if not L.get("skipped")],
        "page_errors": len(run_.get("page_errors") or []),
    }
    return s


def asset_table(run_):
    rows = run_.get("am", {}).get("rows", [])
    return sorted(rows, key=lambda r: -max(r["est_decoded_bytes"], r["peak_est_decoded_bytes"]))


def write(name, data):
    OUT.mkdir(parents=True, exist_ok=True)
    data["summary"] = {k: summarize(v) for k, v in data["runs"].items()}
    (OUT / f"{name}.json").write_text(json.dumps(data, indent=1, default=str))
    (OUT / f"{name}.md").write_text(markdown(name, data))
    return OUT / f"{name}.json"


def markdown(name, data):
    e = data["environment"]
    L = [f"# Profile `{name}` ({data['when']})", "",
         f"Environment: {e['browser']} headless, {e['cpus']} CPUs, {e['platform']}, GPU: {e['gpu']}. {e['method']}.",
         "Estimated decoded memory is the asset manager's own count, not a GPU measurement; browser RSS is the whole Chrome process tree.", ""]
    for label, s in data["summary"].items():
        L += [f"## {label} cache", "", "| Measure | Value |", "|---|---|"]
        L += [f"| Frames (not loading) | {s['frames']} |", f"| Frame CPU ms p50 / p95 / p99 / max | {s['frame_ms']['p50']} / {s['frame_ms']['p95']} / {s['frame_ms']['p99']} / {s['frame_ms']['max']} |",
              f"| Update p95 / render p95 (ms) | {s['update_ms_p95']} / {s['render_ms_p95']} |", f"| Long frames > 16.7 / > 33.3 ms | {s['long_frames_16ms']} / {s['long_frames_33ms']} |",
              f"| Loading-gate frames | {s['stall_frames']} |", f"| Boot settle (ms) | {s['boot_settle_ms']} |",
              f"| Room transitions p50 / p95 / max (ms); ready on entry | {s['room_transition_ms']['p50']} / {s['room_transition_ms']['p95']} / {s['room_transition_ms']['max']}; {s['room_transition_ms']['ready_on_entry']}/{s['room_transition_ms']['count']} |",
              f"| Peak / end estimated decoded (MB) | {s['peak_est_decoded_mb']} / {s['end_est_decoded_mb']} |",
              f"| Fetched (requests / MB / from cache / files fetched twice) | {s['fetch']['requests']} / {s['fetch']['mb']} / {s['fetch']['from_cache']} / {s['fetch']['duplicate_fetch_files']} |",
              f"| AM requested / fetched / hits / dedup / reloads / released / protected / errors | {' / '.join(str(s['am'][k]) for k in ('requested', 'fetched', 'hits', 'dedup', 'reloads', 'released', 'protected', 'errors'))} |",
              f"| Asset load / decode p95 (ms) | {s['asset_load_ms_p95']} / {s['asset_decode_ms_p95']} |",
              f"| JS heap / browser RSS (MB, measured) | {s['js_heap_mb']} / {s['browser_rss_mb']} |", ""]
        if s["levels"]:
            L += ["| Level | gate ms | est. decoded after start / end (MB) | released |", "|---|---|---|---|"]
            L += [f"| {x['level']} | {x['gate_ms']} | {x['est_decoded_after_start_mb']} / {x['est_decoded_end_mb']} | {x['released']} |" for x in s["levels"]]
            L.append("")
        if s["by_state"]:
            L += ["| State | frames | update p95 | render p95 |", "|---|---|---|---|"]
            L += [f"| {k} | {v['frames']} | {v['update_p95']} | {v['render_p95']} |" for k, v in sorted(s["by_state"].items())]
            L.append("")
    first = next(iter(data["runs"].values()))
    L += ["## Largest assets (estimated decoded, end of run)", "", "| Asset | scope | category | w x h | encoded KB | est. decoded MB | loads | owners |", "|---|---|---|---|---|---|---|---|"]
    for r in asset_table(first)[:25]:
        L.append(f"| `{r['id']}` | {r['scope']} | {r['category']} | {r['w']}x{r['h']} | {round(r['encoded_bytes'] / 1e3)} | {round(max(r['est_decoded_bytes'], r['peak_est_decoded_bytes']) / 1e6, 1)} | {r['loads']} | {r['owner_count']} |")
    return "\n".join(L) + "\n"


def compare(a, b):
    A, B = (json.loads(Path(x).read_text()) for x in (a, b))
    out = ["| Measure | before | after | change |", "|---|---|---|---|"]
    for label in ("cold", "warm"):
        sa, sb = A["summary"].get(label), B["summary"].get(label)
        if not sa or not sb:
            continue
        def row(name, x, y):
            ch = "" if x in (None, 0) or y is None else f"{(y - x) / x * 100:+.1f}%"
            out.append(f"| {label}: {name} | {x} | {y} | {ch} |")
        row("peak est. decoded MB", sa["peak_est_decoded_mb"], sb["peak_est_decoded_mb"])
        row("end est. decoded MB", sa["end_est_decoded_mb"], sb["end_est_decoded_mb"])
        row("frame p95 ms", sa["frame_ms"]["p95"], sb["frame_ms"]["p95"])
        row("long frames >33 ms", sa["long_frames_33ms"], sb["long_frames_33ms"])
        row("room transition p95 ms", sa["room_transition_ms"]["p95"], sb["room_transition_ms"]["p95"])
        row("loading-gate frames", sa["stall_frames"], sb["stall_frames"])
        row("fetched MB", sa["fetch"]["mb"], sb["fetch"]["mb"])
        row("AM reloads", sa["am"]["reloads"], sb["am"]["reloads"])
        row("browser RSS MB", sa["browser_rss_mb"], sb["browser_rss_mb"])
    return "\n".join(out)


def main(argv):
    if not argv:
        print(__doc__)
        return 2
    cmd, rest = argv[0], argv[1:]
    opt = {k: rest[rest.index(k) + 1] for k in ("--out", "--frames") if k in rest}
    pos = [a for i, a in enumerate(rest) if not a.startswith("--") and (i == 0 or rest[i - 1] not in ("--out", "--frames"))]
    warm = "--cold-only" not in rest
    frames = int(opt.get("--frames", 90))
    if cmd == "compare":
        print(compare(pos[0], pos[1]))
        return 0
    if cmd == "baseline":   # curate committed summaries: design/infrastructure/perf_baseline.json (small; read by the AI context)
        B = ROOT / "design/infrastructure/perf_baseline.json"
        cur = json.loads(B.read_text()) if B.is_file() else {"format": "shadows2d.perf_baseline/1", "profiles": {}}
        for f in pos:
            d = json.loads(Path(f).read_text())
            label = opt.get("--out") or Path(f).stem
            cur["profiles"][label] = {"when": d["when"], "environment": d["environment"], "config": d["config"], "summary": d["summary"],
                                      "largest_assets": [{k: r[k] for k in ("id", "scope", "category", "w", "h", "encoded_bytes", "peak_est_decoded_bytes", "loads", "owner_count")}
                                                         for r in asset_table(next(iter(d["runs"].values())))[:12]]}
        B.write_text(json.dumps(cur, indent=1) + "\n")
        print(f"wrote {B.relative_to(ROOT)}: {', '.join(cur['profiles'])}")
        return 0
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools/build_prototype.py")], check=True, capture_output=True)
    if cmd == "assets":
        cfg, name = {"levels": [], "chain": False, "frames_per_room": 0}, opt.get("--out", "assets")
    elif cmd == "level":
        lv = LEVEL_KEYS.get(pos[0], pos[0]) if pos else "errand"
        hero = dict(CAMPAIGN).get(lv, "evan")
        cfg, name = {"levels": [[lv, hero]], "chain": False, "frames_per_room": frames}, opt.get("--out", f"level_{lv}")
    elif cmd == "campaign":
        cfg, name = {"levels": CAMPAIGN, "chain": True, "frames_per_room": frames}, opt.get("--out", "campaign")
    else:
        print(__doc__)
        return 2
    init = "window.S2D_TRIM=1;" if "--trim" in rest else ""
    if "--rs2" in rest:
        init += "window.S2D_RENDER_SCALE=2;"
    cfg["init"] = init
    data = run(cfg, warm=warm, init=init)
    p = write(name, data)
    if "--json" in rest:
        print(json.dumps(data["summary"], indent=1))
    else:
        print((OUT / f"{name}.md").read_text())
        print(f"wrote {p.relative_to(ROOT)} and {name}.md")
    bad = sum(v.get("page_errors", 0) for v in data["summary"].values())
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
