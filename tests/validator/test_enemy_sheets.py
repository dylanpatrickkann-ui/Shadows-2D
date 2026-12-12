#!/usr/bin/env python3
"""Illustrated enemy atlas packaging contract. Run: python tests/validator/test_enemy_sheets.py"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))
import build_prototype as build


class EnemySheets(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        old_root = build.ROOT
        self.addCleanup(setattr, build, "ROOT", old_root)
        build.ROOT = Path(self.temp.name)
        folder = build.ROOT / "art/atlases/prototype"
        folder.mkdir(parents=True)
        self.path = "art/atlases/prototype/test.webp"
        (build.ROOT / self.path).touch()
        (folder / "atlas_meta.json").write_text(json.dumps({
            "test": {"names": ["idle0", "attack0"], "cols": 2, "cell": 512, "res": 4}
        }))
        self.enemies = {"test": {"render": {"kind": "brute", "sheet": {
            "atlas": "test", "asset": self.path, "anims": {"idle": ["idle0"], "attack": ["attack0"]}
        }}}}

    def test_asset_is_registered_and_normalized(self):
        result = build.enemy_sheet_assets(copy.deepcopy(self.enemies))
        asset = result["test"]["render"]["sheet"]["asset"]
        self.assertEqual(asset, "@asset:" + self.path)
        self.assertEqual(build.ASSET_RE.findall(json.dumps(result)), [self.path])
        self.assertEqual(build.enemy_sheet_assets(result), result)

    def test_placeholder_is_unchanged(self):
        data = {"foreman": {"render": {"kind": "brute"}}}
        self.assertEqual(build.enemy_sheet_assets(data), data)

    def test_invalid_fields_fail_before_packaging(self):
        cases = [
            ({"atlas": "unknown"}, "unknown atlas"),
            ({"asset": "art/missing.webp"}, "missing atlas image"),
            ({"asset": "../test.webp"}, "repo-relative"),
            ({"anims": {"idle": []}}, "idle animation required"),
            ({"anims": {"idle": ["missing"]}}, "invalid frame list"),
            ({"fps": 0}, "fps must be"),
        ]
        for patch, error in cases:
            with self.subTest(patch=patch):
                data = copy.deepcopy(self.enemies)
                data["test"]["render"]["sheet"].update(patch)
                with self.assertRaisesRegex(SystemExit, error):
                    build.enemy_sheet_assets(data)


if __name__ == "__main__":
    unittest.main()
