"""Case and his drones, 14 approved boards of 2026-12-30: originals untouched, sizes as measured, nobody stands in for Case, no word or rule changed by the art."""
import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art/source/act2_case_drones_2026_12_30"
FILES = {q["asset_id"]: q for q in json.loads((SRC / "PROVENANCE.json").read_text(encoding="utf-8"))["files"]}
META = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
KIT = json.loads((ROOT / "art/atlases/prototype/case_drone_kit.json").read_text(encoding="utf-8"))["frames"]
CAMPS = {"e1": "act2_e1_first_camp", "e2": "act2_e2_ostet", "e3": "act2_e3_hopes_crossing", "e4": "act2_e4_fourth_camp", "e5": "act2_e5_veyrac"}


def level(i):
    return json.loads((ROOT / f"content/levels/{i}/{i}.level.json").read_text(encoding="utf-8"))


def casts():
    for f in sorted(ROOT.glob("art/requests/act2r_*_2026_12_30.board_atlas.json")):
        M = json.loads(f.read_text(encoding="utf-8"))
        rec = json.loads((ROOT / M["library"] / "frames.json").read_text(encoding="utf-8"))["casts"]
        for C in M["casts"]:
            yield C, rec[C["id"]]


class CaseAndDrones(unittest.TestCase):
    def test_originals_are_the_delivered_bytes(self):
        handed = {b["id"]: b["sha256"] for b in json.loads((SRC / "handoff/source_manifest.json").read_text(encoding="utf-8"))["boards"]}
        self.assertEqual(handed, {i: hashlib.sha256((SRC / q["path"]).read_bytes()).hexdigest() for i, q in FILES.items()})
        self.assertEqual(len(handed), 14)

    def test_every_nominal_cell_is_cut(self):
        n = sum(len(C["characters"][c]["frames"]) for C, _ in casts() for c in C["characters"])
        boards = json.loads((SRC / "handoff/source_manifest.json").read_text(encoding="utf-8"))["boards"]
        again = 4                                                    # four standing drones are cut twice: as a figure and as a prop
        self.assertEqual(n + len(KIT) - again + len(list((ROOT / "art/sheets/case/portraits").glob("case_portrait_*.png"))), sum(len(b["frame_map"]) for b in boards))

    def test_case_stands_as_tall_as_evan(self):
        for C, rec in casts():
            for n, r in rec.items():
                if n.split("__")[1] in ("front", "side", "idle0", "walk0", "listen_pockets", "arms_folded", "remote_idle", "snap_prepare", "ritual_idle", "recover_exhausted"):
                    self.assertAlmostEqual(r["logical_height"] / 68, 1, delta=.03, msg=n)

    def test_flying_drones_hang_from_one_point(self):
        for C, rec in casts():
            for ch in C["characters"].values():
                for F in ch["frames"]:
                    if "anchor_px" in F:
                        self.assertEqual(F["lift"], 38, F["name"])

    def test_drawings_fit_and_keep_no_backing(self):
        import numpy as np
        from PIL import Image
        for C, rec in casts():
            w, h = (round(v * C["density"]) for v in C["cell"])
            for n, r in rec.items():
                x, y, pw, ph = r["placed"]
                self.assertTrue(x >= 0 and y >= 0 and x + pw <= w and y + ph <= h, n)
        for a in [C["atlas"] for C, _ in casts()] + ["art/atlases/prototype/case_drone_kit_atlas.webp"]:
            p = np.asarray(Image.open(ROOT / a).convert("RGBA")).astype(int)
            pink = (p[..., 3] > 40) & (np.minimum(p[..., 0], p[..., 2]) - p[..., 1] > 110)
            self.assertLess(pink.sum() / (p[..., 3] > 40).sum(), .0005, a)

    def test_nobody_stands_in_for_case(self):
        for code, lv in CAMPS.items():
            people = [n for r in level(lv)["rooms"] for n in r.get("npcs", [])]
            self.assertEqual([(n["character"], n["name"]) for n in people if n["id"] == f"{code}_case"], [("case", "Case")])
            self.assertNotIn("haven_officer", "".join(p.read_text(encoding="utf-8") for p in (ROOT / f"content/levels/{lv}").rglob("*.json")))

    def test_animations_of_the_camps_exist(self):
        have = META["case_cast"]["chars"]["case"]["anims"]
        for code, lv in CAMPS.items():
            n = next(n for r in level(lv)["rooms"] for n in r.get("npcs", []) if n["id"] == f"{code}_case")
            for a in [n["anim"], *[s["anim"] for s in n.get("anim_states", [])]]:
                self.assertIn(a, have)

    def test_the_civil_drone_and_the_construct_are_left_alone(self):
        """The recon drone is Case's; the civil inspection drone keeps its sheet; the construct is in no level and no enemy."""
        self.assertIn("inspection_drone", META["haven_constructs"]["chars"])
        used = [p.name for d in ("levels", "enemies") for p in (ROOT / "content" / d).rglob("*.json") if "attack_construct" in p.read_text(encoding="utf-8") or "case_ritual" in p.read_text(encoding="utf-8")]
        self.assertEqual(used, [])

    def test_portraits(self):
        P = json.loads((ROOT / "art/atlases/prototype/portraits.json").read_text(encoding="utf-8"))["chars"]["case"]
        self.assertEqual(len(P), 8)
        for d in ("a2d_e1_case", "a2d_e1_q0_camp"):
            D = json.loads((ROOT / f"content/levels/act2_e1_first_camp/dialogue/{d}.dialogue.json").read_text(encoding="utf-8"))
            self.assertLessEqual({n["expression"] for n in D["nodes"].values() if n.get("speaker") == "case" and "expression" in n}, set(P))

    def test_every_board_is_accounted_for(self):
        with open(ROOT / "art/sheets/act2_case_drones/INVENTORY.csv", newline="", encoding="utf-8") as f:
            rows = {r["asset_id"]: r for r in csv.DictReader(f)}
        self.assertEqual(set(rows), set(FILES))
        self.assertTrue(all(r["source_sha256"] == FILES[i]["sha256"] and r["status"] in ("integrated", "reserved") and r["author_review"] == "pending" for i, r in rows.items()))


if __name__ == "__main__":
    unittest.main()
