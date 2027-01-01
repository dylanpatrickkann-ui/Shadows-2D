"""Static acceptance of the author-directed Alainne arrival detour.
Run: python tests/couronne/test_alainne_forest.py
Actual AI flight/reactions: engine/godot/tests/forest_wildlife.gd.
"""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from ai_checks import ai_checks

LEVEL_ID = "act2_alainne_arrival"
L = ROOT / "content/levels" / LEVEL_ID
FOREST = {"av_forest_trail", "av_forest_glade", "av_forest_den"}
Q = "act2_av_arrival"
CS = ROOT / "content/levels/act2_couronne_streets"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def walk(n):
    if isinstance(n, dict):
        yield n
        for v in n.values():
            yield from walk(v)
    elif isinstance(n, list):
        for v in n:
            yield from walk(v)

class Forest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.level = read(L / (LEVEL_ID + ".level.json"))
        cls.rooms = {r["id"]:r for r in cls.level["rooms"]}
        cls.flags = {f["id"] for f in read(ROOT/"content/flags.json")["flags"]}
        cls.spawns = {s["id"]:s for name in FOREST for en in cls.rooms[name]["encounters"]
                      for wave in en["waves"] for s in wave["spawns"]}

    def test_links_and_walk_bounds(self):
        for room in self.rooms.values():
            for e in room.get("exits", []):
                dest = self.rooms[e["to_room"]]
                s = dest["spawns"][e["to_spawn"]]
                self.assertTrue(0 <= s["x"] <= dest["size"]["w"])
                self.assertTrue(dest["floor"]["walk_top"] <= s["y"] <= dest["floor"]["bottom"])
                self.assertTrue(any(back["to_room"] == room["id"] for back in dest["exits"]))
        self.assertEqual({r for r in self.rooms if r.startswith("av_forest_")}, FOREST)

    def test_short_route_and_optional_hunting(self):
        edge = self.rooms["av_edge"]["exits"][0]
        self.assertEqual(edge["locked_if"], {"objective":{"quest":Q,"id":"carry","done":False}})
        self.assertEqual(edge["to_room"], "av_forest_trail")
        trail = self.rooms["av_forest_trail"]
        self.assertEqual(trail["exits"][0]["to_room"], "av_village")
        self.assertNotIn("locked_if", trail["exits"][0])
        self.assertTrue(any(e["to_room"]=="av_forest_glade" for e in trail["exits"]))
        self.assertEqual(self.rooms["av_village"]["exits"][0]["to_room"], "av_forest_trail")
        self.assertTrue(any(e["to_room"]=="av_forest_den" for e in self.rooms["av_forest_glade"]["exits"]))
        for r in FOREST:
            for ex in self.rooms[r]["exits"]:
                self.assertNotIn("locked_if", ex)
        original = [r for r in self.rooms.values() if r["id"] not in FOREST]
        self.assertEqual({r["id"] for r in original}, {"av_edge","av_village","av_tavern"})

    def test_input_restrictions_local_to_forest(self):
        self.assertEqual(self.level["player"]["disabled"], ["board","attack","offense"])
        for r in FOREST:
            self.assertEqual(self.rooms[r]["disabled"], ["board"])
        for r in self.rooms.values():
            if r["id"] not in FOREST:
                self.assertNotIn("disabled",r)

    def test_wildlife_only_and_no_locked_fights(self):
        for r in FOREST:
            for en in self.rooms[r]["encounters"]:
                self.assertTrue(en["ambient"])
                self.assertFalse(en["lock_room"])
            self.assertFalse(self.rooms[r].get("npcs"))
        for s in self.spawns.values():
            archetype = read(ROOT/"content/enemies"/(s["enemy_type"]+".enemy.json"))
            self.assertEqual(archetype["family"],"beast")
            self.assertFalse(archetype["eldritch"])
        self.assertEqual(self.spawns["av_forest_wolf"]["ai"]["vars"]["follower"], 1)
        self.assertIn("canid_affinity", read(ROOT/"content/enemies/wolf.enemy.json")["ai"]["use"])

    def test_rewards_and_escape_flags(self):
        rewards = []
        for r in FOREST:
            room = self.rooms[r]
            for en in room["encounters"]:
                (s,) = en["waves"][0]["spawns"]
                f, d = s["ai"]["add_reactions"]
                self.assertEqual(f["on"], "fled")
                self.assertEqual(d["on"], "death")
                self.assertEqual(set(f["do"][0]), {"set_flag"})
                g = f["do"][0]["set_flag"]
                self.assertIn(g, self.flags)
                self.assertIn({"set_flag":g}, d["do"])
                trigger = next(t for t in room["triggers"]
                               if {"start_encounter":en["id"]} in t["effects"])
                self.assertEqual(trigger["if"], {"not_flag":g})
                self.assertTrue(trigger["once"], "ambient spawns must not stall the story walker")
                found = [e["give_item"] for e in d["do"] if "give_item" in e]
                if s["enemy_type"] in ("deer","rabbit"):
                    self.assertEqual(len(found),1)
                    self.assertEqual(found[0]["id"], "raw_game_meat")
                    self.assertEqual(s["ai"]["disposition"]["rules"]["flight_committed"]["is"], "afraid")
                    self.assertEqual(s["ai"]["states"]["flee"]["on_enter"], [{"set":{"flight_committed":1}}])
                    if s["enemy_type"] == "rabbit":
                        self.assertEqual(s["ai"]["disposition"]["rules"]["startled"]["if"]["all"], [{"player_within":170}])
                    rewards.append(found[0]["reward"])
                else:
                    self.assertFalse(found)
        self.assertEqual(len(set(rewards)),len(rewards))
        self.assertEqual(len(rewards),3)
        self.assertEqual(read(ROOT/"content/items/raw_game_meat.item.json")["kind"],"material")

    def test_dialogue_and_flags(self):
        av_dialogues = {p.stem.split(".")[0] for p in (L/"dialogue").glob("a2d_av_forest_*.dialogue.json")}
        self.assertEqual(av_dialogues, {"a2d_av_forest_wolf","a2d_av_forest_hunt"})
        cs = read(CS / "act2_couronne_streets.level.json")
        res = next(r for r in cs["rooms"] if r["id"]=="cs_residential")
        t = next(t for t in res["triggers"] if t["id"]=="drug_study_talk")
        self.assertNotEqual(t.get("on"), "interact")
        self.assertTrue(t["until_ready"])
        self.assertIn({"set_flag":"act2_cs_exp_drug_study"},t["effects"])
        self.assertIn("act2_cs_exp_drug_study", self.flags)
        for room in [self.rooms[r] for r in FOREST] + [res]:
            for d in walk(room):
                for key in ["set_flag","not_flag","flag"]:
                    if key in d:
                        self.assertIn(d[key], self.flags)
        for p in list((L/"dialogue").glob("a2d_av_forest_*.dialogue.json")) + [CS/"dialogue/a2d_cs_exp_drug_study.dialogue.json"]:
            d = read(p)
            at = d["entry"][0]["node"]
            seen = set()
            while at != "@end":
                self.assertNotIn(at,seen)
                seen.add(at)
                at = d["nodes"][at]["next"]
            self.assertEqual(seen,set(d["nodes"]))

    def test_real_ai_validator(self):
        paths = [(ROOT/"content/ai"/(m+".ai.json"), "ai_module")
                 for m in ["wildlife_prey","canid_affinity","pack_hunter","melee_brawler"]]
        paths.extend((ROOT/"content/enemies"/(e+".enemy.json"),"enemy")
                     for e in ["deer","rabbit","wolf","mountain_lion"])
        paths.append((L/(LEVEL_ID+".level.json"),"level"))
        self.assertEqual(ai_checks([(str(p),t,read(p)) for p,t in paths]), [])

if __name__=="__main__":
    unittest.main()
