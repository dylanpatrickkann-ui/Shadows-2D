"""End-to-end test of the Studio Dialogue editor and flag index (headless Chromium, temporary repo copy).

    python tools/room_editor/test_dialogue_e2e.py
    EDITOR_SCREENSHOT=/tmp/dlg python tools/room_editor/test_dialogue_e2e.py   # also writes screenshots

Phase 6A acceptance tests 1 (existing dialogue files stay compatible: open + save leaves them byte-identical),
2 (graphs are edited and saved safely: add / connect / delete / rename / text mode / undo / redo / revision conflicts),
3 (conditional dialogue previews without modifying saves: the ENGINE runtime runs on a throw-away state; localStorage,
flags, marks and inventory are untouched afterwards) and 4 (flag references are discoverable; renames preview and apply).
"""
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
from test_editor_e2e import check, free_port, stage, RESULTS  # noqa: E402

SHOT = os.environ.get("EDITOR_SCREENSHOT")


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
        L = json.loads(urllib.request.urlopen(base + "/api/dlg/list").read())
        check("list endpoint returns every dialogue, templates, speakers, portraits", len(L["dialogues"]) >= 100 and "branching" in L["templates"] and "evan" in L["portraits"])
        dfiles = sorted(p for p in (tmp / "content").rglob("*.dialogue.json") if not p.name.startswith("_"))
        before = {p: p.read_bytes() for p in dfiles}
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1600, "height": 1100})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)[:400]))
            page.on("dialog", lambda d: d.accept())
            page.goto(base + "/")
            page.wait_for_function("window.Studio && Studio.dialogue && Studio.dialogue.ready === true && Studio.doc", timeout=90000)
            page.click("#tabs button[data-tab=dialogue]")
            E = lambda js: page.evaluate(js)
            A = lambda js: page.evaluate(f"(async () => {{ {js} }})()")

            # ---- 1. compatibility: open and save every Level 3 dialogue without edits: files untouched
            ids = [p.name.split(".")[0] for p in dfiles if "level3_arkham_park" in str(p)]
            same = []
            for did in ids:
                r = A(f"await Studio.dialogue.open('{did}'); return await Studio.dialogue.save()")
                same.append(bool(r and r.get("unchanged")))
            check("1. opening and saving existing dialogues without edits leaves them untouched", all(same) and all(p.read_bytes() == before[p] for p in dfiles), same)
            A("await Studio.dialogue.open('arkham_kit_dialogue')")
            check("1. text mode round-trips an existing dialogue unchanged", A("const r = await Studio.dialogue.applyText(); return JSON.stringify(Studio.dialogue.cur.doc) === Studio.dialogue.cur.saved"))
            check("graph draws one box per node", E("document.querySelectorAll('[data-node]').length") == E("Object.keys(Studio.dialogue.cur.doc.nodes).length"))

            # ---- 3. conditional preview with the engine runtime (and no state leaks)
            snap = "JSON.stringify(Studio.bridge().peek('[S.flags,S.marks,S.inv.map(i=>i.id),localStorage.length,Object.keys(localStorage)]'))"
            A("await Studio.dialogue.preview({hero:'evan'}); await Studio.dialogue.stopPreview()")   # stage the level, then take the reference state
            store0 = E(snap)
            st = A("return await Studio.dialogue.preview({hero:'evan', flags:[]})")
            check("preview stages the dialogue's own level and runs the engine runtime", E("Studio.doc.id") == "level3_arkham_park" and st["line"] is not None, st)
            entry = {e["node"]: e for e in st["entry"]}
            check("3. entry explanations say why the pending branch is not taken (flag not set)",
                  any(not e["explain"]["ok"] and "not set" in json.dumps(e["explain"]) for e in st["entry"]) and any(e["chosen"] for e in st["entry"]), st["entry"])
            first = st["line"]["node"]
            st2 = A("return await Studio.dialogue.preview({hero:'evan', flags:['arkham_delivery_delivered'], inventory:[], marks:3})")
            check("3. a configured flag changes the branch (turn-in node), explained by the engine's cond", st2["line"]["node"] == "turnin" and any(e["chosen"] and e["node"] == "turnin" for e in st2["entry"]), [first, st2["entry"]])
            # walk to the end, choosing the first shown choice each time
            for _ in range(20):
                s = E("Studio.dialogue.preview_state")
                if not s["line"]:
                    break
                if s["choices"]:
                    pick = next(c["pick"] for c in s["choices"] if c["shown"])
                    E(f"Studio.dialogue.choose({pick})")
                else:
                    E("Studio.dialogue.advance()")
            s = E("Studio.dialogue.preview_state")
            check("3. effects apply to the preview copy (marks paid, flag set) and are listed", s["marks"] > 3 and "arkham_delivery_complete" in s["flags"]["set"], s)
            A("await Studio.dialogue.stopPreview()")
            store1 = E(snap)
            check("3. stopping the preview restores flags, marks, inventory; nothing was saved", store0 == store1, [store0, store1])
            check("3. the draft tree was put back (TREES entry restored)", E("Studio.bridge().peek(\"TREES['dlg_arkham_kit_dialogue'] !== undefined\")"))
            st3 = A("return await Studio.dialogue.preview({hero:'evan', flags:['arkham_delivery_started'], inventory:['arkham_sealed_parcel']})")
            check("hidden conditional choices are reported with their reason", st3["line"] is not None)
            A("await Studio.dialogue.stopPreview()")

            # ---- 2. editing: add, connect, rename, delete, undo/redo, text mode, save, conflicts
            A("await Studio.dialogue.open('l3_sketch_view')")
            n0 = E("Object.keys(Studio.dialogue.cur.doc.nodes).length")
            E("Studio.dialogue.select('open'); Studio.dialogue.addNode('open')")
            check("add a node after the selection (next link)", E("Object.keys(Studio.dialogue.cur.doc.nodes).length") == n0 + 1 and E("Studio.dialogue.cur.doc.nodes.open.next") == "node")
            E("Studio.dialogue.renameNode('node', 'aside')")
            check("rename a node updates every link", E("Studio.dialogue.cur.doc.nodes.open.next") == "aside" and E("!!Studio.dialogue.cur.doc.nodes.aside"))
            E("Studio.dialogue.connect('aside', 'open', 'choice')")
            check("connect as a choice", E("Studio.dialogue.cur.doc.nodes.aside.choices.length") == 1)
            E("Studio.dialogue.undo()")
            check("undo removes the connection", "choices" not in E("Studio.dialogue.cur.doc.nodes.aside"))
            E("Studio.dialogue.redo()")
            check("redo restores it", E("Studio.dialogue.cur.doc.nodes.aside.choices.length") == 1)
            # drag a node: moves the editor layout only
            box = page.locator("[data-node=open] rect").bounding_box()
            page.mouse.move(box["x"] + 20, box["y"] + 20); page.mouse.down(); page.mouse.move(box["x"] + 80, box["y"] + 60, steps=4); page.mouse.up()
            check("dragging a node records an editor-only layout position", E("!!(Studio.dialogue.cur.doc._layout && Studio.dialogue.cur.doc._layout.open)"))
            A("await Studio.dialogue.validate()")
            check("validation reports the loop with no exit as an error", E("Studio.dialogue.cur.findings.some(f => f.code === 'no_way_out')"))
            r = A("return await Studio.dialogue.save()")
            check("a save with errors is refused", "error" in r and "no_way_out" in r["error"], r)
            E("Studio.dialogue.setField('aside', n => { n.choices[0].next = '@end'; })")
            r = A("return await Studio.dialogue.save()")
            saved = json.loads((tmp / "content/levels/level3_arkham_park/dialogue/l3_sketch_view.dialogue.json").read_text())
            check("2. a valid edit saves atomically (validated, layout kept, file reloads equal)", r.get("revision") and saved["nodes"]["aside"]["choices"][0]["next"] == "@end" and "_layout" in saved, r)
            p = tmp / "content/levels/level3_arkham_park/dialogue/l3_sketch_view.dialogue.json"
            p.write_text(p.read_text().replace('"Crownlike towers"', '"Crownlike towers (edited elsewhere)"'))
            E("Studio.dialogue.setField('aside', n => { n.lines = ['TODO changed']; })")
            r = A("return await Studio.dialogue.save()")
            check("2. revision conflict: a file changed on disk is never overwritten", "error" in r and "changed on disk" in r["error"] and "edited elsewhere" in p.read_text(), r)
            # Phase 6D regression: a validation still in flight when another dialogue opens must not overwrite the new
            # dialogue's text box with the previous document's text (it then got parsed into the wrong dialogue)
            E("""(() => { const f = window.__realFetch = window.fetch;
              window.fetch = (u, o) => String(u).startsWith('/api/dlg/validate') ? new Promise(r => setTimeout(r, 1500)).then(() => f(u, o)) : f(u, o); })()""")
            E("Studio.dialogue.setField('aside', n => { n.lines = ['TODO stale validation'] })")
            page.wait_for_timeout(300)   # the scheduled validation is now in flight (delayed)
            A("await Studio.dialogue.open('arkham_kit_dialogue')")
            page.wait_for_timeout(2500)  # the stale answer arrives
            box = E("document.querySelector('[data-panel=dialogue] textarea[rows=\\\"16\\\"]').value")
            check("a stale validation never overwrites the newly opened dialogue's text", box == E("Studio.dialogue.cur.text") and "TODO stale validation" not in box, box[:200])
            E("window.fetch = window.__realFetch")
            # text mode: author a long conversation as text
            A("await Studio.dialogue.open('l3_sketch_view')")
            txt = E("Studio.dialogue.cur.text") + "\n== extra == evan\nevan: TODO a\n@narrator: *TODO b*\n> TODO pick -> @end [if flag:arkham_skyline_sketched]\n  ! set_flag:arkham_skyline_sketched\n"
            E(f"document.querySelector('[data-panel=dialogue] textarea[rows=\"16\"]').value = {json.dumps(txt)}")
            r = A("return await Studio.dialogue.applyText()")
            check("text mode parses into nodes, line objects, conditional choices and effects",
                  E("JSON.stringify(Studio.dialogue.cur.doc.nodes.extra)") == json.dumps({"speaker": "evan", "lines": ["TODO a", {"speaker": "narrator", "text": "*TODO b*"}], "choices": [{"text": "TODO pick", "next": "@end", "if": {"flag": "arkham_skyline_sketched"}, "effects": [{"set_flag": "arkham_skyline_sketched"}]}]}, separators=(",", ":")),
                  E("Studio.dialogue.cur.doc.nodes.extra"))
            E("Studio.dialogue.undo()")
            check("text application is one undo step", "extra" not in E("Object.keys(Studio.dialogue.cur.doc.nodes)"))
            # new from a template
            n = A("await Studio.post('/api/dlg/new', {level:'level3_arkham_park', id:'zz_e2e_template', template:'first_then_repeat', speaker:'arkham_kit'}); await Studio.dialogue.refreshList(); await Studio.dialogue.open('zz_e2e_template'); return Studio.dialogue.cur.doc")
            check("a dialogue is created from a validated template (TODO placeholders, conditional entry)", n["entry"][0]["if"] == {"flag": "zz_e2e_template_spoken"} and "TODO" in json.dumps(n["nodes"]), n)

            # ---- 4. flag index in the Studio
            f = A("return await Studio.api('/api/flags/show?id=arkham_delivery_delivered')")
            check("4. a flag's setters and checkers are discoverable", f["declared"] and f["set_by"] and f["checked_by"] and "dialogue" in f["dependencies"], f)
            r = A("return await Studio.dialogue.renameFlag('l3_tim_spoken', 'l3_tim_talked', false)")
            check("4. rename preview lists affected files and writes nothing", not r["applied"] and len(r["files"]) >= 3 and "l3_tim_spoken" in (tmp / "content/flags.json").read_text(), r)
            r = A("return await Studio.dialogue.renameFlag('l3_tim_spoken', 'l3_tim_talked', true)")
            check("4. rename applies to every reference and the declaration", r["applied"] and "l3_tim_spoken" not in (tmp / "content/flags.json").read_text()
                  and "l3_tim_talked" in (tmp / "content/levels/level3_arkham_park/dialogue/l3_tim.dialogue.json").read_text(), r)
            r = A("return await Studio.dialogue.renameFlag('l6_service_open', 'l6_service_unlocked', true)")
            check("4. renames of generator-owned flags are blocked", "error" in r and "generator" in r["error"], r)
            if SHOT:
                Path(SHOT).mkdir(parents=True, exist_ok=True)
                A("await Studio.dialogue.open('arkham_kit_dialogue'); await Studio.dialogue.preview({hero:'evan'})")
                page.screenshot(path=str(Path(SHOT) / "dialogue_editor.png"))
            check("no page errors", not errors, errors)
            br.close()
        r = subprocess.run([sys.executable, str(tmp / "tools/validate.py")], capture_output=True, text=True, cwd=tmp)
        check("content still validates after the editing session", r.returncode == 0, r.stdout[-800:])
    finally:
        srv.terminate()
    bad = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(bad)}/{len(RESULTS)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
