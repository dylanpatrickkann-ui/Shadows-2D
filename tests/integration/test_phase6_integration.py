"""Phase 6D cross-system integration tests (deterministic; noncanonical fixtures only).

    python tests/integration/test_phase6_integration.py            # all scenarios
    python tests/integration/test_phase6_integration.py --no-studio  # skip F (no browser Studio round trip)

A-D  engine scenarios: tests/integration/phase6_scenarios.js runs inside the real built page through the regression
     harness (every asset pinned, seeded randomness): dialogue-driven quest, alternative objective routes, encounter ->
     event -> quest -> cinematic -> progression unlock (with an interrupted cinematic), save / reload / room transition /
     character switch / checkpoint with rewards paid exactly once.
E    campaign progression on the real campaign, the real production register and deliberately invalid fixtures.
F    Studio authoring round trip on a temporary copy: edit a dialogue, create a quest from a template, author an
     encounter; validate and save (revision conflict, undo); rebuild incrementally without art; the edits reach the
     engine page; incremental and full builds of the prototype are byte-identical; quest / dialogue / encounter masters
     never feed an art target.

Fixtures use `zz_it_` ids, live in memory or in a temporary copy, and never become canonical content.
"""
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tests/regression"))
sys.path.insert(0, str(ROOT / "tests/campaign"))
sys.path.insert(0, str(ROOT / "tools/room_editor"))

RESULTS = []


def check(name, ok, got=None):
    RESULTS.append((name, bool(ok)))
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   got: {json.dumps(got, default=str)[:600]}"), flush=True)


# ------------------------------------------------------------------------------------------------ A-D engine scenarios
def scenarios(html=ROOT / "engine/prototype/index.html"):
    import harness
    res = harness.run_probes(html, [str(ROOT / "tests/integration/phase6_scenarios.js")])
    r = next(iter(res["probes"].values()))
    if "_error" in r:
        check("A-D scenario probe ran", False, r["_error"])
        return
    for c in r["checks"]:
        check(c["name"], c["ok"], c.get("got"))
    check("A-D no page errors", not res["page_errors"], res["page_errors"][:5])


# ------------------------------------------------------------------------------------------------ E campaign progression
def campaign_invalid():
    import campaignfx as CF
    import narrcore as N
    from test_campaign import fixture_root
    tmp = fixture_root()
    try:
        ctx = N.Ctx(tmp)
        res = {r["level"]: r for r in CF.simulate(ctx, ["zz_fixture", "zz_impossible"], max_states=3000)}
        check("E. a deliberately impossible path is detected", res["zz_impossible"]["verdict"] != "proven_reachable", res["zz_impossible"]["verdict"])
        check("E. a softlock (refusing the key) is detected on the fixture", bool(res["zz_fixture"]["softlocks"]))
        F = CF.continuity(ctx)
        check("E. invalid party and power-before-unlock content are flagged", any(f["code"] == "party_not_allowed" and f["where"] == "zz_fixture" for f in F), [f["code"] for f in F][:10])
        q = json.loads((tmp / "content/quests/zz_quest.quest.json").read_text())
        q.update(id="zz_it_planning", status="planning")
        (tmp / "content/quests/zz_it_planning.quest.json").write_text(json.dumps(q))
        import build_prototype as BP
        quests = {"zz_quest": {"status": "implemented"}, "zz_it_planning": {"status": "planning"}}
        check("E. planning quests are never injected into the game", list(BP.TRANSFORMS["QUESTS"](quests)) == ["zz_quest"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


# ------------------------------------------------------------------------------------------------ F Studio round trip
def stage_build_copy():
    """A temporary copy that can build without touching the repo: tools, content, engine and build/ are copied; art and
    design are read through symlinks (art targets are never run here: --no-art)."""
    tmp = Path(tempfile.mkdtemp(prefix="phase6d-it-"))
    for d in ("tools", "content", "engine"):
        shutil.copytree(ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__"), symlinks=True)
    shutil.copytree(ROOT / "build", tmp / "build", ignore=shutil.ignore_patterns("editor_cache", "test_tmp", "dist"))
    for d in ("art", "design", "ai_context"):
        (tmp / d).symlink_to(ROOT / d, target_is_directory=True)
    for f in ("TRACKER.csv", "shadows", "README.md"):
        if (ROOT / f).exists():
            shutil.copy(ROOT / f, tmp / f)
    return tmp


def graph(tmp, code):
    r = subprocess.run([sys.executable, "-c", "import sys, json; sys.path.insert(0, 'tools'); import build_graph as G; g = G.Graph(log=lambda *a: None); " + code],
                       cwd=tmp, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def studio(tmp):
    from playwright.sync_api import sync_playwright
    from test_editor_e2e import free_port
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(150):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1600, "height": 1100})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:400]))
            page.on("dialog", lambda d: d.accept())
            page.goto(f"http://127.0.0.1:{port}/?hotreload=0")
            page.wait_for_function("window.Studio && Studio.dialogue && Studio.dialogue.ready && Studio.quests && Studio.quests.ready && Studio.world && Studio.world.ready && Studio.doc", timeout=120000)
            E = lambda js: page.evaluate(js)
            A = lambda js: page.evaluate(f"(async () => {{ {js} }})()")

            # dialogue: edit the practice volunteer's line (noncanonical test level), validate, undo / redo, save
            dp = tmp / "content/levels/test_utilities/dialogue/utility_practice.dialogue.json"
            page.click("#tabs button[data-tab=dialogue]")
            A("await Studio.dialogue.open('utility_practice')")
            E("Studio.dialogue.setField('start', n => { n.lines = ['Fixture line from the Phase 6D round trip.']; })")
            E("Studio.dialogue.undo()")
            check("F. dialogue edit is undoable", "I can help you practise" in json.dumps(E("Studio.dialogue.cur.doc.nodes.start.lines")))
            E("Studio.dialogue.redo()")
            r = A("return await Studio.dialogue.save()")
            check("F. dialogue edit validates and saves", "revision" in r and "Phase 6D round trip" in dp.read_text(), r)
            st = A("return await Studio.dialogue.preview({hero:'evan', flags:[]})")
            check("F. the Studio preview runs the edited dialogue on the engine runtime", st and st.get("line") and "Phase 6D" in json.dumps(st["line"]), st and st.get("line"))
            A("await Studio.dialogue.stopPreview()")
            dp.write_text(dp.read_text().replace("Phase 6D round trip", "Phase 6D round trip (edited elsewhere)"))
            E("Studio.dialogue.setField('start', n => { n.lines = ['TODO conflicting edit']; })")
            r = A("return await Studio.dialogue.save()")
            check("F. dialogue revision conflict: a file changed on disk is never overwritten", "error" in r and "edited elsewhere" in dp.read_text(), r)
            A("await Studio.dialogue.open('utility_practice')")

            # quest: a planning record from a template (noncanonical ids), validated and saved
            page.click("#tabs button[data-tab=quests]")
            r = A("return await Studio.quests.createFromTemplate('delivery', 'zz_it_studio_delivery', {lead:'evan', giver:'practice_reader', recipient:'practice_reader', item:'practice_necklace', delivered_flag:'zz_it_delivered', paid_flag:'zz_it_paid'})")
            qp = tmp / "content/quests/zz_it_studio_delivery.quest.json"
            check("F. a quest from a template validates and saves as a planning record", qp.is_file() and json.loads(qp.read_text())["status"] == "planning", r)
            E("Studio.quests.set('category', 'bounty')")
            E("Studio.quests.undo()")
            check("F. quest edits are undoable", E("Studio.quests.cur.doc.category") != "bounty")
            qp.write_text(qp.read_text().replace('"TODO title"', '"edited elsewhere"'))
            E("Studio.quests.set('category', 'bounty')")
            r = A("return await Studio.quests.save()")
            check("F. quest revision conflict refused", "error" in r, r)

            # encounter: authored from registered enemies on the AI test level, saved with the level
            page.click("#tabs button[data-tab=world]")
            A("await Studio.quests.openRoom('test_enemy_ai', 'ai_yard')")
            page.wait_for_function("Studio.doc && Studio.doc.id === 'test_enemy_ai' && Studio.bridge() && Studio.bridge().source", timeout=60000)
            E("Studio.world.addEncounter('zz_it_fight'); Studio.world.addSpawn('zz_it_fight', 0, 'street_thug', {x: 300, y: 260}); Studio.world.setEncounter('zz_it_fight', e => { e.auto_start = true; })")
            check("F. an unregistered enemy type is refused", E("Studio.world.addSpawn('zz_it_fight', 0, 'invented_monster')") is False)
            E("document.getElementById('save').click()")
            # the save runs the validator first, so its duration depends on the machine: wait for the file, not for a fixed time
            lp = tmp / "content/levels/test_enemy_ai/test_enemy_ai.level.json"
            for _ in range(120):
                if "zz_it_fight" in lp.read_text():
                    break
                page.wait_for_timeout(500)
            lv = json.loads(lp.read_text())
            check("F. the encounter saves with its level", any(e["id"] == "zz_it_fight" for r_ in lv["rooms"] for e in r_.get("encounters", [])))
            check("F. no Studio page errors", not errors, errors[:5])
            br.close()
    finally:
        srv.terminate()


def round_trip():
    tmp = stage_build_copy()
    try:
        # warm build state for this copy (no art), so the round trip measures incremental work
        t0 = time.time()
        first = graph(tmp, "print(json.dumps(g.build(only=['validate','prototype','narrative_reports','registry'], include_art=False)))")
        check("F. baseline no-art build of the copy succeeds", not first["failed"], first["failed"])
        noop = graph(tmp, "print(json.dumps(g.build(only=['validate','prototype','narrative_reports','registry'], dry_run=True, include_art=False)))")
        check("F. an unchanged tree rebuilds nothing", not [r for r in noop["targets"] if r["action"] == "build"], [r["target"] for r in noop["targets"] if r["action"] == "build"])

        studio(tmp)
        r = subprocess.run([sys.executable, "tools/validate.py"], cwd=tmp, capture_output=True, text=True)
        check("F. the content validator accepts the authored data", r.returncode == 0 and r.stdout.strip().endswith("OK"), r.stdout[-800:])

        changed = ["content/levels/test_utilities/dialogue/utility_practice.dialogue.json", "content/quests/zz_it_studio_delivery.quest.json",
                   "content/levels/test_enemy_ai/test_enemy_ai.level.json"]
        feeds = graph(tmp, f"ch = {json.dumps(changed)}; print(json.dumps({{n: sorted(set(ch) & set(g.input_files(t))) for n, t in g.T.items() if set(ch) & set(g.input_files(t))}}))")
        art = [n for n in feeds if g_kind_art(n)]
        check("F. dialogue, quest and encounter masters feed no art target (no atlas or portrait rebuild)", not art, art)
        dry = graph(tmp, "print(json.dumps(g.build(dry_run=True, include_art=False)))")
        stale = sorted(r["target"] for r in dry["targets"] if r["action"] == "build")
        check("F. the incremental build schedules only the targets these masters feed", set(stale) <= set(feeds) and "prototype" in stale, {"stale": stale, "feeds": sorted(feeds)})
        t1 = time.time()
        inc = graph(tmp, "print(json.dumps(g.build(only=['validate','prototype'], include_art=False)))")
        inc_s = round(time.time() - t1, 1)
        check("F. incremental rebuild succeeds", not inc["failed"] and "prototype" in inc["built"], inc["failed"])
        html = (tmp / "engine/prototype/index.html").read_bytes()
        full = graph(tmp, "print(json.dumps(g.build(only=['prototype'], full=True, include_art=False)))")
        check("F. incremental and full builds of the prototype are byte-identical", not full["failed"] and (tmp / "engine/prototype/index.html").read_bytes() == html)
        print(f"      (incremental: scheduled {stale}; validate+prototype rebuilt in {inc_s} s)")

        # the edits reach the actual engine page
        import harness
        probe = tmp / "zz_it_preview.js"
        probe.write_text("""(() => { const checks = [], ok = (n, c, g) => checks.push({name: n, ok: !!c, got: c ? undefined : g});
          const line = JSON.stringify(TREES.dlg_utility_practice);
          ok('F. engine page carries the edited dialogue line', line.includes('Phase 6D round trip'), line.slice(0, 200));
          HERO = 'evan'; begin('aitest');
          ok('F. engine page carries the authored encounter', Object.values(ROOMS).some(R => (R.encounters || []).some(e => e.id === 'zz_it_fight')));
          ok('F. the planning quest is not playable (not injected)', !QUESTS.zz_it_studio_delivery);
          return {checks}; })()""")
        res = harness.run_probes(tmp / "engine/prototype/index.html", [str(probe)])
        out = next(iter(res["probes"].values()))
        for c in out.get("checks", []):
            check(c["name"], c["ok"], c.get("got"))
        if "_error" in out:
            check("F. engine preview probe ran", False, out["_error"])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


def g_kind_art(name):
    return name.startswith("atlas:") or name == "portraits"


def main():
    t0 = time.time()
    scenarios()
    campaign_e()
    campaign_invalid()
    if "--no-studio" not in sys.argv:
        round_trip()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed ({round(time.time() - t0)} s)")
    sys.exit(1 if bad else 0)


def campaign_e():
    import campaignfx as CF
    import narrcore as N
    ctx = N.Ctx()
    m = CF.model(ctx)
    units = m.get("units") or []
    check("E. the real production register feeds the campaign model", len(units) > 150 and any(u["unit_id"] == "E1.q1" for u in units), len(units))
    levels = set(m["levels"])
    leaks = [u["unit_id"] for u in units if u.get("indicator") in ("implemented", "playable", "tested") and not (u.get("level_id") and u["level_id"] in levels)]
    check("E. no register row is treated as built without a real level", not leaks, leaks[:10])
    later = {u["indicator"] for u in units if str(u.get("act")) in ("3", "4", "5")}   # Act II has playable greyboxes since 2026-12-26
    check("E. planned Act III-V units stay planning records (not playable)", later <= {"planned", "briefed", "blocked", "deferred"}, sorted(later))
    open_ids = {d["id"] for d in m["decisions"] if d.get("status") == "open"}
    check("E. unresolved author decisions stay open blockers", {"rose_lockpick_book_one"} <= open_ids and "hub_interleaving" not in open_ids, sorted(open_ids))
    closed = [d for d in m["decisions"] if d.get("status") == "decided"]   # blindfold trial and first-hub quests: decided by the author 2026-12-09
    check("E. a decided question records its answer and source, and blocks nothing", closed and all(d.get("decision") and d.get("source") for d in closed)
          and not any(d["id"] in (u.get("decisions") or []) for d in closed for u in units), [d["id"] for d in closed])
    hub = next(d for d in m["decisions"] if d["id"] == "hub_interleaving")
    check("E. a decision names the units it affects and is settled in the record", hub["status"] == "decided" and hub["affects"]["group_prefix"] == "Act II hubs", hub)
    check("E. the real campaign has no continuity or model errors", not [f for f in CF.check_model(m, ctx) if f["severity"] == "error"])
    order = m["campaigns"]["book_one"]["levels"]
    check("E. the campaign order comes from the campaign file (Level 2 retired into Level 1's diner)", order[2:5] == ["prologue_party", "level1_errand", "level3_arkham_park"] and "level2_breakfast" not in order and order[0] == "opening" and order[order.index("fangs_point") + 1] == "act2_blue_rose_fall", order)
    res = CF.simulate(ctx, ["level1_errand", "level3_arkham_park"], max_states=8000, chain=True)
    check("E. representative mandatory chain (Level 1 -> Level 3) is proven reachable, state carried across the hand-over",
          all(r["verdict"] == "proven_reachable" and not r.get("softlocks") for r in res) and "carried_to_next" in res[0],
          [(r["level"], r["verdict"]) for r in res])
    bad = CF.simulate(ctx, ["level1_errand", "level2_breakfast"], max_states=4000, chain=True)
    check("E. an invalid path (Level 1's end state into the retired breakfast level) is detected", bad[1]["verdict"] == "proven_impossible", [(r["level"], r["verdict"]) for r in bad])

if __name__ == "__main__":
    main()
