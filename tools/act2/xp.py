"""Experience of the Act II campaign. DRAFT numbers (engineer's proposal for the author's level targets of 2026-12-26); the reasoning and
the plan for the later acts are in design/rules/book-one-xp.md. This file is the only place the Act II amounts are set.

Main path: each lead's mandatory quests and fights of a region add up to exactly its budget, so the levels at the end of a region follow
from the XP curve (content/rules/mechanics.rules.json). Optional quests pay a flat amount per region. Fights pay as a whole when they are
won, never per kill: summons, illusions and drills are worth nothing. Quests and story fights pay once; patrols pay on every return.
"""
PRELUDE = {  # Evan and Alex 3 -> 6 (750), Sophetia 2 -> 5 (600)
    "act2_blue_rose_fall": 100, "act2_tulio_ship_escape": 200, "act2_couronne_streets": 200, "act2_couronne_mist": 250,
    "act2_xeras_debrief": 100, "act2_alex_cell": 300, "act2_alainne_arrival": 150, "act2_alainne_inn": 200,
    "act2_blue_rose_wreck": 200, "act2_couronne_outskirts": 400,
}
MAIN = {"evan": (280, 310, 340, 370, 400), "alex": (280, 310, 340, 370, 400), "sophetia": (300, 350, 400, 450, 500)}   # 6 -> 10 and 5 -> 10
SIDE = (60, 80, 100, 120, 140)     # one optional quest, its fights included
PATROL = (30, 35, 40, 45, 50)      # one respawning fight, every time it is won
WEIGHT = {"quest": 3, "intro": 1, "fight": 2, "boss": 4}


def _split(total, parts):
    """total shared by weight in steps of 5; the rest goes to the last part. parts: [(target dict, weight)]"""
    s, left = sum(w for _, w in parts), total
    for t, w in parts[:-1]:
        t["xp"] = int(total * w / s / 5) * 5
        left -= t["xp"]
    parts[-1][0]["xp"] = left


def assign(L):
    """Sets Q["xp"] and step.k["xp"] on a level. A flashback's fights pay nothing of their own (no XP comes from the past)."""
    qs = [L.quests[i] for i in L.order_q]
    fights = lambda Q: [s for st in Q["stages"] for s in st if s.kind == "fight" and "area" not in (s.k["res"] or {}) and not Q.get("no_fight_xp")]
    if not L.hub:
        _split(PRELUDE[L.id], [(Q, 1) for Q in qs if Q["mandatory"]])
        return
    n = L.hub - 1
    parts = []
    for Q in qs:
        if Q["mandatory"]:
            parts += [(s.k, WEIGHT["boss" if s.k["boss"] else "fight"]) for s in fights(Q)] + [(Q, WEIGHT["intro" if Q["n"] == "q0" else "quest"])]
        else:
            _split(SIDE[n], [(s.k, WEIGHT["boss" if s.k["boss"] else "fight"]) for s in fights(Q)] + [(Q, WEIGHT["quest"])])
    _split(MAIN[L.lead][n], parts)
