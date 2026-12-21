"""End-to-end test of the Studio Cinematic Director (headless Chromium, temporary repo copy).

    python tools/room_editor/test_director_e2e.py
    EDITOR_SCREENSHOT=/tmp/dir python tools/room_editor/test_director_e2e.py   # also writes screenshots

Phase 5 acceptance tests 2 (the timeline saves valid cinematic data), 3 (Studio and game playback agree: the same
compiler output runs on the same engine runtime), 15 (preview never mutates saved state) and 16 (patches with a stale
revision are rejected), plus the editing tools: clips, drag/resize, undo/redo, copy/paste, markers, staging drag,
dialogue inspector, Workbench hand-off, deterministic scrubbing, context export, atomic revision-checked saves.
"""
import io
import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
import zipfile
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "tools"))
from test_editor_e2e import check, free_port, stage, RESULTS  # noqa: E402

SHOT = os.environ.get("EDITOR_SCREENSHOT")


def strip_preview(o):
    """The preview compile adds '@seg<i>' markers (playhead mapping); everything else must equal the build's output."""
    if isinstance(o, dict):
        if list(o) == ["parallel"]:
            lanes = [strip_preview(l) for l in o["parallel"]]
            lanes = [l for l in lanes if l]
            return lanes[0] if len(lanes) == 1 else {"parallel": lanes}
        return {k: strip_preview(v) for k, v in o.items()}
    if isinstance(o, list):
        out = []
        for x in o:
            if isinstance(x, dict) and list(x) == ["marker"] and str(x["marker"]).startswith("@seg"):
                continue
            y = strip_preview(x)
            if isinstance(x, dict) and list(x) == ["parallel"] and isinstance(y, list):
                out += y
            else:
                out.append(y)
        # drop the leading waits of a lane that only held markers
        return [] if all(isinstance(x, dict) and list(x) == ["wait"] for x in out) and out else out
    return o


def main():
    from playwright.sync_api import sync_playwright
    tmp = stage()
    (tmp / "ai_context").symlink_to(ROOT / "ai_context", target_is_directory=True)
    port = free_port()
    srv = subprocess.Popen([sys.executable, str(tmp / "tools/room_editor/server.py"), "--port", str(port)], stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    try:
        for _ in range(100):
            try:
                socket.create_connection(("127.0.0.1", port), timeout=0.2).close(); break
            except OSError:
                time.sleep(0.1)
        base = f"http://127.0.0.1:{port}"
        L = json.loads(urllib.request.urlopen(base + "/api/cine/list").read())
        check("list endpoint returns every cinematic, the vocabulary, templates and staging",
              {"prologue_rooftop_sit", "steamworks_skyrail", "steamworks_station"} <= {c["id"] for c in L["cinematics"]} and L["vocabulary"]["format"] == "shadows2d.cine_vocabulary/1"
              and "approach_and_hold" in L["templates"] and "face_to_face" in L["staging"])
        check("the Director is served the engine's own vocabulary (byte-identical)", urllib.request.urlopen(base + "/shared/cine_vocabulary.json").read() == (ROOT / "engine/shared/cine_vocabulary.json").read_bytes())
        try:
            urllib.request.urlopen(urllib.request.Request(base + "/api/cine/list", headers={"Host": "evil.example"}))
            check("rejects non-local Host", False)
        except urllib.error.HTTPError as e:
            check("rejects non-local Host", e.code == 403)
        try:
            urllib.request.urlopen(urllib.request.Request(base + "/api/cine/save", data=b"{}", headers={"Content-Type": "application/json"}))
            check("writes need the editor session token", False)
        except urllib.error.HTTPError as e:
            check("writes need the editor session token", e.code == 403)
        with sync_playwright() as pw:
            br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox"])
            page = br.new_page(viewport={"width": 1600, "height": 1100})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e) + " @ " + str(getattr(e, "stack", ""))[:600]))
            page.on("dialog", lambda d: d.accept())
            page.goto(base + "/")
            page.wait_for_function("window.Studio && Studio.cinematics && Studio.cinematics.ready === true && Studio.doc", timeout=90000)
            page.click("#tabs button[data-tab=cinematics]")
            E = lambda js: page.evaluate(js)
            A = lambda js: page.evaluate(f"(async () => {{ {js} }})()")

            # ---- 3. Studio and game agree: the Director previews exactly what the build injects
            import cinefx
            build = cinefx.runtime_cinematics(cinefx.Ctx().cinematics)
            mism = []
            for cid in ("prologue_rooftop_sit", "steamworks_skyrail", "steamworks_station", "diner_booth_plate"):
                r = A(f"return await Studio.post('/api/cine/compile', {{id: '{cid}', document: (await Studio.api('/api/cine/get?id={cid}')).document}})")
                if strip_preview(r["compiled"]) != json.loads(json.dumps(build[cid])):
                    mism.append(cid)
            check("3. preview data = the build's compiled data (same compiler)", not mism, mism)
            A("await Studio.cinematics.open('prologue_rooftop_sit')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.compiled && Studio.doc.id === 'prologue_party'", timeout=60000)
            check("opening a cinematic stages its level and room in the live preview", E("Studio.doc.id") == "prologue_party" and E("document.getElementById('room').value") == "2,-1")
            check("schedule: walk is variable-length, the seat sync is a barrier", E("Studio.cinematics.cur.schedule.alex_walk.variable") and E("Studio.cinematics.cur.schedule.seated.sync") == "barrier")
            page.wait_for_function("Studio.bridge() && Studio.bridge().stage && Studio.bridge().stage.markers.alex_seat", timeout=30000)
            check("staging overlay shows the seat marker and Alex's path", E("Object.keys(Studio.bridge().stage.markers).includes('alex_seat') && Studio.bridge().stage.paths.length >= 1"))
            flags0 = E("JSON.stringify(Studio.bridge().peek('[S.flags,S.marks,S.inv,S.seen]'))")
            r = A("return await Studio.cinematics.seek('two_shot')")
            g = E("Studio.bridge().peek('({x:p.x/K,y:p.y/K,pose:S.cine&&S.cine.actors.alex.pose,zoom:camShot&&camShot.zoom})')")
            check("3. scrubbing the rooftop to its marker seats Alex exactly on the approved spot (engine runtime)",
                  r["ok"] and abs(g["x"] - 485.113636) < 0.01 and abs(g["y"] - 28.636363636363637) < 0.01 and g["pose"] == "alex_seated", g)
            r2 = A("return await Studio.cinematics.seek('two_shot')")
            check("scrubbing is deterministic", abs(r2["clock"] - r["clock"]) < 1e-9, [r["clock"], r2["clock"]])
            A("await Studio.cinematics.seek(2.2)"); page.wait_for_timeout(100)
            check("timeline playhead maps the runtime clock back to timeline time", abs(E("Studio.cinematics.view.playhead") - 2.2) < 0.05, E("Studio.cinematics.view.playhead"))
            c0 = E("Studio.bridge().cineState().clock"); A("Studio.cinematics.frame(5)")
            st = E("Studio.bridge().cineState()")
            check("frame stepping advances the runtime by exact frames", st["running"] and abs(st["clock"] - c0 - 5 / 60) < 1e-6, [c0, st["clock"]])
            A("await Studio.cinematics.play(false)"); page.wait_for_timeout(800)
            st = E("Studio.bridge().cineState()")
            check("play runs the engine's cinematic in preview; dialogue waits for input (or autoplay)", st["running"] or st["marks"], st)
            A("Studio.cinematics.stop()")
            flags1 = E("JSON.stringify(Studio.bridge().peek('[S.flags,S.marks,S.inv,S.seen]'))")
            check("15. preview, seek and stop leave flags, marks, inventory and once-records untouched", flags0 == flags1, [flags0, flags1])

            # ---- editing: clips, drag/resize, undo/redo, copy/paste, markers, dialogue inspector
            # The Skyrail scene only times its opening since 2026-12-10 (dialogue cues carry the rest). Timeline editing is tested
            # on the staged copy with a longer pair track, so restaging the real scene cannot break these checks.
            sky = tmp / "content/levels/level1_errand/cinematics/steamworks_skyrail.cinematic.json"
            J = json.loads(sky.read_text(encoding="utf-8"))
            next(t for t in J["timeline"]["tracks"] if t["id"] == "pair")["clips"] = [
                {"id": i, "at": at, "dur": dur, "step": {"pose": {"actor": "pair", "pose": p}}} for i, at, dur, p in (
                    ("p_quiet", 0, 5.8, "quiet_hangover"), ("p_explains", 5.8, 2.6, "chuck_explains"), ("p_headache", 8.4, 2.2, "evan_headache"),
                    ("p_responds", 10.6, 2.4, "evan_responds"), ("p_withdraws", 13.0, 2.2, "evan_withdraws"), ("p_silence", 15.2, 1.6, "shared_silence"))]
            sky.write_text(json.dumps(J, indent=1), encoding="utf-8")
            A("await Studio.cinematics.open('steamworks_skyrail')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.id === 'steamworks_skyrail' && Studio.doc.id === 'level1_errand'", timeout=60000)
            n0 = E("Studio.cinematics.cur.doc.timeline.tracks.flatMap(t => t.clips).length")
            cid = E("Studio.cinematics.addClip('camera', 'shake', 20)")
            check("add a clip from the vocabulary at a time", cid and E(f"!!Studio.cinematics.cur.doc.timeline.tracks.find(t => t.id === 'camera').clips.find(c => c.id === '{cid}')"))
            E("Studio.cinematics.select('p_explains')")
            page.locator("[data-param=pose]").select_option("evan_responds")
            check("inspector edits step parameters (pose list from the cinematic)", E("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].step.pose.pose") == "evan_responds")
            E("Studio.cinematics.view.scroll = 5; Studio.cinematics.select('p_explains')")   # the narrow panel shows ~6 s: scroll to the clip
            page.locator("canvas.timeline").scroll_into_view_if_needed(); page.wait_for_timeout(100)
            box = page.locator("canvas.timeline").bounding_box()
            z = E("Studio.cinematics.view.zoom"); sc = E("Studio.cinematics.view.scroll")
            row = E("Studio.cinematics.cur.doc.timeline.tracks.filter(t => !Studio.cinematics.view.hidden[t.id]).findIndex(t => t.id === 'pair')")
            x = box["x"] + 78 + (5.8 - sc) * z + 4; y = box["y"] + 18 + row * 22 + 11
            page.mouse.move(x, y); page.mouse.down(); page.mouse.move(x + z * 0.5, y, steps=4); page.mouse.up()
            check("drag-and-drop moves a clip in time (snapped to 0.05 s)", abs(E("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].at") - 6.3) < 1e-6, E("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].at"))
            E("Studio.cinematics.undo()")
            check("undo restores the previous time", E("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].at") == 5.8)
            E("Studio.cinematics.redo()")
            check("redo re-applies it", abs(E("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].at") - 6.3) < 1e-6)
            E("Studio.cinematics.select('p_quiet'); Studio.cinematics.copyClip(); Studio.cinematics.view.playhead = 3; Studio.cinematics.pasteClip()")
            check("copy and paste a clip (new id, at the playhead)", E("Studio.cinematics.cur.doc.timeline.tracks[2].clips.some(c => c.id === 'p_quiet_2' && c.at === 3)"))
            E("Studio.cinematics.deleteClip()")
            check("delete a clip", E("Studio.cinematics.cur.doc.timeline.tracks.flatMap(t => t.clips).length") == n0 + 1)
            A("await Studio.cinematics.compile()")
            check("timeline markers survive editing; schedule recompiled through the server", "push_in" in E("Studio.cinematics.cur.doc.timeline.markers") and E("Studio.cinematics.cur.schedule.p_explains.start") == 6.3)

            # ---- 2. save valid data (atomic, revision-checked), then the master validates
            r = A("return await Studio.cinematics.save()")
            saved = json.loads((tmp / "content/levels/level1_errand/cinematics/steamworks_skyrail.cinematic.json").read_text())
            check("2. Studio timeline saves valid cinematic data (validated by the compiler before the atomic write)",
                  "revision" in r and saved["timeline"]["tracks"][2]["clips"][1]["at"] == 6.3 and not [f for f in r["findings"] if f["severity"] == "error"], r)
            (tmp / "content/levels/level1_errand/cinematics/steamworks_skyrail.cinematic.json").write_text(json.dumps({**saved, "title": "changed on disk"}, indent=1))
            r = A("Studio.cinematics.view.zoom = Studio.cinematics.view.zoom; Studio.cinematics.cur.doc.title = 'mine'; return await Studio.cinematics.save()")
            check("a save over a file changed on disk is refused (revision conflict)", "error" in r and "changed on disk" in r["error"], r)
            bad = A("Studio.cinematics.cur.doc.timeline.tracks[2].clips[1].step.pose.actor = 'ghost'; return await Studio.cinematics.save()")
            check("an invalid timeline is never saved", "error" in bad and "missing_actor" in bad["error"], bad)

            # ---- 16. patches: stale revision rejected; fresh patch previewed, applied as one undo step
            A("await Studio.cinematics.open('steamworks_skyrail')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.doc.title === 'changed on disk'")
            stale = A("return await Studio.cinematics.applyPatch({format: 'shadows2d.cinematic_patch/1', cinematic: 'steamworks_skyrail', base_revision: '0'.repeat(64), ops: [{op: 'set_clip', clip: 'p_headache', set: {at: 9}}]})")
            check("16. a patch made against another revision is rejected", "error" in stale and "revision" in stale["error"], stale)
            rev = E("Studio.cinematics.cur.revision")
            ok = A(f"return await Studio.cinematics.applyPatch({{format: 'shadows2d.cinematic_patch/1', cinematic: 'steamworks_skyrail', base_revision: '{rev}', ops: [{{op: 'set_params', clip: 'push_in', params: {{zoom: 4}}}}]}})")
            check("a current patch is previewed, applied to the draft (not saved) and undoable", ok.get("ok") and E("Studio.cinematics.cur.doc.timeline.tracks[1].clips[1].step.shot.zoom") == 4 and E("Studio.cinematics.dirty()"))
            E("Studio.cinematics.undo()")
            check("undo reverts the whole patch", E("Studio.cinematics.cur.doc.timeline.tracks[1].clips[1].step.shot.zoom") == 3)

            # ---- staging: drag a marker in the room; dialogue inspector; Workbench hand-off; new cinematic; conversion
            # Phase 6D regression: a hot-reload poll still in flight when the Director switches level must not be read as a
            # change of the new level (it reloaded the preview and dropped the staging overlay: the Phase 6B CI failure).
            # Let the earlier on-disk edit's legitimate reload settle, then slow /api/changes down as a loaded server would.
            page.wait_for_timeout(4500)
            page.wait_for_function("!Studio.previewReloading", timeout=60000)
            E("""(() => { const f = window.__realFetch = window.fetch; window.__reloads = 0; window.__inflight = 0;
              document.getElementById('game').addEventListener('load', () => window.__reloads++);
              window.fetch = (u, o) => String(u).startsWith('/api/changes') ? (window.__inflight++, new Promise(r => setTimeout(r, 1500)).then(() => f(u, o)).finally(() => window.__inflight--)) : f(u, o); })()""")
            page.wait_for_function("window.__inflight > 0", timeout=10000)
            A("await Studio.cinematics.open('prologue_rooftop_sit')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.id === 'prologue_rooftop_sit' && Studio.doc.id === 'prologue_party'", timeout=60000)
            page.wait_for_timeout(5000)
            check("hot reload: a poll in flight during a level switch does not reload the preview (staging kept)", E("window.__reloads") == 0, E("window.__reloads"))
            E("window.fetch = window.__realFetch")
            page.wait_for_function("!Studio.previewReloading && Studio.bridge() && Studio.bridge().stage && Studio.bridge().stage.markers.alex_seat", timeout=30000)
            page.locator("#game").scroll_into_view_if_needed(); page.wait_for_timeout(200)
            gb = page.locator("#game").bounding_box()
            s = E("(() => { const b = Studio.bridge(), m = b.stage.markers.alex_seat, s = b.screen(m.x, m.y - (m.h || 0)), c = b.peek('cv').getBoundingClientRect(); return {x: s.x * c.width / b.peek('LW()') + c.left, y: s.y * c.height / b.peek('LH()') + c.top}; })()")
            page.mouse.move(gb["x"] + s["x"], gb["y"] + s["y"]); page.mouse.down(); page.mouse.move(gb["x"] + s["x"] + 40, gb["y"] + s["y"], steps=5); page.mouse.up()
            page.wait_for_timeout(300)
            mx = E("Studio.cinematics.cur.doc.markers.alex_seat.x")
            check("staging: dragging the seat marker in the live room moves it (one undo step)", mx > 486, mx)
            E("Studio.cinematics.undo()")
            check("staging drag is undoable", abs(E("Studio.cinematics.cur.doc.markers.alex_seat.x") - 485.113636) < 1e-6)
            cid = E("Studio.cinematics.addClip('camera', 'focus', 3)")
            check("camera clip targets the cinematic's actors", E(f"Studio.cinematics.cur.doc.timeline.tracks[1].clips.find(c => c.id === '{cid}').step.focus.actor") in ("alex", "evan"))
            E("Studio.cinematics.undo()")
            A("Studio.cinematics.cur.doc.dialogue = 'prologue_rooftop_evan'")
            did = E("Studio.cinematics.addClip('sync', 'dialogue', 3)") or E("(() => { Studio.cinematics.cur.doc.timeline.tracks.push({id: 'talk', kind: 'dialogue', clips: []}); return Studio.cinematics.addClip('talk', 'dialogue', 3); })()")
            page.wait_for_timeout(200)
            check("dialogue-node inspector lists the node's lines and choices", "Evan" in page.inner_text("#panels section[data-panel=cinematics]") or "What're you drawing" in page.inner_text("#panels section[data-panel=cinematics]"))
            E("Studio.cinematics.undo(); Studio.cinematics.undo()")
            E("Studio.cinematics.select('alex_walk')")
            check("Workbench hand-off: an action clip opens the Animation Workbench on the engine resolution",
                  A("const W = Studio.animation; await new Promise(r => { const t = setInterval(() => { if (W.ready) { clearInterval(t); r(); } }, 50); }); return W.show('alex', 'pick_up') && document.querySelector('#tabs button[data-tab=animation]').classList.contains('on')"))
            page.click("#tabs button[data-tab=cinematics]")
            n = A("await Studio.post('/api/cine/new', {level: 'prologue_party', id: 't5_new_scene', room: '2,-1', title: 'test'}); return (await Studio.api('/api/cine/get?id=t5_new_scene')).document")
            check("new timeline cinematic created from the Director (validated skeleton)", n["timeline"]["tracks"][0]["kind"] == "camera" and (tmp / "content/levels/prologue_party/cinematics/t5_new_scene.cinematic.json").exists())
            A("await Studio.cinematics.open('diner_booth_plate')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.id === 'diner_booth_plate'", timeout=60000)
            check("steps-format cinematics open read-only in the timeline (no forced conversion)", E("!Studio.cinematics.cur.doc.timeline"))
            A("await Studio.cinematics.open('steamworks_station')")
            page.wait_for_function("Studio.cinematics.cur && Studio.cinematics.cur.id === 'steamworks_station'", timeout=60000)
            size = A("return await Studio.cinematics.exportContext()")
            check("AI context package exported (compact zip with a staging screenshot)", isinstance(size, (int, float)) and 2000 < size < 2_000_000, size)
            z = urllib.request.urlopen(urllib.request.Request(base + "/api/cine/context", data=json.dumps({"id": "steamworks_station"}).encode(), method="POST",
                                                              headers={"Content-Type": "application/json", "Origin": base, "X-Editor-Token": E("Studio.token")})).read()
            names = zipfile.ZipFile(io.BytesIO(z)).namelist()
            check("context package lists room, actors, vocabulary, validation and a patch template", {"room.json", "actors.json", "vocabulary.json", "validation.json", "patch_template.json"} <= set(names), names)
            if SHOT:
                Path(SHOT).mkdir(parents=True, exist_ok=True)
                A("await Studio.cinematics.open('steamworks_skyrail')"); page.wait_for_timeout(1500)
                E("Studio.cinematics.select('push_in')"); page.wait_for_timeout(300)
                page.screenshot(path=str(Path(SHOT) / "director_skyrail.png"))
                A("await Studio.cinematics.open('prologue_rooftop_sit')"); page.wait_for_timeout(1500)
                E("Studio.cinematics.select('alex_sit')"); page.wait_for_timeout(300)
                page.screenshot(path=str(Path(SHOT) / "director_rooftop_staging.png"))
                A("await Studio.cinematics.seek('two_shot')"); page.wait_for_timeout(300)
                page.locator("#game").screenshot(path=str(Path(SHOT) / "director_rooftop_two_shot.png"))
            check("no page errors", not errors, errors)
            br.close()
    finally:
        srv.terminate()
    fails = [n for n, ok in RESULTS if not ok]
    print(f"\n{len(RESULTS) - len(fails)}/{len(RESULTS)} passed")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
