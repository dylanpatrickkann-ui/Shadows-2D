"""End-to-end test of the Studio Quest editor, Encounter designer and exploration overlay, and the quest runtime inside
the engine page (headless Chromium, temporary repo copy).

    python tools/room_editor/test_quest_e2e.py

Phase 6B acceptance tests 5 (sequential / parallel / alternative objectives in the editor), 6 (quest progress survives
save and checkpoint restoration in the engine), 7 (completion effects and rewards run exactly once in the engine),
8 (quest items are cleaned up), 9 (encounters authored visually from registered enemies), 10 (utility interactions use
the existing handlers' data), 11 (templates generate valid unique references).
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
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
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
            page.wait_for_function("window.Studio && Studio.quests && Studio.quests.ready && Studio.world && Studio.world.ready && Studio.doc", timeout=90000)
            E = lambda js: page.evaluate(js)
            A = lambda js: page.evaluate(f"(async () => {{ {js} }})()")
            page.click("#tabs button[data-tab=quests]")

            # ---- quest editor on a real quest
            A("await Studio.quests.open('arkham_last_mile')")
            check("opens a quest master; graph has stages, objectives and the requirement edge",
                  E("Studio.quests.cur.graph.edges.some(e => e.kind === 'requires' && e.from === 'obj:carry_parcel')") and E("document.querySelectorAll('[data-qnode]').length") >= 6)
            j = A("return await Studio.quests.journal({party:['evan'], flags:['arkham_delivery_started'], inventory:['arkham_sealed_parcel']})")
            check("journal preview: active with the parcel objective done (item carried before acceptance)",
                  j["state"] == "active" and [o["id"] for o in j["objectives"] if o["done"]] == ["carry_parcel"], j)
            j = A("return await Studio.quests.journal({party:['evan'], flags:['arkham_delivery_started','arkham_delivery_delivered','arkham_delivery_complete']})")
            check("journal preview: completed quests move to Completed", j["state"] == "completed" and j["journal"]["Completed"], j)
            j = A("return await Studio.quests.journal({party:['alex'], flags:['arkham_delivery_started']})")
            check("another lead's quest does not progress (character switch)", j["state"] == "available", j)

            # ---- 11. template instantiation + 5. sequential / parallel / alternatives
            inst = A("return await Studio.quests.instantiate('utility_challenge', 'zz_e2e_util', {lead:'evan', utility:'telekinesis', alt_flag:'l3_tim_spoken'})")
            objs = inst["document"]["stages"][0]["objectives"]
            check("11. a template instance has unique ids, TODO text, no rewards, planning status, an alternatives group",
                  len({o["id"] for o in objs}) == len(objs) and inst["document"]["rewards"] == [] and inst["document"]["status"] == "planning"
                  and all(o.get("group") == "solution" for o in objs) and "TODO" in json.dumps(inst["document"]), inst)
            inst2 = A("return await Studio.quests.instantiate('utility_challenge', 'zz_e2e_util2', {lead:'evan', utility:'telekinesis'})")
            check("11. leaving an optional parameter empty drops that alternative (no dangling group)", [o.get("group") for o in inst2["document"]["stages"][0]["objectives"]] == [None], inst2)
            r = A("return await Studio.quests.createFromTemplate('delivery', 'zz_e2e_delivery', {lead:'evan', giver:'arkham_kit', recipient:'arkham_venn', item:'arkham_sealed_parcel', delivered_flag:'arkham_delivery_delivered', paid_flag:'arkham_delivery_complete'})")
            p = tmp / "content/quests/zz_e2e_delivery.quest.json"
            check("creating from a template writes a validated planning record", p.is_file() and json.loads(p.read_text())["status"] == "planning")
            E("Studio.quests.addStage('extra'); Studio.quests.addObjective('extra', {id:'a', type:'condition', complete_if:{flag:'l3_tim_spoken'}}); Studio.quests.addObjective('extra', {id:'b', type:'discover', target:{flag:'l3_flyer_read'}})")
            E("Studio.quests.addObjective('extra', {id:'c1', type:'talk', target:{npc:'arkham_merrit'}, group:'route'}); Studio.quests.addObjective('extra', {id:'c2', type:'condition', complete_if:{flag:'l3_crown_seen'}, group:'route'})")
            E("Studio.quests.setObjective('b', o => { o.requires = ['a']; })")
            A("await Studio.quests.validate()")
            g = E("Studio.quests.cur.graph")
            check("5. the editor builds sequential (requires), parallel and alternative objectives",
                  {"from": "obj:a", "to": "obj:b", "kind": "requires"} in g["edges"] and any(e["kind"] == "alt" for e in g["edges"]), g["edges"])
            E("Studio.quests.setObjective('a', o => { o.requires = ['b']; })")
            A("await Studio.quests.validate()")
            check("a requirement cycle is an error", E("Studio.quests.cur.findings.some(f => f.code === 'requirement_cycle')"))
            r = A("return await Studio.quests.save()")
            check("saves with errors are refused", "error" in r and "requirement_cycle" in r["error"], r)
            E("Studio.quests.undo()")
            check("undo restores the previous requirement", E("JSON.stringify(Studio.quests.cur.doc.stages[2].objectives[0].requires || null)") == "null")
            E("Studio.quests.redo(); Studio.quests.undo()")
            r = A("return await Studio.quests.save()")
            check("a valid quest saves (atomic, revision-checked)", r.get("revision") and len(json.loads(p.read_text())["stages"]) == 3, r)
            p.write_text(p.read_text().replace('"TODO title"', '"edited elsewhere"'))
            E("Studio.quests.set('category', 'bounty')")
            r = A("return await Studio.quests.save()")
            check("revision conflict: a quest changed on disk is not overwritten", "error" in r and "edited elsewhere" in p.read_text(), r)

            # ---- 6/7/8. the quest runtime inside the engine page (Level 3, real quest master, real effects)
            A("await Studio.quests.openRoom('level3_arkham_park', 'boulevard')")
            page.wait_for_function("Studio.doc && Studio.doc.id === 'level3_arkham_park' && Studio.bridge() && Studio.bridge().source", timeout=60000)
            eng = lambda js: E(f"Studio.bridge().peek({json.dumps('(()=>{' + js + '})()')})")
            check("the engine page carries the implemented quests (planning records are not injected)",
                  eng("return Object.keys(QUESTS).filter(k=>!k.startsWith('act2_')).sort().join(',')") == "arkham_forgotten_towers_quest,arkham_last_mile,arkham_technical_difficulties")
            st = eng("S.flags.arkham_delivery_started=1;addItem('arkham_sealed_parcel','Sealed parcel','',null);QuestFX.tick(questHost());return [QuestFX.state('arkham_last_mile',questHost()),QuestFX.objectives('arkham_last_mile',questHost()).filter(o=>o.done).map(o=>o.id)]")
            check("engine: the quest starts from its flag and latches the carried parcel", st == ["active", ["carry_parcel"]], st)
            st = eng("window.__sv=JSON.stringify(serialize());S.flags.arkham_delivery_delivered=1;QuestFX.tick(questHost());return QuestFX.state('arkham_last_mile',questHost())")
            sv = json.loads(eng("return window.__sv"))
            check("6. quest progress is in the save (namespaced flags only; no other store)", sv["flags"].get("quest:arkham_last_mile:active") == 1 and sv["flags"].get("quest:arkham_last_mile:obj:carry_parcel") == 1, sv["flags"])
            m0 = eng("return S.marks")
            st = eng("runEffects([{set_flag:'arkham_delivery_complete'},{add_marks:6}]);QuestFX.tick(questHost());return [QuestFX.state('arkham_last_mile',questHost()),S.inv.some(i=>i.id==='arkham_sealed_parcel')]")
            check("8. completion removes the quest item", st == ["completed", False], st)
            # a quest with rewards: replaying its completion pays once
            eng("QUESTS.zz_runtime={format:'shadows2d.quest/1',id:'zz_runtime',title:'t',objectives:[{id:'o',type:'condition',complete_if:{flag:'l3_crown_seen'}}],turn_in:{npc:'arkham_kit'},rewards:[{add_marks:4}],on_complete:[{set_flag:'l3_departed'}]};return 1")
            st = eng("const H=questHost();runEffects([{quest:{start:'zz_runtime'}},{set_flag:'l3_crown_seen'}]);QuestFX.tick(H);const m=S.marks;runEffects([{quest:{complete:'zz_runtime'}}]);runEffects([{quest:{complete:'zz_runtime'}}]);QuestFX.tick(H);runEffects([{quest:{complete:'zz_runtime',force:true}}]);return [m,S.marks,QuestFX.state('zz_runtime',H),!!S.flags.l3_departed]")
            check("7. rewards and completion effects run exactly once (repeat effects, ticks and forced completion pay nothing more)", st[1] == st[0] + 4 and st[2] == "completed" and st[3], st)
            st = eng("const cur=S.marks;loadGame(JSON.parse(window.__sv));const H=questHost();QuestFX.tick(H);return [QuestFX.state('arkham_last_mile',H),QuestFX.objectives('arkham_last_mile',H).filter(o=>o.done).map(o=>o.id),S.inv.some(i=>i.id==='arkham_sealed_parcel'),S.marks]")
            check("6. restoring the save restores quest state, objectives and the item together", st[0] == "active" and st[1] == ["carry_parcel"] and st[2], st)
            st = eng("runEffects([{checkpoint:true}]);const snap=JSON.stringify(serialize());S.flags.arkham_delivery_delivered=1;QuestFX.tick(questHost());loadGame(JSON.parse(snap));QuestFX.tick(questHost());return QuestFX.objectives('arkham_last_mile',questHost()).filter(o=>o.done).map(o=>o.id)")
            check("6. a checkpoint reload rolls the objective back with the rest of the state", st == ["carry_parcel"], st)

            # ---- 9. encounter designer on the AI test level
            page.click("#tabs button[data-tab=world]")
            A("await Studio.quests.openRoom('test_enemy_ai', 'ai_yard')")
            page.wait_for_function("Studio.doc && Studio.doc.id === 'test_enemy_ai' && Studio.bridge() && Studio.bridge().source", timeout=60000)
            cat = E("Studio.world.catalog")
            check("9. the catalog lists registered enemies with bestiary names and AI modules", "construct_drone" in cat["enemies"] and cat["ai_modules"], list(cat["enemies"]))
            n0 = E("Studio.bridge().allObjects().filter(o => o.type === 'enemy').length")
            E("Studio.world.addEncounter('zz_e2e_fight'); Studio.world.addSpawn('zz_e2e_fight', 0, 'street_thug', {x: 300, y: 260}); Studio.world.addWave('zz_e2e_fight', {when: {alive_lte: 0}}); Studio.world.addSpawn('zz_e2e_fight', 1, 'construct_drone')")
            check("9. spawns from registered enemy types appear in the room preview as movable objects", E("Studio.bridge().allObjects().filter(o => o.type === 'enemy').length") == n0 + 2)
            ok = E("Studio.world.addSpawn('zz_e2e_fight', 0, 'invented_monster')")
            check("9. an unregistered enemy type is refused", ok is False and E("Studio.currentRoom().encounters.find(e => e.id === 'zz_e2e_fight').waves[0].spawns.length") == 1)
            check("9. no stats or rewards are proposed", "stats" not in json.dumps(E("Studio.currentRoom().encounters.find(e => e.id === 'zz_e2e_fight')")))
            r = A("return await Studio.world.check()")
            check("9. findings name the encounter that nothing starts (no auto_start, no start_encounter)", any(f["code"] == "encounter_never_starts" and "zz_e2e_fight" in f["where"] for f in r["findings"]), [f["code"] for f in r["findings"]])
            E("Studio.world.setEncounter('zz_e2e_fight', e => { e.auto_start = true; })")
            E("Studio.world.setObjective('zz_e2e_fight', {type: 'survive', seconds: 20, text: 'Hold'}); Studio.world.setObjective('zz_e2e_fight', {seconds: 25})")
            check("9. an encounter's objective is edited field by field", E("Studio.currentRoom().encounters.find(e => e.id === 'zz_e2e_fight').resolution") == {"type": "survive", "seconds": 25, "text": "Hold"})
            E("Studio.world.setObjective('zz_e2e_fight', {type: null})")
            check("9. without a type it is an ordinary fight again", E("Studio.currentRoom().encounters.find(e => e.id === 'zz_e2e_fight').resolution === undefined"))

            # ---- tuning: enemy numbers, inherited numbers, refusal
            page.click("#tabs button[data-tab=tuning]")
            page.wait_for_function("Studio.tuning.ready && Studio.tuning.cur", timeout=30000)
            A("await Studio.tuning.open('enemy/street_thug')")
            f = tmp / "content/enemies/street_thug.enemy.json"
            hp, inh = json.loads(f.read_text())["stats"]["hp"], E("Studio.tuning.cur.rows.find(r => r.from && r.kind === 'number')")
            page.locator("[data-panel=tuning] input[style*='text-align']").first.fill(str(hp + 5))
            page.keyboard.press("Tab")
            E(f"Studio.tuning.set({json.dumps(inh['path'])}, {inh['value'] + 1})")
            r = A("return await Studio.tuning.save()")
            d = json.loads(f.read_text())
            for k in inh["path"]:
                got = (got if k != inh["path"][0] else d)[k]
            check("tuning: a number typed in the tab and an inherited one are saved to the enemy's own file", d["stats"]["hp"] == hp + 5 and got == inh["value"] + 1 and r.get("overrides") == 1, r if "error" in r else [d["stats"], got])
            E("Studio.tuning.set('stats.hp', -3)")
            r = A("return await Studio.tuning.save()")
            check("tuning: a value that does not fit is refused and nothing is written", "error" in r and json.loads(f.read_text())["stats"]["hp"] == hp + 5, r)
            E("Studio.tuning.revert()")
            # ---- sound: listen, and give the open room its music
            page.click("#tabs button[data-tab=sound]")
            page.wait_for_function("Studio.sound.ready", timeout=30000)
            check("sound: the library is listed and a file plays", E("Studio.sound.lib.sounds.length") > 40 and A("return await Studio.sound.play('mus_haven').then(() => new Promise(r => setTimeout(() => r(true), 300)))") is True)
            here = E("Studio.currentRoom().id")
            r = A(f"return await Studio.sound.assign('music', {json.dumps(here)}, 'mus_boss')")
            check("sound: a room's music is saved to the level's sound file", r["rooms"][here]["music"] == "mus_boss" and json.loads((tmp / "content/level_audio/test_enemy_ai_audio.level_audio.json").read_text()) == r, r)
            r = A(f"return await Studio.sound.assign('music', {json.dumps(here)}, 'step')")
            check("sound: a footstep is refused as music", r["rooms"][here]["music"] == "mus_boss" and "not music" in E("document.querySelector('[data-panel=sound] .error').textContent"))
            page.click("#tabs button[data-tab=world]")
            E("document.getElementById('save').click()")
            lvp = tmp / "content/levels/test_enemy_ai/test_enemy_ai.level.json"
            for _ in range(80):   # the save validates all content first: wait for the write (up to 20 s), not a fixed 1.5 s
                page.wait_for_timeout(250)
                if "zz_e2e_fight" in lvp.read_text():
                    break
            lv = json.loads(lvp.read_text())
            enc = next(e for r_ in lv["rooms"] for e in r_.get("encounters", []) if e["id"] == "zz_e2e_fight")
            check("9. the encounter saves with the level (validated main save)", enc["auto_start"] and len(enc["waves"]) == 2 and enc["waves"][1]["when"] == {"alive_lte": 0}, enc)

            # ---- 10. interactions + 11 overlay
            A("await Studio.quests.openRoom('test_utilities', 'utility_yard')")
            page.wait_for_function("Studio.doc && Studio.doc.id === 'test_utilities'", timeout=60000)
            pts = A("return await Studio.world.overlay(true)")
            check("10. exploration points list the room's utility interactions with who can use them",
                  any(p["kind"] == "telekinesis" and set(p["needs"]) == {"alex", "evan"} for p in pts) and E("!!Studio.bridge().explore"), [(p["kind"], p["needs"]) for p in pts][:8])
            idx = E("Studio.currentRoom().props.findIndex(p => p.id && !p.telekinesis && !p.arcane)")
            E(f"Studio.select(['props', {idx}]); Studio.world.setInteraction(['props', {idx}], 'telekinesis', {{target: null}})")
            pr = E(f"Studio.currentRoom().props[{idx}]")
            check("10. adding a telekinesis interaction also tags the prop (the handler's own requirement)", "telekinesis" in pr.get("tags", []) and "telekinesis" in pr, pr)
            kinds = E("Studio.world.catalog.interactions")
            check("10. Book Two utilities are marked dormant for Book One", not kinds["lockpick"]["book_one"] and kinds["telekinesis"]["book_one"] and kinds["arcane"]["book_one"])
            check("no page errors", not errors, errors)
            br.close()
        r = subprocess.run([sys.executable, str(tmp / "tools/validate.py")], capture_output=True, text=True, cwd=tmp)
        check("content still validates after the session", r.returncode == 0, r.stdout[-800:])
    finally:
        srv.terminate()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
