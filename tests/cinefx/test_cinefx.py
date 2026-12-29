"""Cinematic director (tools/cinefx.py): timeline compiler, templates, staging, markers, validation findings, events,
patches, atomic saves, context packages, build integration and the migrated scenes.

Run: python tests/cinefx/test_cinefx.py   (also part of `./shadows test`, suite "cinematic director").
The runtime side (sequential/parallel execution, dialogue waits, ownership, preview, events) runs inside the engine:
tests/regression/cinefx.js (harness label "Cinematic director & events").
"""
import copy
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import cinefx  # noqa: E402

CTX = cinefx.Ctx()
ROOF = {"format": "shadows2d.cinematic/1", "room": "2,-1", "actors": {"alex": {"ref": "hero"}, "evan": {"ref": "npc", "npc": "evan_sit"}}}
ROOF_POSES = CTX.cinematics["prologue_rooftop_sit"]["poses"]


def ctx_with(cid, doc, level="prologue_party"):
    """A context whose cinematic `cid` is `doc` (in-memory; nothing is written)."""
    c = copy.copy(CTX)
    c.cinematics = {**CTX.cinematics, cid: {"id": cid, **doc}}
    c.cine_files = {**CTX.cine_files, cid: (CTX.level_dirs[level] / "cinematics" / f"{cid}.cinematic.json", level)}
    return c


def findings(doc, cid="t_case"):
    c = ctx_with(cid, {**ROOF, **doc})
    return cinefx.check_cinematic(cid, c, [])


def codes(F, sev=None):
    return {f["code"] for f in F if sev is None or f["severity"] == sev}


def clip(cid, at, step, **kw):
    return {"id": cid, "at": at, "step": step, **kw}


class Timeline(unittest.TestCase):
    def comp(self, tracks, **kw):
        out = []
        steps, sched = cinefx.compile_timeline({"tracks": tracks, **kw}, "t", out)
        return steps, sched, out

    def test_tracks_become_parallel_lanes_with_waits(self):
        steps, _, out = self.comp([
            {"id": "cam", "kind": "camera", "clips": [clip("s1", 0, {"shot": {"x": 1, "y": 2}}), clip("s2", 2.5, {"shot": {"x": 3, "y": 4, "move": 1}})]},
            {"id": "a", "kind": "actor", "clips": [clip("p1", 1, {"pose": {"actor": "evan", "pose": "x"}})]}])
        self.assertEqual(out, [])
        self.assertEqual(steps, [{"parallel": [[{"wait": 1.0}, {"pose": {"actor": "evan", "pose": "x"}}],
                                               [{"shot": {"x": 1, "y": 2}}, {"wait": 2.5}, {"shot": {"x": 3, "y": 4, "move": 1}}]]}])

    def test_single_track_is_sequential(self):
        steps, _, _ = self.comp([{"id": "a", "kind": "actor", "clips": [clip("m", 0, {"move": {"actor": "evan", "x": 1, "t": 2}}), clip("p", 2, {"pose": {"actor": "evan", "pose": "x"}})]}])
        self.assertEqual(steps, [{"move": {"actor": "evan", "x": 1, "t": 2}}, {"pose": {"actor": "evan", "pose": "x"}}])

    def test_dialogue_clip_is_a_sync_point_and_until_reverts_after_it(self):
        steps, sched, out = self.comp([
            {"id": "d", "kind": "dialogue", "clips": [clip("talk", 1, {"dialogue": {"node": "a", "until": "b"}}, dur=3)]},
            {"id": "e", "kind": "actor", "clips": [clip("speak", 1, {"pose": {"actor": "evan", "pose": "talking"}}, until="talk"),
                                                    clip("after", 5, {"pose": {"actor": "evan", "pose": "nod"}})]}])
        self.assertEqual(out, [])
        # before the dialogue: wait 1, speaking pose; the dialogue waits for the player; after: revert + 1 s later the nod
        self.assertEqual(steps[0], [{"wait": 1.0}, {"pose": {"actor": "evan", "pose": "talking"}}][0])
        self.assertIn({"dialogue": {"node": "a", "until": "b"}}, steps)
        after = steps[steps.index({"dialogue": {"node": "a", "until": "b"}}) + 1]
        self.assertEqual(after, {"parallel": [[{"wait": 1.0}, {"pose": {"actor": "evan", "pose": "nod"}}], [{"pose": {"actor": "evan", "pose": None}}]]})
        self.assertEqual(sched["speak"]["revert_at"], 4.0)

    def test_clip_inside_a_sync_window_is_an_error(self):
        _, _, out = self.comp([{"id": "d", "kind": "dialogue", "clips": [clip("talk", 1, {"dialogue": {"node": "a"}}, dur=3)]},
                               {"id": "e", "kind": "actor", "clips": [clip("x", 2, {"pose": {"actor": "evan", "pose": "p"}})]}])
        self.assertIn("clip_in_sync_window", codes(out))

    def test_overlap_on_a_track_and_dependency_cycles(self):
        _, _, out = self.comp([{"id": "a", "kind": "actor", "clips": [clip("m", 0, {"move": {"actor": "evan", "x": 1, "t": 2}}), clip("p", 1, {"move": {"actor": "evan", "x": 2, "t": 1}})]}])
        self.assertIn("clip_overlap", codes(out))
        _, _, out = self.comp([{"id": "a", "kind": "actor", "clips": [clip("m", {"after": "p"}, {"wait": 1}), clip("p", {"after": "m"}, {"wait": 1})]}])
        self.assertIn("clip_dependency_cycle", codes(out))

    def test_variable_steps_and_sync_barriers(self):
        steps, sched, out = self.comp([
            {"id": "a", "kind": "actor", "clips": [clip("w", 0, {"walk": {"actor": "alex", "x": 9}}, dur=1), clip("sit", {"after": "w"}, {"move": {"actor": "alex", "x": 10, "t": .5}})]},
            {"id": "s", "kind": "gameplay", "clips": [clip("b", {"after": "sit"}, {"sync": True})]},
            {"id": "e", "kind": "actor", "clips": [clip("ev", {"after": "sit"}, {"pose": {"actor": "evan", "pose": "p"}})]}])
        self.assertEqual(out, [])
        self.assertTrue(sched["w"]["variable"])
        # the move follows the variable walk directly (no wait); evan waits for the barrier, not for a fixed time
        self.assertEqual(steps, [{"walk": {"actor": "alex", "x": 9}}, {"move": {"actor": "alex", "x": 10, "t": .5}}, {"pose": {"actor": "evan", "pose": "p"}}])

    def test_conditional_clips_become_branches_and_markers_are_kept(self):
        steps, _, _ = self.comp([{"id": "a", "kind": "actor", "clips": [clip("p", 0, {"pose": {"actor": "evan", "pose": "p"}}, **{"if": {"flag": "f"}})]}], markers={"m": 0.5})
        self.assertIn({"branch": {"if": {"flag": "f"}, "then": [{"pose": {"actor": "evan", "pose": "p"}}]}}, steps[0]["parallel"][1])
        self.assertEqual(steps[0]["parallel"][0], [{"wait": 0.5}, {"marker": "m"}])

    def test_revert_with_duration(self):
        steps, _, _ = self.comp([{"id": "l", "kind": "lighting", "clips": [clip("lamp", 1, {"light": {"id": "lamp", "on": False}}, dur=2, revert=True)]}])
        self.assertEqual(steps, [{"parallel": [[{"wait": 1.0}, {"light": {"id": "lamp", "on": False}}], [{"wait": 3.0}, {"light": {"id": "lamp", "on": None}}]]}])


class Migrations(unittest.TestCase):
    """Representative scenes: the compiled data reproduces the approved staging."""

    def test_station_template_instance_is_identical(self):
        orig = [{"letterbox": True}, {"pose": {"actor": "pair", "pose": "walk"}}, {"face": {"actor": "pair", "dir": "left"}},
                {"shot": {"x": 320, "y": 300, "h": 120, "zoom": 1}}, {"move": {"actor": "pair", "x": 330, "y": 326, "t": 9.0}},
                {"pose": {"actor": "pair", "pose": "stand"}}, {"hold": 0.8}]
        J, _ = cinefx.compile_cinematic(CTX.cinematics["steamworks_station"], CTX, "s", [])
        self.assertEqual(J["intro"], orig)
        self.assertEqual(J["end"][0], {"set_flag": "stw_station_seen"})

    def test_skyrail_timeline_opens_and_dialogue_cues_carry_the_beats(self):
        # restaged 2026-12-10 (71b7e90): a timed opening, then the player-advanced dialogue poses the pair line by line
        J, info = cinefx.compile_cinematic(CTX.cinematics["steamworks_skyrail"], CTX, "s", [])
        lanes = J["intro"][0]["parallel"]
        times = {}
        for lane in lanes:
            t = 0.0
            for st in lane:
                k, v = cinefx.one(st)
                if k == "wait":
                    t += v
                elif k == "pose":
                    times[v["pose"]] = round(t, 4)
                elif k == "shot":
                    times.setdefault("shots", []).append(round(t, 4))
                    t += v.get("move", 0) if v.get("wait") else 0
        self.assertEqual({k: v for k, v in times.items() if k != "shots"},
                         {"quiet_hangover": 0})
        self.assertEqual(times["shots"], [0, 2.4])
        cued = {st["pose"]["pose"] for steps in J["cues"].values() for st in steps if "pose" in st}
        self.assertEqual(cued, {"chuck_explains", "evan_headache", "evan_responds", "evan_withdraws"})
        self.assertEqual(next(st["pose"]["pose"] for st in J["outro"] if "pose" in st), "shared_silence")
        self.assertEqual(J["end"][0], {"set_flag": "stw_skyrail_seen"})

    def test_rooftop_seat_marker_and_cues_untouched(self):
        src = CTX.cinematics["prologue_rooftop_sit"]
        J, info = cinefx.compile_cinematic(src, CTX, "r", [])
        seat = J["intro"][0]["parallel"][0][1]["move"]
        self.assertEqual((seat["x"], seat["y"], seat["h"], seat["face"], seat["pose"]), (485.113636, 224.0909090909091, 28.636363636363637, "right", "alex_seated"))
        self.assertEqual(J["cues"], src["cues"])
        self.assertNotIn("auto_dialogue", J)   # the conversation still starts from the dialogue's entry rules
        self.assertEqual(info["schedule"]["seated"]["sync"], "barrier")

    def test_legacy_cinematics_pass_through_unchanged(self):
        J, _ = cinefx.compile_cinematic(CTX.cinematics["diner_booth_plate"], CTX, "d", [])
        self.assertIs(J, CTX.cinematics["diner_booth_plate"])

    def test_every_shipped_cinematic_compiles_without_errors(self):
        for cid in CTX.cinematics:
            with self.subTest(cid):
                out = []
                cinefx.compile_cinematic(CTX.cinematics[cid], CTX, cid, out)
                self.assertEqual([f for f in out if f["severity"] == "error"], [])


class Templates(unittest.TestCase):
    SAMPLE = {"actor": "evan", "hero": "alex", "other": "evan", "a": "alex", "b": "evan", "a_character": "alex", "b_character": "evan",
              "supporter": "alex", "supported": "evan", "giver": "evan", "walk_pose": "alex_seated", "stand_pose": "evan_seated",
              "shot_x": 470, "shot_y": 230, "to_x": 480, "to_y": 236, "t": 1, "x": 480, "y": 230, "costume": "alex_tank_top",
              "cue": None, "room": "2,-1", "spawn": None}

    def test_every_template_instantiates_and_validates_in_a_real_room(self):
        for tid, T in CTX.templates.items():
            with self.subTest(tid):
                self.assertEqual(cinefx.check_template(T, tid), [])
                params = {k: self.SAMPLE[k] for k in T["params"] if k in self.SAMPLE and self.SAMPLE[k] is not None}
                if "cue" in T["params"]:
                    params["cue"] = sorted(CTX.cues)[0]
                if "spawn" in T["params"]:
                    params["spawn"] = sorted(CTX.room("prologue_party", "2,-1")["spawns"])[0]
                if "actor" in T["params"] and tid in ("examine_object_scene", "character_awakens", "character_collapses", "change_clothing"):
                    params["actor"] = "alex"
                doc = {**ROOF, "dialogue": "prologue_rooftop_evan", "poses": ROOF_POSES, "template": tid, "params": params, "end": [{"set_flag": "t"}]}
                F = findings(doc)
                errs = [f for f in F if f["severity"] == "error"]
                self.assertEqual(errs, [], tid)

    def test_parameters_are_checked(self):
        F = findings({"template": "approach_and_hold", "params": {"actor": "evan", "bogus": 1}})
        self.assertTrue({"template_param_missing", "template_param_unknown"} <= codes(F))

    def test_templates_never_embed_outcomes_or_text(self):
        bad = {"id": "x", "params": {}, "body": {"intro": [{"effects": [{"set_flag": "secret"}]}, {"dialogue": {"node": "a"}}], "end": [{"give_item": "ichor"}],
                                                 "lines": ["invented"]}}
        c = codes(cinefx.check_template(bad, "x"))
        self.assertTrue({"template_embeds_persistent_effect", "template_embeds_outcome", "template_embeds_dialogue"} <= c, c)
        ok = {"id": "y", "params": {"flag": {"type": "string"}}, "body": {"intro": [{"effects": [{"set_flag": "${flag}"}]}]}}
        self.assertEqual(cinefx.check_template(ok, "y"), [])


class Staging(unittest.TestCase):
    def test_arrangement_markers_places_and_flip(self):
        out = []
        doc = {**ROOF, "staging": [{"arrangement": "face_to_face", "at": {"x": 400, "y": 230}, "roles": {"a": "alex", "b": "evan"}, "flip": True}],
               "markers": {"door": {"rel": "face_to_face.a", "dx": -50}}}
        M, places = cinefx.resolve_markers(doc, CTX, "t", out)
        self.assertEqual(out, [])
        self.assertEqual((M["face_to_face.a"]["x"], M["face_to_face.a"]["face"]), (428, "left"))   # flipped
        self.assertEqual(M["door"]["x"], 378)                                                         # relative positioning
        self.assertEqual(places[0], {"place": {"actor": "alex", "x": 428, "y": 230, "face": "left"}})
        self.assertIn("face_to_face.camera", M)

    def test_to_markers_and_macros_compile_away(self):
        doc = {**ROOF, "markers": {"door": {"x": 300, "y": 230}, "two": {"x": 480, "y": 228, "zoom": 3}},
               "intro": [{"enter": {"actor": "evan", "from": {"x": 250, "y": 230}, "to": "door", "t": 1}}, {"camera_marker": {"marker": "two", "move": 1}}, {"leave": {"actor": "evan", "to": "door"}}],
               "end": [{"set_flag": "x"}]}
        J, _ = cinefx.compile_cinematic(doc, CTX, "t", [])
        self.assertEqual(J["intro"][:3], [{"show": {"actor": "evan"}}, {"place": {"actor": "evan", "x": 250, "y": 230}}, {"move": {"actor": "evan", "t": 1, "x": 300, "y": 230}}])
        self.assertEqual(J["intro"][3], {"shot": {"x": 480, "y": 228, "h": 30, "zoom": 3, "move": 1}})
        self.assertEqual(J["intro"][-1], {"hide": {"actor": "evan"}})
        self.assertFalse(any(k in J for k in ("markers", "timeline", "staging")))


class Findings(unittest.TestCase):
    """Every coverage category is detected; definite errors vs heuristic warnings."""

    def test_codes(self):
        cases = {
            "missing_actor": {"intro": [{"move": {"actor": "ghost", "x": 1, "t": 1}}]},
            "missing_appearance": {"intro": [{"appearance": {"actor": "alex", "costume": "rose_field"}}]},
            "missing_animation": {"intro": [{"action": {"actor": "alex", "action": "no_such_action"}}]},
            "missing_portrait": {"intro": [{"expression": {"character": "alex", "expression": "no_such_face"}}]},
            "unsupported_action": {"intro": [{"teleport": {"actor": "alex"}}]},
            "invalid_attachment": {"intro": [{"attach": {"actor": "alex", "attachment": "nope"}}]},
            "invalid_attachment_anchor": {"intro": [{"attach": {"actor": "alex", "attachment": "ichor_vial_held"}}]},
            "invalid_camera_target": {"intro": [{"focus_between": {"actors": ["alex", "ghost"]}}]},
            "unresolved_dialogue_reference": {"dialogue": "prologue_rooftop_evan", "intro": [{"dialogue": {"node": "nope"}}]},
            "invalid_room_transition": {"intro": [{"transition": {"room": "nowhere", "spawn": "x"}}]},
            "unreachable_branch": {"intro": [{"branch": {"if": {"flag": "flag_nobody_sets_t5"}, "then": [{"hold": 1}]}}]},
            "conflicting_actor_ownership": {"intro": [{"parallel": [[{"move": {"actor": "evan", "x": 1, "t": 1}}], [{"move": {"actor": "evan", "x": 2, "t": 1}}]]}]},
            "conflicting_camera_tracks": {"intro": [{"parallel": [[{"shot": {"x": 1, "y": 1}}], [{"focus": {"actor": "evan"}}]]}]},
            "unbounded_wait": {"dialogue": "prologue_rooftop_evan", "intro": [{"dialogue": {"node": "hit", "until": "draw"}}]},
            "missing_completion_behavior": {"intro": [{"hold": 1}]},
            "possible_duplicate_persistent_effect": {"intro": [{"effects": [{"give_item": "ichor"}]}]},
            "asset_requires_preload": {"intro": [{"appearance": {"actor": "alex", "costume": "alex_tank_top"}}]},
        }
        for code, doc in cases.items():
            with self.subTest(code):
                d = {"end": [{"set_flag": "x"}], **doc} if code not in ("missing_completion_behavior", "possible_duplicate_persistent_effect") else doc
                F = findings(d)
                self.assertIn(code, codes(F), F)
        F = findings({"intro": [{"hold": 1}]})
        self.assertTrue(all(f.get("heuristic") for f in F if f["code"] == "missing_completion_behavior"))
        self.assertEqual(codes(findings({"intro": [{"move": {"actor": "ghost", "x": 1}}], "end": [{"set_flag": "x"}]}), "error") & {"missing_actor"}, {"missing_actor"})

    def test_transitions_between_shots(self):
        """transition: room optional, incoming cinematic must exist and play where the transition lands, style is a closed set."""
        E = lambda doc: codes(findings({"end": [{"set_flag": "x"}], **doc}), "error")
        roof_cine = next(c for c, J in CTX.cinematics.items() if J.get("room") == ROOF["room"])
        other = next(c for c, J in CTX.cinematics.items() if J.get("room") and J.get("room") != ROOF["room"])
        self.assertEqual(E({"outro": [{"transition": {"cinematic": roof_cine, "style": "dissolve", "fade_in": 1.2}}]}) & {"invalid_room_transition", "unknown_cinematic", "bad_param"}, set())
        self.assertEqual(E({"outro": [{"transition": {"style": "fade", "fade": 0.7, "hold": 0.1}}]}) & {"invalid_room_transition", "missing_param"}, set())
        self.assertIn("bad_param", E({"outro": [{"transition": {"style": "wipe"}}]}))
        self.assertIn("unknown_cinematic", E({"outro": [{"transition": {"cinematic": "no_such_cinematic"}}]}))
        self.assertIn("invalid_room_transition", E({"outro": [{"transition": {"cinematic": other}}]}))   # plays in another room
        self.assertIn("invalid_room_transition", E({"outro": [{"transition": {"spawn": "start"}}]}))     # a spawn needs its room
        self.assertIn("unknown_param", E({"outro": [{"transition": {"dissolve": 1}}]}))

    def test_sound_cues_name_real_sounds(self):
        F = findings({"intro": [{"music": {"id": "mus_quiet"}}, {"music": None}, {"sfx": {"id": "theme"}}, {"ambience": {"id": "mus_quiet"}}], "end": [{"set_flag": "x"}]})
        self.assertEqual(sum(f["code"] == "unknown_sound" and f["severity"] == "error" for f in F), 2, F)

    def test_timeline_track_conflicts(self):
        tl = {"tracks": [{"id": "c1", "kind": "camera", "clips": [clip("a", 0, {"shot": {"x": 1, "y": 1}})]},
                         {"id": "c2", "kind": "camera", "clips": [clip("b", 0, {"shot": {"x": 1, "y": 1}})]},
                         {"id": "e1", "kind": "actor", "clips": [clip("m1", 0, {"move": {"actor": "evan", "x": 1, "t": 2}})]},
                         {"id": "e2", "kind": "actor", "clips": [clip("m2", 1, {"move": {"actor": "evan", "x": 2, "t": 2}})]}]}
        c = codes(findings({"timeline": tl, "end": [{"set_flag": "x"}]}), "error")
        self.assertTrue({"conflicting_camera_tracks", "conflicting_actor_ownership"} <= c, c)

    def test_shipped_content_has_no_errors(self):
        self.assertEqual([f for f in cinefx.check_all(CTX) if f["severity"] == "error"], [])


class Events(unittest.TestCase):
    def ev(self, e, level="prologue_party"):
        c = copy.copy(CTX)
        c.events = {**CTX.events, "t_ev": {"id": "t_ev", "format": "shadows2d.event/1", **e}}
        c.event_files = {**CTX.event_files, "t_ev": (CTX.level_dirs[level] / "events" / "t_ev.event.json", level)}
        return cinefx.check_event("t_ev", c, [])

    def test_normalise(self):
        r = cinefx.normalize_event({"id": "e", "format": "shadows2d.event/1", "title": "x", "on": [{"room_enter": {"room": "a"}}, {"flag": {"flag": "f"}}], "steps": []}, "lv")
        self.assertEqual((r["on"], r["level"]), ([["room_enter", {"room": "a"}], ["flag", {"flag": "f"}]], "lv"))
        self.assertNotIn("title", r)

    def test_valid_event(self):
        F = self.ev({"on": {"npc": {"npc": "evan_sit"}}, "consume": True, "steps": [{"wait": 0.2}, {"parallel": [[{"bark": {"speaker": "alex", "text": "hm"}}], [{"wait": 0.5}]]},
                                                                                   {"branch": {"if": {"flag": "prologue_ted_paid"}, "then": [{"play": {"cinematic": "prologue_rooftop_sit"}}]}}],
                     "on_complete": [{"set_flag": "prologue_ted_paid"}]})
        self.assertEqual([f for f in F if f["severity"] == "error"], [])

    def test_bad_event(self):
        F = self.ev({"on": {"npc": {"npc": "nobody"}, "teleport": {}}, "checkpoint": "sometimes", "steps": [{"play": {"cinematic": "diner_booth_plate"}}, {"shot": {"x": 1, "y": 1}}], "once": False})
        c = codes(F)
        self.assertTrue({"bad_trigger", "unknown_trigger", "bad_param", "unknown_cinematic", "unsupported_action", "missing_completion_behavior"} <= c, c)


class Patches(unittest.TestCase):
    def setUp(self):
        # patch mechanics are tested on a longer timeline than the current scene has (it only times its opening), so
        # restaging the scene cannot break them
        self.doc = copy.deepcopy(CTX.cinematics["steamworks_skyrail"])
        pair = next(t for t in self.doc["timeline"]["tracks"] if t["id"] == "pair")
        pair["clips"] = [clip(i, at, {"pose": {"actor": "pair", "pose": p}}) for i, at, p in (
            ("p_quiet", 0, "quiet_hangover"), ("p_explains", 5.8, "chuck_explains"), ("p_headache", 8.4, "evan_headache"),
            ("p_responds", 10.6, "evan_responds"), ("p_withdraws", 13.0, "evan_withdraws"), ("p_silence", 15.2, "shared_silence"))]
        next(t for t in self.doc["timeline"]["tracks"] if t["id"] == "camera")["clips"].append(clip("tail", 18, {"hold": 1}))
        self.rev = cinefx.sha(json.dumps(self.doc))

    def patch(self, ops, rev=None):
        return {"format": "shadows2d.cinematic_patch/1", "cinematic": "steamworks_skyrail", "base_revision": rev or self.rev, "ops": ops}

    def test_targeted_changes_preserve_unrelated_content(self):
        new, ch = cinefx.apply_patch(self.doc, self.patch([
            {"op": "set_clip", "clip": "p_explains", "set": {"at": 6.0}},
            {"op": "set_params", "clip": "push_in", "params": {"zoom": 4}},
            {"op": "set_step", "clip": "p_headache", "step": {"pose": {"actor": "pair", "pose": "evan_responds"}}},
            {"op": "add_clip", "track": "camera", "clip": clip("extra", 20, {"shake": {"amp": 1, "t": 0.2}})},
            {"op": "remove_clip", "clip": "tail"},
            {"op": "reorder", "track": "pair", "order": ["p_quiet", "p_headache", "p_explains", "p_responds", "p_withdraws", "p_silence"]},
            {"op": "set_marker", "name": "spot", "value": {"x": 1, "y": 2}}]), self.rev)
        idx = cinefx._clip_index(new)
        tr = new["timeline"]["tracks"]
        get = lambda c: tr[idx[c][0]]["clips"][idx[c][1]]
        self.assertEqual(get("p_explains")["at"], 6.0)
        self.assertEqual(get("push_in")["step"]["shot"]["zoom"], 4)
        self.assertNotIn("tail", idx)
        self.assertEqual(new["end"], self.doc["end"])
        self.assertEqual(new["poses"], self.doc["poses"])
        self.assertEqual(len(ch), 7)
        self.assertEqual(self.doc["timeline"]["tracks"][1]["clips"][1]["step"]["shot"]["zoom"], 3)   # the original is untouched

    def test_conflicting_revisions_are_rejected(self):
        with self.assertRaises(cinefx.PatchConflict):
            cinefx.apply_patch(self.doc, self.patch([{"op": "set_clip", "clip": "p_explains", "set": {"at": 6}}], rev="0" * 64), self.rev)
        # rebase: every op carries an expect that still holds
        new, _ = cinefx.apply_patch(self.doc, self.patch([{"op": "set_clip", "clip": "p_explains", "expect": {"at": 5.8}, "set": {"at": 6}}], rev="0" * 64), self.rev)
        self.assertEqual(new["timeline"]["tracks"][2]["clips"][1]["at"], 6)
        with self.assertRaises(cinefx.PatchConflict):
            cinefx.apply_patch(self.doc, self.patch([{"op": "set_clip", "clip": "p_explains", "expect": {"at": 1}, "set": {"at": 6}}], rev="0" * 64), self.rev)
        with self.assertRaises(cinefx.PatchConflict):
            cinefx.apply_patch(self.doc, self.patch([{"op": "set", "path": "/end/0", "expect": {"set_flag": "other"}, "value": {}}], rev="0" * 64), self.rev)

    def test_check_patch_previews_without_writing(self):
        f, _ = CTX.cine_files["steamworks_skyrail"]
        raw = f.read_bytes()
        rep = cinefx.check_patch(self.patch([{"op": "set_params", "clip": "push_in", "params": {"actor": "ghost"}}], rev=cinefx.sha(raw)), CTX)
        self.assertFalse(rep["ok"])
        self.assertEqual(f.read_bytes(), raw)

    def test_atomic_revision_checked_save(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "x.cinematic.json"
            p.write_text(json.dumps({"id": "x"}))
            c = copy.copy(CTX)
            c.cine_files = {"x": (p, "prologue_party")}
            rev = cinefx.sha(p.read_bytes())
            new_rev = cinefx.save_cinematic("x", {"id": "x", "title": "t"}, rev, c)
            self.assertEqual(json.loads(p.read_text())["title"], "t")
            self.assertEqual(new_rev, cinefx.sha(p.read_bytes()))
            with self.assertRaises(cinefx.PatchConflict):
                cinefx.save_cinematic("x", {"id": "x"}, rev, c)
            self.assertEqual([q.name for q in Path(d).iterdir()], ["x.cinematic.json"])   # no temp file left


class ContextPackage(unittest.TestCase):
    def test_package_contents(self):
        z = zipfile.ZipFile(io.BytesIO(cinefx.context_package("prologue_rooftop_sit", CTX)))
        names = set(z.namelist())
        self.assertTrue({"context.json", "cinematic.json", "compiled.json", "room.json", "actors.json", "dialogue.json", "flags.json", "vocabulary.json",
                         "camera.json", "props.json", "validation.json", "missing_assets.json", "patch_template.json", "README.md"} <= names, names)
        meta = json.loads(z.read("context.json"))
        f, _ = CTX.cine_files["prologue_rooftop_sit"]
        self.assertEqual(meta["source_revision"], cinefx.sha(f.read_bytes()))
        self.assertIn("alex_seat", meta["markers"])
        actors = json.loads(z.read("actors.json"))
        self.assertEqual(actors["evan"]["character"], "evan")
        self.assertIn("smirk", actors["alex"]["portraits"])
        self.assertEqual(json.loads(z.read("patch_template.json"))["base_revision"], meta["source_revision"])
        self.assertLess(sum(i.file_size for i in z.infolist()), 400_000)   # compact: no repository dump


class Handoffs(unittest.TestCase):
    def test_cinematic_handoff_and_completion_patch_check(self):
        import handoff as H
        hp, zp = cinefx.handoff("steamworks_skyrail", "t5_handoff_unit", ctx=CTX)
        pp = ROOT / "design/handoffs/t5_handoff_unit.patch.json"
        try:
            h = json.loads(hp.read_text())
            self.assertEqual(H.validate_handoff(h), ([], []))
            self.assertTrue(zipfile.is_zipfile(zp))
            rev = h["deliverables"][0]["base_revision"]
            c = {"format": "shadows2d.completion/1", "task_id": "t5_handoff_unit", "handoff_sha256": H.sha_file(hp), "completed": "2026-12-08", "commit": "abcdef1",
                 "changes": [], "outputs": [{"path": str(pp.relative_to(ROOT))}], "tests": [{"id": t["id"], "result": "pass"} for t in h["acceptance_tests"]],
                 "limitations": [], "deferred": [], "author_decisions": []}
            pp.write_text(json.dumps({"format": "shadows2d.cinematic_patch/1", "cinematic": "steamworks_skyrail", "base_revision": rev,
                                      "ops": [{"op": "set_clip", "clip": "push_in", "set": {"at": 2.6}}]}))
            self.assertEqual(H.validate_completion(c)[0], [])
            pp.write_text(json.dumps({"format": "shadows2d.cinematic_patch/1", "cinematic": "steamworks_skyrail", "base_revision": "0" * 64,
                                      "ops": [{"op": "set_clip", "clip": "push_in", "set": {"at": 2.6}}]}))
            self.assertTrue(any("rejected" in e for e in H.validate_completion(c)[0]))
            bad = {**h, "cinematic": None}
            self.assertTrue(any("names its cinematic" in e for e in H.validate_handoff(bad)[0]))
        finally:
            for q in (hp, zp, pp):
                if q.exists():
                    q.unlink()


class BuildIntegration(unittest.TestCase):
    def test_injection_and_incremental_dependencies(self):
        import build_graph
        import build_prototype
        T = {t.name: t for t in build_graph.targets(ROOT)}
        self.assertIn("tools/cinefx.py", T["prototype"].tools)
        self.assertIn("engine/shared/*.json", T["prototype"].inputs)
        self.assertIn("tools/cinefx.py", T["validate"].tools)
        self.assertIn("cinematic_coverage", T)
        g = build_graph.Graph(ROOT, log=lambda *a: None)
        self.assertIn("content/levels/prologue_party/cinematics/prologue_rooftop_sit.cinematic.json", g.input_files(T["prototype"]))
        self.assertIn("content/cinematic_templates/approach_and_hold.cine_template.json", g.input_files(T["cinematic_coverage"]))
        cine = build_prototype._cine_transform("CINE")(build_prototype.master_value("glob", "content/levels/*/cinematics", "cinematic"))
        self.assertNotIn("timeline", cine["steamworks_skyrail"])
        self.assertNotIn("template", cine["steamworks_station"])

    def test_vocabulary_matches_engine(self):
        code = (ROOT / "engine/prototype/index.code.html").read_text(encoding="utf-8")
        self.assertIn("/*@include engine/shared/cine_vocabulary.json*/", code)
        V = cinefx.vocab()
        for k, s in V["steps"].items():
            if s.get("support") == "godot":   # only the game runs it; the page steps over it (design/godot/DIVERGENCES.md)
                continue
            if "cinematic" in s["runner"] and not s.get("compiled"):
                with self.subTest(k):
                    self.assertTrue(f"k==='{k}'" in code or f"'{k}'" in code, f"engine has no handler for cinematic step {k}")
        for c in V["conditions"]:
            self.assertIn(f"case'{c}'", code)

    def test_coverage_report(self):
        with tempfile.TemporaryDirectory() as d:
            rep = cinefx.write_reports(d)
            self.assertTrue((Path(d) / "cinematic_coverage.md").read_text().startswith("# Cinematic coverage"))
            self.assertEqual(set(rep["by_code"]), set(cinefx.COVERAGE_CODES))
            self.assertIn("prologue_rooftop_sit", rep["cinematics"])
            self.assertEqual(rep["cinematics"]["steamworks_skyrail"]["format"], "timeline")


if __name__ == "__main__":
    unittest.main(verbosity=1)
