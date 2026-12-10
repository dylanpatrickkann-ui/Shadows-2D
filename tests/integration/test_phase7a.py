"""Phase 7A runtime integration tests (deterministic; noncanonical `zz_` fixtures only).

    python tests/integration/test_phase7a.py

Engine scenarios (tests/integration/phase7a_scenarios.js, inside the real built page through the regression harness):
character-specific ability unlocks, the quest journal, followers, escort / protect objectives, wallets and persistent
encounters, each with save / checkpoint / character-switch / room-transition cases. Then the Python side: the shared
modules under node (tests/phase7/*_node.cjs) and the campaign continuity check for premature ability use.
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/regression"))
RESULTS = []


def check(name, ok, got=None):
    RESULTS.append((name, bool(ok)))
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   got: {json.dumps(got, default=str)[:600]}"), flush=True)


def engine():
    import harness
    res = harness.run_probes(ROOT / "engine/prototype/index.html", [str(ROOT / "tests/fixtures/fixtures.js"), str(ROOT / "tests/integration/phase7a_scenarios.js")])
    fx = res["probes"][str(ROOT / "tests/fixtures/fixtures.js")]
    check("7A fixture library loads (tests/fixtures/fixtures.js)", isinstance(fx, dict) and fx.get("ok"), fx)
    r = res["probes"][str(ROOT / "tests/integration/phase7a_scenarios.js")]
    if "_error" in r:
        check("7A scenario probe ran", False, r["_error"])
        return
    for c in r["checks"]:
        check(c["name"], c["ok"], c.get("got"))
    check("7A no page errors", not res["page_errors"], res["page_errors"][:5])
    print(f"  (engine scenarios {r.get('ms')} ms)")


def node_units():
    for f in sorted((ROOT / "tests/phase7").glob("*_node.cjs")):
        p = subprocess.run(["node", str(f)], capture_output=True, text=True, cwd=ROOT)
        check(f"node {f.name}: {p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr.strip()[:200]}", p.returncode == 0, p.stdout[-800:] + p.stderr[-400:])


def continuity():
    """Premature ability use is detected: a fixture level asks for Alex's telepathy before any level sets its flag."""
    import shutil
    import tempfile
    import campaignfx as CF
    import narrcore as N
    tmp = Path(tempfile.mkdtemp(prefix="s2d_7a_"))
    try:
        for d in ("content", "design/gdd", "design/adaptation", "design/rules", "tools"):
            shutil.copytree(ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__"), dirs_exist_ok=True)
        lv = json.loads((ROOT / "content/levels/level3_arkham_park/level3_arkham_park.level.json").read_text())
        lv["id"] = "zz_it_early_telepathy"
        lv["player"]["party"] = ["alex"]
        lv["rooms"][0]["npcs"].append({"id": "zz_it_mind", "name": "Fixture mind", "pos": {"x": 100, "y": 250}, "telepathy": {"dialogue": "l3_tim", "window_fraction": 0.3}})
        (tmp / "content/levels/zz_it_early_telepathy").mkdir(parents=True)
        (tmp / "content/levels/zz_it_early_telepathy/zz_it_early_telepathy.level.json").write_text(json.dumps(lv))
        F = CF.continuity(N.Ctx(tmp))
        hit = [f for f in F if f["code"] == "ability_before_unlock" and "zz_it_mind" in f["where"]]
        check("continuity: telepathy target before Alex's Fang's Point flag is reported", hit, [f["code"] for f in F][:12])
        # runtime data checks (tools/runtimefx.py): bad persistence, reset_on misuse, unknown currencies, merchant currency
        lv2 = json.loads((tmp / "content/levels/zz_it_early_telepathy/zz_it_early_telepathy.level.json").read_text())
        lv2["player"]["currency"] = "crowns"
        lv2["rooms"][0]["encounters"] = [{"id": "zz_a", "persistence": "forever", "waves": []}, {"id": "zz_b", "persistence": "once", "reset_on": ["level_start"], "waves": []}]
        lv2["rooms"][0]["markers"] = {"bad": {"x": "left"}}
        lv2["rooms"][0]["npcs"].append({"id": "zz_it_shop", "name": "Shop", "pos": {"x": 50, "y": 250}, "dialogue": "zz_it_shop", "merchant": {"currency": "crowns"}})
        lv2["rooms"][0]["triggers"] = [{"id": "zz_t", "effects": [{"add_money": {"gold": 3}}, {"add_marks": 1}]}]
        (tmp / "content/levels/zz_it_early_telepathy/zz_it_early_telepathy.level.json").write_text(json.dumps(lv2))
        (tmp / "content/levels/zz_it_early_telepathy/dialogue").mkdir(exist_ok=True)
        (tmp / "content/levels/zz_it_early_telepathy/dialogue/zz_it_shop.dialogue.json").write_text(json.dumps(
            {"id": "zz_it_shop", "speakers": {"s": {"name": "S"}}, "entry": [{"node": "a"}], "nodes": {"a": {"speaker": "s", "lines": ["x"], "choices": [{"text": "Buy", "next": "@end", "effects": [{"take_money": {"dollars": 5}}]}]}}}))
        import runtimefx as RF
        codes = {f["code"] for f in RF.check_all(N.Ctx(tmp))}
        check("runtime checks: bad persistence / reset_on / marker / unknown currency / merchant currency / legacy marks in a crowns level",
              {"bad_persistence", "reset_on_not_resettable", "bad_marker", "unknown_currency", "merchant_currency", "legacy_marks"} <= codes, sorted(codes))
        check("runtime checks: the real content is clean", not [f for f in RF.check_all(N.Ctx(ROOT)) if f["severity"] == "error"])
        check("continuity: the real campaign has no premature ability use", not [f for f in CF.continuity(N.Ctx(ROOT)) if f["code"] == "ability_before_unlock"])
        st = N.State.from_config({"party": ["alex"], "flags": ["awakening_alex"]}, N.Ctx(ROOT))
        ctx = N.Ctx(ROOT)
        check("simulator mirrors utilityUnlocked(): Alex TK yes, telepathy no until power_telepathy_send_alex",
              CF.utility_unlocked(ctx, st, "alex", "telekinesis") and not CF.utility_unlocked(ctx, st, "alex", "telepathy"))
        st.flags["power_telepathy_send_alex"] = 1
        check("...and yes after the flag; Evan still no", CF.utility_unlocked(ctx, st, "alex", "telepathy") and not CF.utility_unlocked(ctx, st, "evan", "telepathy"))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    import build_prototype  # noqa: F401  (build first so the page matches the sources)
    subprocess.run([sys.executable, str(ROOT / "tools/build_prototype.py")], check=True, cwd=ROOT, capture_output=True)
    node_units()
    continuity()
    engine()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\nPhase 7A: {len(RESULTS) - len(bad)}/{len(RESULTS)} pass")
    sys.exit(1 if bad else 0)
