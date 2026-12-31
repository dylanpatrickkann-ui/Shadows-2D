"""The approved Act II prelude boards of 2026-12-30 (54): originals untouched, working copies reproducible, sizes as measured, every board accounted for."""
import csv
import hashlib
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "art/source/act2_prelude_2026_12_30"
MANIFESTS = sorted(ROOT.glob("art/requests/act2p_*_2026_12_30.board_atlas.json"))
FILES = {q["asset_id"]: q for q in json.loads((SRC / "PROVENANCE.json").read_text(encoding="utf-8"))["files"]}
META = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))


def casts():
    for f in MANIFESTS:
        M = json.loads(f.read_text(encoding="utf-8"))
        rec = json.loads((ROOT / M["library"] / "frames.json").read_text(encoding="utf-8"))["casts"]
        for C in M["casts"]:
            yield M, C, rec[C["id"]]


class PreludeArt(unittest.TestCase):
    def test_originals_are_the_delivered_bytes(self):
        bad = [i for i, q in FILES.items() if hashlib.sha256((SRC / q["path"]).read_bytes()).hexdigest() != q["sha256"]]
        self.assertEqual((len(FILES), len({q["sha256"] for q in FILES.values()}), len(MANIFESTS), bad), (54, 54, 10, []))

    def test_working_copies_are_what_the_tool_makes(self):
        r = subprocess.run([sys.executable, "tools/derive_act2_prelude.py", "--check"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_one_lunge_sheet(self):
        cut = {F["source"] for _, C, _ in casts() if C["id"] == "tulio_duel_cast" for F in C["characters"]["tulio_duel"]["frames"] if F["name"].startswith("lunge")}
        self.assertEqual(cut, {"TULIO-C2"})

    def test_people_keep_their_size(self):
        tall = {"mays": (66, "idle0 walk0 front hands_behind star_sign stand"), "imperial_guard": (76, "idle0 idle1 walk0 walk4"), "imperial_guard_b": (76, "idle0 walk0"), "tulio_duel": (77, "flourish0 thrust2 lunge0 wind_beckon parry0"),
                "couronne_pastor": (64, "idle0 pray look_up"), "evan_cou": (67, "smoke_point smoke_draw smoke_shape"), "emera_cou": (64, "look_down hold_chain"), "veraken_cou": (55, "knife_warn knife_low"),
                "pilgrim_a": (67, "idle0 step0"), "pilgrim_f": (61, "idle0 step0")}
        for _, C, rec in casts():
            for c in C["characters"]:
                for name in tall.get(c, (0, ""))[1].split():
                    h = rec[f"{c}__{name}"]["logical_height"]
                    self.assertAlmostEqual(h / tall[c][0], 1, delta=.09, msg=f"{c}.{name} is {h}")

    def test_the_hoodie_is_charcoal(self):
        """Alex's hoodie at the inn is a neutral dark grey, not brown (author, 2026-12-30)."""
        import numpy as np
        from PIL import Image
        m = META["act2p_inn_cast"]
        a = Image.open(ROOT / "art/atlases/prototype" / m["src"]).convert("RGBA")
        i = m["names"].index("alex_ai__asleep")
        x, y = i % m["cols"] * m["cw"], i // m["cols"] * m["cell"]
        px = np.asarray(a.crop((x, y, x + m["cw"], y + m["cell"]))).astype(int)
        ys, xs = np.nonzero(px[..., 3] > 250)
        mid = px[ys.min():ys.max(), xs.min() + (xs.max() - xs.min()) * 35 // 100:xs.min() + (xs.max() - xs.min()) * 55 // 100]
        r, g, b = np.median(mid[mid[..., 3] > 250][:, :3], axis=0)
        self.assertLess(max(r, g, b) - min(r, g, b), 14, (r, g, b))
        self.assertLess(max(r, g, b), 110)
        self.assertGreaterEqual(b + 4, r, "brown has more red than blue")

    def test_no_backing_left_in_the_paint(self):
        import numpy as np
        from PIL import Image
        for _, C, _ in casts():
            a = np.asarray(Image.open(ROOT / C["atlas"]).convert("RGBA")).astype(int)
            pink = (a[..., 3] > 40) & (np.minimum(a[..., 0], a[..., 2]) - a[..., 1] > 110)
            self.assertLess(pink.sum() / (a[..., 3] > 40).sum(), .0005, C["id"])

    def test_every_drawing_fits_its_cell(self):
        for _, C, rec in casts():
            w, h = (round(v * C["density"]) for v in C["cell"])
            for n, r in rec.items():
                x, y, pw, ph = r["placed"]
                self.assertTrue(x >= 0 and y >= 0 and x + pw <= w and y + ph <= h, f"{C['id']}.{n}: {r['placed']} in {w}x{h}")

    def test_every_board_is_accounted_for(self):
        with open(ROOT / "art/sheets/act2_prelude/INVENTORY.csv", newline="", encoding="utf-8") as f:
            rows = {r["asset_id"]: r for r in csv.DictReader(f)}
        self.assertEqual(set(rows), set(FILES))
        self.assertTrue(all(r["status"] in ("integrated", "reserved", "reference") and r["imported"] == "yes" for r in rows.values()))
        self.assertTrue(all(r["source_sha256"] == FILES[i]["sha256"] for i, r in rows.items()))

    def test_animations_name_drawings_that_exist(self):
        for _, C, _ in casts():
            m = META[C["meta_id"]]
            for c, A in m["chars"].items():
                for an, fr in A["anims"].items():
                    self.assertLessEqual(set(fr), set(m["names"]), f"{c}.{an}")

    def test_ways_out_of_the_resized_rooms(self):
        """Inside the room, on its floor, no two on top of each other (a resize once laid the docks' street door over the way back to the gate)."""
        for lv in ("act2_couronne_streets", "act2_couronne_mist", "act2_couronne_outskirts", "act2_alainne_inn"):
            for r in json.loads((ROOT / f"content/levels/{lv}/{lv}.level.json").read_text(encoding="utf-8"))["rooms"]:
                A = [(e["id"], e["area"]) for e in r.get("exits") or []]
                for i, (n, a) in enumerate(A):
                    self.assertTrue(0 <= a["x"] and a["x"] + a["w"] <= r["size"]["w"] and a["y"] < r["floor"]["bottom"], f"{r['id']}.{n}: {a}")
                    for m, b in A[i + 1:]:
                        self.assertFalse(a["x"] < b["x"] + b["w"] and b["x"] < a["x"] + a["w"] and a["y"] < b["y"] + b["h"] and b["y"] < a["y"] + a["h"], f"{r['id']}: {n} on {m}")


if __name__ == "__main__":
    unittest.main()
