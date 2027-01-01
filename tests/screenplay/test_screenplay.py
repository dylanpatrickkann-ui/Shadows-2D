#!/usr/bin/env python3
"""tools/screenplay.py and tools/roomkit.py: text in, ordinary masters out; nothing overwritten by accident. Runs on a throw-away copy of one level."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import cinefx  # noqa: E402
import roomkit  # noqa: E402
import screenplay as sp  # noqa: E402

failed = []


def ok(name, good, got=""):
    print(("ok    " if good else "FAIL  ") + name + ("" if good else f": {str(got)[:300]}"))
    if not good:
        failed.append(name)


def bad(text):
    try:
        for s in sp.parse(text):
            s.files()
    except sp.Bad as e:
        return str(e)
    return None


LEVEL = "act2_alainne_arrival"
PLAY = f'''
=== {LEVEL} / quest act2_av_arrival | A test
flag act2_zz_test | Only here.
step one | First | use av_edge 10 250 40 40 "Look" | cine_a2_zz_one | [{{"set_flag": "act2_zz_test"}}]
step two | Second | other
step three | Third | at av_village | cine_a2_zz_three
=== {LEVEL} / cine_a2_zz_one | 2.99: a test | av_edge | Ch. 0
cast alex=hero rose=npc:av_rose
voice yarth="Yarth"
- place alex 100 280 right; pose alex @accuse; on alex,rose 2.4; (hold 0.1; hold 0.2) & go rose 156 237 v=50
alex: "Don't" -- wait... | Second box.
- {{"parallel": [[{{"strokes": {{"at": {{"x": 1, "y": 250}}, "lines": "star"}}}}]]}}; lash alex 140 280
yarth~: Few.
- hold 0.4
end [{{"checkpoint": true}}]
release 100 280 left
=== {LEVEL} / cine_a2_zz_three | 2.99: silent | av_village
cast alex=hero
- hold 1
'''


def main():
    tmp = Path(tempfile.mkdtemp())
    for d in (f"content/levels/{LEVEL}", "content/quests"):
        shutil.copytree(ROOT / d, tmp / d)
    shutil.copy(ROOT / "content/flags.json", tmp / "content/flags.json")
    lf = tmp / f"content/levels/{LEVEL}/{LEVEL}.level.json"
    old = json.loads(lf.read_text(encoding="utf-8"))
    old["rooms"][0]["triggers"] += [{"id": "left_over", "if": {"all": [{"objective": {"quest": "act2_av_arrival", "id": "long_gone", "done": False}}]}, "effects": []}]
    lf.write_text(json.dumps(old, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    # places that are not steps of the quest (the forest's animals and talk): writing the scene must leave every one of them
    others = {t["id"] for r in old["rooms"] for t in r.get("triggers", []) if '"objective": {' not in json.dumps(t.get("if")) and t["id"] != "arrival"}
    before = {f: f.read_text(encoding="utf-8") for f in (tmp / "content").rglob("*.json")}
    sp.ROOT, real = tmp, sp.ROOT
    try:
        play = tmp / "t.play"
        play.write_text(PLAY, encoding="utf-8")
        import registry
        sp._T = registry.runtime_tables()
        sp._P = {"alex", "rose"}
        done, kept = sp.write(play)
        base = tmp / "content/levels" / LEVEL
        C = json.loads((base / "cinematics/cine_a2_zz_one.cinematic.json").read_text(encoding="utf-8"))
        D = json.loads((base / "dialogue/a2d_zz_one.dialogue.json").read_text(encoding="utf-8"))
        ok("writes a dialogue and a cinematic", not kept and C["dialogue"] == D["id"] == "a2d_zz_one", (done, kept))
        ok("the opening, the cue and the close go where they belong", len(C["intro"]) == 4 and list(C["cues"]) == ["n02"] and C["outro"] == [{"hold": .4}], C)
        ok("typesets", D["nodes"]["n01"]["lines"] == ["“Don’t” — wait…", "Second box."], D["nodes"]["n01"])
        ok("thoughts and voices", D["speakers"]["yarth_mind"] == {"name": "Yarth", "portrait": False, "voice": "mind"}, D["speakers"])
        ok("turns a drawing that looks to the left", C["poses"]["alex_accuse"]["mirror"] is True, C["poses"])
        lanes = C["intro"][-1]["parallel"]
        ok("lanes; somebody else walks at the speed asked for, from where the room has them", len(lanes) == 2 and lanes[1][2]["move"]["t"] == 2.0 and lanes[1][2]["move"]["face"] == "left", lanes)
        ok("a drawing named deep inside a step becomes lines", isinstance(C["cues"]["n02"][0]["parallel"][0][0]["strokes"]["lines"], list), C["cues"])
        ok("reports its objective and shows the next as the goal", C["end"][:2] == [{"quest": {"quest": "act2_av_arrival", "objective": "one"}}, {"objective": "Second."}] and C["end"][-1] == {"checkpoint": True}, C["end"])
        L = json.loads((base / f"{LEVEL}.level.json").read_text(encoding="utf-8"))
        R = {r["id"]: r for r in L["rooms"]}
        T = {t["id"]: t for r in L["rooms"] for t in r.get("triggers", [])}
        ok("places start the scenes, in order", T["one"]["label"] == "Look" and T["one"]["effects"][0] == {"set_flag": "act2_zz_test"} and {"objective": {"quest": "act2_av_arrival", "id": "two", "done": True}} in T["three"]["if"]["all"], T)
        ok("the old steps' places are gone, the arrival stays", set(T) == {"arrival", "one", "three"} | others, (sorted(T), sorted(others)))
        Q = json.loads((tmp / "content/quests/act2_av_arrival.quest.json").read_text(encoding="utf-8"))
        old = json.loads(before[tmp / "content/quests/act2_av_arrival.quest.json"])
        ok("rewards and what follows are left alone", all(Q[k] == old[k] for k in ("rewards", "on_complete", "start", "id")) and [s["objectives"][0]["id"] for s in Q["stages"]] == ["one", "two", "three"], Q)
        F = (tmp / "content/flags.json").read_text(encoding="utf-8")
        ok("declares its flag and keeps the file's layout", "act2_zz_test" in F and F.count("\n") - before[tmp / "content/flags.json"].count("\n") == 5, F.count("\n"))
        f = base / "dialogue/a2d_zz_one.dialogue.json"
        f.write_text(f.read_text(encoding="utf-8").replace("Few.", "Edited in the Studio."), encoding="utf-8")
        ok("an edited scene is not overwritten", sp.write(play)[1] == [f] and "Edited" in f.read_text(encoding="utf-8"))
        ok("unless asked", sp.write(play, force=True)[0] == [f] and "Few." in f.read_text(encoding="utf-8"))
        text = sp.show("cine_a2_zz_one")
        ok("shows an existing scene as text", "yarth~: Few." in text and "hold 0.4" in text, text)
        ok("finds what nothing starts any more", "cine_a2_av_arrival_carry.cinematic.json" in {q.name for q in sp.orphans(LEVEL)} and "cine_a2_zz_one.cinematic.json" not in {q.name for q in sp.orphans(LEVEL)})
        words, was = (base / "dialogue/a2d_zz_one.dialogue.json").read_text(encoding="utf-8"), json.loads((base / "cinematics/cine_a2_zz_one.cinematic.json").read_text(encoding="utf-8"))
        play.write_text(f"=== {LEVEL} / restage cine_a2_zz_one\n- place alex 100 250 right; hold 1\n> {next(iter(json.loads(words)['nodes'].values()))['lines'][0][:6]}\n- hold 2\n", encoding="utf-8")
        sp.write(play)
        now = json.loads((base / "cinematics/cine_a2_zz_one.cinematic.json").read_text(encoding="utf-8"))
        ok("a restage block changes the staging, never a word or the end", now["intro"][-1] == {"hold": 1} and now["outro"] == [{"hold": 2}] and now["cues"] == {} and now["end"] == was["end"]
           and (base / "dialogue/a2d_zz_one.dialogue.json").read_text(encoding="utf-8") == words, now)
        head = f"=== {LEVEL} / cine_a2_zz_x | t | av_edge\ncast alex=hero\n"
        said = base / "dialogue/a2d_zz_one.dialogue.json"
        D = json.loads(said.read_text(encoding="utf-8"))
        D["nodes"]["n02"] |= {"choices": [{"text": "Yes", "next": "@end", "effects": [{"checkpoint": True}]}, {"text": "No", "next": "@end"}]}
        said.write_text(json.dumps(D, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        play.write_text(f'''=== {LEVEL} / talk a2d_zz_one
draft
[n02]
rose: One. | Two.
alex: Three.
? *Sure.*
? *No way.*
=== {LEVEL} / words act2_av_arrival | New title
completed It's done.
''', encoding="utf-8")
        for _ in range(2):                 # twice: nothing piles up
            sp.write(play)
        D = json.loads(said.read_text(encoding="utf-8"))
        ok("a talk block changes words, not what they do", D["nodes"]["n02"] == {"speaker": "rose", "lines": ["One.", "Two."], "next": "n02_1"} and [c["text"] for c in D["nodes"]["n02_1"]["choices"]] == ["*Sure.*", "*No way.*"]
           and D["nodes"]["n02_1"]["choices"][0]["effects"] == [{"checkpoint": True}] and "n02_2" not in D["nodes"] and D["notes"] == sp.DRAFT, D)
        Q2 = json.loads((tmp / "content/quests/act2_av_arrival.quest.json").read_text(encoding="utf-8"))
        ok("a words block changes the title and the journal only", Q2["title"] == "New title" and Q2["journal"]["completed"] == "It’s done." and Q2["stages"] == Q["stages"], Q2)
        play.write_text(f"=== {LEVEL} / barks\nnobody_here: Hello.\n", encoding="utf-8")
        try:
            sp.write(play)
            e = ""
        except sp.Bad as x:
            e = str(x)
        ok("a bark for nothing is an error", "nobody_here" in e, e)
        for name, t, want in [("an unknown drawing", head + "- pose alex @nope\n", "no drawing"), ("somebody not on stage", head + "- hide bob\n", "not in the cast"), ("a stranger's line", head + "bob: Hi.\n", "neither in the cast"),
                              ("a direction it does not know", head + "- dance alex\n", "cannot read"), ("a missing level", "=== nowhere / cine_x | t | r\n- hold 1\n", "no level")]:
            e = bad(t)
            ok(f"says what is wrong: {name}", e and want in e, e)
    finally:
        sp.ROOT = real
        shutil.rmtree(tmp)
    out = []
    spec = cinefx.vocab()["steps"]["strokes"] if hasattr(cinefx, "vocab") else json.loads((ROOT / "engine/shared/cine_vocabulary.json").read_text(encoding="utf-8"))["steps"]["strokes"]
    cinefx._params_ok("strokes", {"at": {"x": 1, "y": 1}, "lines": "web"}, spec, "t", "p", out)
    ok("the validator refuses a drawing that is only a name", any(f["code"] == "bad_param" for f in out), out)
    room = {"id": "zz", "size": {"w": 600, "h": 360}, "camera": {"mode": "follow", "zoom": 1}, "props": [{"id": "zz_bg_old"}, {"id": "story"}], "npcs": [1], "triggers": [2]}
    roomkit.dress(room, "timber", ["imp_set_bed@100,220,4*1.5!"], ["300,214,70,190,.5,#ffffff"], "#555555")
    again = json.dumps(roomkit.dress(json.loads(json.dumps(room)), "timber", ["imp_set_bed@100,220,4*1.5!"], ["300,214,70,190,.5,#ffffff"], "#555555"))
    P = {p["id"]: p for p in room["props"]}
    ok("dressing replaces scenery and keeps the story", "zz_bg_old" not in P and "story" in P and room["npcs"] == [1] and P["zz_set_0"] == {"id": "zz_set_0", "sprite": "imp_set_bed", "pos": {"x": 100, "y": 220}, "solid": False, "elev": 4.0, "scale": 1.5, "flip_x": True}, P.get("zz_set_0"))
    ok("dressing twice changes nothing", again == json.dumps(room))
    print("OK" if not failed else "FAILED: " + ", ".join(failed))
    return bool(failed)


if __name__ == "__main__":
    sys.exit(main())
