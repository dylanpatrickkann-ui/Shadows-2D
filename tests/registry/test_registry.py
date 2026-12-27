"""New levels, casts and kits register themselves, and nothing the page shows is registered twice (tools/registry.py). No browser."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/godot")]
import registry as R  # noqa: E402


class Registry(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.root = Path(t.name)
        for f in ["art/registry.json", "content/level_registry.json", *(p.relative_to(ROOT) for p in (ROOT / R.PROTO).glob("*.json"))]:
            (self.root / f).parent.mkdir(parents=True, exist_ok=True)
            (self.root / f).write_bytes((ROOT / f).read_bytes())
        (self.root / "content/levels").mkdir()
        R.level_files.cache_clear()
        self.addCleanup(R.level_files.cache_clear)

    def level(self, i, **more):
        text = (ROOT / "content/levels/_template_level/_template.level.json").read_text(encoding="utf-8").replace("__ID__", i).replace("__NAME__", "New")
        d = self.root / "content/levels" / i
        d.mkdir()
        (d / f"{i}.level.json").write_text(json.dumps(json.loads(text) | more))

    def test_a_new_level_needs_only_its_folder(self):
        self.level("zz_a")
        self.assertIn("zz_a", R.unlisted_levels(self.root))
        T = R.runtime_tables(self.root)["levels"]["zz_a"]
        self.assertEqual((T["key"], T["start"], T["party"]), ("zz_a", "zz_a_street", ["evan"]))
        self.assertEqual(T["styles"]["zz_a_street"], {"d": "res", "grid": [0, 0]})
        self.assertIn("zz_a", R.page_levels(self.root)["levels"])

    def test_a_new_cast_and_kit_need_only_their_own_files(self):
        free = len(R.art(self.root)["kits"])
        meta = json.loads((self.root / R.PROTO / "atlas_meta.json").read_text())
        meta["zz_cast"] = {"src": "zz.webp", "cell": 224, "ax": 112, "ay": 214, "res": 2, "cols": 1, "names": ["a0"], "chars": {"zz_person": {"anims": {"idle": ["a0"]}}}}
        (self.root / R.PROTO / "atlas_meta.json").write_text(json.dumps(meta))
        (self.root / R.PROTO / "zz_kit.json").write_text(json.dumps({"im": free, "atlas": "zz_kit.webp", "frames": {"zz_f": {"x": 0, "y": 0, "w": 1, "h": 1}}}))
        T = R.runtime_tables(self.root)
        self.assertEqual(T["atlases"][T["nsh"]["zz_person"][0]]["src"], R.PROTO + "zz.webp")
        self.assertEqual((T["meta"]["zz_person"]["cell"], T["meta"]["zz_person"]["ax"]), (112, 56))       # logical pixels
        self.assertEqual(T["kit_images"][free], R.PROTO + "zz_kit.webp")
        self.assertEqual(R.kit_frames(self.root)[0]["zz_f"]["im"], free)
        self.assertEqual(R.page_art(self.root)["casts"]["zz_cast"], "@asset:" + R.PROTO + "zz.webp")

    def test_a_kit_with_a_taken_number_says_which_is_free(self):
        (self.root / R.PROTO / "zz_kit.json").write_text(json.dumps({"im": 3, "atlas": "z.webp", "frames": {"a": {}}}))
        with self.assertRaises(SystemExit) as e:
            R.art(self.root)
        self.assertIn(str(len(json.loads((ROOT / "art/registry.json").read_text())["kits"])), str(e.exception))

    def test_the_repo_itself_is_consistent(self):
        R.level_files.cache_clear()
        self.assertEqual(R.main(), 0)
        keys = [v["key"] for v in R.level_table().values()]
        self.assertEqual(len(keys), len(set(keys)))

    def test_a_draft_replaces_the_saved_level_in_the_preview_only(self):
        import build_content as bc
        i = "level1_errand"
        R.level_files.cache_clear()
        J = json.loads((ROOT / R.level_files()[i]).read_text(encoding="utf-8"))
        J["rooms"][0]["name"] = "Draft"
        self.assertEqual(bc.build({i: J})["levels"][i]["rooms"][0]["name"], "Draft")
        self.assertNotEqual(bc.build()["levels"][i]["rooms"][0]["name"], "Draft")


if __name__ == "__main__":
    unittest.main()
