"""Unit tests for the studio's Python side: room patches, room graph, generator ownership guard, prefab saves,
the asset catalog and the server's safety rules. No browser.

    python -m unittest discover -s tools/room_editor -p 'test_studio_server.py'
"""
import copy
import http.client
import importlib.util
import json
import os
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import room_patch as RP  # noqa: E402
import room_graph as RG  # noqa: E402
import generated_guard as GG  # noqa: E402

spec = importlib.util.spec_from_file_location("studio_server", HERE / "server.py")
server = importlib.util.module_from_spec(spec); spec.loader.exec_module(server)


def level():
    return {"format": "shadows2d.level/1", "id": "sample", "title": "Sample", "player": {"party": ["evan"], "start_room": "a", "start_spawn": "start"},
            "rooms": [
                {"id": "a", "size": {"w": 400, "h": 360}, "floor": {"top": 190, "bottom": 340}, "spawns": {"start": {"x": 10, "y": 250}, "from_b": {"x": 380, "y": 250}},
                 "props": [{"id": "lamp", "sprite": "x", "atlas": "haven_kit_atlas", "pos": {"x": 100, "y": 220}, "solid": False, "unknown": {"keep": 1.0}}],
                 "npcs": [{"id": "tim_a", "character": "tim", "pos": {"x": 200, "y": 250}}],
                 "lighting": {"sources": [{"id": "glow", "prop": "lamp", "at": {"x": 0, "y": 0, "h": 5}}]},
                 "exits": [{"id": "to_b", "area": {"x": 390, "y": 190, "w": 10, "h": 150}, "to_room": "b", "to_spawn": "from_a"}]},
                {"id": "b", "size": {"w": 400, "h": 360}, "floor": {"top": 190, "bottom": 340}, "spawns": {"from_a": {"x": 10, "y": 250}},
                 "exits": [{"id": "to_a", "area": {"x": 0, "y": 190, "w": 10, "h": 150}, "to_room": "a", "to_spawn": "from_b"}]},
            ]}


class PlayInGodotTests(unittest.TestCase):
    """The button's server side: the open draft goes to the game, the master is never written (tools/godot/preview.py)."""
    def test_draft_goes_to_the_game_and_the_file_stays(self):
        sys.path.insert(0, str(ROOT / "tools/godot"))
        import preview as G
        rel = "content/levels/level1_errand/level1_errand.level.json"
        before = (ROOT / rel).read_bytes()
        doc = json.loads(before)
        doc["rooms"][0]["name"] = "Draft"
        sent = []
        with patch.object(G, "show", lambda *a: sent.append(a) or "opened"):
            r = server.play_in_godot({"path": rel, "level": doc["id"], "room": doc["rooms"][0]["id"], "document": doc})
        self.assertEqual(r, {"state": "opened"})
        self.assertEqual((sent[0][0], sent[0][3]["rooms"][0]["name"]), (doc["id"], "Draft"))
        self.assertEqual((ROOT / rel).read_bytes(), before)

    def test_saving_does_not_open_a_window(self):
        self.assertEqual(server.play_in_godot({"level": "level1_errand", "only_if_open": True}), {"state": "closed"})

    def test_a_missing_godot_is_explained(self):
        sys.path.insert(0, str(ROOT / "tools/godot"))
        import preview as G
        with patch.object(G, "find_godot", lambda: None), self.assertRaises(ValueError) as e:
            server.play_in_godot({"level": "level1_errand"})
        self.assertIn("Downloads", str(e.exception))


class TuningTests(unittest.TestCase):
    """tools/tuning.py on copies: one value changes, the rest of the file keeps its bytes; an inherited value becomes the enemy's own."""
    def setUp(self):
        import tuning
        self.T, self.d = tuning, tempfile.TemporaryDirectory()
        r = Path(self.d.name)
        for rel in ("content/enemies/bandit.enemy.json", "content/ai/melee_brawler.ai.json", "content/rules/factions.factions.json",
                    "content/levels/act2_e2_ostet/act2_e2_ostet.level.json", "content/levels/act2_alainne_inn/act2_alainne_inn.level.json"):
            (r / rel).parent.mkdir(parents=True, exist_ok=True)
            (r / rel).write_bytes((ROOT / rel).read_bytes())
        self.r, self.p = r, patch.object(tuning, "ROOT", r)
        self.p.start()

    def tearDown(self):
        self.p.stop()
        self.d.cleanup()

    def save(self, ref, *ch, check=None):
        return self.T.save(ref, self.T.show(ref)["revision"], [{"path": p, "value": v} for p, v in ch], check=check)

    def test_one_number_changes_nothing_else(self):
        f = self.r / "content/ai/melee_brawler.ai.json"      # laid out by hand
        before = f.read_text()
        self.save("ai/melee_brawler", (["attacks", "jab", "weight"], 7), (["states", "close_in", "duration"], [0.6, 1.2]))
        self.assertEqual(f.read_text(), before.replace('"weight": 3', '"weight": 7', 1).replace("[0.5, 1.1]", "[0.6, 1.2]", 1))

    def test_inherited_value_becomes_the_enemys_own(self):
        module = (self.r / "content/ai/melee_brawler.ai.json").read_bytes()
        row = next(q for q in self.T.show("enemy/bandit")["rows"] if q["path"] == ["ai", "attacks", "jab", "cooldown"])
        self.assertEqual(row["from"], "melee_brawler")
        self.assertEqual(self.save("enemy/bandit", (row["path"], 0.9))["overrides"], 1)
        row = next(q for q in self.T.show("enemy/bandit")["rows"] if q["path"] == ["ai", "attacks", "jab", "cooldown"])
        self.assertEqual((row["value"], row["from"]), (0.9, None))
        self.assertEqual((self.r / "content/ai/melee_brawler.ai.json").read_bytes(), module)

    def test_faction(self):
        f = self.r / "content/enemies/bandit.enemy.json"
        before = f.read_text()
        self.save("enemy/bandit", (["faction"], "beyond"))
        self.assertEqual(f.read_text(), before.replace('"faction": "outlaw"', '"faction": "beyond"'))
        f.write_text(before.replace('  "faction": "outlaw",\n', ""))
        self.save("enemy/bandit", (["faction"], "outlaw"))
        self.assertEqual(f.read_text(), before)
        with self.assertRaises(self.T.Bad):
            self.save("enemy/bandit", (["faction"], "witches"))

    def test_what_a_room_does(self):
        f = self.r / "content/levels/act2_e2_ostet/act2_e2_ostet.level.json"
        before = f.read_text()
        self.assertEqual([q["ref"] for q in self.T.listing()["files"] if q["group"] == "room"], ["room/act2_e2_ostet"])      # the inn has nothing of the kind
        row = next(q for q in self.T.show("room/act2_e2_ostet")["rows"] if q["label"] == "e2_stair · hazards · stone_0 · warn_s")
        self.save("room/act2_e2_ostet", (row["path"], 1.4))
        a, b = json.loads(before), json.loads(f.read_text())
        room = next(q for q in a["rooms"] if q["id"] == "e2_stair")
        room["hazards"][0]["warn_s"] = 1.4
        self.assertEqual(a, b)
        self.assertEqual(len(f.read_text().splitlines()), len(before.splitlines()))

    def test_refusals(self):
        f = self.r / "content/enemies/bandit.enemy.json"
        before = f.read_bytes()
        for ch in ((["stats", "hp"], "many"), (["stats", "hp"], -1), (["stats", "luck"], 3), (["ai", "states", "close_in", "duration"], [2, 1]), (["ai", "add_reactions", 0, "once"], 1)):
            with self.assertRaises(self.T.Bad):
                self.save("enemy/bandit", ch)
        with self.assertRaises(self.T.Bad):
            self.save("enemy/bandit", (["stats", "hp"], 500), check=lambda: "not today")
        with self.assertRaises(self.T.Conflict):
            self.T.save("enemy/bandit", "old", [], check=None)
        with self.assertRaises(self.T.Bad):
            self.save("faction", (["relations", "imperial", "outlaw"], "cross"))
        self.assertEqual(f.read_bytes(), before)
        self.save("faction", (["relations", "imperial", "outlaw"], "neutral"))


class RoomPatchTests(unittest.TestCase):
    def base(self, L, room="a"):
        return RP.canon_sha(next(r for r in L["rooms"] if r["id"] == room))

    def patch(self, L, ops, room="a", base=None):
        return {"format": RP.FORMAT, "level": "sample", "room": room, "base": {"room_sha256": base or self.base(L, room)}, "ops": ops}

    def test_set_merge_add_remove_keep_unknown_fields(self):
        L = level()
        rep = RP.check(L, self.patch(L, [
            {"op": "set", "target": "props/lamp", "path": "pos.x", "value": 120, "expect": 100},
            {"op": "merge", "target": "npcs/tim_a", "value": {"facing": "left"}},
            {"op": "add", "collection": "colliders", "value": {"id": "box", "x": 1, "y": 200, "w": 10, "d": 5, "h": 10}},
            {"op": "add", "collection": "spawns", "name": "side", "value": {"x": 50, "y": 260}},
            {"op": "remove", "target": "lights/glow"},
            {"op": "set", "target": "room", "path": "floor.top", "value": 196}]))
        self.assertTrue(rep["ok"], rep["errors"])
        r = rep["room"]
        self.assertEqual(r["props"][0]["pos"]["x"], 120)
        self.assertEqual(r["props"][0]["unknown"], {"keep": 1.0}, "unrelated fields survive")
        self.assertEqual(r["npcs"][0]["facing"], "left")
        self.assertEqual(r["colliders"][0]["id"], "box")
        self.assertIn("side", r["spawns"])
        self.assertEqual(r["lighting"]["sources"], [])
        self.assertEqual(r["floor"]["top"], 196)
        self.assertEqual(L["rooms"][0]["props"][0]["pos"]["x"], 100, "check() never mutates the level")

    def test_conflicting_revision_rejected(self):
        L = level(); old = self.base(L)
        L["rooms"][0]["props"][0]["pos"]["y"] = 230          # edited after the export
        rep = RP.check(L, self.patch(L, [{"op": "set", "target": "props/lamp", "path": "pos.y", "value": 1}], base=old))
        self.assertFalse(rep["ok"]); self.assertTrue(rep["conflict"])

    def test_stale_base_with_matching_expect_is_rebased(self):
        L = level(); old = self.base(L)
        L["rooms"][0]["npcs"][0]["pos"]["y"] = 260           # unrelated edit after the export
        rep = RP.check(L, self.patch(L, [{"op": "set", "target": "props/lamp", "path": "pos.x", "value": 130, "expect": 100}], base=old))
        self.assertTrue(rep["ok"]); self.assertTrue(rep["rebased"])
        self.assertEqual(rep["room"]["npcs"][0]["pos"]["y"], 260, "the newer edit is kept")

    def test_expect_mismatch_on_current_base_rejected(self):
        L = level()
        rep = RP.check(L, self.patch(L, [{"op": "set", "target": "props/lamp", "path": "pos.x", "value": 130, "expect": 99}]))
        self.assertFalse(rep["ok"])

    def test_duplicate_id_and_bad_targets_rejected(self):
        L = level()
        for ops in ([{"op": "add", "collection": "props", "value": {"id": "to_a"}}],        # id used in room b
                    [{"op": "set", "target": "props/nope", "path": "pos.x", "value": 1}],
                    [{"op": "set", "target": "room", "path": "id", "value": "z"}],
                    [{"op": "explode", "target": "room"}]):
            self.assertFalse(RP.check(L, self.patch(L, ops))["ok"], ops)
        self.assertFalse(RP.check(L, {**self.patch(L, []), "ops": []})["ok"])
        self.assertFalse(RP.check(L, {**self.patch(L, [{"op": "remove", "target": "props/lamp"}]), "level": "other"})["ok"])
        self.assertFalse(RP.check(L, {**self.patch(L, [{"op": "remove", "target": "props/lamp"}]), "base": {}})["ok"])


class RoomGraphTests(unittest.TestCase):
    def test_clean_level(self):
        g = RG.graph(level())
        self.assertEqual(g["issues"], []); self.assertEqual(g["reachable"], ["a", "b"])

    def test_broken_exit_missing_spawn_unreachable_and_start(self):
        L = level()
        L["rooms"][0]["exits"][0]["to_spawn"] = "nowhere"
        L["rooms"].append({"id": "c", "size": {"w": 10, "h": 10}, "spawns": {}})
        L["rooms"][1]["exits"].append({"id": "to_x", "area": {}, "to_room": "x"})
        L["player"]["start_spawn"] = "ghost"
        msgs = " | ".join(i["message"] for i in RG.graph(L)["issues"])
        for s in ("missing spawn 'nowhere'", "missing room 'x'", "no spawn points", "potentially unreachable", "start_spawn 'ghost'"):
            self.assertIn(s, msgs)

    def test_scripted_go_and_cinematic_rooms_count_as_reachable(self):
        L = level(); L["rooms"].append({"id": "c", "size": {"w": 10, "h": 10}, "spawns": {"s": {"x": 1, "y": 1}}})
        L["rooms"][1]["triggers"] = [{"id": "t", "effects": [{"script": [{"go": {"room": "c", "spawn": "s"}}]}]}]
        self.assertIn("c", RG.graph(L)["reachable"])
        L2 = level(); L2["rooms"].append({"id": "cine", "size": {"w": 10, "h": 10}, "spawns": {"s": {"x": 1, "y": 1}}, "hide_hero": True})
        L2["rooms"][0]["triggers"] = [{"id": "t", "effects": [{"cinematic": "intro"}]}]
        self.assertIn("cine", RG.graph(L2, (), [{"id": "intro", "room": "cine"}])["reachable"])

    def test_every_repository_level_has_no_graph_errors(self):
        for p in sorted((ROOT / "content/levels").glob("*/*.level.json")):
            if p.parent.name.startswith("_"):
                continue
            g = RG.graph(json.loads(p.read_text()), *RG.level_extras(p))
            self.assertEqual([i for i in g["issues"] if i["severity"] == "error"], [], p.name)


class GuardTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        (self.root / "content/levels/sample").mkdir(parents=True)
        self.path = self.root / "content/levels/sample/sample.level.json"
        self.patches = [patch.object(GG, "ROOT", self.root), patch.object(GG, "LEDGER", self.root / "content/generated_ledger.json")]
        for p in self.patches:
            p.start()

    def tearDown(self):
        for p in self.patches:
            p.stop()
        self.tmp.cleanup()

    def run_gen(self, L, owns=None, **kw):
        g = GG.Guard(self.root / "tools/gen.py", **kw); g.write(self.path, L, owns=owns)
        try:
            g.finish(); return 0
        except SystemExit as e:
            return e.code

    def test_first_run_writes_and_records(self):
        self.assertEqual(self.run_gen(level()), 0)
        led = json.loads((self.root / "content/generated_ledger.json").read_text())["units"]
        self.assertIn("content/levels/sample/sample.level.json#room:a", led)

    def test_hand_edit_is_never_overwritten(self):
        self.run_gen(level())
        L = json.loads(self.path.read_text()); L["rooms"][0]["name"] = "hand"; self.path.write_text(json.dumps(L))
        new = level(); new["rooms"][0]["props"][0]["pos"]["x"] = 5          # generator output changed too
        self.assertEqual(self.run_gen(new), 1, "conflict exits 1")
        self.assertEqual(json.loads(self.path.read_text())["rooms"][0]["name"], "hand")
        GG.adopt("content/levels/sample/sample.level.json#room:a")
        self.assertEqual(self.run_gen(new), 0, "adopted (manual) rooms are kept silently")
        self.assertEqual(json.loads(self.path.read_text())["rooms"][0]["name"], "hand")
        self.assertEqual(self.run_gen(new, force=True), 0)

    def test_unedited_rooms_regenerate_and_foreign_rooms_survive(self):
        self.run_gen(level())
        L = json.loads(self.path.read_text()); L["rooms"].append({"id": "editor_room", "size": {"w": 1, "h": 1}}); self.path.write_text(json.dumps(L))
        new = level(); new["rooms"][1]["name"] = "regenerated"
        self.assertEqual(self.run_gen(new), 0)
        out = json.loads(self.path.read_text())
        self.assertEqual(out["rooms"][1]["name"], "regenerated")
        self.assertIn("editor_room", [r["id"] for r in out["rooms"]], "a room the generator never made is kept")

    def test_owns_limits_what_a_generator_changes(self):
        self.run_gen(level())
        new = level(); new["rooms"][0]["name"] = "x"; new["rooms"][1]["name"] = "y"
        self.assertEqual(self.run_gen(new, owns=lambda k: k == "room:b"), 0)
        out = json.loads(self.path.read_text())
        self.assertNotIn("name", out["rooms"][0]); self.assertEqual(out["rooms"][1]["name"], "y")

    def test_identical_output_leaves_file_bytes_alone(self):
        self.run_gen(level())
        self.path.write_text(json.dumps(level(), indent=4))                 # same data, other formatting
        raw = self.path.read_bytes()
        self.assertEqual(self.run_gen(level()), 0)
        self.assertEqual(self.path.read_bytes(), raw)

    def test_seed_mode_writes_nothing(self):
        self.path.write_text(json.dumps(level()))
        raw = self.path.read_bytes(); new = level(); new["rooms"][0]["name"] = "differs"
        self.assertEqual(self.run_gen(new, seed=True), 0)
        self.assertEqual(self.path.read_bytes(), raw)
        u = json.loads((self.root / "content/generated_ledger.json").read_text())["units"]
        self.assertEqual(u["content/levels/sample/sample.level.json#room:a"]["policy"], "manual")
        self.assertEqual(u["content/levels/sample/sample.level.json#room:b"]["policy"], "generated")

    def test_repository_ledger_is_in_sync(self):
        with patch.object(GG, "ROOT", ROOT), patch.object(GG, "LEDGER", ROOT / "content/generated_ledger.json"):
            led = GG.load_ledger()["units"]
            edited = [f"{f}#{k}" for f in sorted({k.split('#')[0] for k in led}) for k, v in GG.ownership(f).items() if v["state"] in ("edited", "missing")]
        # an edited generated unit is safe (the generator refuses to overwrite it) but should be adopted or ported
        self.assertEqual(edited, [], "generated units edited by hand: adopt them (tools/generated_guard.py adopt) or port the edit")


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.root = Path(self.tmp.name)
        self.rel = "content/levels/sample/sample.level.json"
        (self.root / "content/levels/sample").mkdir(parents=True)
        (self.root / self.rel).write_text(json.dumps(level()))
        self.p = [patch.object(server, "ROOT", self.root), patch.object(server, "validate_draft", return_value="OK")]
        for x in self.p:
            x.start()
        self.http = server.HTTPServer(("127.0.0.1", 0), server.Handler)
        self.t = threading.Thread(target=self.http.serve_forever, daemon=True); self.t.start()
        self.host = f"127.0.0.1:{self.http.server_port}"

    def tearDown(self):
        self.http.shutdown(); self.http.server_close(); self.t.join()
        for x in self.p:
            x.stop()
        self.tmp.cleanup()

    def req(self, path, body=None, headers=None):
        c = http.client.HTTPConnection(self.host)
        h = {"Origin": "http://" + self.host, "X-Editor-Token": server.TOKEN, "Content-Type": "application/json", **(headers or {})}
        c.request("POST" if body is not None else "GET", path, body=json.dumps(body) if body is not None else None, headers=h)
        r = c.getresponse(); raw = r.read(); c.close()
        try:
            return r.status, json.loads(raw)
        except ValueError:
            return r.status, raw

    def test_editor_only_data_can_never_be_saved(self):
        doc = level(); doc["rooms"][0]["_editor_ref"] = {"key": "evan"}
        raw = (self.root / self.rel).read_bytes()
        st, d = self.req("/api/save", {"path": self.rel, "revision": server.digest(raw), "document": doc})
        self.assertEqual(st, 400); self.assertIn("Editor-only", d["error"])

    def test_patch_check_endpoint(self):
        L = level(); sha = RP.canon_sha(L["rooms"][0])
        st, rep = self.req("/api/patch/check", {"path": self.rel, "document": L, "patch": {"format": RP.FORMAT, "level": "sample", "room": "a", "base": {"room_sha256": sha}, "ops": [{"op": "set", "target": "props/lamp", "path": "scale", "value": 1.2}]}})
        self.assertEqual(st, 200); self.assertTrue(rep["ok"]); self.assertEqual(rep["room"]["props"][0]["scale"], 1.2)

    def test_graph_endpoint(self):
        st, g = self.req("/api/graph", {"path": self.rel, "document": level()})
        self.assertEqual(st, 200); self.assertEqual(g["reachable"], ["a", "b"])

    def test_prefab_save_new_conflict_and_validation(self):
        pf = {"format": "shadows2d.prefab/1", "id": "lamp_set", "title": "Lamp", "objects": {"props": [{"id": "lamp", "sprite": "x", "pos": {"x": 0, "y": 0}}]}}
        st, d = self.req("/api/prefab", {"prefab": pf})
        self.assertEqual(st, 200, d); path = self.root / "content/prefabs/lamp_set.prefab.json"; self.assertTrue(path.is_file())
        st, d = self.req("/api/prefab", {"prefab": pf})
        self.assertEqual(st, 409, "an existing prefab is not overwritten without its revision")
        st, d = self.req("/api/prefab", {"prefab": pf, "revision": server.digest(path.read_bytes())})
        self.assertEqual(st, 200)
        for bad in ({**pf, "id": "Bad Id"}, {**pf, "format": "x"}, {**pf, "objects": {}}):
            self.assertEqual(self.req("/api/prefab", {"prefab": bad})[0], 400)
        st, lst = self.req("/api/prefabs")
        self.assertEqual([p["prefab"]["id"] for p in lst["prefabs"]], ["lamp_set"])

    def test_writes_need_token_origin_and_local_host(self):
        self.assertEqual(self.req("/api/prefab", {"prefab": {}}, {"X-Editor-Token": "nope"})[0], 403)
        self.assertEqual(self.req("/api/patch/check", {"x": 1}, {"Origin": "http://evil.test"})[0], 403)
        self.assertEqual(self.req("/api/levels", headers={"Host": "evil.test"})[0], 403)

    def test_adopt_only_units_of_the_open_level(self):
        st, d = self.req("/api/ownership/adopt", {"path": self.rel, "unit": "content/flags.json#flag:x"})
        self.assertEqual(st, 400)

    def test_static_files_and_art_paths_are_restricted(self):
        self.assertEqual(self.req("/server.py")[0], 404)
        self.assertEqual(self.req("/repo/content/flags.json")[0], 404)
        self.assertEqual(self.req("/repo/art/../tools/room_editor/server.py")[0], 404)


class AssetCatalogTests(unittest.TestCase):
    def test_catalog_and_thumbnails(self):
        sys.path.insert(0, str(HERE))
        import assets as A
        c = A.build_catalog()
        kinds = {i["kind"] for i in c["items"]}
        self.assertTrue({"kit_frame", "cast_actor", "anim_set", "character", "portrait"} <= kinds, kinds)
        frame = next(i for i in c["items"] if i["kind"] == "kit_frame")
        self.assertIn(frame["kit"], c["kits"])
        self.assertTrue(all(k["atlas"].endswith("_atlas") for k in c["kits"].values()))
        data = A.thumb_frame(frame["kit"], frame["id"], 64)
        self.assertEqual(data[:4], b"RIFF")
        self.assertTrue(all(i["approval"] for i in c["items"] if "approval" in i))
        # approval is never inferred from existence: a kit with no record says so
        self.assertTrue(any(k["approval"] == "not_recorded" for k in c["kits"].values()))


if __name__ == "__main__":
    unittest.main(verbosity=2)
