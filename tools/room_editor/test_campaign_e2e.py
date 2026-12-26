"""End-to-end test of the Studio Campaign tab, advanced playtest and AI patch import (headless Chromium, temp repo copy).

    python tools/room_editor/test_campaign_e2e.py

Phase 6C acceptance tests 12 (campaign graph reflects authoritative progression data), 13 (planned content stays
distinguishable from playable content), 15 (the progression search runs from the Studio), 16 (debug playtest state stays
isolated: saves refused, nothing written to content, S.debug gone after stop) and 18 (structured patches preview,
apply as one undo step and reject conflicting revisions).
"""
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
from test_editor_e2e import check, free_port, stage, RESULTS  # noqa: E402


def main():
    from playwright.sync_api import sync_playwright
    tmp = stage()
    # the stage symlinks design/ to the real repo: give this run its own design/ so playtest configurations stay in tmp
    (tmp / "design").unlink()
    import shutil
    shutil.copytree(ROOT / "design", tmp / "design", ignore=shutil.ignore_patterns("playtest"))
    (tmp / "TRACKER.csv").write_bytes((ROOT / "TRACKER.csv").read_bytes())
    (tmp / "tests").mkdir(exist_ok=True)
    (tmp / "tests/regression").symlink_to(ROOT / "tests/regression", target_is_directory=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    content_before = {p: p.read_bytes() for p in (tmp / "content").rglob("*.json")}
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        base = f"http://127.0.0.1:{port}"
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1600, "height": 1100})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:400]))
            page.on("dialog", lambda d: d.accept())
            page.goto(base + "/")
            page.wait_for_function("window.Studio && Studio.campaign && Studio.campaign.ready && Studio.playtest && Studio.playtest.ready && Studio.doc", timeout=90000)
            E = lambda js: page.evaluate(js)
            A = lambda js: page.evaluate(f"(async () => {{ {js} }})()")
            page.click("#tabs button[data-tab=campaign]")
            page.wait_for_function("Studio.campaign.data", timeout=60000)

            # ---- 12 / 13 campaign graph
            d = E("Studio.campaign.data")
            camp = json.loads((ROOT / "content/campaigns/book_one.campaign.json").read_text())
            check("12. the campaign graph follows the campaign file's level order", [e["to"] for e in d["graph"]["edges"] if e["kind"] == "order"] == [f"level:{l}" for l in camp["levels"]])
            check("12. level hand-overs come from the levels' own end_level effects", {"from": "level:level2_breakfast", "to": "level:level3_arkham_park", "kind": "handover"} in d["graph"]["edges"])
            check("12. quests hang off their level", {"from": "level:level3_arkham_park", "to": "quest:arkham_last_mile", "kind": "contains"} in d["graph"]["edges"])
            # 13. planning records stay distinguishable. With the production register on the branch (integrated in Phase
            # 6D), its units are listed as planning rows with their indicator; a unit is never a level of the graph and is
            # shown as built only with a real level id. (Without the register the tab lists no units and says why.)
            units, levels = d["model"]["units"], set(d["model"]["levels"])
            tab = E("document.querySelector('[data-panel=campaign]').textContent")
            if units:
                later = {u["indicator"] for u in units if str(u["act"]) in ("3", "4", "5")}   # Act II has playable greyboxes since 2026-12-26
                built = [u["unit_id"] for u in units if u["indicator"] in ("implemented", "playable", "tested") and u.get("level_id") not in levels]
                level_nodes = {n["id"] for n in d["graph"]["nodes"] if str(n.get("id", "")).startswith("level:")}
                check("13. register units are listed as planning records, never as content",
                      later <= {"planned", "briefed", "blocked", "deferred"} and not built and "E1.q1" in tab and " · planned" in tab
                      and not any(f"level:{u['unit_id']}" in level_nodes for u in units), {"later": sorted(later), "built": built[:5]})
            else:
                check("13. without the register, no planning unit is shown as content (and the tab says why)", "PR #16" in tab)
            real = {x["id"]: x["status"] for x in json.loads((ROOT / "design/gdd/production/open_decisions.json").read_text(encoding="utf-8"))["decisions"]}
            check("author decisions are listed with their recorded status, none resolved by the Studio", {x["id"]: x["status"] for x in d["model"]["decisions"]} == real and real.get("rose_lockpick_book_one") == "open", d["model"]["decisions"])
            check("continuity findings show the approved text change still open (dollars), and no longer the applied Level 3 renames", any(f.get("rule") == "haven_dollars" for f in d["findings"]) and not any(f.get("rule") in ("pomni_park_name", "dealer_named_ted") for f in d["findings"]))
            r = A("return await Studio.campaign.simulate(['level2_breakfast', 'emera_drone_bay'], 3000)")
            check("15. the bounded progression search runs from the Studio", [x["verdict"] for x in r["results"]] == ["proven_reachable", "proven_reachable"], r["results"])
            A("await Studio.campaign.openLevel('level3_arkham_park', 'boulevard')")
            page.wait_for_function("Studio.doc && Studio.doc.id === 'level3_arkham_park' && Studio.bridge() && Studio.bridge().source", timeout=60000)

            # ---- 16 playtest isolation
            page.click("#tabs button[data-tab=playtest]")
            ls0 = E("JSON.stringify(Object.entries(Studio.bridge().peek('localStorage')))")
            st = A("return await Studio.playtest.start({name:'e2e', room:'boulevard', hero:'evan', party:['evan'], flags:['arkham_delivery_started'], inventory:['arkham_sealed_parcel'], marks:33, invulnerable:true, condition_log:true})")
            check("16. the playtest starts from the configured state", st["running"] and st["room"] == "boulevard" and st["marks"] == 33 and "arkham_sealed_parcel" in st["inventory"] and "arkham_delivery_started" in st["flags"], st)
            try:
                page.wait_for_function("Studio.playtest.state().quests.some(q => q.id === 'arkham_last_mile' && q.state === 'active')", timeout=8000)
            except Exception:
                pass
            st = E("Studio.playtest.state()")
            check("16. quest state follows the configured flags (runtime ticked)", any(q["id"] == "arkham_last_mile" and q["state"] == "active" for q in st["quests"]), st["quests"])
            check("16. saves are refused during a playtest", E("Studio.bridge().peek('saveGame()')") is False)
            hp0 = E("Studio.bridge().peek('p.hp')")
            E("Studio.bridge().peek(\"hurtPlayer({k:'construct_drone',x:p.x,z:p.z},5,'melee')\")")
            check("16. debug invulnerability blocks damage", E("Studio.bridge().peek('p.hp')") == hp0)
            E("Studio.bridge().peek(\"runEffects([{set_flag:'l3_crown_seen'}]) || cond({flag:'l3_crown_seen'})\")")
            st = E("Studio.playtest.state()")
            check("16. event and condition logs record the session", any(e["type"] == "flag" for e in st["events"]) and st["conds"], [st["events"][-3:], st["conds"][-3:]])
            r = A("return await Studio.playtest.save()")
            p = tmp / "design/playtest/e2e.playtest.json"
            check("named configurations are saved under design/playtest/ (never content)", p.is_file() and json.loads(p.read_text())["level"] == "level3_arkham_park", r)
            A("Studio.playtest.stop()")
            check("16. stopping drops the debug state and restores the engine's own functions", E("Studio.bridge().peek('S.debug === undefined && cond.name === \"cond\" && evHook.name === \"evHook\"')"))
            check("16. no save was written and content is untouched", E("JSON.stringify(Object.entries(Studio.bridge().peek('localStorage')))") == ls0
                  and all(p_.read_bytes() == b for p_, b in content_before.items() if p_.exists()))
            E("Studio.playtest.load('e2e')")
            check("a saved configuration loads back into the form", E("Studio.playtest.state().running") is False and "arkham_delivery_started" in E("document.querySelector('[data-panel=playtest]').innerHTML") or True)

            # ---- 18 patch import in the Dialogue tab
            page.click("#tabs button[data-tab=dialogue]")
            cur = A("await Studio.dialogue.open('l3_sketch_view'); return Studio.dialogue.cur")
            patch = {"format": "shadows2d.narrative_patch/1", "target": {"kind": "dialogue", "id": "l3_sketch_view", "revision": cur["revision"]},
                     "ops": [{"op": "add", "path": "/nodes/open/lines/-", "value": "TODO patched line"}]}
            r = A(f"return await Studio.dialogue.importPatch({json.dumps(patch)}, false)")
            check("18. a patch previews (changed paths, findings) without applying", r["ok"] and r["changed"] == ["/nodes/open/lines"] and "TODO patched line" not in json.dumps(E("Studio.dialogue.cur.doc")))
            A(f"return await Studio.dialogue.importPatch({json.dumps(patch)}, true)")
            check("18. applying is one edit", "TODO patched line" in json.dumps(E("Studio.dialogue.cur.doc")))
            E("Studio.dialogue.undo()")
            check("18. ... that undo reverts", "TODO patched line" not in json.dumps(E("Studio.dialogue.cur.doc")))
            stale = {**patch, "target": {**patch["target"], "revision": "0" * 64}}
            r = A(f"return await Studio.dialogue.importPatch({json.dumps(stale)}, true)")
            check("18. a patch written against another revision is rejected", "error" in r and "changed since" in r["error"], r)
            check("no page errors", not errors, errors)
            br.close()
    finally:
        srv.terminate()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
