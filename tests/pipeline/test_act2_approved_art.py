"""The approved Act II boards of 2026-12-30: originals untouched, working copies reproducible, the rejected drawing nowhere, sizes as measured."""
import csv
import hashlib
import json
import statistics
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art/source/act2_approved_2026_12_30"
MANIFESTS = sorted(ROOT.glob("art/requests/act2_*_2026_12_30.board_atlas.json"))
FILES = {q["asset_id"]: q for q in json.loads((SRC / "PROVENANCE.json").read_text(encoding="utf-8"))["files"]}
META = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))


def casts():
    for f in MANIFESTS:
        M = json.loads(f.read_text(encoding="utf-8"))
        rec = json.loads((ROOT / M["library"] / "frames.json").read_text(encoding="utf-8"))["casts"]
        for C in M["casts"]:
            yield M, C, rec[C["id"]]


class ApprovedArt(unittest.TestCase):
    def test_originals_are_the_approved_bytes(self):
        bad = [i for i, q in FILES.items() if hashlib.sha256((SRC / q["path"]).read_bytes()).hexdigest() != q["sha256"]]
        self.assertEqual((len(MANIFESTS), bad), (7, []))

    def test_working_copies_are_what_the_tool_makes(self):
        r = subprocess.run([sys.executable, "tools/derive_act2_approved.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_the_rejected_drawing_is_nowhere(self):
        for M, C, _ in casts():
            for c, A in C["characters"].items():
                for F in A["frames"]:
                    if F["source"] == "RN-09":
                        x, y, w, h = F["rect"]
                        self.assertFalse(x + w > 1069 + 40 and y < 480, f"{c}.{F['name']} cuts RN-09 top right")

    def test_people_keep_their_size(self):
        tall = {"gretta": (75, "idle0 idle1 neutral offer lift_up run0 walk1"), "gretta_axe": (75, "rest lower guard_high invoke0"), "rainoc": (70, "idle0 walk2 explain arms_crossed gather hold_chest"),
                "rainoc_blades": (70, "stand hilts draw"), "attendant": (64, "idle walk1 tray"), "alex_crow": (66, "stand heed"), "rose_av": (67, "idle"), "crow": (13, "idle0 look3 step0 land5")}
        for _, C, rec in casts():
            for c in C["characters"]:
                for name in tall.get(c, (0, ""))[1].split():
                    h = rec[f"{c}__{name}"]["logical_height"]
                    self.assertAlmostEqual(h / tall[c][0], 1, delta=.09, msg=f"{c}.{name} is {h}")

    def test_no_backing_left_in_the_paint(self):
        import numpy as np
        from PIL import Image
        for _, C, _ in casts():
            a = np.asarray(Image.open(ROOT / C["atlas"]).convert("RGBA")).astype(int)
            pink = (a[..., 3] > 40) & (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 110)
            self.assertLess(pink.sum() / (a[..., 3] > 40).sum(), .0005, C["id"])

    def test_every_board_is_accounted_for(self):
        with open(ROOT / "art/sheets/act2_approved/INVENTORY.csv", newline="", encoding="utf-8") as f:
            rows = {r["asset_id"]: r for r in csv.DictReader(f)}
        self.assertEqual(set(rows), set(FILES))
        self.assertTrue(all(r["status"] in ("integrated", "library", "reference") for r in rows.values()))

    def test_animations_name_drawings_that_exist(self):
        for _, C, _ in casts():
            m = META[C["meta_id"]]
            for c, A in m["chars"].items():
                for an, fr in A["anims"].items():
                    self.assertLessEqual(set(fr), set(m["names"]), f"{c}.{an}")
        self.assertGreater(statistics.mean(len(m["names"]) for m in (META[C["meta_id"]] for _, C, _ in casts())), 15)


if __name__ == "__main__":
    unittest.main()
