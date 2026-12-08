#!/usr/bin/env python3
"""Phase 6A narrative authoring: dialogue model, text mode, validation, preview, flag index, renames, conformance.

    python tests/narrative/test_narrative.py        (also `./shadows test`, suite "narrative")

The same condition vectors run against the engine's own cond() in tests/narrative/narrative_node.cjs.
"""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import narrcore as N  # noqa: E402
import dialoguefx as D  # noqa: E402
import flagindex as FI  # noqa: E402

CTX = N.Ctx()


def codes(F, sev=None):
    return {f["code"] for f in F if sev is None or f["severity"] == sev}


class Conformance(unittest.TestCase):
    def test_python_vectors(self):
        V = json.loads((HERE / "vectors.json").read_text())
        for i, v in enumerate(V["vectors"]):
            st = N.State.from_config({**{k: v2 for k, v2 in V["states"][v["state"]].items() if k != "inventory"}, "inventory": V["states"][v["state"]]["inventory"]})
            self.assertEqual(N.cond(v["cond"], st), v["expect"], f"vector {i}: {v}")
            self.assertEqual(N.explain(v["cond"], st)["ok"], v["expect"], f"explain vector {i}")

    def test_engine_vectors(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        r = subprocess.run([node, str(HERE / "narrative_node.cjs")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)


class DialogueCompatibility(unittest.TestCase):
    def test_every_dialogue_round_trips_byte_for_byte(self):
        bad = []
        for did, d in CTX.dialogues.items():
            raw = CTX.dialogue_paths[did].read_bytes()
            if D.serialize(D.from_text(D.to_text(d), d), D.file_style(raw)) != raw:
                bad.append(did)
        self.assertEqual(bad, [])

    def test_existing_dialogues_have_no_errors(self):
        errs = [f for f in D.check_all(CTX) if f["severity"] == "error"]
        self.assertEqual(errs, [])

    def test_layout_is_deterministic_and_covers_every_node(self):
        d = CTX.dialogues["arkham_kit_dialogue"]
        a, b = D.layout(d), D.layout(copy.deepcopy(d))
        self.assertEqual(a, b)
        self.assertEqual(set(a), set(d["nodes"]))


class DialogueValidation(unittest.TestCase):
    def base(self):
        return {"format": D.FORMAT, "id": "t", "speakers": {"evan": {"name": "Evan", "character": "evan"}},
                "entry": [{"node": "a"}], "nodes": {"a": {"speaker": "evan", "lines": ["x"], "next": "@end"}}}

    def test_clean(self):
        self.assertFalse(codes(D.validate(self.base(), CTX), "error"))

    def test_targets_and_loops(self):
        d = self.base()
        d["nodes"]["a"]["next"] = "missing"
        self.assertIn("next_target", codes(D.validate(d, CTX)))
        d = self.base()
        d["nodes"]["a"]["next"] = "b"
        d["nodes"]["b"] = {"speaker": "evan", "lines": ["y"], "next": "a"}
        self.assertIn("no_way_out", codes(D.validate(d, CTX), "error"))
        d["nodes"]["b"] = {"speaker": "evan", "lines": ["y"], "choices": [{"text": "again", "next": "a"}, {"text": "bye", "next": "@end"}]}
        self.assertNotIn("no_way_out", codes(D.validate(d, CTX)))

    def test_next_ignored_when_choices_exist(self):
        d = self.base()
        d["nodes"]["a"]["choices"] = [{"text": "loop", "next": "a"}]
        F = D.validate(d, CTX)
        self.assertIn("next_and_choices", codes(F))
        self.assertIn("no_way_out", codes(F, "error"))

    def test_references(self):
        d = self.base()
        d["nodes"]["a"]["effects"] = [{"set_flag": "never_declared_flag"}, {"cinematic": "nope"}, {"wobble": 1}, {"start_dialogue": "nope"}]
        d["nodes"]["a"]["choices"] = [{"text": "x", "next": "@end", "if": {"has_item": "no_such_item"}}, {"text": "x", "next": "@end", "if": {"teleport": 1}}]
        c = codes(D.validate(d, CTX))
        self.assertTrue({"undeclared_flag", "unknown_cinematic", "unknown_effect", "unknown_dialogue", "unknown_item", "duplicate_choice", "unknown_condition"} <= c, c)

    def test_entry_rules(self):
        d = self.base()
        d["entry"] = [{"node": "a"}, {"node": "a", "if": {"flag": "x"}}]
        self.assertIn("entry_unreachable", codes(D.validate(d, CTX)))
        d["entry"] = [{"node": "zzz"}]
        self.assertIn("entry_target", codes(D.validate(d, CTX), "error"))

    def test_expression_checked_against_portraits(self):
        d = self.base()
        d["nodes"]["a"]["expression"] = "not_an_expression"
        self.assertIn("expression_missing", codes(D.validate(d, CTX)))
        d["nodes"]["a"]["expression"] = "neutral"
        self.assertNotIn("expression_missing", codes(D.validate(d, CTX)))

    def test_templates_are_structural_and_valid(self):
        for tid in D.templates():
            doc = D.instantiate_template(tid, "zz_tpl", "level3_arkham_park", {"speaker": "arkham_kit", "hero": "evan"}, CTX)
            self.assertFalse(codes(D.validate(doc, CTX), "error"), tid)
            lines = [l if isinstance(l, str) else l["text"] for n in doc["nodes"].values() for l in n["lines"]]
            self.assertTrue(all("TODO" in l for l in lines), f"{tid}: templates must not contain dialogue")


class TextMode(unittest.TestCase):
    def test_parse_errors_have_line_numbers(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            D.from_text("== a == evan\n> no arrow here\n")

    def test_shorthand_and_objects(self):
        d = D.from_text("@entry -> a [if flag:x]\n== a == evan\nevan: hi\n@chuck {\"expression\":\"smile\"}: yo\n! set_flag:x\n> go -> @end [if has_item:k]\n  ! add_marks:6\n")
        self.assertEqual(d["entry"], [{"node": "a", "if": {"flag": "x"}}])
        a = d["nodes"]["a"]
        self.assertEqual(a["lines"], ["hi", {"speaker": "chuck", "text": "yo", "expression": "smile"}])
        self.assertEqual(a["effects"], [{"set_flag": "x"}])
        self.assertEqual(a["choices"], [{"text": "go", "next": "@end", "if": {"has_item": "k"}, "effects": [{"add_marks": 6}]}])

    def test_scene_template_converts(self):
        txt = (ROOT / "content/levels/_template_level/scenes/_template.scene.txt").read_text().replace("__ID__", "zz_scene")
        d = D.scene_to_dialogue(txt, "zz_scene", "level3_arkham_park", CTX)
        self.assertEqual(d["entry"], [{"node": "start"}])
        self.assertIn("todo_speaker", d["speakers"])
        self.assertEqual(d["nodes"]["start"]["speaker"], "narrator")
        self.assertEqual(d["nodes"]["start"]["lines"], ["*TODO*", {"speaker": "todo_speaker", "text": "TODO"}])
        self.assertEqual(d["nodes"]["next_node"]["effects"], [{"set_flag": "zz_scene_completed"}])
        self.assertIn("next_node", [c["next"] for c in d["nodes"]["start"]["choices"]])


class Preview(unittest.TestCase):
    def test_conditional_branch_and_sandbox(self):
        d = CTX.dialogues["arkham_kit_dialogue"]
        r0 = D.preview(d, {"hero": "evan"}, [], CTX)
        r1 = D.preview(d, {"hero": "evan", "flags": ["arkham_delivery_delivered"], "marks": 3}, [0, 0, 0], CTX)
        self.assertNotEqual(r0["steps"][0]["node"], "turnin")
        self.assertEqual(r1["steps"][0]["node"], "turnin")
        self.assertTrue(any(e["chosen"] and e["node"] == "turnin" for e in r1["entry"]))
        self.assertGreater(r1["state_after"]["marks"], 3)
        self.assertEqual(r1["state_before"]["marks"], 3)

    def test_sandbox_lists_world_effects(self):
        st = N.State.from_config({"hero": "evan"})
        N.apply_effects([{"set_flag": "a"}, {"checkpoint": True}, {"cinematic": "x"}, {"end_level": True}], st, CTX, mode="sandbox")
        self.assertEqual(st.flags, {"a": 1})
        self.assertEqual([x["would_run"] for x in st.log if "would_run" in x], [{"checkpoint": True}, {"cinematic": "x"}, {"end_level": True}])


class FlagIndex(unittest.TestCase):
    def test_real_content(self):
        idx = FI.Index(CTX)
        f = idx.flag("arkham_delivery_delivered")
        self.assertTrue(f["declared"] and f["set_by"] and f["checked_by"])
        self.assertIn("dialogue", f["dependencies"])
        self.assertFalse([x for x in idx.findings() if x["severity"] == "error"])
        lock = idx.flag("l6_service_open")
        self.assertTrue(any("lockpick" in r["path"] for r in lock["refs"] if r["role"] == "set"), "lockpick unlock flags count as set")

    def test_contradictions(self):
        c = {"all": [{"flag": "x"}, {"not_flag": "x"}, {"has_item": "i"}, {"not_item": "i"}, {"flag": "roof_evan_approach_pressed"}, {"flag": "roof_evan_approach_joked"},
                     {"marks_gte": 5}, {"marks_lt": 5}]}
        out = FI.contradictions(c, CTX)
        self.assertEqual(len(out), 3, out)   # flag/not_flag, has/not item, marks window (the second group value is from another group)
        c2 = {"all": [{"flag": "roof_evan_approach_pressed"}, {"flag": "roof_evan_approach_gave_space"}]}
        self.assertTrue(any("exclusive group" in x for x in FI.contradictions(c2, CTX)))


class FlagFixture(unittest.TestCase):
    """Deliberately broken content in a temporary repository copy (no real content is changed)."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp(prefix="narr-"))
        shutil.copytree(ROOT / "content", cls.tmp / "content")
        (cls.tmp / "engine/prototype").mkdir(parents=True)
        (cls.tmp / "engine/prototype/index.code.html").write_text("// empty engine")
        (cls.tmp / "engine/shared").mkdir()
        shutil.copy(ROOT / "engine/shared/cine_vocabulary.json", cls.tmp / "engine/shared/")
        fl = json.loads((cls.tmp / "content/flags.json").read_text())
        fl["flags"] += [{"id": "zz_scoped", "meaning": "test", "scope": {"levels": ["level2_breakfast"]}}, {"id": "zz_never_set", "meaning": "test"},
                        {"id": "zzneverset", "meaning": "near duplicate"}]
        (cls.tmp / "content/flags.json").write_text(json.dumps(fl, indent=2) + "\n")
        dlg = {"format": D.FORMAT, "id": "zz_fix", "speakers": {"evan": {"name": "Evan", "character": "evan"}}, "entry": [{"node": "a", "if": {"all": [{"flag": "zz_never_set"}, {"not_flag": "zz_never_set"}]}}, {"node": "a"}],
               "nodes": {"a": {"speaker": "evan", "lines": ["x"], "next": "@end", "effects": [{"set_flag": "zz_undeclared"}, {"set_flag": "zz_scoped"}]}}}
        (cls.tmp / "content/levels/level3_arkham_park/dialogue/zz_fix.dialogue.json").write_text(json.dumps(dlg, indent=2) + "\n")
        cls.ctx = N.Ctx(cls.tmp)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_findings(self):
        old = FI.ENGINE
        FI.ENGINE = self.tmp / "engine/prototype/index.code.html"
        try:
            F = FI.Index(self.ctx).findings()
        finally:
            FI.ENGINE = old
        c = {(f["code"], f.get("flag")) for f in F}
        self.assertIn(("undeclared_flag", "zz_undeclared"), c)
        self.assertIn(("never_set", "zz_never_set"), c)
        self.assertIn(("out_of_scope", "zz_scoped"), c)
        self.assertTrue(any(f["code"] == "near_duplicate" and "zzneverset" in f["msg"] for f in F))
        self.assertTrue(any(f["code"] == "contradictory_condition" and "zz_fix" in f["where"] for f in F))

    def test_rename_preview_apply_and_conflict(self):
        r = FI.rename("arkham_delivery_delivered", "arkham_parcel_delivered", ctx=self.ctx)
        self.assertFalse(r["applied"])
        self.assertIn("content/flags.json", [f["file"] for f in r["files"]])
        before = {f["file"]: (self.tmp / f["file"]).read_bytes() for f in r["files"]}
        stale = {**{f["file"]: f["revision"] for f in r["files"]}, r["files"][0]["file"]: "0" * 64}
        with self.assertRaises(D.Conflict):
            FI.rename("arkham_delivery_delivered", "arkham_parcel_delivered", apply=True, ctx=self.ctx, revisions=stale)
        self.assertEqual(before, {f: (self.tmp / f).read_bytes() for f in before}, "a conflict writes nothing")
        FI.rename("arkham_delivery_delivered", "arkham_parcel_delivered", apply=True, ctx=self.ctx)
        ctx2 = N.Ctx(self.tmp)
        self.assertIn("arkham_parcel_delivered", ctx2.flag_decl)
        self.assertNotIn("arkham_delivery_delivered", ctx2.flag_decl)
        txt = "".join((self.tmp / f).read_text() for f in before)
        self.assertNotIn('"arkham_delivery_delivered"', txt)
        with self.assertRaisesRegex(ValueError, "group"):
            FI.rename("roof_evan_approach_pressed", "x_y", ctx=ctx2)


class Saves(unittest.TestCase):
    def test_save_is_revision_checked_and_atomic(self):
        tmp = Path(tempfile.mkdtemp(prefix="dlg-"))
        try:
            shutil.copytree(ROOT / "content", tmp / "content")
            (tmp / "engine/shared").mkdir(parents=True)
            shutil.copy(ROOT / "engine/shared/cine_vocabulary.json", tmp / "engine/shared/")
            ctx = N.Ctx(tmp)
            cur = D.load("l3_sketch_view", ctx)
            self.assertTrue(D.save("l3_sketch_view", cur["document"], cur["revision"], ctx)["unchanged"])
            doc = copy.deepcopy(cur["document"])
            doc["nodes"]["open"]["lines"].append("TODO extra")
            with self.assertRaises(D.Conflict):
                D.save("l3_sketch_view", doc, "0" * 64, ctx)
            r = D.save("l3_sketch_view", doc, cur["revision"], ctx)
            self.assertNotEqual(r["revision"], cur["revision"])
            bad = copy.deepcopy(doc)
            bad["nodes"]["open"]["next"] = "nowhere"
            with self.assertRaisesRegex(ValueError, "next_target"):
                D.save("l3_sketch_view", bad, r["revision"], ctx)
            with self.assertRaisesRegex(ValueError, "id cannot change"):
                D.save("l3_sketch_view", {**doc, "id": "other"}, r["revision"], ctx)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    unittest.main(verbosity=1)
