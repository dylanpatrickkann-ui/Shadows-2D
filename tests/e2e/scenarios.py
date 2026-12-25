"""Scenarios of the end-to-end campaign regression."""
from game import PLAY_ORDER, new_game, play_on


def full(g, c):
    """New Game to the end of Act I, reading every scene"""
    new_game(g)
    r = play_on(g, vials=True)
    lv = g.log("levels")
    c.ok("the act is finished", r["how"] == "end" and r["at"]["level"] == "fangs_point", r)
    c.ok("every campaign level is played once, in order, without the menu", [q["level"] for q in lv] == PLAY_ORDER, [q["level"] for q in lv])
    return {"result": r, "levels": lv, "rooms": g.log("rooms"), "ko": g.log("ko"), "cines": g.log("cines"), "diag": g.log("diag"), "log": g.log("log")}


SCENARIOS = {"full": full}
