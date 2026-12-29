"""End-to-end test of the desktop room editor in headless Chromium.

Runs the real server against a temporary copy of the repository (art is linked, never written), opens the editor UI and
drives it with the mouse and keyboard: open/save round trips for every level, select by sprite, drag, resize, scale,
draw order, add/duplicate/delete, undo/redo and a validated save.

    python tools/room_editor/test_editor_e2e.py        (needs Playwright + Chromium, like tests/regression/harness.py)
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
RESULTS = []


def check(name, ok, got=None):
    RESULTS.append((name, bool(ok)))
    print(("PASS  " if ok else "FAIL  ") + name + ("" if ok else f"   got: {got!r}"[:400]), flush=True)


def stage():
    tmp = Path(tempfile.mkdtemp(prefix="room-editor-e2e-"))
    for d in ("tools", "content"):
        shutil.copytree(ROOT / d, tmp / d, ignore=shutil.ignore_patterns("__pycache__"))
    (tmp / "engine/prototype").mkdir(parents=True)
    shutil.copy(ROOT / "engine/prototype/index.code.html", tmp / "engine/prototype/index.code.html")
    shutil.copytree(ROOT / "audio", tmp / "audio")
    shutil.copytree(ROOT / "engine/shared", tmp / "engine/shared")   # modules the build inlines (/*@include ...*/)
    for d in ("art", "design", "build"):
        if (ROOT / d).exists():
            (tmp / d).symlink_to(ROOT / d, target_is_directory=True)
    return tmp


def free_port():
    s = socket.socket(); s.bind(("127.0.0.1", 0)); port = s.getsockname()[1]; s.close(); return port


def main():
    from playwright.sync_api import sync_playwright
    tmp = stage(); port = free_port()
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
            page = br.new_page(viewport={"width": 1600, "height": 1000})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.on("dialog", lambda d: d.accept())
            page.goto(f"http://127.0.0.1:{port}/?level=test_enemy_ai&hotreload=0")   # hot reload is covered by test_studio_e2e.py
            page.wait_for_function("document.getElementById('status').textContent.startsWith('Loaded')", timeout=60000)
            game = page.frame_locator("#game")
            frame = page.frames[1]
            E = lambda js: page.evaluate(js)
            F = lambda js: frame.evaluate(js)

            def to_page(x, y):
                box = page.locator("#game").bounding_box()
                r = F("(()=>{const cv=document.querySelector('canvas'),r=cv.getBoundingClientRect();return{l:r.left,t:r.top,w:r.width,h:r.height,cw:cv.width/(window.s2dRenderScale?s2dRenderScale():1),ch:cv.height/(window.s2dRenderScale?s2dRenderScale():1)}})()")
                return box["x"] + r["l"] + x * r["w"] / r["cw"], box["y"] + r["t"] + y * r["h"] / r["ch"]

            def doc_room():
                return E("JSON.parse(JSON.stringify(doc.rooms.find(r=>r.id===document.getElementById('room').value)))")

            def settle():
                page.wait_for_timeout(60)

            # 1. Open + save without edits leaves every level file byte-identical.
            opts = E("[...document.getElementById('level').options].map(o=>o.value)")
            for rel in opts:
                page.select_option("#level", rel)
                page.wait_for_function(f"document.getElementById('status').textContent.startsWith('Loaded {rel}')", timeout=60000)
                page.click("#save")
                page.wait_for_function("!document.getElementById('status').textContent.startsWith('Loaded')", timeout=60000)
                status = E("document.getElementById('status').textContent")
                if "Nothing to save" not in status:
                    check(f"no-op save leaves {rel} untouched", False, status)
            changed = [str(p.relative_to(tmp)) for p in levels if p.read_bytes() != before[p]]
            check(f"open + save without edits: all {len(opts)} levels byte-identical on disk", not changed and len(opts) == len(levels), changed)

            # 2. Select a prop by clicking its sprite (not its anchor).
            rel = "content/levels/test_enemy_ai/test_enemy_ai.level.json"
            page.select_option("#level", rel)
            page.wait_for_function(f"document.getElementById('status').textContent.startsWith('Loaded {rel}')", timeout=60000)
            settle()
            b = F("(()=>{const E=window.roomEditor,o=E.objects().find(o=>o.type==='prop'&&o.value.id==='yard_crates_a');return E.spriteBox(o)})()")
            check("prop sprite bounds come from the engine's built prop", b and b["w"] > 10 and b["h"] > 10, b)
            cx, cy = to_page(b["x"] + b["w"] / 2, b["y"] + b["h"] * 0.35)
            page.mouse.click(cx, cy); settle()
            check("click on a prop sprite selects it", E("JSON.stringify(selection)") == '["props",0]', E("JSON.stringify(selection)"))

            # 3. Drag it: position and footprint move together, one undo step, undo/redo restore exactly.
            r0 = doc_room(); p0 = r0["props"][0]
            page.mouse.move(cx, cy); page.mouse.down()
            for i in range(1, 9):
                page.mouse.move(cx + i * 10, cy + i * 3); page.wait_for_timeout(15)
            page.mouse.up(); settle()
            p1 = doc_room()["props"][0]
            dx, dy = p1["pos"]["x"] - p0["pos"]["x"], p1["pos"]["y"] - p0["pos"]["y"]
            check("drag moves the prop", dx > 20 and dy > 3, (dx, dy))
            check("its footprint moves by the same amount",
                  abs((p1["footprint"]["x"] - p0["footprint"]["x"]) - dx) < 0.02 and abs((p1["footprint"]["y"] - p0["footprint"]["y"]) - dy) < 0.02, p1["footprint"])
            check("one drag = one undo step", E("past.length") == 1, E("past.length"))
            page.keyboard.press("Control+z"); settle()
            check("undo restores the prop exactly", doc_room()["props"][0] == p0, doc_room()["props"][0])
            page.keyboard.press("Control+Shift+z"); settle()
            check("redo reapplies the drag", doc_room()["props"][0] == p1)
            check("a click without movement adds no undo step", (page.mouse.click(cx + 80, cy + 24), settle(), E("past.length"))[2] == 1, E("past.length"))

            # 4. Resize a trigger with its handle.
            page.keyboard.press("Escape"); settle()
            E("select(['triggers',1])"); settle()
            t0 = doc_room()["triggers"][1]["area"]
            h = F("window.roomEditor.handles(window.roomEditor.objects().find(o=>JSON.stringify(o.path)==='[\"triggers\",1]').rect).se")
            hx, hy = to_page(*h)
            page.mouse.move(hx, hy); page.mouse.down(); page.mouse.move(hx + 30, hy + 15, steps=5); page.mouse.up(); settle()
            t1 = doc_room()["triggers"][1]["area"]
            check("dragging the SE handle grows the trigger", t1["w"] > t0["w"] + 10 and t1["h"] > t0["h"] + 3 and t1["x"] == t0["x"] and t1["y"] == t0["y"], (t0, t1))
            check("resize shows Width/Height fields", E("[...document.querySelectorAll('#quick label')].map(l=>l.firstChild.textContent).join(',')").startswith("X,Y (depth),Width,Height"))
            # dragging inside a rectangle moves it
            mid = F("(()=>{const E=window.roomEditor,s=E.rectScreen(E.objects().find(o=>JSON.stringify(o.path)==='[\"triggers\",1]').rect);return[s.x+s.w/2,s.y+s.h/2]})()")
            mx, my = to_page(*mid)
            page.mouse.move(mx, my); page.mouse.down(); page.mouse.move(mx - 40, my, steps=5); page.mouse.up(); settle()
            t2 = doc_room()["triggers"][1]["area"]
            if os.environ.get("EDITOR_SCREENSHOT"):
                page.screenshot(path=os.environ["EDITOR_SCREENSHOT"] + "_trigger.png")
            check("dragging inside a trigger moves it, size kept", t2["x"] < t1["x"] - 10 and t2["w"] == t1["w"], (t1, t2))

            # 5. Collider: resize uses w/d.
            E("document.getElementById('add').value='collider';document.getElementById('add').onchange()"); settle()
            sel = json.loads(E("JSON.stringify(selection)"))
            c0 = doc_room()["colliders"][-1]
            check("Add > Collider creates a selected collider with w/d/h", sel[0] == "colliders" and {"w", "d", "h"} <= set(c0), (sel, c0))
            h = F("window.roomEditor.handles(window.roomEditor.objects().find(o=>o.type==='collider'&&o.value.id===%s).rect).s" % json.dumps(c0["id"]))
            hx, hy = to_page(*h)
            page.mouse.move(hx, hy); page.mouse.down(); page.mouse.move(hx, hy + 20, steps=4); page.mouse.up(); settle()
            c1 = doc_room()["colliders"][-1]
            check("collider S handle changes its depth (d)", c1["d"] > c0["d"] and c1["w"] == c0["w"], (c0, c1))
            page.keyboard.press("Control+d"); settle()
            ids = [c["id"] for c in doc_room()["colliders"]]
            check("Ctrl+D duplicates with a unique id", len(ids) == len(set(ids)) and len(ids) == 2, ids)
            page.keyboard.press("Delete"); settle()
            page.keyboard.press("Escape"); settle(); E("select(['colliders',0])"); page.keyboard.press("Delete"); settle()
            check("Delete removes colliders", "colliders" not in doc_room() or doc_room()["colliders"] == [], doc_room().get("colliders"))

            # 6. Scale with keys (merged into one undo step) and with the field.
            E("select(['props',1])"); n0 = E("past.length")
            for _ in range(3):
                page.keyboard.press("]")
            settle()
            s = doc_room()["props"][1].get("scale")
            check("] scales the prop up (×1.05 per press)", s and abs(s - 1.16) < 0.011, s)
            check("repeated scale presses are one undo step", E("past.length") == n0 + 1, E("past.length") - n0)
            page.keyboard.press("Control+z"); settle()
            check("undo removes the scale again", "scale" not in doc_room()["props"][1], doc_room()["props"][1])

            # 7. Draw order: bring the back crate in front of the other.
            order = F("window.roomEditor.drawOrder().map(o=>JSON.stringify(o.path))")
            back = json.loads(order[0]); E(f"select({json.dumps(back)})")
            b_before = F("(()=>{const E=window.roomEditor;return E.spriteBox(E.objects().find(o=>JSON.stringify(o.path)===%s))})()" % json.dumps(json.dumps(back, separators=(',', ':'))))
            page.keyboard.press("PageUp"); settle()
            order2 = F("window.roomEditor.drawOrder().map(o=>JSON.stringify(o.path))")
            check("Page Up moves a prop one step forward in the engine's paint order", order2.index(json.dumps(back, separators=(',', ':'))) == 1, (order, order2))
            moved = doc_room()[back[0]][back[1]]
            check("...by writing sort_offset (order only), not depth_offset", "sort_offset" in moved and "depth_offset" not in moved, moved)
            b2 = F("(()=>{const E=window.roomEditor;return E.spriteBox(E.objects().find(o=>JSON.stringify(o.path)===%s))})()" % json.dumps(json.dumps(back, separators=(',', ':'))))
            check("...and the art does not move", abs(b2["y"] - b_before["y"]) < 0.5 and abs(b2["x"] - b_before["x"]) < 0.5, (b_before, b2))
            if os.environ.get("EDITOR_SCREENSHOT"):
                page.screenshot(path=os.environ["EDITOR_SCREENSHOT"] + "_prop.png")
            check("draw order panel lists neighbours", E("document.querySelectorAll('#order .order-row').length") >= 2)

            # 8. Alt+click cycles through overlapping objects.
            spawn = F("(()=>{const E=window.roomEditor,o=E.objects().find(o=>o.type==='spawn'&&o.label==='start');return E.screen(o.at.x,o.at.y)})()")
            sx, sy = to_page(spawn["x"], spawn["y"])
            page.mouse.click(sx, sy); settle(); first = E("JSON.stringify(selection)")
            page.keyboard.down("Alt"); page.mouse.click(sx, sy); page.keyboard.up("Alt"); settle(); second = E("JSON.stringify(selection)")
            check("click selects the spawn anchor; Alt+click picks the next object under it", first == '["spawns","start"]' and second != first, (first, second))

            # 9. Layers hide guides and stop picking.
            E("document.querySelector('#layers input[data-layer=spawn]').click()"); settle()
            page.keyboard.press("Escape"); settle(); page.mouse.click(sx, sy); settle()
            check("hidden layer can't be picked", E("JSON.stringify(selection)") != '["spawns","start"]', E("JSON.stringify(selection)"))
            E("document.querySelector('#layers input[data-layer=spawn]').click()")

            # 10. Inspector Apply keeps unknown fields; save writes valid JSON with only the edits.
            E("select(['props',1])")
            v = json.loads(E("document.getElementById('inspector').value")); v["editor_test_unknown"] = {"keep": [1.0, 2]}
            page.fill("#inspector", json.dumps(v)); page.click("#apply"); settle()
            page.click("#save")
            page.wait_for_function("/Saved|failed|changed|Error|must/.test(document.getElementById('status').textContent)", timeout=60000)
            status = E("document.getElementById('status').textContent")
            check("edited level saves through the validator", status.startswith("Saved"), status[:300])
            path = tmp / rel
            new = json.loads(path.read_text()); old = json.loads(before[path])
            check("saved file keeps fields the editor doesn't know", new["rooms"][0]["props"][1]["editor_test_unknown"] == {"keep": [1.0, 2]})
            check("untouched rooms are unchanged", new["rooms"][1] == old["rooms"][1])
            check("saved file keeps the original indentation", path.read_text().startswith('{\n "format"'), path.read_text()[:30])
            check("no unsaved-changes marker after save", E("document.getElementById('dirty').textContent") == "")

            # 11. A float-heavy level: edit one value, every other 1.0-style number survives.
            fl = "content/levels/emera_drone_bay/emera_drone_bay.level.json"
            page.select_option("#level", fl)
            page.wait_for_function(f"document.getElementById('status').textContent.startsWith('Loaded {fl}')", timeout=60000)
            E("select(['spawns',Object.keys(currentRoom().spawns)[0]])"); page.keyboard.press("ArrowRight"); page.keyboard.press("ArrowRight")
            page.click("#save")
            page.wait_for_function("/Saved|failed|changed|Error/.test(document.getElementById('status').textContent)", timeout=60000)
            raw0 = before[tmp / fl].decode().splitlines(); raw1 = (tmp / fl).read_text().splitlines()
            diff = [i for i, (a, c) in enumerate(zip(raw0, raw1)) if a != c]
            check("editing one spawn changes one line of a float-heavy file (90.0 stays 90.0)", len(raw0) == len(raw1) and len(diff) == 1, [(raw0[i], raw1[i]) for i in diff[:4]])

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
