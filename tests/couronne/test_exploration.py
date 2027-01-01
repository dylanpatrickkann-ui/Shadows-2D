"""Static acceptance checks for Couronne's author-directed exploration greybox.
Run from any checkout: python tests/couronne/test_exploration.py.
These tests do not replace the Godot walking/controller tests.
"""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
LEVEL = ROOT / "content/levels/act2_couronne_streets"
LEVEL_ID = "act2_couronne_streets"
BASE_QUEST = "act2_cs_thief"
DRAFT = "act2_cs_exp_"

def read(path):
    return json.loads(path.read_text(encoding="utf-8"))

def nodes(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from nodes(v)
    elif isinstance(x, list):
        for v in x:
            yield from nodes(v)

class Couronne(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.level = read(LEVEL / (LEVEL_ID + ".level.json"))
        cls.rooms = {r["id"]: r for r in cls.level["rooms"]}
        cls.dialogues = {d["id"]: d for p in (LEVEL / "dialogue").glob("*.dialogue.json") if (d := read(p))}
        cls.flags = {f["id"] for f in read(ROOT / "content/flags.json")["flags"]}
        cls.quest = read(ROOT / "content/quests/act2_cs_thief.quest.json")

    def test_exits_and_spawns(self):
        self.assertEqual(len(self.rooms), len(self.level["rooms"]))
        for room in self.rooms.values():
            for e in room.get("exits", []):
                with self.subTest(room=room["id"], exit=e["id"]):
                    self.assertIn(e["to_room"], self.rooms)
                    dest = self.rooms[e["to_room"]]
                    self.assertIn(e["to_spawn"], dest["spawns"])
                    sp = dest["spawns"][e["to_spawn"]]
                    self.assertTrue(0 <= sp["x"] <= dest["size"]["w"])
                    self.assertTrue(dest["floor"]["top"] <= sp["y"] <= dest["floor"]["bottom"])

    def test_freely_explorable_loops(self):
        def reach(skip=None, opened=()):
            seen, todo = set(), ["cs_gate"]
            while todo:
                r = todo.pop()
                if r in seen: continue
                seen.add(r)
                for e in self.rooms[r].get("exits", []):
                    if (r, e["to_room"]) == skip: continue
                    lock = e.get("locked_if")
                    if lock and lock.get("not_flag") not in opened: continue
                    todo.append(e["to_room"])
            return seen
        open_rooms = {"cs_gate","cs_square","cs_market","cs_temple","cs_residential","cs_docks","cs_warehouse_yard","cs_backstreets","cs_slums"}
        self.assertEqual(reach(), open_rooms)
        # Never depend on the original gate to harbor corridor alone.
        self.assertEqual(reach(("cs_gate","cs_docks")), open_rooms)
        self.assertEqual(reach(("cs_docks","cs_backstreets")), open_rooms)
        self.assertEqual(reach(opened=(DRAFT+"warehouse_unlocked", DRAFT+"loading_clear")), open_rooms|{"cs_warehouse_loading","cs_warehouse_store"})

    def test_plot_preserved(self):
        self.assertEqual(self.quest["on_complete"], [{"end_level":"act2_alainne_inn"}])
        self.assertEqual([o["id"] for s in self.quest["stages"] for o in s["objectives"]],
                         ["docks","passage","missing","kid","snag","mind","guards","run","ritual","summoning"])
        for origin in ("cs_docks","cs_slums"):
            e = next(e for e in self.rooms[origin]["exits"] if e["to_room"]=="cs_alley")
            self.assertEqual(e["locked_if"], {"objective":{"quest":BASE_QUEST,"id":"missing","done":False}})
        self.assertFalse(any(n["character"].startswith("veraken") for n in self.rooms["cs_slums"]["npcs"]))
        self.assertTrue(any(n["character"]=="gretta" for n in self.rooms["cs_temple"]["npcs"]))
        for room,tid in [("cs_gate","arrival"),("cs_docks","docks")]:
            t = next(t for t in self.rooms[room]["triggers"] if t["id"]==tid)
            self.assertNotEqual(t.get("on"),"interact")
            self.assertGreater(t["area"]["x"],0)

    def test_dialogue_and_flag_links(self):
        for o in nodes(self.level):
            for k in ("dialogue","start_dialogue"):
                v=o.get(k)
                if isinstance(v,str) and v.startswith("a2d_cs_exp_"):
                    self.assertIn(v,self.dialogues)
        for d in self.dialogues.values():
            if not d["id"].startswith("a2d_cs_exp_"): continue
            for o in nodes(d):
                if "next" in o: self.assertIn(o["next"],set(d["nodes"])|{"@end"})
                if "node" in o: self.assertIn(o["node"],d["nodes"])
                if "speaker" in o: self.assertIn(o["speaker"],d["speakers"])
        used=set()
        for data in [self.level,*self.dialogues.values()]:
            for o in nodes(data):
                for k in ("flag","not_flag","set_flag","clear_flag"):
                    v=o.get(k)
                    if isinstance(v,str) and v.startswith(DRAFT): used.add(v)
        self.assertTrue(used)
        self.assertLessEqual(used,self.flags)
    
    def test_shop(self):
        d=self.dialogues["a2d_cs_exp_shop"]
        choices=d["nodes"]["shop"]["choices"]
        buys=[c for c in choices if c.get("effects")]
        self.assertEqual(len(buys),3)
        for c in buys:
            cost=next(-e["transfer_marks"] for e in c["effects"] if "transfer_marks" in e)
            iid=next(e["give_item"] for e in c["effects"] if "give_item" in e)
            self.assertNotIn("ichor",iid)
            item=read(ROOT/"content/items"/(iid+".item.json"))
            self.assertEqual(cost,item["price_marks"])
            self.assertIn({"marks_gte":cost},c["if"]["all"])
            self.assertIn({"not_item":iid},c["if"]["all"])

    def test_warehouse_rewards_and_robber(self):
        for room,clear,paid in (("cs_warehouse_loading","loading_clear","loading_loot"),("cs_warehouse_store","stock_clear","stock_loot")):
            r=self.rooms[room]
            enc=r["encounters"][0]
            self.assertEqual(enc["waves"][0]["spawns"][0]["enemy_type"],"couronne_guard")
            self.assertIn({"set_flag":DRAFT+clear},enc["on_clear"])
            loot=next(t for t in r["triggers"] if t["id"]=="loot")
            self.assertIn({"flag":DRAFT+clear},loot["if"]["all"])
            self.assertIn({"not_flag":DRAFT+paid},loot["if"]["all"])
            self.assertIn({"set_flag":DRAFT+paid},loot["effects"])
        r=self.rooms["cs_backstreets"]
        enc=r["encounters"][0]
        self.assertEqual(enc["waves"][0]["spawns"][0]["enemy_type"],"bandit")
        self.assertIn({"set_flag":DRAFT+"robber_clear"},enc["on_clear"])
        crate=next(p for p in r["props"] if "telekinesis" in p)
        self.assertEqual(crate["telekinesis"]["target"],enc["waves"][0]["spawns"][0]["id"])
        
if __name__=="__main__":
    unittest.main()
