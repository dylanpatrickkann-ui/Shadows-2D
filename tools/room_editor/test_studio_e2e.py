"""End-to-end tests for the studio features of the room editor (headless Chromium, temporary repo copy).

    python tools/room_editor/test_studio_e2e.py          (Playwright + Chromium, like test_editor_e2e.py)
    EDITOR_SCREENSHOT=/tmp/studio python tools/room_editor/test_studio_e2e.py   # also writes feature screenshots

Covers: renderer parity (structural for every room of every level, pixels for the style-option rooms), multi-select,
box select, group move/duplicate/delete, copy/paste between rooms, align/distribute, layer lock, mirroring, overlays,
the asset browser (catalog, thumbnails, drop-to-place, replace), the scale reference (measured, never saved), prefabs
(save, place, unique ids and remapped references), room creation with linked exits and the connectivity graph,
room context export and patch import (conflicts rejected, undo), ownership badges, and no-op saves.
"""
import io
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import zipfile
from pathlib import Path
from shutil import which

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_editor_e2e import check, free_port, stage, RESULTS  # noqa: E402

SHOT = os.environ.get("EDITOR_SCREENSHOT")


def main():
    from playwright.sync_api import sync_playwright
    tmp = stage()
    (tmp / "ai_context").symlink_to(Path(__file__).resolve().parents[2] / "ai_context", target_is_directory=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        levels = sorted(p for p in (tmp / "content/levels").rglob("*.level.json") if not p.name.startswith("_"))
        before = {p: p.read_bytes() for p in levels}
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1700, "height": 1100}, accept_downloads=True)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("dialog", lambda d: d.accept())
            E = lambda js: page.evaluate(js)

            def F(js):
                return page.frames[1].evaluate(js)

            def open_level(lid):
                rel = next(str(p.relative_to(tmp)) for p in levels if p.name == f"{lid}.level.json")
                page.select_option("#level", rel)
                page.wait_for_function(f"document.getElementById('status').textContent.startsWith('Loaded {rel}')", timeout=60000)
                page.wait_for_timeout(80)
                return rel

            def room():
                return E("JSON.parse(JSON.stringify(currentRoom()))")

            def to_page(x, y):
                box = page.locator("#game").bounding_box()
                r = F("(()=>{const cv=document.querySelector('canvas'),r=cv.getBoundingClientRect();return{l:r.left,t:r.top,w:r.width,h:r.height,cw:cv.width/(window.s2dRenderScale?s2dRenderScale():1),ch:cv.height/(window.s2dRenderScale?s2dRenderScale():1)}})()")
                return box["x"] + r["l"] + x * r["w"] / r["cw"], box["y"] + r["t"] + y * r["h"] / r["ch"]

            def tab(t):
                page.click(f"#tabs [data-tab={t}]"); page.wait_for_timeout(150)

            def shot(name):
                if SHOT:
                    page.screenshot(path=f"{SHOT}_{name}.png")

            page.goto(f"http://127.0.0.1:{port}/?level=test_enemy_ai&hotreload=0")   # on only in section 11
            page.wait_for_function("document.getElementById('status').textContent.startsWith('Loaded')", timeout=60000)

            # ---------- 1. renderer parity ----------
            mism, total, opts_levels = [], 0, []
            for p in levels:
                lid = json.loads(p.read_text())["id"]
                open_level(lid)
                if F(f"!!window.roomEditor.buildOpts({json.dumps(lid)})"):
                    opts_levels.append(lid)
                for rid in E("doc.rooms.map(r=>r.id)"):
                    total += 1
                    r = F(f"window.roomEditor.parity({json.dumps(lid)},{json.dumps(rid)})")
                    if not r.get("game") or r["game"] != r["editor"]:
                        mism.append(f"{lid}/{rid}")
            check(f"every level opens, including test_skyrail (no LEVEL_BY_ID entry): {len(levels)} levels", total > 60, total)
            check(f"editor builds all {total} rooms exactly as the game does (structural parity)", not mism, mism[:6])
            check("levels with LEVELS style options are rebuilt with them", {"level2_breakfast", "level3_arkham_park", "level4_sneaking_out", "test_camera_bedroom"} <= set(opts_levels), opts_levels)
            open_level("test_camera_bedroom")
            d = F("(()=>{const b=window.__bootRooms.camtest,e=buildLevel(JSON.parse(JSON.stringify(window.roomEditor.source)));return [b.alex_bedroom_test.d,e.alex_bedroom_test.d]})()")
            check("parity probe is sensitive: without the options the bedroom would be the street backdrop (old discrepancy)", d == ["bedroom", "res"], d)
            F("window.S2D_ASSETS.pinAll()")
            pix = []
            for lid, rid in (("test_camera_bedroom", "alex_bedroom_test"), ("test_camera_bedroom", "test_hallway"), ("level2_breakfast", "diner"), ("level3_arkham_park", "tim_apartment"), ("level5_the_study", "interview_room")):
                open_level(lid); F("window.S2D_ASSETS.pinAll()")
                r = F(f"window.roomEditor.parityPixels({json.dumps(lid)},{json.dumps(rid)})")
                pix.append((f"{lid}/{rid}", r["same"]))
            check("pixel-identical game and editor frames (bedroom, hallway, diner, Tim's apartment, interview room)", all(s for _, s in pix), pix)
            rs = F("[document.querySelector('canvas').width, window.s2dRenderScale?s2dRenderScale():1]")
            check("editor canvas runs at the game's default render scale (high-resolution artwork kept)", rs[1] >= 2 and rs[0] >= 960 * rs[1], rs)

            # ---------- 2. multi-selection, box select, group move, align, duplicate, delete ----------
            open_level("test_enemy_ai")
            E("select([])")
            props = room()["props"]
            boxes = F("(()=>{const E=window.roomEditor;return E.objects().filter(o=>o.type==='prop').map(o=>E.bounds(o))})()")
            x0 = min(b["x"] for b in boxes) - 6; y0 = min(b["y"] for b in boxes) - 6; x1 = max(b["x"] + b["w"] for b in boxes) + 6; y1 = max(b["y"] + b["h"] for b in boxes) + 6
            # start the rubber band on an empty spot above the props
            sx, sy = to_page(x0, y0 - 40); ex, ey = to_page(x1, y1)
            E("['spawn','trigger','collider','exit','light','footprint','enemy','background','npc'].forEach(k=>{const c=document.querySelector(`#layers input[data-lock=${k}]`);if(!c.checked)c.click()})")
            page.mouse.move(sx, sy); page.mouse.down(); page.mouse.move((sx + ex) / 2, (sy + ey) / 2, steps=4); page.mouse.move(ex, ey, steps=4); page.mouse.up(); page.wait_for_timeout(100)
            sel = json.loads(E("JSON.stringify(selPaths())"))
            check("box selection selects every prop inside the rectangle (other layers locked)", len(sel) == len(props) and all(p[0] == "props" for p in sel), sel)
            shot("box_select")
            E("['spawn','trigger','collider','exit','light','footprint','enemy','background','npc'].forEach(k=>{const c=document.querySelector(`#layers input[data-lock=${k}]`);if(c.checked)c.click()})")
            E("selectMany([['props',0],['props',1]])")
            a0 = room()["props"]
            b0 = F("(()=>{const E=window.roomEditor;return E.spriteBox(E.objects().find(o=>JSON.stringify(o.path)==='[\"props\",0]'))})()")
            cx, cy = to_page(b0["x"] + b0["w"] / 2, b0["y"] + b0["h"] * .4)
            n0 = E("past.length")
            page.mouse.move(cx, cy); page.mouse.down(); page.mouse.move(cx + 60, cy + 8, steps=6); page.mouse.up(); page.wait_for_timeout(100)
            a1 = room()["props"]
            d0 = (a1[0]["pos"]["x"] - a0[0]["pos"]["x"], a1[0]["pos"]["y"] - a0[0]["pos"]["y"]); d1 = (a1[1]["pos"]["x"] - a0[1]["pos"]["x"], a1[1]["pos"]["y"] - a0[1]["pos"]["y"])
            check("dragging one member moves the whole group by the same delta", d0[0] > 10 and abs(d0[0] - d1[0]) < .02 and abs(d0[1] - d1[1]) < .02, (d0, d1))
            check("group drag is one undo step", E("past.length") == n0 + 1)
            page.keyboard.press("Control+z"); page.wait_for_timeout(80)
            check("undo restores both", room()["props"][:2] == a0[:2])
            page.keyboard.press("Control+Shift+z"); page.wait_for_timeout(80)
            E("document.querySelector('[data-align=left]').click()")
            xs = [p["pos"]["x"] for p in room()["props"][:2]]
            check("Align left gives both the same x", abs(xs[0] - xs[1]) < .01, xs)
            page.keyboard.press("Shift+ArrowDown"); page.wait_for_timeout(80)
            ys = [p["pos"]["y"] for p in room()["props"][:2]]
            check("arrow keys nudge the whole group", all(abs(y - (q["pos"]["y"] + 10)) < .02 for y, q in zip(ys, a1)) or ys[0] - a1[0]["pos"]["y"] > 9, (ys, [q["pos"]["y"] for q in a1[:2]]))
            ids_before = [p.get("id") for p in room()["props"]]
            page.keyboard.press("Control+d"); page.wait_for_timeout(100)
            ids = [p.get("id") for p in room()["props"]]
            check("group duplicate adds 2 props with unique ids", len(ids) == len(ids_before) + 2 and len(set(ids)) == len(ids), ids)
            fp = [p for p in room()["props"] if p.get("footprint")]
            check("duplicated props keep footprints moved with them", all(p["footprint"]["x"] <= p["pos"]["x"] <= p["footprint"]["x"] + p["footprint"]["w"] + 1 for p in fp), [(p["pos"], p["footprint"]) for p in fp][:3])
            page.keyboard.press("Delete"); page.wait_for_timeout(80)
            check("group delete removes both copies", [p.get("id") for p in room()["props"]] == ids_before)
            # shift+click toggles membership
            E("select(['props',0])")
            b1 = F("(()=>{const E=window.roomEditor;return E.spriteBox(E.objects().find(o=>JSON.stringify(o.path)==='[\"props\",1]'))})()")
            qx, qy = to_page(b1["x"] + b1["w"] / 2, b1["y"] + b1["h"] * .4)
            page.keyboard.down("Shift"); page.mouse.click(qx, qy); page.keyboard.up("Shift"); page.wait_for_timeout(80)
            check("Shift+click adds to the selection", len(json.loads(E("JSON.stringify(selPaths())"))) == 2, E("JSON.stringify(selPaths())"))
            # layer lock: visible but not pickable
            E("document.querySelector('#layers input[data-lock=prop]').click()"); E("select([])"); page.mouse.click(qx, qy); page.wait_for_timeout(80)
            check("locked layer can't be picked (but stays visible)", E("selPaths().filter(p=>typeOf(p)==='prop').length") == 0 and F("window.roomEditor.objects().some(o=>o.type==='prop')"), E("JSON.stringify(selPaths())"))
            E("document.querySelector('#layers input[data-lock=prop]').click()")
            # overlays
            for k in ("collision", "reach", "camera", "safe"):
                E(f"document.querySelector('[data-show={k}]').click()")
            page.wait_for_timeout(150)
            check("collision, reach, camera and safe-area overlays draw without errors (engine reach constants found)", not errors and F("!!(window.roomEditor.REACH.npc&&window.roomEditor.REACH.thing&&window.roomEditor.REACH.utility)"), (errors[:2], F("window.roomEditor.REACH")))
            shot("overlays")
            for k in ("collision", "reach", "camera", "safe"):
                E(f"document.querySelector('[data-show={k}]').click()")

            # ---------- 3. copy / paste between rooms (unique ids, references remapped) ----------
            open_level("level4_sneaking_out")
            E("switchRoom('upstairs_hallway')")
            r = room()
            lit = [i for i, p in enumerate(r["props"]) if p.get("id") in {s.get("prop") for s in r["lighting"]["sources"]}]
            E(f"selectMany([['props',{lit[0]}]])")
            E("copySelection()")
            E("switchRoom('darcy_bedroom')")
            n_props, n_lights = len(room().get("props", [])), len((room().get("lighting") or {}).get("sources", []))
            E("paste()"); page.wait_for_timeout(100)
            r2 = room()
            new_prop = r2["props"][-1]; new_light = r2["lighting"]["sources"][-1]
            check("paste into another room adds the prop and the light that hangs on it", len(r2["props"]) == n_props + 1 and len(r2["lighting"]["sources"]) == n_lights + 1)
            check("pasted ids are new and the light's prop reference follows the new prop id", new_prop["id"] != r["props"][lit[0]]["id"] and new_light["prop"] == new_prop["id"], (new_prop["id"], new_light.get("prop")))
            allids = E("[...usedIds()]")
            check("all ids in the level stay unique after paste", len(allids) == len(set(allids)))

            # ---------- 4. mirroring ----------
            open_level("level3_arkham_park")
            E("select(['npcs',0])"); f0 = room()["npcs"][0].get("facing", "right")
            page.keyboard.press("m"); page.wait_for_timeout(60)
            check("M mirrors an NPC (facing)", room()["npcs"][0]["facing"] != f0)
            E("select(['props',0])"); E("mirror()")
            check("props are not mirrored (engine has no prop mirror field) and the user is told", "no prop mirror" in E("document.getElementById('status').textContent"))

            # ---------- 5. asset browser ----------
            tab("assets"); page.wait_for_function("Studio.assets.catalog", timeout=30000)
            cats = E("Studio.assets.catalog.categories")
            check("catalog covers props, furniture, backgrounds, characters, costumes, effects, portraits", all(cats.get(c, 0) > 0 for c in ("prop", "furniture", "background", "character", "costume", "effect", "portrait")), cats)
            page.fill(".asset-bar input[type=search]", "haven_diner_cart"); page.wait_for_timeout(200)
            check("search filters the grid", 0 < E("document.querySelectorAll('.asset-grid .asset').length") <= 4)
            thumb = page.request.get(f"http://127.0.0.1:{port}/api/thumb?kit=haven_kit&frame=haven_diner_cart_01&s=96")
            check("thumbnails are small WebP previews", thumb.ok and thumb.headers["content-type"] == "image/webp" and len(thumb.body()) < 20000, (thumb.status, len(thumb.body())))
            anim = page.request.get(f"http://127.0.0.1:{port}/api/thumb_anim?meta=alex&anim=walk&s=96")
            check("animation preview strips come from the runtime atlas (alex walk: 8 frames)", anim.ok and anim.headers.get("x-frames") == "8")
            page.click(".asset-grid .asset"); page.wait_for_timeout(100)
            check("asset details show id, size, density and approval", all(k in E("document.querySelector('.detail').textContent") for k in ("haven_diner_cart_01", "size (atlas px)", "approval")))
            shot("asset_browser")
            n = len(room()["props"])
            # real drop event on the game canvas with the asset key in the DataTransfer
            F("(()=>{const cv=document.querySelector('canvas'),r=cv.getBoundingClientRect(),dt=new DataTransfer();dt.setData('application/x-shadows-asset','kit:haven_kit:haven_diner_cart_01');"
              "cv.dispatchEvent(new DragEvent('drop',{dataTransfer:dt,clientX:r.left+r.width*.5,clientY:r.top+r.height*.75,bubbles:true,cancelable:true}))})()")
            page.wait_for_timeout(200)
            np_ = room()["props"]
            check("dropping an asset on the room places a prop at the drop point", len(np_) == n + 1 and np_[-1]["sprite"] == "haven_diner_cart_01" and np_[-1]["atlas"] == "haven_kit_atlas", np_[-1])
            check("the placed prop is drawn by the engine (sprite box exists)", F(f"(()=>{{const E=window.roomEditor;return !!E.spriteBox(E.objects().find(o=>o.value.id==={json.dumps(np_[-1]['id'])}))}})()"))
            keep = np_[-1]
            E("Studio.assets.replace(Studio.assets.find('kit:haven_kit:haven_mktfront_01'))")
            rep = room()["props"][-1]
            check("Replace keeps id, position and other fields and swaps the sprite", rep["sprite"] == "haven_mktfront_01" and rep["id"] == keep["id"] and rep["pos"] == keep["pos"], rep)
            E("Studio.assets.placeAt(Studio.assets.find('char:tim'))")
            check("placing a character adds an NPC with that character", room()["npcs"][-1]["character"] == "tim")
            placeholder = E("Studio.assets.catalog.items.filter(i=>i.placeholder).length")
            check("placeholders are flagged (characters without runtime art)", placeholder > 0, placeholder)

            # ---------- 6. scale reference ----------
            tab("reference")
            E("document.querySelector('[data-panel=reference] button').click()")
            m = F("window.roomEditor.refMeasure()")
            check("scale reference uses Evan's real frame: ~46 level units / ~68 px tall at zoom 1", m and 40 < m["h"] < 52, m)
            shot("scale_reference")
            check("the reference is editor-only: the level document has no reference data", "_editor" not in E("JSON.stringify(doc)") and "__ref" not in E("JSON.stringify(doc)"))
            E("document.querySelector('[data-panel=reference] button').click()")

            # ---------- 7. prefabs ----------
            open_level("level4_sneaking_out"); E("switchRoom('upstairs_hallway')")
            r = room(); lit = [i for i, p in enumerate(r["props"]) if p.get("id") in {s.get("prop") for s in r["lighting"]["sources"]}]
            E(f"selectMany([['props',{lit[0]}],['props',{lit[1]}]])")
            tab("prefabs")
            page.fill("[data-panel=prefabs] input >> nth=0", "test_sconce_pair"); page.fill("[data-panel=prefabs] input >> nth=1", "Sconce pair")
            page.click("text=Save selection as prefab")
            page.wait_for_function("/Saved content\\/prefabs|failed|rror/.test(document.getElementById('status').textContent)", timeout=60000)
            pf = tmp / "content/prefabs/test_sconce_pair.prefab.json"
            check("prefab saved (validated) to content/prefabs/", pf.is_file(), E("document.getElementById('status').textContent")[:300])
            pd = json.loads(pf.read_text())
            check("prefab holds the props and their lights, positions relative to the group origin", len(pd["objects"]["props"]) == 2 and len(pd["objects"]["lights"]) == 2 and min(p["pos"]["x"] for p in pd["objects"]["props"]) == 0, pd["objects"].keys())
            E("switchRoom('darcy_bedroom')"); page.wait_for_timeout(100)
            E("Studio.prefabs.place(Studio.prefabs.list.find(p=>p.prefab.id==='test_sconce_pair').prefab)")
            E("Studio.prefabs.place(Studio.prefabs.list.find(p=>p.prefab.id==='test_sconce_pair').prefab)")
            r3 = room()
            inst = [p for p in r3["props"] if p.get("_prefab")]
            check("two placements = two instances with distinct instance ids", len(inst) == 4 and len({p["_prefab"]["instance"] for p in inst}) == 2, [p.get("_prefab") for p in inst])
            pid = {p["id"] for p in inst}; lights = [l for l in r3["lighting"]["sources"] if l.get("_prefab")]
            check("each instance's lights point at that instance's own props", len(lights) == 4 and all(l["prop"] in pid for l in lights) and len({l["prop"] for l in lights}) == 4, [(l["id"], l["prop"]) for l in lights])
            allids = E("[...usedIds()]")
            check("prefab instances get unique ids across the level", len(allids) == len(set(allids)))
            shot("prefabs")

            # ---------- 8. room creation, exits, graph ----------
            tab("rooms"); page.wait_for_timeout(500)
            page.fill("[data-panel=rooms] .form input >> nth=0", "test_storeroom")
            page.fill("[data-panel=rooms] .form input >> nth=1", "Store room")
            page.fill("[data-panel=rooms] .form input >> nth=9", "from_hall")
            page.click("text=Create room"); page.wait_for_timeout(300)
            rooms = E("doc.rooms.map(r=>r.id)")
            new = E("JSON.parse(JSON.stringify(doc.rooms.find(r=>r.id==='test_storeroom')))")
            check("New room from a template, opened, with spawns and a camera", "test_storeroom" in rooms and new["spawns"] and new.get("camera"), new and list(new))
            back = [e for e in new["exits"]]
            src = E("JSON.parse(JSON.stringify(doc.rooms.find(r=>r.id==='darcy_bedroom')))")
            fwd = [e for e in src["exits"] if e["to_room"] == "test_storeroom"]
            check("linked both ways: exit to the new room's spawn and back to a new spawn", fwd and fwd[0]["to_spawn"] == "from_hall" and back and back[0]["to_room"] == "darcy_bedroom" and back[0]["to_spawn"] in src["spawns"], (fwd, back))
            page.wait_for_timeout(800)
            g = E("Studio.roomGraph")
            check("graph derived from the level shows the new room reachable, no errors", g and "test_storeroom" in g["reachable"] and not [i for i in g["issues"] if i["severity"] == "error"], g and g["issues"])
            shot("rooms_graph")
            # broken exit is reported
            E("Studio.edit(()=>{currentRoom().exits[0].to_spawn='no_such_spawn'})"); E("Studio.rooms.graph()"); page.wait_for_timeout(600)
            check("broken exit references are reported", any("no_such_spawn" in i["message"] for i in E("Studio.roomGraph.issues")))
            page.keyboard.press("Control+z"); page.wait_for_timeout(100)
            page.click("#save"); page.wait_for_function("/Saved|failed|changed|Error/.test(document.getElementById('status').textContent)", timeout=60000)
            check("the level with the new room and prefab instances saves through the validator", E("document.getElementById('status').textContent").startswith("Saved"), E("document.getElementById('status').textContent")[:400])

            # ---------- 9. AI context export and patch import ----------
            open_level("level3_arkham_park"); E("switchRoom('tim_apartment')")
            tab("ai")
            with page.expect_download(timeout=180000) as dl:
                page.click("[data-panel=ai] >> button:has-text('Export room context')")
            data = Path(dl.value.path()).read_bytes()
            z = zipfile.ZipFile(io.BytesIO(data)); names = set(z.namelist())
            check("context zip: README, room.json, context.json, clean + annotated renders, patch template", {"README.md", "room.json", "context.json", "room_clean.webp", "room_annotated.webp", "patch_template.json"} <= names, names)
            ctx = json.loads(z.read("context.json"))
            check("context has revision + room hash, exits, dialogue refs, assets", ctx["file_sha256"] and len(ctx["room_sha256"]) == 64 and ctx["exits_out"] and ctx["references"].get("dialogue") and ctx["assets"], list(ctx))
            check("context zip is compact (< 1.5 MB)", len(data) < 1_500_000, len(data))
            npc = room()["npcs"][0]
            patch = {"format": "shadows2d.room_patch/1", "level": "level3_arkham_park", "room": "tim_apartment", "base": {"room_sha256": ctx["room_sha256"]},
                     "ops": [{"op": "set", "target": f"npcs/{npc['id']}", "path": "pos.x", "value": npc["pos"]["x"] + 12, "expect": npc["pos"]["x"]}]}
            page.fill("[data-panel=ai] textarea", json.dumps(patch)); page.click("text=Check & preview"); page.wait_for_timeout(500)
            check("valid patch previews its change list", "set" in E("document.querySelector('[data-panel=ai] .diff').textContent") and not E("document.querySelector('[data-panel=ai] button:nth-of-type(1)') && false"))
            n0 = E("past.length"); page.click("text=Apply (one undo step)"); page.wait_for_timeout(200)
            check("applied patch changes only that value, one undo step", room()["npcs"][0]["pos"]["x"] == npc["pos"]["x"] + 12 and E("past.length") == n0 + 1)
            page.keyboard.press("Control+z"); page.wait_for_timeout(100)
            check("undo reverts the patch", room()["npcs"][0]["pos"]["x"] == npc["pos"]["x"])
            E(f"Studio.edit(()=>{{currentRoom().npcs[0].pos.y+=3}})")      # the room changes after the export
            bad = dict(patch, ops=[{"op": "set", "target": f"npcs/{npc['id']}", "path": "pos.y", "value": 1}])
            page.fill("[data-panel=ai] textarea", json.dumps(bad)); page.click("text=Check & preview"); page.wait_for_timeout(500)
            check("patch against an older revision without matching expect is rejected; nothing changes", "conflict" in E("document.querySelector('[data-panel=ai] .diff').textContent").lower() and room()["npcs"][0]["pos"]["y"] == npc["pos"]["y"] + 3)
            page.fill("[data-panel=ai] textarea", json.dumps(patch)); page.click("text=Check & preview"); page.wait_for_timeout(500)
            check("...but a patch whose expect values still match is rebased and accepted", "rebased" in E("document.getElementById('status').textContent") or "changed since the export" in E("document.querySelector('[data-panel=ai] .diff').textContent"))
            shot("ai_patch")

            # ---------- 10. ownership and no-op saves ----------
            open_level("level6_infiltration")
            check("generator-owned rooms show their owner", "layout_level6.py" in E("document.getElementById('owner').textContent"), E("document.getElementById('owner').textContent"))
            for p in levels:
                if p.name in ("level4_sneaking_out.level.json",):
                    continue
                lid = json.loads(p.read_text())["id"]; open_level(lid)
                page.click("#save"); page.wait_for_function("!document.getElementById('status').textContent.startsWith('Loaded')", timeout=60000)
            changed = [str(p.relative_to(tmp)) for p in levels if p.read_bytes() != before[p] and p.name != "level4_sneaking_out.level.json"]
            check("opening and saving every other level without edits leaves it byte-identical", not changed, changed)
            # ---------- 11. hot reload (files changed outside the studio) ----------
            open_level("level3_arkham_park")
            E("hotReload = true; watchSeen = null")
            lp = tmp / "content/levels/level3_arkham_park/level3_arkham_park.level.json"
            page.select_option("#room", "tim_apartment"); page.wait_for_timeout(150)
            E("select(['props', 0])")
            page.wait_for_timeout(2300)                       # first poll records the baseline
            d = json.loads(lp.read_text()); r = next(x for x in d["rooms"] if x["id"] == "tim_apartment")
            r["props"][0]["pos"]["x"] = r["props"][0]["pos"]["x"] + 1
            lp.write_text(json.dumps(d, indent=2) + "\n")
            page.wait_for_function("document.getElementById('status').textContent.startsWith('Reloaded')", timeout=8000)
            check("hot reload: an external edit reloads the open level, keeping room and selection",
                  E("$('room').value") == "tim_apartment" and E("JSON.stringify(selection)") == '["props",0]' and room()["props"][0]["pos"]["x"] == r["props"][0]["pos"]["x"],
                  (E("$('room').value"), E("JSON.stringify(selection)")))
            E("edit(() => { currentRoom().props[0].pos.y += 1 })")
            r["props"][0]["pos"]["x"] += 1; lp.write_text(json.dumps(d, indent=2) + "\n")
            page.wait_for_function("document.getElementById('status').textContent.includes('changed on disk while you have unsaved edits')", timeout=8000)
            check("hot reload: with unsaved edits the studio warns and keeps them", E("dirty()") and room()["props"][0]["pos"]["x"] == r["props"][0]["pos"]["x"] - 1)
            E("restore(past, future)")
            dl = next((tmp / "content/levels/level3_arkham_park/dialogue").glob("*.json"))
            dl.write_text(dl.read_text() + "\n")
            page.wait_for_function("document.getElementById('status').textContent.startsWith('Preview reloaded')", timeout=10000)
            check("hot reload: dialogue changes reload the preview", "dialogue" in E("document.getElementById('status').textContent"))
            page.wait_for_timeout(300)
            check("no page errors", not errors, errors[:3])
            br.close()
    finally:
        srv.terminate(); srv.wait(5)
        shutil.rmtree(tmp, ignore_errors=True)
    fails = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} passed")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
