"""Imperial irregulars, package A11 of 2026-12-31: originals untouched, the two replacement drawings used, sizes as measured."""
import csv
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art/source/act2_irregulars_2026_12_31"
META = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
KIT = json.loads((ROOT / "art/atlases/prototype/irregulars_kit.json").read_text(encoding="utf-8"))["frames"]
MEN = {"bandit": 68, "bandit_b": 68, "brigand": 72, "highwayman": 68, "poacher": 68}
ENEMIES = {k: json.loads((ROOT / f"content/enemies/{k}.enemy.json").read_text(encoding="utf-8")) for k in ("bandit", "brigand", "highwayman", "poacher")}


def handed():
    with open(SRC / "handoff/MANIFEST.csv", newline="", encoding="utf-8") as f:
        return {r["sheet_id"]: r for r in csv.DictReader(f)}


def request(g):
    return json.loads((ROOT / f"art/requests/act2i_{g}_2026_12_31.board_atlas.json").read_text(encoding="utf-8"))


def frames(g):
    return [F for C in request(g)["casts"] for A in C["characters"].values() for F in A["frames"]]


def level(i):
    return json.loads((ROOT / f"content/levels/{i}/{i}.level.json").read_text(encoding="utf-8"))


class Irregulars(unittest.TestCase):
    def test_originals_are_the_delivered_bytes(self):
        M = handed()
        self.assertEqual(len(M), 40)
        for i, r in M.items():
            self.assertEqual(hashlib.sha256((SRC / r["file"]).read_bytes()).hexdigest(), r["sha256"], i)

    def test_every_usable_pose_is_cut_once(self):
        poses = [(F["source"], tuple(F["rect"])) for g in MEN for F in frames(g)]
        self.assertEqual((len(poses), len(set(poses)), len(KIT)), (372, 372, 12))     # 372 cells, two of them flawed, two replacements

    def test_the_two_flawed_drawings_are_replaced(self):
        for g, board, cols, rows, cell in (("brigand", "BRIGAND-08", 4, 3, (1, 2)), ("poacher", "POACHER-08", 4, 3, (2, 2))):
            r = handed()[board]
            w, h = int(r["width_px"]) / cols, int(r["height_px"]) / rows
            at = {(int((F["rect"][0] + F["rect"][2] / 2) // w), int((F["rect"][1] + F["rect"][3] / 2) // h)) for F in frames(g) if F["source"] == board}
            self.assertEqual(len(at), 11)
            self.assertNotIn(cell, at)
            self.assertEqual(len([F for F in frames(g) if F["source"].startswith(board + "-F")]), 1)

    def test_the_bow_never_changes_hands_in_an_animation(self):
        for c in ("irr_poacher", "irr_poacher_scene"):
            self.assertNotIn("__swap", "".join(f for L in META[c + "_cast"]["chars"][c]["anims"].values() for f in L))

    def test_standing_heights(self):
        for g, h in MEN.items():
            rec = json.loads((ROOT / f"art/sheets/act2_irregulars/{g}/frames.json").read_text(encoding="utf-8"))["casts"]
            for C in rec.values():
                for n, r in C.items():
                    if n.split("__")[1] in ("front", "side", "idle0", "walk0", "talk"):
                        self.assertAlmostEqual(r["logical_height"] / h, 1, delta=.04, msg=n)

    def test_drawings_fit_and_nobody_brings_a_neighbour(self):
        import numpy as np
        from PIL import Image
        from scipy import ndimage as ndi
        for g in MEN:
            rec = json.loads((ROOT / f"art/sheets/act2_irregulars/{g}/frames.json").read_text(encoding="utf-8"))["casts"]
            for C in request(g)["casts"]:
                M = META[C["id"]]
                a = np.asarray(Image.open(ROOT / C["atlas"]))[..., 3]
                for i, n in enumerate(M["names"]):
                    x, y, w, h = rec[C["id"]][n]["placed"]
                    self.assertTrue(x >= 0 and y >= 0 and x + w <= M["cw"] and y + h <= M["cell"], n)
                    q = a[i // M["cols"] * M["cell"]:, i % M["cols"] * M["cw"]:][:M["cell"], :M["cw"]] > 90
                    lab, k = ndi.label(ndi.binary_dilation(q, iterations=2))
                    loose = sorted(int((q & (lab == j + 1)).sum()) for j in range(k))[:-1]
                    lying = n.split("__")[1][:4] in ("fall", "yiel")              # a weapon let go; elsewhere only bits of a bowstring
                    self.assertLess(max(loose, default=0), 2000 if lying else 40, n)

    def test_enemies_are_drawn(self):
        for k, e in ENEMIES.items():
            self.assertEqual((e["render"]["kind"], e["render"]["char"]), ("sprite", "irr_" + k))
        self.assertIn(ENEMIES["poacher"]["render"]["projectile"]["frame"], KIT)

    def test_bandits_come_in_two_looks_wherever_two_fight(self):
        for lv in ("act2_a1_alainne", "act2_a2_calais", "act2_a5_mireval", "act2_e1_first_camp", "act2_s1_refugee_camp", "act2_s4_valcroix"):
            for r in level(lv)["rooms"]:
                for en in r.get("encounters", []):
                    for wv in en["waves"]:
                        looks = [s.get("render", {}).get("char", "irr_bandit") for s in wv["spawns"] if s["enemy_type"] == "bandit"]
                        self.assertEqual(looks, [("irr_bandit", "irr_bandit_b")[i % 2] for i in range(len(looks))], en["id"])

    def test_the_seven_are_the_same_men_before_and_in_the_fight(self):
        road = next(r for r in level("act2_a1_alainne")["rooms"] if r["id"] == "a1_road")
        scene = sorted(n["character"] for n in road["npcs"] if n["id"].startswith(("a1_lead", "a1_ban", "a1_bow")))
        fight = sorted(s.get("render", {}).get("char") or ENEMIES[s["enemy_type"]]["render"]["char"] for s in road["encounters"][0]["waves"][0]["spawns"])
        self.assertEqual((len(fight), scene), (7, fight))
        self.assertEqual(road["encounters"][0]["reactions"], [{"on": "start", "do": [{"set_flag": "power_devour_alex"}, {"devour": "leader"}]}])

    def test_every_board_is_accounted_for(self):
        with open(ROOT / "art/sheets/act2_irregulars/INVENTORY.csv", newline="", encoding="utf-8") as f:
            rows = {r["asset_id"]: r for r in csv.DictReader(f)}
        M = handed()
        self.assertEqual(set(rows), set(M))
        self.assertTrue(all(r["source_sha256"] == M[i]["sha256"] and r["status"] in ("integrated", "reserved") and r["author_review"] == "pending" for i, r in rows.items()))


if __name__ == "__main__":
    unittest.main()
