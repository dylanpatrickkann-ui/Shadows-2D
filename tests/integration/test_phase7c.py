#!/usr/bin/env python3
"""Phase 7C engineering-efficiency checks (design/infrastructure/phase7c_report.md).

    python tests/integration/test_phase7c.py           # everything (two headless browser runs, ~40 s)
    python tests/integration/test_phase7c.py --quick   # no browser: symbols, test impact, change impact, packs, router,
                                                       # fixtures catalog, asset-manager extraction

Covers: the symbol index (definitions, confirmed / heuristic edges, the AssetFX alias, the built-page source map);
test impact (targeted, generated, conservative fallback); change impact; subsystem context packs; the task router's
engine context and its size; the fixture library and its state fixtures (catalog, Studio listing, applied in the
engine); the asset-manager extraction; diagnostic packages: a bug injected during play is exported, summarised with
source-mapped frames, reproduced from the package (same error, same end state) and absent when the bug is not
re-applied; packages carry no storage, cookies or URL parameters beyond the engine's own.
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/regression"))
QUICK = "--quick" in sys.argv
R = {"pass": 0, "fail": 0}


def check(name, ok, got=None):
    R["pass" if ok else "fail"] += 1
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok or got is None else f"  -> {str(got)[:300]}"))


def symbols():
    import symbols as Y
    idx = Y.load()
    st = idx["stats"]
    check("symbols: index covers the engine, shared modules and tools", st["files"] >= 60 and st["definitions"] > 2000, st)
    check("symbols: confirmed, heuristic and dynamic edges are kept apart", st["confirmed"] > 10000 and st["heuristic"] > 0 and "dynamic" in st, st)
    d = Y.find(idx, "AM.request")
    check("symbols: AssetFX's object is indexed as AM (AM.request in engine/shared/assetfx.js)", any(x["file"] == "engine/shared/assetfx.js" for x in d), d)
    check("symbols: engine glue added with Object.assign resolves (AM.roomNeeds)", any(x["file"] == "engine/prototype/index.code.html" for x in Y.find(idx, "AM.roomNeeds")))
    cal = Y.callers(idx, "folSync")
    check("symbols: callers of folSync include folEffect (confirmed)", any(c.get("from") == "folEffect" and c["kind"] == "confirmed" for c in cal), cal[:3])
    dep = Y.dependencies(idx, "AM.enterRoom")
    check("symbols: dependencies of AM.enterRoom include AM.roomNeeds and AM.request", "AM.roomNeeds" in dep and "AM.request" in dep, sorted(dep)[:12])
    check("symbols: a local or parameter never becomes a global edge (no edge to 'e' from AM.evict)", not any(c.get("from") == "AM.evict" for c in Y.callers(idx, "e")))
    check("symbols: every definition of a subsystem file is tagged", all(x.get("subsystem") == "followers" for x in Y.find(idx, r"FollowFX\..*") if x["kind"] == "function"))
    sm = Y.source_map()
    built = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8").splitlines()
    n = next(i + 1 for i, l in enumerate(built) if l.startswith("function utilityUnlocked("))
    f, ln = Y.map_line(n, sm)
    src = (ROOT / f).read_text(encoding="utf-8").splitlines()
    check("symbols: a built-page line maps back to its source line", f == "engine/prototype/index.code.html" and src[ln - 1].startswith("function utilityUnlocked("), (f, ln))
    n2 = next(i + 1 for i, l in enumerate(built) if "const AssetFX = (() => {" in l)
    check("symbols: an inlined shared-module line maps to its module file", Y.map_line(n2, sm)[0] == "engine/shared/assetfx.js", Y.map_line(n2, sm))


def impact():
    import test_impact as TI
    r = TI.impact(["engine/shared/followfx.js"])
    ids = {t["id"] for t in r["tests"]}
    check("test impact: followfx -> its node tests, the 7A scenarios and the engine regression", {"phase7_node", "phase7a", "regression"} <= ids and not r["conservative"], ids)
    r = TI.impact(["engine/shared/assetfx.js"])
    check("test impact: the extracted asset manager -> its node test, 7B and regression", {"assetfx_node", "phase7b", "regression"} <= {t["id"] for t in r["tests"]}, [t["id"] for t in r["tests"]])
    r = TI.impact(["engine/prototype/index.html"])
    check("test impact: the generated page -> regression", "regression" in {t["id"] for t in r["tests"]})
    r = TI.impact(["somewhere/unknown.thing"])
    check("test impact: an unknown file falls back to the broad suites (conservative)", r["conservative"] and set(TI.BROAD) <= {t["id"] for t in r["tests"]}, r)
    r = TI.impact(["tools/subsystems.json"])
    check("test impact: a shared interface (subsystem map) is conservative", r["conservative"] or len(r["tests"]) >= 3, r)
    r = TI.for_subsystem("followers")
    check("test impact: --subsystem followers names targeted commands", any("shared_modules_node" in t["command"] for t in r["tests"]), r["tests"])
    t0 = time.time()
    out = subprocess.run([sys.executable, "tools/shadows.py", "test", "--impact", "engine/shared/followfx.js", "--explain"], cwd=ROOT, capture_output=True, text=True)
    check("test impact: CLI explains its selection", "belongs to subsystem followers" in out.stdout and time.time() - t0 < 30, out.stdout[-400:] + out.stderr[-300:])


def change_impact():
    import change_impact as C
    r = C.report(files=["content/levels/level6_infiltration/level6_infiltration.level.json"])
    check("change impact: a level change lists the unresolved decision about that level", any("rose_lockpick_book_one" in d and "THIS CHANGE'S LEVEL" in d for d in r["decisions"]), r["decisions"])
    r = C.report(files=["engine/shared/followfx.js"])
    check("change impact: an engine change names subsystem, tests and the pack to refresh",
          r["subsystems"] == ["followers"] and "ai_context/engine/followers.md" in r["ai_context"] and r["tests"], (r["subsystems"], r["ai_context"]))
    check("change impact: summary is short", len(C.summary(r).encode()) < 6000, len(C.summary(r)))


def packs():
    import context_packs as CP
    T = CP.build_all()
    S = json.loads((ROOT / "tools/subsystems.json").read_text())["subsystems"]
    check("packs: one per subsystem + index", set(T) == {f"engine/{s}.md" for s in S} | {"engine/INDEX.md"}, sorted(set(T) ^ ({f"engine/{s}.md" for s in S} | {"engine/INDEX.md"})))
    big = {k: len(v.encode()) for k, v in T.items() if len(v.encode()) > CP.PACK_LIMIT}
    check("packs: every pack within the 8 KB limit", not big, big)
    p = T["engine/followers.md"]
    check("packs: followers pack names code ranges, rules, tests and constraints",
          "engine/shared/followfx.js" in p and "design/rules/followers.md" in p and "./shadows test --subsystem followers" in p and "Constraints" in p)
    a = T["engine/asset_management.md"]
    check("packs: asset-management pack names the extracted module and its node test", "engine/shared/assetfx.js" in a and "assetfx_node.cjs" in a)
    check("packs: rooms_props pack lists the pre-existing Level 3 failures", "Pre-existing failures" in T["engine/rooms_props.md"])
    on_disk = ROOT / "ai_context/engine/followers.md"
    check("packs: ai_context carries the packs (build_ai_context)", on_disk.is_file() and on_disk.read_text().strip() == p.strip(), on_disk)
    sz = CP.sizes()
    check("packs: each pack is smaller than the source it summarises", all(r["pack_bytes"] < r["source_bytes"] for r in sz if r["source_bytes"]),
          [r for r in sz if r["source_bytes"] and r["pack_bytes"] >= r["source_bytes"]])


def router():
    import task_router as TR
    import narrcore as N
    ctx = N.Ctx()
    b = TR.briefing("engine_change", "followers", ctx)
    t = TR.text(b)
    check("router: engine_change briefing under 10 KB", len(t.encode()) < 10240, len(t.encode()))
    check("router: names the pack, line ranges, tests and fixtures (not the whole engine page)",
          "ai_context/engine/followers.md" in t and "engine/prototype/index.code.html:" in t and "shared_modules_node" in t and "S2D_FIX.hub" in t
          and "engine/prototype/index.code.html" not in b["authoritative_files"], b["authoritative_files"])
    b = TR.briefing("engine_mechanic", "follower", ctx)
    check("router: a free-text engine id resolves to its subsystem", (b.get("engine") or {}).get("subsystems") == ["followers"], b.get("engine"))
    b = TR.briefing("bug", "engine/shared/walletfx.js", ctx)
    check("router: a file id resolves through test impact (walletfx -> inventory_currency)", "inventory_currency" in ((b.get("engine") or {}).get("subsystems") or []), b.get("engine"))
    b = TR.briefing("bug", "level6_infiltration", ctx)
    check("router: bug briefings list pre-existing failures and the diagnostics route", (b.get("engine") or {}).get("known_failures") and (b.get("engine") or {}).get("diagnostics"))
    rows = TR.measure_engine(ctx)
    sub = [r for r in rows if r["subsystems"]]
    check("router: subsystem-resolved engine tasks name < 64 KB in total (was 500 KB+ with the whole engine page)", sub and all(r["total_bytes"] < 65536 for r in sub), rows)
    gen = TR.measure(ctx)
    check("router: every content-task briefing still under 10 KB", all(r["briefing_bytes"] < 10240 for r in gen), [(r["type"], r["briefing_bytes"]) for r in gen])


def fixtures():
    cat = json.loads((ROOT / "tests/fixtures/catalog.json").read_text())
    S = set(json.loads((ROOT / "tools/subsystems.json").read_text())["subsystems"])
    check("fixtures: catalog subsystems exist", all(set(x.get("subsystems", [])) <= S for x in cat["builders"] + cat["states"]))
    src = (ROOT / "tests/fixtures/fixtures.js").read_text()
    check("fixtures: every builder in the catalog exists in fixtures.js", all(f"{x['id']}(" in src or f"{x['id']}:" in src for x in cat["builders"]), [x["id"] for x in cat["builders"] if f"{x['id']}(" not in src])
    sys.path.insert(0, str(ROOT / "tools/room_editor"))
    import server as SV
    flags = json.loads((ROOT / "content/flags.json").read_text())
    flagset = {f["id"] if isinstance(f, dict) else f for f in flags.get("flags", [])}
    bad = []
    for x in cat["states"]:
        c = json.loads((ROOT / x["file"]).read_text())
        if set(c) - SV.PLAYTEST_KEYS - {"format"}:
            bad.append((x["id"], "keys", set(c) - SV.PLAYTEST_KEYS))
        lv = ROOT / f"content/levels/{c['level']}/{c['level']}.level.json"
        if not lv.is_file() or c.get("room") not in {r["id"] for r in json.loads(lv.read_text())["rooms"]}:
            bad.append((x["id"], "level/room"))
        if not c["level"].startswith("test_"):
            bad.append((x["id"], "not a test level"))
        for f in c.get("flags", []) + c.get("clear_flags", []):
            if f not in flagset:
                bad.append((x["id"], "flag", f))
    check("fixtures: state fixtures are valid playtest configs on test levels with declared flags", not bad, bad)
    ls = SV.fixture_states()
    check("fixtures: Studio lists the state fixtures read-only", len(ls) == len(cat["states"]) and all(x["readonly"] and x["name"].startswith("fixture: ") for x in ls), ls[:1])
    check("fixtures: listed with the saved configurations", sum(1 for x in SV.playtest_list() if x.get("fixture")) == len(cat["states"]))


def extraction():
    code = (ROOT / "engine/prototype/index.code.html").read_text()
    check("extraction: the engine includes AssetFX and builds AM from it", "/*@include engine/shared/assetfx.js*/" in code and "const AM=AssetFX.create(" in code and "const AM={" not in code)
    mod = (ROOT / "engine/shared/assetfx.js").read_text()
    leaks = [g for g in ("ASSET_BASE", "ASSET_INFO", "TRIM_FULL", "LAZY_SHEETS", "LAZY_CASTS", "KITS_12", "LEVEL_SHEETS", "location.", "window.") if g in mod.split("*/", 1)[1]]
    check("extraction: the core reads no engine globals (hooks only)", not leaks, leaks)
    r = subprocess.run(["node", "tests/phase7/assetfx_node.cjs"], cwd=ROOT, capture_output=True, text=True)
    check("extraction: asset manager core node tests", r.returncode == 0, r.stdout[-400:])
    built = (ROOT / "engine/prototype/index.html").read_text()
    check("extraction: the built page inlines the module once", built.count("const AssetFX = (() => {") == 1)
    sys.path.insert(0, str(ROOT / "tools/room_editor"))
    import server as SV
    try:
        pv = SV.preview()
        check("Studio preview still patches the engine (loop with the diagnostic recorder, buildLevel, bridge)", "roomEditor.playtestTick" in pv and "DIAG.frame" in pv and "const AssetFX" in pv)
    except Exception as e:
        check("Studio preview still patches the engine (loop with the diagnostic recorder, buildLevel, bridge)", False, e)


# ---------------------------------------------------------------- browser
STATES_JS = r"""
(() => {
  const X = window.S2D_FIX, out = {};
  const ALL = __STATES__, load = n => ALL[n];
  const on = () => { X.fresh('utiltest', 'alex'); };
  on(); X.state(load('telepathy_locked_both'));
  out.locked = [utilityUnlocked('alex', 'telepathy'), utilityUnlocked('evan', 'telepathy'), utilityUnlocked('alex', 'telekinesis')];
  on(); X.state(load('telepathy_alex_only'));
  out.alex_only = [utilityUnlocked('alex', 'telepathy'), utilityUnlocked('evan', 'telepathy')];
  on(); X.state(load('utilities_forced'));
  out.forced = [utilityUnlocked('evan', 'telepathy'), !!S.flags.power_telepathy_evan, saveGame()];
  on(); delete S.debug; X.state(load('two_wallets'));
  out.wallet = { ...S.wallet };
  on(); delete S.debug; X.state(load('encounter_forced_cleared'));
  out.enc = EncounterFX.state(ROOMS.utility_yard.encounters[0], 'utility_yard', encHost());
  X.cleanup('utiltest');
  return out;
})()
"""

# the fixture bug: once the hero has walked 20 px right of where the first update after injection saw it, the follower
# update throws. Its reference point lives in the injected closure, so a replay that re-applies it sees the same bug.
BUG = ("{const _zzU=updFollowers;let x0=null;updFollowers=function(){if(x0===null)x0=p.x;if(p.x>x0+20)"
       "throw new Error('zz diag fixture bug: follower update past the marker');return _zzU.apply(this,arguments)}};")

RECORD_JS = r"""
(() => {
  localStorage.removeItem(SAVE_KEY); HERO = 'alex'; begin('utiltest'); keys = {}; pressed = {};
  __BUG__
  const x0 = p.x;
  DIAG.anchor({ ...serialize(), cp: { room: rk, x: p.x, z: p.z } }, { level: levelIdOf(LEVEL), room: rk });
  let err = null;
  for (let i = 0; i < 400 && !err; i++) {
    keys = i < 300 ? { right: true } : {}; pressed = {};
    DIAG.frame(1 / 60, keys, pressed);
    try { step(1 / 60); draw(); } catch (e) { err = e; DIAG.error(String(e.message), String(e.stack)); }
  }
  keys = {};
  const pkg = exportDiagnostic('phase 7C test');
  localStorage.removeItem(SAVE_KEY);
  return { pkg, err: err && err.message, x: p.x, x0 };
})()
"""


def browser():
    import harness
    states = {x["id"]: json.loads((ROOT / x["file"]).read_text()) for x in json.loads((ROOT / "tests/fixtures/catalog.json").read_text())["states"]}
    tmp = ROOT / "build/phase7c"
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "states_probe.js").write_text(STATES_JS.replace("__STATES__", json.dumps(states)))
    (tmp / "record_probe.js").write_text(RECORD_JS.replace("__BUG__", BUG))
    res = harness.run_probes(ROOT / "engine/prototype/index.html", [str(ROOT / "tests/fixtures/fixtures.js"), str(tmp / "states_probe.js"), str(tmp / "record_probe.js")])
    P = res["probes"]
    st = P[str(tmp / "states_probe.js")]
    if "_error" in st:
        check("fixtures in engine: state probe ran", False, st["_error"])
    else:
        check("fixtures in engine: telepathy_locked_both locks telepathy for both, telekinesis open", st["locked"] == [False, False, True], st["locked"])
        check("fixtures in engine: telepathy_alex_only unlocks Alex only", st["alex_only"] == [True, False], st["alex_only"])
        check("fixtures in engine: utilities_forced unlocks without the flag and refuses to save", st["forced"] == [True, False, False], st["forced"])
        check("fixtures in engine: two_wallets sets both wallets", st["wallet"].get("dollars") == 7 and st["wallet"].get("crowns") == 3, st["wallet"])
        check("fixtures in engine: encounter_forced_cleared overrides the derived state", st["enc"] == "cleared", st["enc"])
    rec = P[str(tmp / "record_probe.js")]
    if "_error" in rec:
        check("diagnostics: record probe ran", False, rec["_error"])
        return
    pkg = rec["pkg"]
    check("diagnostics: the injected bug fired during play", rec["err"] and "zz diag fixture bug" in rec["err"], rec)
    raw = json.dumps(pkg)
    check("diagnostics: package is bounded (< 400 KB with screenshot)", len(raw) < 400_000, len(raw))
    check("diagnostics: package carries build, state, history and repro data",
          all(k in pkg for k in ("build", "level", "room", "flags", "quests", "encounters", "followers", "assets", "history", "repro", "save")) and pkg["build"].get("code_sha"), list(pkg))
    check("diagnostics: no cookies, credentials or foreign storage", "cookie" not in raw.lower() and "password" not in raw.lower() and "localStorage" not in raw
          and set((pkg.get("engine") or {}).get("params") or {}) <= {"assets", "trim", "render_scale", "evan_2x"}, (pkg.get("engine") or {}).get("params"))
    p = tmp / "fixture_bug.diag.json"
    p.write_text(raw)
    import diag
    s = diag.summary(pkg)
    check("diagnostics: summary maps the error's frames to source files", "zz diag fixture bug" in s and ("index.code.html:" in s or "engine/shared/" in s), s[-600:])
    r1 = diag.repro(pkg, inject=BUG)
    check("diagnostics: replay with the bug re-applied reproduces the error", r1.get("ok") and r1.get("reproduced_errors"), {k: r1.get(k) for k in ("ok", "reason", "frames", "thrown", "missing_errors")})
    sm = r1.get("state_match") or {}
    check("diagnostics: the replayed end state matches the package (level, room, flags, wallet, quests)", sm and all(sm.values()), sm)
    r2 = diag.repro(pkg)
    check("diagnostics: without the bug the replay runs clean (a fix can be verified)", r2.get("ok") and not r2.get("thrown") and not r2.get("reproduced_errors"), r2.get("thrown"))
    out = subprocess.run([sys.executable, "tools/shadows.py", "diag", "show", str(p)], cwd=ROOT, capture_output=True, text=True)
    check("diagnostics: ./shadows diag show prints the summary", "zz diag fixture bug" in out.stdout, out.stdout[-300:] + out.stderr[-300:])
    check("diagnostics/fixtures: no page errors besides the recorded bug", not [e for e in res["page_errors"] if "zz diag" not in e], res["page_errors"][:4])


def main():
    t0 = time.time()
    for fn in (symbols, impact, change_impact, packs, router, fixtures, extraction):
        try:
            fn()
        except Exception as e:   # report and keep going
            import traceback
            check(f"{fn.__name__} raised", False, traceback.format_exc()[-600:])
    if not QUICK:
        browser()
    print(f"\nPhase 7C{' (quick)' if QUICK else ''}: {R['pass']}/{R['pass'] + R['fail']} pass  ({time.time() - t0:.1f}s)")
    return 1 if R["fail"] else 0


if __name__ == "__main__":
    sys.exit(main())
