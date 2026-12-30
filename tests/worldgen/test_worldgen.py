#!/usr/bin/env python3
"""World generator (tools/worldgen.py): python tests/worldgen/test_worldgen.py"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import validate  # noqa: E402
import worldgen as W  # noqa: E402

R = W.RULES
VILLAGE = {"id": "zz_gen", "seed": 7, "places": [{"id": "road", "kind": "woodland_road"}, {"id": "town", "kind": "village", "enter": ["inn", "smithy", "store"]}, {"id": "pass", "kind": "rocky_pass"}]}


def master(level, room):
    L = json.loads((ROOT / f"content/levels/{level}/{level}.level.json").read_text(encoding="utf-8"))
    return next(r for r in L["rooms"] if r["id"] == room)


class Rules(unittest.TestCase):
    def test_every_piece_is_approved_art(self):
        """A piece may only name a frame of a registered kit."""
        def names(o):
            if isinstance(o, dict):
                for k, v in o.items():
                    yield from names(k)
                    yield from names(v)
            elif isinstance(o, list):
                for v in o:
                    yield from names(v)
            elif isinstance(o, str) and o.startswith(("imp_", "wld_", "tsd_")):
                m = W.PIECE.match(o)
                yield from (m[1] if m else o).split("|")
        self.assertEqual([n for n in names(R) if n not in W.KIT], [])

    def test_names_resolve(self):
        for I in R["interiors"].values():
            for g in I["need"] + I["fill"] + I["islands"]:
                self.assertIn(g, R["indoor_groups"])
        for O in R["outdoors"].values():
            self.assertTrue(set(O.get("lots", [])) <= set(R["lots"]) and set(O.get("groups", [])) <= set(R["camp_groups"]))
        for L in R["lots"].values():
            self.assertIn(L["building"], R["doors"])
            self.assertIn(L["inside"], R["interiors"])


class Places(unittest.TestCase):
    def test_every_kind_can_be_walked(self):
        for kind in [*R["interiors"], *R["outdoors"]]:
            for seed in (1, 2, 3):
                with self.subTest(kind=kind, seed=seed):
                    L, notes = W.level({"id": "zz_gen", "seed": seed, "places": [{"id": "a", "kind": "clearing"}, {"id": "b", "kind": kind}, {"id": "c", "kind": "clearing"}]})
                    self.assertEqual([n for n in notes if ": error: " in n], [])

    def test_ruined_and_dark(self):
        for kind in ("village", "refugee_camp", "garrison"):
            _, notes = W.level({"id": "zz_gen", "damage": 1, "time": "night", "places": [{"kind": kind}]})
            self.assertEqual([n for n in notes if ": error: " in n], [])

    def test_same_seed_same_place(self):
        self.assertEqual(W.level(VILLAGE), W.level(VILLAGE))
        self.assertNotEqual(W.level(VILLAGE)[0]["rooms"], W.level({**VILLAGE, "seed": 8})[0]["rooms"])


class Levels(unittest.TestCase):
    def setUp(self):
        self.L, self.notes = W.level(VILLAGE)
        self.rooms = {r["id"]: r for r in self.L["rooms"]}

    def test_schema(self):
        self.assertEqual(validate.schema_errors("zz_gen", "level", self.L), [])
        docs = [("zz_gen", "level", self.L)]
        self.assertEqual(validate.camera_checks(docs)[0] + validate.kit_checks(docs), [])

    def test_every_exit_has_a_way_back(self):
        for r in self.rooms.values():
            for e in r["exits"]:
                to = self.rooms[e["to_room"]]
                self.assertIn(e["to_spawn"], to["spawns"])
                self.assertIn(r["id"], [b["to_room"] for b in to["exits"]])

    def test_doors_are_where_the_art_has_them(self):
        town = self.rooms["town"]
        for e in town["exits"]:
            if e["kind"] == "door":
                lot = R["lots"][e["to_room"].removeprefix("town_")]
                x = e["area"]["x"] + e["area"]["w"] / 2
                spots = [p["pos"]["x"] + (R["doors"][p["sprite"]] - .5) * W.size(p["sprite"])[0] for p in town["props"] if p["sprite"] == lot["building"]]
                self.assertTrue(any(abs(x - s) < 1 for s in spots), e["id"])

    def test_no_story(self):
        text = json.dumps(self.L)
        for word in ("dialogue", "quest", "set_flag", "enemy_type", "give_item"):
            self.assertNotIn(f'"{word}"', text)

    def test_bad_briefs(self):
        for b in ({"id": "Bad Id", "places": []}, {"id": "a", "places": [{"kind": "moon"}]}, {"id": "a", "places": [{"kind": "village", "enter": ["casino"]}]},
                  {"id": "a", "places": [{"kind": "clearing", "enter": ["inn"]}]}, {"id": "a", "places": [{"id": "x", "kind": "clearing"}, {"id": "x", "kind": "clearing"}]}):
            with self.assertRaises(SystemExit):
                W.level(b)


class Redress(unittest.TestCase):
    def test_story_stays(self):
        for level, room, kind in (("act2_a1_alainne", "a1_inn", "tavern"), ("act2_a1_alainne", "a1_square", "village"), ("act2_a2_calais", "a2_market", "market_town")):
            with self.subTest(room=room):
                old = master(level, room)
                before = json.dumps(old, sort_keys=True)
                new, bad = W.redress(old, kind, 1)
                self.assertEqual(json.dumps(old, sort_keys=True), before)
                own = (f"{room}_bg_", f"{room}_set_")
                rest = lambda r: [p for p in r["props"] if not p["id"].startswith(own)]  # noqa: E731
                self.assertEqual(rest(new), rest(old))
                for k in old:
                    if k not in ("props", "background", "background_motion", "camera", "lighting", "ambient", "floor", "notes"):
                        self.assertEqual(new[k], old[k], k)
                self.assertEqual([m for s, m in bad if s == "error"], [])

    def test_blocked_way_is_found(self):
        r = {"size": {"w": 300}, "floor": {"walk_top": 242, "bottom": 340}, "spawns": {"a": {"x": 20, "y": 300}, "b": {"x": 280, "y": 300}},
             "props": [{"id": "wall", "solid": True, "footprint": {"x": 140, "y": 200, "w": 20, "h": 160}}]}
        self.assertEqual(W.reach(r)[0], ["spawn b"])


if __name__ == "__main__":
    unittest.main()
