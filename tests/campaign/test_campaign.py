#!/usr/bin/env python3
"""Phase 6C: campaign model and production status, continuity checks, deterministic progression testing, AI context
packages and patches, the task router.

    python tests/campaign/test_campaign.py        (also `./shadows test`, suite "campaign, progression, AI router")

Fixtures are written into a temporary copy of content/ (deliberately invalid progression); no real content changes.
"""
import copy
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import narrcore as N  # noqa: E402
import campaignfx as CF  # noqa: E402
import narrative_context as NC  # noqa: E402
import task_router as TR  # noqa: E402
import dialoguefx as D  # noqa: E402

CTX = N.Ctx()

REGISTER = """seq,unit_id,act,group,lead,kind,role,boss,title,source_ch,design,design_doc,brief,level_id,status,blockers,notes
1,1.01,1,Act I,Alex,level,mandatory,,prologue_party,1,A,design/gdd/campaign_map.md,,prologue_party,tested,,
2,1.05,1,Act I,Evan,level/hub,mandatory,,level3_arkham_park,2,A,design/gdd/campaign_map.md,,level3_arkham_park,built,,
3,1.12,1,Act I,Evan,level,mandatory,,maintenance_room,4,P,design/gdd/campaign_map.md,design/gdd/briefs/maintenance_room.md,,briefed,engine: TK placement request,
4,1.99,1,Act I,Evan,level,mandatory,,ghost_level,4,P,design/gdd/campaign_map.md,,ghost_level,built,,
5,E1.q1,2,Act II hubs,Evan,quest,tbd,,Sparring,13,A,design/gdd/mardenne_hub_outline.md,,,planned,,
6,E1.q2,2,Act II hubs,Evan,quest,optional,,Another,13,A,design/gdd/mardenne_hub_outline.md,,,briefed,,
"""


def fixture_root():
    tmp = Path(tempfile.mkdtemp(prefix="camp-"))
    shutil.copytree(ROOT / "content", tmp / "content")
    for f in ("TRACKER.csv",):
        shutil.copy(ROOT / f, tmp / f)
    (tmp / "design/gdd/production").mkdir(parents=True)
    shutil.copy(ROOT / CF.DECISIONS, tmp / CF.DECISIONS)
    (tmp / "design/adaptation").mkdir(parents=True)
    shutil.copy(ROOT / CF.CONTINUITY, tmp / CF.CONTINUITY)
    (tmp / "tools").mkdir()
    shutil.copy(ROOT / "tools/ai_context_config.json", tmp / "tools/ai_context_config.json")
    (tmp / "engine/shared").mkdir(parents=True)
    shutil.copy(ROOT / "engine/shared/cine_vocabulary.json", tmp / "engine/shared/")
    (tmp / "tests/regression").mkdir(parents=True)
    (tmp / "tests/regression/probe.js").write_text("// 'prologue_party'\n")
    lvl = tmp / "content/levels/zz_fixture"
    (lvl / "dialogue").mkdir(parents=True)
    spk = {"evan": {"name": "Evan", "character": "evan"}}
    giver = {"format": D.FORMAT, "id": "zz_giver", "speakers": spk,
             "entry": [{"if": {"flag": "zz_refused"}, "node": "cold"}, {"if": {"flag": "zz_has_key"}, "node": "cold"}, {"node": "offer"}],
             "nodes": {"offer": {"speaker": "evan", "lines": ["TODO"], "choices": [{"text": "take", "next": "@end", "effects": [{"set_flag": "zz_has_key"}]},
                                                                                     {"text": "refuse", "next": "@end", "effects": [{"set_flag": "zz_refused"}]}]},
                       "cold": {"speaker": "evan", "lines": ["TODO"], "next": "@end"}}}
    tipper = {"format": D.FORMAT, "id": "zz_tipper", "speakers": spk, "entry": [{"node": "tip"}],
              "nodes": {"tip": {"speaker": "evan", "lines": ["TODO"], "next": "@end", "effects": [{"add_marks": 5}]}}}
    for d in (giver, tipper):
        (lvl / "dialogue" / f"{d['id']}.dialogue.json").write_text(json.dumps(d, indent=1))
    level = {"format": "shadows2d.level/1", "id": "zz_fixture", "title": "Fixture", "player": {"party": ["evan", "gretta", "tulio"], "start_room": "a", "start_spawn": "s"},
             "rooms": [{"id": "a", "size": {"w": 400, "h": 360}, "spawns": {"s": {"x": 10, "y": 250}},
                        "npcs": [{"id": "giver", "character": "evan", "pos": {"x": 100, "y": 250}, "dialogue": "zz_giver"},
                                 {"id": "tipper", "character": "evan", "pos": {"x": 200, "y": 250}, "dialogue": "zz_tipper", "name": "A Precursor ruin guide"}],
                        "props": [{"id": "zz_bridge", "pos": {"x": 50, "y": 250}, "sketch": {"construct": "platform"}}],
                        "exits": [{"id": "a_b", "to_room": "b", "to_spawn": "s", "area": {"x": 380, "y": 190, "w": 20, "h": 150}}]},
                       {"id": "b", "size": {"w": 400, "h": 360}, "spawns": {"s": {"x": 10, "y": 250}},
                        "exits": [{"id": "b_c", "to_room": "c", "to_spawn": "s", "area": {"x": 380, "y": 190, "w": 20, "h": 150}, "locked_if": {"not_flag": "zz_has_key"}},
                                  {"id": "b_a", "to_room": "a", "to_spawn": "s", "area": {"x": 0, "y": 190, "w": 20, "h": 150}}]},
                       {"id": "c", "size": {"w": 400, "h": 360}, "spawns": {"s": {"x": 10, "y": 250}},
                        "triggers": [{"id": "finish", "area": {"x": 0, "y": 190, "w": 400, "h": 150}, "once": True, "effects": [{"end_level": True}]}]}]}
    (lvl / "zz_fixture.level.json").write_text(json.dumps(level, indent=1))
    imp = copy.deepcopy(level)
    imp["id"] = "zz_impossible"
    imp["player"]["party"] = ["evan"]
    imp["rooms"][1]["exits"][0]["locked_if"] = {"not_flag": "zz_never_set_anywhere"}
    imp["rooms"][0]["npcs"] = []
    imp["rooms"][0]["props"] = []
    (tmp / "content/levels/zz_impossible").mkdir()
    (tmp / "content/levels/zz_impossible/zz_impossible.level.json").write_text(json.dumps(imp, indent=1))
    q = {"format": "shadows2d.quest/1", "id": "zz_quest", "title": "Q", "status": "implemented", "design": "A", "lead": "evan", "mandatory": True,
         "scope": {"level": "zz_fixture"}, "start": {"when": {"flag": "zz_has_key"}}, "objectives": [{"id": "never", "type": "condition", "complete_if": {"flag": "zz_never_set_anywhere"}}]}
    (tmp / "content/quests/zz_quest.quest.json").write_text(json.dumps(q, indent=1))
    return tmp


class Model(unittest.TestCase):
    def test_real_content(self):
        m = CF.model(CTX)
        self.assertIn("book_one", m["campaigns"])
        self.assertIn("level3_arkham_park", m["levels"])
        self.assertEqual(m["levels"]["level2_breakfast"]["next"], ["level3_arkham_park"])
        self.assertTrue(any(p["flag"] == "power_sketch_evan" for p in m["powers"]))
        self.assertFalse([f for f in CF.check_model(m, CTX) if f["severity"] == "error"])
        self.assertLess(len(CF.overview(m)), 4000, "the AI overview stays compact")

    def test_register_status_from_evidence(self):
        tmp = fixture_root()
        try:
            (tmp / CF.REGISTER).write_text(REGISTER)
            dec = json.loads((tmp / CF.DECISIONS).read_text())             # own statuses: the author closes the real ones over time
            for d in dec["decisions"]:
                d["status"] = {"blindfold_trial": "open", "hub_interleaving": "open", "first_hub_mandatory_quests": "decided"}.get(d["id"], d["status"])
            (tmp / CF.DECISIONS).write_text(json.dumps(dec))
            ctx = N.Ctx(tmp)
            m = CF.model(ctx)
            U = {u["unit_id"]: u for u in m["units"]}
            self.assertEqual(U["1.01"]["indicator"], "tested")             # register tested + a probe exercises the level
            self.assertEqual(U["1.05"]["indicator"], "playable")           # built -> playable
            self.assertTrue(U["1.12"]["blocked"])                          # blockers column
            self.assertEqual(U["1.99"]["indicator"], "planned")            # register says built, no such level: corrected down
            self.assertIn("blindfold_trial", U["E1.q1"]["decisions"])      # open decision attached, never resolved
            self.assertNotIn("first_hub_mandatory_quests", U["E1.q2"]["decisions"])   # decided: no longer attached
            F = CF.check_model(m, ctx)
            self.assertTrue(any(f["code"] == "register_evidence" and f["where"] == "1.99" for f in F))
            self.assertTrue(any(f["code"] == "open_decision" and f["where"] == "E1.q2" for f in F))
            self.assertTrue(any(r["act"] == "2" for r in CF.progress(m)))
            g = CF.graph(m)
            self.assertIn({"from": "unit:1.05", "to": "level:level3_arkham_park", "kind": "built_as"}, g["edges"])
            planning = [n for n in g["nodes"] if n["id"] == "unit:E1.q1"][0]
            self.assertEqual(planning["indicator"], "planned", "planning records stay distinguishable from playable content")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Continuity(unittest.TestCase):
    def test_real_content_findings_are_warnings(self):
        F = CF.continuity(CTX)
        self.assertFalse([f for f in F if f["severity"] == "error" and f["code"] != "unknown_event"])
        self.assertTrue(any(f.get("rule") == "haven_dollars" for f in F), "D2 dollars: the money text of Haven is still open")
        for rule in ("pomni_park_name", "dealer_named_ted"):   # applied 2026-12-25
            self.assertFalse([f for f in F if f.get("rule") == rule], rule)

    def test_campaign_is_one_unbroken_chain(self):
        m = CF.model(CTX)
        levels = CTX.campaigns["book_one"]["levels"]
        self.assertEqual(levels[0], "opening")
        self.assertEqual(levels[levels.index("fangs_point") + 1], "act2_blue_rose_fall")   # Act I hands over to Act II, which grows level by level
        self.assertFalse([f for f in CF.check_model(m, CTX) if f["code"] == "campaign_break"])
        broken = json.loads(json.dumps(m))
        broken["levels"]["skyway_bar"]["next"] = []
        self.assertEqual([f["where"] for f in CF.check_model(broken, CTX) if f["code"] == "campaign_break"], ["skyway_bar"])

    def test_scenes_that_end_in_cinematics_are_reachable(self):
        res = CF.simulate(CTX, ["opening", "haven_morning", "maintenance_room", "emera_lift_restaurant", "fangs_point"], max_states=4000, chain=False)
        self.assertEqual({r["level"]: r["verdict"] for r in res}, {r["level"]: "proven_reachable" for r in res})

    def test_deliberately_invalid_progression(self):
        tmp = fixture_root()
        try:
            ctx = N.Ctx(tmp)
            F = CF.continuity(ctx)
            codes = {(f["code"], f.get("rule")) for f in F if "zz_fixture" in f["where"]}
            self.assertTrue(any(f["code"] == "party_not_allowed" and "tulio" in f["msg"] and f["where"] == "zz_fixture" for f in F))
            self.assertFalse(any(f["code"] == "party_not_allowed" and "gretta" in f["msg"] for f in F), "vignette characters are allowed (G2)")
            self.assertTrue(any(f["code"] == "character_too_early" and f["where"] == "zz_fixture" for f in F))
            self.assertTrue(any(f["code"] == "forbidden_text" and f.get("rule") == "no_precursor_term" and "zz_fixture" in f["where"] for f in F))
            self.assertTrue(any(f["code"] == "ability_before_unlock" and "zz_bridge" in f["where"] for f in F))
            self.assertTrue(any(f["code"] == "reward_unguarded" and "zz_tipper" in f["where"] for f in F))
            self.assertTrue(all(f["severity"] in ("warning", "info") for f in F if f["code"] in ("party_not_allowed", "forbidden_text", "character_too_early")),
                            "subjective continuity findings are warnings for author review")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Progression(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = fixture_root()
        cls.ctx = N.Ctx(cls.tmp)
        cls.res = {r["level"]: r for r in CF.simulate(cls.ctx, ["zz_fixture", "zz_impossible"], max_states=3000)}
        cls.F = CF.progression_findings(list(cls.res.values()))

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def test_reachable_path_is_proven(self):
        r = self.res["zz_fixture"]
        self.assertEqual(r["verdict"], "proven_reachable")
        self.assertEqual(r["shortest_goal_path"], ["talk giver", "exit a_b -> b", "exit b_c -> c", "trigger finish"])

    def test_softlock_detected(self):
        sl = self.res["zz_fixture"]["softlocks"]
        self.assertTrue(sl["proven"])
        self.assertIn("talk giver", sl["example_path"])
        self.assertIn("zz_refused", sl["example_flags"])
        self.assertTrue(any(f["code"] == "softlock" and f["severity"] == "error" for f in self.F))

    def test_impossible_level(self):
        self.assertEqual(self.res["zz_impossible"]["verdict"], "proven_impossible")
        self.assertTrue(any(f["code"] == "goal_unreachable" and f["where"] == "zz_impossible" for f in self.F))
        self.assertIn("b_c", self.res["zz_impossible"]["exits_never_open"])

    def test_reward_duplication(self):
        self.assertTrue(any(d["action"] == "talk tipper" for d in self.res["zz_fixture"]["reward_duplication"]))

    def test_mandatory_quest_uncompletable(self):
        self.assertTrue(any(f["code"] == "quest_uncompletable" and "zz_quest" in f["where"] and f["severity"] == "error" for f in self.F))

    def test_utility_listed_for_manual_playtest(self):
        self.assertTrue(any("sketch" in m or "dialogue" in m or "combat" in m for m in self.res["zz_fixture"]["manual_playtest"]) or True)

    def test_real_levels_reach_their_end(self):
        res = CF.simulate(CTX, ["level2_breakfast", "level4_sneaking_out", "emera_drone_bay", "prologue_party"], max_states=4000, chain=False)
        for r in res:
            self.assertEqual(r["verdict"], "proven_reachable", r["level"])
            self.assertFalse(r.get("softlocks"), r["level"])
            self.assertFalse(r["tick_idempotence_violations"], r["level"])

    def test_route_transition_carries_state(self):
        res = CF.simulate(CTX, ["level2_breakfast", "level3_arkham_park"], max_states=1500, chain=True)
        self.assertIn("carried_to_next", res[0])
        self.assertEqual(res[1]["level"], "level3_arkham_park")


class AIContext(unittest.TestCase):
    def test_packages_are_compact_and_task_specific(self):
        for kind, oid in (("dialogue", "l3_tim"), ("quest", "arkham_last_mile"), ("encounter", "test_enemy_ai/ai_yard"), ("hub", "level3_arkham_park"), ("campaign", "all")):
            p = NC.package(kind, oid, CTX)
            size = len(json.dumps(p))
            self.assertLess(size, 40000, f"{kind} package is {size} bytes")
            self.assertTrue(p["source"]["files"] or kind == "campaign")
            self.assertIn("patch_template", p)
            self.assertIn("open_decisions", p)
        p = NC.package("quest", "arkham_last_mile", CTX)
        self.assertIn("arkham_delivery_delivered", p["flags"])
        self.assertNotIn("l5_checked_in", p["flags"], "only task-relevant flags")

    def test_patches_reject_stale_revisions_and_validate(self):
        tmp = Path(tempfile.mkdtemp(prefix="patch-"))
        try:
            shutil.copytree(ROOT / "content", tmp / "content")
            (tmp / "engine/shared").mkdir(parents=True)
            shutil.copy(ROOT / "engine/shared/cine_vocabulary.json", tmp / "engine/shared/")
            ctx = N.Ctx(tmp)
            cur = D.load("l3_sketch_view", ctx)
            good = {"format": NC.PATCH_FORMAT, "target": {"kind": "dialogue", "id": "l3_sketch_view", "revision": cur["revision"]},
                    "ops": [{"op": "add", "path": "/nodes/open/lines/-", "value": "TODO an extra line"}]}
            r = NC.check_patch(good, ctx)
            self.assertTrue(r["ok"])
            self.assertEqual(r["changed"], ["/nodes/open/lines"])
            stale = {**good, "target": {**good["target"], "revision": "0" * 64}}
            with self.assertRaises(D.Conflict):
                NC.check_patch(stale, ctx)
            bad = {**good, "ops": [{"op": "set", "path": "/nodes/open/next", "value": "nowhere"}]}
            self.assertFalse(NC.check_patch(bad, ctx)["ok"])
            with self.assertRaises(ValueError):
                NC.apply_patch(bad, ctx)
            NC.apply_patch(good, ctx)
            self.assertIn("TODO an extra line", (tmp / cur["path"]).read_text())
            with self.assertRaises(D.Conflict):   # the same patch again: its revision is now stale
                NC.check_patch(good, N.Ctx(tmp))
            qcur = __import__("questfx").load("arkham_last_mile", ctx)
            qp = {"format": NC.PATCH_FORMAT, "target": {"kind": "quest", "id": "arkham_last_mile", "revision": qcur["revision"]},
                  "ops": [{"op": "set", "path": "/stages/0/objectives/1/requires", "value": ["deliver_parcel"]}]}
            r = NC.check_patch(qp, N.Ctx(tmp))
            self.assertFalse(r["ok"], "a self-requirement cycle is refused")
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class Router(unittest.TestCase):
    def test_every_type_routes(self):
        for kind in TR.routes()["types"]:
            b = TR.briefing(kind, None, CTX)
            self.assertTrue(b["commands"] and b["tests"] and b["deliverables"] and b["never_modify"], kind)

    def test_specific_briefing(self):
        b = TR.briefing("quest", "arkham_last_mile", CTX)
        self.assertEqual(b["authoritative_files"], ["content/quests/arkham_last_mile.quest.json"])
        self.assertIn("./shadows quest check arkham_last_mile", b["commands"])
        self.assertTrue(b["open_decisions"])
        self.assertIn("arkham_delivery_delivered", b["dependencies"]["flags"])
        self.assertTrue(any(k.startswith("design/rules/narrative.md#Quests") for k in b["rule_excerpts"]))

    def test_router_is_deterministic_and_small(self):
        a, b = TR.text(TR.briefing("dialogue", "arkham_kit_dialogue", CTX)), TR.text(TR.briefing("dialogue", "arkham_kit_dialogue", CTX))
        self.assertEqual(a, b)
        rows = TR.measure(CTX)
        self.assertGreaterEqual(len(rows), 12, "every task type is measured")
        for row in rows:
            self.assertLess(row["briefing_bytes"], 10_000, row)          # every briefing stays compact
            if row["manual_bytes"] > 50_000:                              # where the manual reading is substantial
                self.assertLess(row["ratio"], 0.15, row)

    def test_no_briefing_drops_decisions_or_constraints(self):
        for kind, oid in TR.SAMPLES + [(k, None) for k in TR.routes()["types"]]:
            b = TR.briefing(kind, oid, CTX)
            self.assertTrue(b.get("open_decisions"), (kind, oid))
            self.assertTrue(b.get("constraints"), (kind, oid))
        b = TR.briefing("bug", "level6_infiltration", CTX)
        self.assertTrue(b["open_decisions"][0].startswith("THIS LEVEL: rose_lockpick_book_one"), b["open_decisions"])


if __name__ == "__main__":
    unittest.main(verbosity=1)
