"""Phase 7B performance and resource management tests.

    python tests/perf/test_phase7b.py            # browser probes + unit tests
    python tests/perf/test_phase7b.py --quick    # unit tests only (no browser)

Browser: frame-trim pixel identity (default off: exact; opt-in: resampling-level), asset lifetime policy (unpinned).
Units: atlas audit / trim bounds, budgets and structural checks, profiler aggregation.
"""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/regression"))
RESULTS = []


def check(name, ok, got=None):
    RESULTS.append((name, bool(ok)))
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   got: {json.dumps(got, default=str)[:600]}"), flush=True)


def probe_pinned(name, init=""):
    import harness
    old = os.environ.get("S2D_INIT_JS")
    os.environ["S2D_INIT_JS"] = init
    try:
        res = harness.run_probes(ROOT / "engine/prototype/index.html", [str(ROOT / "tests/perf" / name)])
    finally:
        if old is None:
            os.environ.pop("S2D_INIT_JS", None)
        else:
            os.environ["S2D_INIT_JS"] = old
    r = next(iter(res["probes"].values()))
    return r, res["page_errors"]


def probe_unpinned(name):
    """Like harness.run_asset_loading: a fresh page, NOT pinned, requestAnimationFrame stubbed."""
    from playwright.sync_api import sync_playwright
    from proto_serve import PAGE_URL, host_args, serve
    import harness
    src = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8").replace(harness.ANCHOR, harness.ANCHOR + harness.HOOK)
    errs = []
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox", *host_args(srv.port)])
        page = br.new_page()
        page.route("http*://**", lambda r: r.abort())
        page.route("http://study.test/**", lambda r: r.continue_())
        page.add_init_script(harness.SEED)
        page.add_init_script("window.S2D_RENDER_SCALE=1;window.requestAnimationFrame=()=>0;")
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(PAGE_URL, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        res = page.evaluate("c=>window.__ev(c)", (ROOT / "tests/perf" / name).read_text(encoding="utf-8"))
        br.close()
    return res, errs


def browser():
    for label, init in (("default (trim off)", ""), ("opt-in trim", "window.S2D_TRIM=1;")):
        r, errs = probe_pinned("trim_identity.js", init)
        if "_error" in r:
            check(f"trim identity {label} ran", False, r["_error"])
            continue
        for c in r["checks"]:
            check(f"trim {label}: {c['name']}", c["ok"], c.get("got"))
        check(f"trim {label}: no page errors", not errs, errs[:3])
        if init:
            print(f"  (opt-in trim keeps {r.get('share')} of sampled cell pixels; worst resampling delta {json.dumps(r.get('worst'))})")
    r, errs = probe_unpinned("am_policy.js")
    if "_error" in r:
        check("asset policy probe ran", False, r["_error"])
    else:
        for c in r["checks"]:
            check(f"asset policy: {c['name']}", c["ok"], c.get("got"))
    check("asset policy: no page errors", not errs, errs[:3])


def units():
    import atlas_audit as AA
    import atlas_trim as AT
    import perf_checks as PC
    import perf_profile as PP
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text())
    r = AA.audit_one("darcy", meta["darcy"])
    check("atlas audit: dimensions, decoded estimates, transparency and duplicates for one atlas",
          r and r["w"] > 0 and r["kept_decoded_bytes"] > 0 and 0 < r["transparent_fraction"] < 1 and isinstance(r["duplicate_frames"], list), r and {k: r[k] for k in ("w", "h", "transparent_fraction")})
    rec = AA.recommendations([dict(r, trim_saving_bytes=9e6, transparent_fraction=.9)], {})
    check("atlas audit: recommendations ranked, proposals only", rec and rec[0]["kind"] == "trim_padding")
    check("frame-trim bounds are current for every atlas (tools/atlas_trim.py --check)", AT.stale(json.loads((ROOT / "art/atlases/prototype/atlas_trim.json").read_text())) == [])
    tb = json.loads((ROOT / "art/atlases/prototype/atlas_trim.json").read_text())
    rs_ok = all(all(b[0] % v["res"] == 0 and b[1] % v["res"] == 0 and b[2] % v["res"] == 0 and b[3] % v["res"] == 0 for b in v["frames"].values()) for v in tb["atlases"].values())
    check("frame-trim rectangles are aligned to each atlas density (whole logical pixels)", rs_ok)
    F = PC.structural()
    check("structural checks run without a browser and only warn", all(f["severity"] == "warning" for f in F), F[:3])
    fake = {"name": "fake", "summary": {"cold": {"peak_est_decoded_mb": 5000, "fetch": {"mb": 999, "duplicate_fetch_files": 99}, "boot_settle_ms": 99999,
                                                  "room_transition_ms": {"p95": 5000}, "long_frames_33ms": 500, "frames": 1000, "stall_frames": 7, "levels": []}}}
    codes = {f["code"] for f in PC.against_profile(fake)}
    check("budgets: every budget reports a warning when exceeded", {"peak_decoded", "fetch_volume", "boot_latency", "room_transition", "long_frames", "stall_frames", "duplicate_fetches"} <= codes, sorted(codes))
    good = json.loads((ROOT / "design/infrastructure/perf_baseline.json").read_text())["profiles"]["after_7b"]
    check("budgets: the measured Phase 7B profile is within budget", not PC.against_profile({"name": "after_7b", "summary": good["summary"]}),
          PC.against_profile({"name": "after_7b", "summary": good["summary"]}))
    run = {"frames": [{"k": "explore", "u": 1, "r": 2, "all": x} for x in (1, 2, 3, 40, 5)] + [{"k": "loading", "u": 0, "r": 0, "all": 99}],
           "transitions": [{"kind": "room", "ms": 10, "ready_on_entry": True}, {"kind": "level", "level": "x", "ms": 5}], "am": {"rows": [], "stats": {}}, "env": {}}
    s = PP.summarize(run)
    check("profiler aggregation: percentiles, long frames and loading frames counted separately", s["frames"] == 5 and s["long_frames_33ms"] == 1 and s["stall_frames"] == 1 and s["frame_ms"]["p50"] == 3, s)


if __name__ == "__main__":
    subprocess.run([sys.executable, str(ROOT / "tools/build_prototype.py")], check=True, cwd=ROOT, capture_output=True)
    units()
    if "--quick" not in sys.argv:
        browser()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\nPhase 7B: {len(RESULTS) - len(bad)}/{len(RESULTS)} pass")
    sys.exit(1 if bad else 0)
