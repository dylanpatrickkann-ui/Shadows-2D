#!/usr/bin/env python3
"""Tests for tools/build_ai_context.py (no browser; Pillow + numpy for the preview test).

Run:  python tests/ai_context/test_build_ai_context.py
Writes only to temporary folders; the repo's ai_context/ is not touched.
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_ai_context as G  # noqa: E402

QUIET = lambda *a: None  # noqa: E731


def git_status():
    try:
        return subprocess.run(["git", "status", "--porcelain", "--untracked-files=no"], cwd=ROOT,
                              capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return None


def snapshot(out):
    return {p.relative_to(out).as_posix(): p.read_bytes() for p in sorted(out.rglob("*")) if p.is_file()}


class TextOutputs(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = Path(tempfile.mkdtemp())
        cls.out = cls.tmp / "ctx"
        cls.status_before = git_status()
        cls.r1 = G.build(cls.out, previews=False, log=QUIET)
        cls.snap1 = snapshot(cls.out)
        cls.r2 = G.build(cls.out, previews=False, log=QUIET)
        cls.snap2 = snapshot(cls.out)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def load(self, name):
        return json.loads((self.out / "registry" / name).read_text(encoding="utf-8"))

    def test_deterministic_and_incremental(self):
        self.assertEqual(self.snap1, self.snap2, "two runs must give byte-identical output")
        self.assertEqual(self.r2["text_written"], 0, "an unchanged repo must rewrite nothing")

    def test_repo_untouched(self):
        if self.status_before is not None:
            self.assertEqual(git_status(), self.status_before, "the generator must not modify tracked files")

    def test_expected_files(self):
        for f in ("INDEX.md", "DRIFT.md", "manifest.json", "registry/characters.json", "registry/assets_runtime.json",
                  "registry/assets_source.json", "registry/animations.json", "registry/levels.json",
                  "registry/dialogue.json", "registry/engine_capabilities.json", "registry/art_status.json",
                  "registry/environments.json", "registry/art_libraries.json"):
            self.assertTrue((self.out / f).is_file(), f)
        for f, b in self.snap1.items():
            self.assertLess(len(b), 1_000_000, f"{f} must stay under the 1 MB contents-API limit")

    def test_packs_exist_and_are_indexed(self):
        index = (self.out / "INDEX.md").read_text(encoding="utf-8")
        for c in self.load("characters.json")["characters"]:
            self.assertTrue((self.out / c["pack"].replace("ai_context/", "", 1)).is_file(), c["id"])
        for lv in self.load("levels.json")["levels"]:
            self.assertTrue((self.out / lv["pack"].replace("ai_context/", "", 1)).is_file(), lv["id"])
            self.assertIn(f"scenes/{lv['id']}.md", index)
        self.assertIn("ASSISTANT_PROTOCOL.md", index)

    def test_paths_hashes_dimensions(self):
        rt = self.load("assets_runtime.json")
        self.assertGreater(len(rt["assets"]), 50)
        for a in rt["assets"][:20]:
            self.assertTrue((ROOT / a["path"]).is_file(), a["path"])
            self.assertEqual(a["sha256"], G.sha256(a["path"]))
            self.assertEqual(a["pixels"], G.dims(a["path"]))
        anims = self.load("animations.json")["atlases"]
        rose = anims["rose"]
        self.assertEqual(rose["logical_cell"], [112, 112])   # HD since 2026-12-17: cell is atlas px (448 at res 4)
        self.assertEqual(rose["anims"]["walk"], 8)

    def test_approval_never_inferred_from_existence(self):
        allowed = set(G.APPROVAL_VOCAB) | {"other", "mixed"}
        for s in self.load("assets_source.json")["assets"]:
            self.assertIn(s["approval"], allowed, s["path"])
            if s["approval"] != "not_recorded":
                self.assertIn("evidence", s, f"{s['path']}: an approval needs a record")
        for k, st in self.load("art_status.json")["packages"].items():
            a = st["approval"]
            self.assertIn(a["approval"], allowed, k)
            if a["approval"] != "not_recorded":
                self.assertTrue(a.get("evidence") or a.get("records"), k)
            for track in ("resolution", "slicing", "atlas_packing", "engine_integration"):
                self.assertIn(track, st, k)
        # a file with no record stays not_recorded even though it exists
        self.assertEqual(G.approval_index().get("0" * 64), None)
        self.assertEqual(G.norm_status(None), "not_recorded")

    def test_engine_capabilities_match_docs(self):
        caps = self.load("engine_capabilities.json")
        for k in ("set_flag", "start_dialogue", "script", "end_level"):
            self.assertIn(k, caps["effects"])
        for k in ("flag", "not_flag", "all", "any", "not"):
            self.assertIn(k, caps["conditions"])
        d = caps["drift"]
        self.assertEqual(d["effects_undocumented"], [], "document new engine effects in design/rules/content-format.md")
        self.assertEqual(d["conditions_undocumented"], [])
        ack = set(G.CFG.get("acknowledged_drift", {}))
        self.assertEqual(set(d["effects_documented_not_in_engine"]) - ack, set())

    def test_check_mode(self):
        r = subprocess.run([sys.executable, str(ROOT / "tools/build_ai_context.py"), "--check", "--out", str(self.out)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        (self.out / "registry/levels.json").write_text("{}\n", encoding="utf-8")
        r = subprocess.run([sys.executable, str(ROOT / "tools/build_ai_context.py"), "--check", "--out", str(self.out)],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 1)
        G.build(self.out, previews=False, log=QUIET)   # restore for other tests


@unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow not installed")
class Previews(unittest.TestCase):
    def test_incremental_previews(self):
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / "ctx"
            sel = ["tim", "skyrail_plates_atlas"]
            r1 = G.build(out, previews=True, select=sel, log=QUIET)
            self.assertEqual(r1["previews"].get("built"), 2, r1)
            a = out / "previews/characters/tim.webp"
            b = out / "previews/environments/skyrail_plates_atlas.webp"
            self.assertTrue(a.is_file() and b.is_file())
            self.assertEqual(a.read_bytes()[:4], b"RIFF")
            mt = a.stat().st_mtime_ns
            r2 = G.build(out, previews=True, select=sel, log=QUIET)
            self.assertEqual(r2["previews"].get("built", 0), 0, r2)
            self.assertEqual(r2["previews"].get("unchanged"), 2)
            self.assertEqual(a.stat().st_mtime_ns, mt, "an unchanged preview must not be rewritten")
            man = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
            self.assertIn("previews/characters/tim.webp", man["previews"])
            r3 = G.build(out, previews=True, select=sel, force=True, log=QUIET)
            self.assertEqual(r3["previews"].get("built"), 2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
