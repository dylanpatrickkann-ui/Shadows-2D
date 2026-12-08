"""Character & animation framework (tools/charfx.py): conformance vectors, validation, coverage reports.

Run: python tests/charfx/test_charfx.py   (also part of `./shadows test`, suite "character framework").
The same vectors run against the engine runtime in tests/charfx/charfx_node.cjs.
"""
import copy
import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import charfx  # noqa: E402

FIX = json.loads((HERE / "fixture.json").read_text(encoding="utf-8"))
VECTORS = json.loads((HERE / "vectors.json").read_text(encoding="utf-8"))["vectors"]


def lib(fx=None):
    f = copy.deepcopy(fx or FIX)
    return charfx.Library(META=f["META"], COSTUMES=f["COSTUMES"], ACTIONS=f["ACTIONS"], PAIRED=f["PAIRED"], ATTACH=f["ATTACH"],
                          PORT=f["PORT"], CHARS=f["CHARS"])


class Vectors(unittest.TestCase):
    def test_vectors(self):
        for v in VECTORS:
            with self.subTest(v["name"]):
                L, e, a = lib(), v["expect"], v["args"]
                if v["fn"] == "animation":
                    r = L.resolve_animation(a[0], a[1], strict=bool(a[2]) if len(a) > 2 else False)
                    an = r.get("anim") or {}
                    got = {"ok": r["ok"], "via": r["via"], "costume": r["costume"], "fallback": r.get("fallback"), "hold": r.get("hold"),
                           "frames": [f["f"] for f in an.get("frames", [])] or None, "ms": [round(f["ms"]) for f in an.get("frames", [])] or None,
                           "markers": an.get("markers"), "priority": an.get("priority"), "loop": an.get("loop"), "hold_last": an.get("hold_last")}
                    for k, x in e.items():
                        self.assertEqual(got[k], x, k)
                elif v["fn"] == "action":
                    r = L.resolve_action(*a)
                    for k, x in e.items():
                        self.assertEqual(r.get(k), x, k)
                elif v["fn"] == "portrait":
                    r = L.resolve_portrait(*a)
                    self.assertEqual(r["key"] if r else None, e)
                elif v["fn"] == "costume":
                    self.assertEqual(L.resolve_costume(*a), e)
                elif v["fn"] == "identity":
                    self.assertEqual(L.identity_of(a[0]), e)
                elif v["fn"] == "paired":
                    r = L.paired_plan(*a)
                    self.assertEqual(r["ok"], e["ok"])
                    if e["ok"]:
                        self.assertEqual(r["combined"]["animId"] if r["combined"] else None, e["combined"])
                        self.assertEqual({q["role"]: q["hidden"] for q in r["participants"]}, e["hidden"])
                        for role, fr in (e.get("frames") or {}).items():
                            q = next(q for q in r["participants"] if q["role"] == role)
                            self.assertEqual([f["f"] for f in q["anim"]["frames"]], fr)


class Validation(unittest.TestCase):
    def errors(self, fx):
        e, _ = charfx.check(lib(fx), levels=set())
        return e

    def test_fixture_validates(self):
        known = {"tchar", "other"}
        orig = charfx._dir
        charfx._dir = lambda sub, suf: {k: {} for k in known} if sub == "npcs" else orig(sub, suf)
        try:
            e = [x for x in self.errors(FIX) if "kit" not in x]   # the fixture sprite kit does not exist on disk
            self.assertEqual(e, [])
        finally:
            charfx._dir = orig

    def test_wildcard_inheritance_rejected(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_formal"]["inherits"] = [{"from": "tchar_default", "animations": ["*"]}]
        self.assertTrue(any("explicitly" in x for x in self.errors(fx)))

    def test_cross_character_inheritance_rejected(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_formal"]["inherits"] = [{"from": "other_default", "animations": ["idle"], "reason": "x"}]
        self.assertTrue(any("another character" in x for x in self.errors(fx)))

    def test_scale_incompatible_inheritance_rejected(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_default"]["inherits"] = [{"from": "tchar_big", "animations": ["cast"], "reason": "x"}]
        self.assertTrue(any("logical cell" in x for x in self.errors(fx)))
        fx["COSTUMES"]["tchar_default"]["inherits"][0]["scale_verified"] = "checked side by side in the workbench"
        self.assertFalse(any("logical cell" in x for x in self.errors(fx)))

    def test_two_defaults_rejected(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_formal"]["default"] = True
        self.assertTrue(any("several default" in x for x in self.errors(fx)))

    def test_unknown_action_animation_rejected(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_captive"]["actions"] = {"tcast": "cast"}
        self.assertTrue(any("does not resolve" in x for x in self.errors(fx)))

    def test_combined_must_represent_participants(self):
        fx = copy.deepcopy(FIX)
        fx["COSTUMES"]["tchar_other_pair"]["represents"] = ["tchar", "someone_else"]
        self.assertTrue(any("represents" in x for x in self.errors(fx)))


class Content(unittest.TestCase):
    def test_content_validates(self):
        e, _ = charfx.check()
        self.assertEqual(e, [])

    def test_identity_unchanged_by_costume(self):
        L = charfx.Library()
        for actor in ("alex_hospital", "alex_study", "alex_scene_b", "alex_companion"):
            self.assertEqual(L.identity_of(actor), "alex", actor)
        self.assertEqual({L.COSTUMES[c]["character"] for c in L.by_char["alex"]}, {"alex"})

    def test_legacy_outfits_map_to_costumes(self):
        L = charfx.Library()
        self.assertEqual(L.resolve_costume("alex", {"outfit": "tank_top"}), "alex_tank_top")
        self.assertEqual(L.resolve_costume("alex", {}), "alex_hoodie")
        self.assertEqual(L.resolve_costume("rose", {}), "rose_field")

    def test_legacy_timing_preserved(self):
        """Canonical metadata keeps every legacy frame list and fps (combat and scene timing unchanged)."""
        L = charfx.Library()
        M = L.META
        for cid, c in L.COSTUMES.items():
            s = c["sheet"]
            A = (M[s["atlas"]].get("chars") or {}).get(s["actor"]) if s.get("actor") else M[s["atlas"]]
            for aid, fr in (A.get("anims") or {}).items():
                if aid in (c.get("animations") or {}):
                    continue
                a = L.sheet_of(cid)["anims"][aid]
                self.assertEqual([f["f"] for f in a["frames"]], fr, f"{cid}.{aid}")
                fps = (A.get("fps") or {}).get(aid)
                if fps:
                    self.assertAlmostEqual(a["frames"][0]["ms"], 1000 / fps, places=6, msg=f"{cid}.{aid}")


class Coverage(unittest.TestCase):
    def test_report_flags_deliberately_missing_animations(self):
        fx = copy.deepcopy(FIX)
        L = lib(fx)
        orig_use = charfx.content_usage
        charfx.content_usage = lambda L_: {"npc": [{"level": "t", "actor": "other_actor", "anim": "dance_missing"}], "hero": [],
                                           "actions": [{"level": "t", "character": "tchar", "costume": "tchar_captive", "action": "tcast"}],
                                           "paired": [], "appearance": [], "attach": [], "cinematic_frames": [], "expressions": {}}
        try:
            rep = charfx.coverage(L)
        finally:
            charfx.content_usage = orig_use
        miss = {(i["costume"], i["anim"]) for i in rep["issues"]["missing_required_animation"]}
        self.assertIn(("other_default", "dance_missing"), miss)            # content-required, deliberately missing
        self.assertIn(("tchar_captive", "hurt"), miss)                     # engine-required for a playable costume
        self.assertTrue(any(i.get("action") == "tcast" and i.get("requirement") == "content" for i in rep["issues"]["unresolved_semantic_action"]))
        self.assertTrue(any(i.get("action") == "tdance" and i.get("requirement") == "speculative" for i in rep["issues"]["unresolved_semantic_action"]))
        self.assertIn("missing_anchor", rep["issues"])                     # tchar_formal holds tprop with no hand_r anchor
        needed = charfx.art_needed(rep)
        self.assertTrue(any(n["kind"] == "animation" and n["animation"] == "dance_missing" for n in needed))

    def test_real_report_and_cli(self):
        out = ROOT / "build" / "test_tmp" / "charfx"
        shutil.rmtree(out, ignore_errors=True)
        r = subprocess.run([sys.executable, str(ROOT / "tools" / "charfx.py"), "report", "--out", str(out)], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.loads((out / "character_coverage.json").read_text(encoding="utf-8"))
        self.assertIn("alex_hoodie", rep["costumes"])
        self.assertTrue((out / "character_coverage.md").read_text(encoding="utf-8").startswith("# Character & costume coverage"))
        # Rose's staff disguise really lacks talk/hurt (the engine shows her idle frame): reported, not hidden
        self.assertIn({"costume": "rose_hospital", "anim": "talk", "kind": "engine"}, rep["issues"]["missing_required_animation"])
        self.assertTrue(rep["memory"]["levels"]["level5_the_study"]["decoded_mb"] > 0)


class NodeRuntime(unittest.TestCase):
    def test_node_suite(self):
        node = shutil.which("node")
        if not node:
            self.skipTest("node not installed")
        r = subprocess.run([node, str(HERE / "charfx_node.cjs")], capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout[-3000:] + r.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=1)
