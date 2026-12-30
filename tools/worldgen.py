#!/usr/bin/env python3
"""World generator: believable rooms, settlements and whole levels from approved kits (guide: design/rules/world-generation.md).

    ./shadows generate kinds                                        what it can build
    ./shadows generate place village --seed 4 --time dusk           one place; --variants 3 for a choice
    ./shadows generate level BRIEF.json [--apply]                   a linked level: roads, a settlement, the interiors behind its doors
    ./shadows generate redress LEVEL ROOM --kind tavern [--apply]   new scenery for an existing room; people, story props, triggers, exits stay
    ./shadows generate check LEVEL [ROOM]                           can everything be reached; overlaps, repeats, texture memory

Without --apply nothing in content/ changes: level files and pictures go to build/worldgen/. The same seed gives the same place.
It places approved art only and writes no dialogue, quest, enemy, reward or number of combat. What belongs together is data:
tools/worldgen_rules.json.
"""
import argparse
import functools
import json
import random
import re
import subprocess
import sys
from collections import Counter, deque
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import generated_guard as guard  # noqa: E402
import layout_imperial as imperial  # noqa: E402
import registry  # noqa: E402
import roomkit  # noqa: E402

RULES = json.loads((ROOT / "tools/worldgen_rules.json").read_text(encoding="utf-8"))
KIT = registry.kit_frames()[0]
imperial.KIT.update(KIT)
K, OUT = imperial.K, ROOT / "build/worldgen"
WALK, FRONT, TRAIL = 242, 338, 306             # highest and lowest walkable line; bottom of the trail band
HERO = (9, 4)                                  # half width and depth kept free around the hero's feet
PIECE = re.compile(r"^([a-z0-9_|]+)(?:@(-?[\d.]+),(-?[\d.]+)|#(-?[\d.]+),([\d.]+)|\^(\d+),(-?[\d.]+),([\d.]+))(!?)(?:\?([\d.]+))?$")
r1 = lambda v: round(v, 1)  # noqa: E731


def size(s):
    return KIT[s]["w"] / K, KIT[s]["h"] / K


def outdoors(kind):
    return kind in RULES["outdoors"]


class Room:
    """A room being planned: what stands where, and which floor must stay free."""

    def __init__(self, rid, w, rng, time="day", damage=0.0, indoor=False):
        self.id, self.w, self.rng, self.time, self.damage, self.indoor = rid, w, rng, time, damage, indoor
        self.props, self.rects, self.keep, self.lamps, self.people, self.doors, self.plumes, self.bg = [], [], [], [], [], [], [], []

    # ---- placing
    def clash(self, s, x, y, slack=.22, ignore=()):
        """Same depth and overlapping, hiding most of something, or standing on floor that has to stay free."""
        w, h = size(s)
        if any(x + w / 2 > a and x - w / 2 < b and y > c and y - 6 < d for a, b, c, d in self.keep):
            return True
        for q in self.rects:
            if q["id"] in ignore:
                continue
            ox = min(x + w / 2, q["x"] + q["w"] / 2) - max(x - w / 2, q["x"] - q["w"] / 2)
            if ox <= 0:
                continue
            if abs(y - q["y"]) < 13 and ox > slack * min(w, q["w"]):
                return True
            f, k = ((y, h, w), (q["y"], q["h"], q["w"])) if y > q["y"] else ((q["y"], q["h"], q["w"]), (y, h, w))
            hidden = ox * max(0, k[0] - max(f[0] - f[1], k[0] - k[1])) / (k[1] * k[2])
            if hidden > .45:
                return True
        return any(abs(x - d) < w / 2 + 13 and y > 236 and y - h < 236 for d in self.doors)

    def add(self, s, x, y, solid=None, flip=False, note=True, **kw):
        pid = f"{self.id}_set_g{len(self.props)}"
        foot = (KIT[s].get("collision") or {}).get("footprint")
        if y <= WALK - 30 or not foot or not foot[0]:              # behind the walkable floor, or the kit gives it no collision
            solid = False
        P = imperial.prop(pid, s, x, y, solid=solid, **kw)
        if flip:
            P["flip_x"] = True
        self.props.append(P)
        w, h = size(s)
        if note:
            self.rects.append({"x": x, "y": y, "w": w, "h": h, "s": s, "id": pid})
        L = RULES["lights"].get(s)
        if L and (self.indoor or not L.get("outdoor") or RULES["times"][self.time].get("dark")):
            self.lamps.append((x, y, L["h"], L["radius"], L.get("color", "#ffbf73"), L.get("intensity", .75), L["radius"] > 95))
        if s in RULES["fires"]:
            try:
                F = imperial.fixture(pid + "_flame", s, x, y, "fire")
            except (KeyError, ValueError):
                F = None                       # this frame has no flame anchor
            if F:
                self.props.append({k: v for k, v in F.items() if k != "notes"})
                self.lamps.append((x, y, F["elev"], 75, "#ffb15c", .75, True))
                try:
                    self.plumes.append(imperial.plume(s, x, y, "smoke"))
                except (KeyError, ValueError):
                    pass
        return pid

    def pick(self, names):
        """An alternative of "a|b|c": the one used least so far in this room."""
        n = Counter(p.get("sprite") for p in self.props)
        o = names.split("|")
        self.rng.shuffle(o)
        s = min(o, key=lambda q: n[q])
        return RULES["damage_swaps"].get(s, s) if self.rng.random() < self.damage else s

    def group(self, G, cx, y0=0, mirror=False):
        """Place a functional group. The first piece must fit; the others are left out where they do not."""
        done, sign = [], -1 if mirror else 1
        for i, t in enumerate(G["pieces"]):
            m = PIECE.match(t)
            if not m:
                raise SystemExit(f"worldgen_rules.json: cannot read piece {t!r}")
            if m[10] and self.rng.random() > float(m[10]):
                done.append(None)
                continue
            s, flip = self.pick(m[1]), bool(m[9]) != mirror
            w, h = size(s)
            if m[6] is not None:                                   # on top of an earlier piece
                base = done[int(m[6])] if int(m[6]) < len(done) else None
                if base:
                    dx = sign * float(m[7])
                    pid = f"{self.id}_set_g{len(self.props)}"
                    self.props.append({"id": pid, "sprite": s, "pos": {"x": r1(base[1] + dx), "y": base[2]}, "solid": False, "on_top": {"of": base[0], "x": r1(dx), "inset": float(m[8])}})
                    L = RULES["lights"].get(s)
                    if L:
                        self.lamps.append((base[1] + dx, base[2], base[3] - float(m[8]) + L["h"], L["radius"], L.get("color", "#ffbf73"), L["intensity"], False))
                done.append(None)
                continue
            if m[4] is not None:                                   # hung on the wall
                x = cx + sign * float(m[4])
                self.hang(s, x, float(m[5]))
                done.append(None)
                continue
            x, y = cx + sign * float(m[2]), y0 + float(m[3])
            if not w / 2 - 8 <= x <= self.w - w / 2 + 8 or self.clash(s, x, y, ignore={d[0] for d in done if d}):
                if i == 0:
                    return None
                done.append(None)
                continue
            done.append((self.add(s, x, y, flip=flip), x, y, h))
        for t in G.get("people", []):
            dx, py, face = t.split(",")
            self.people.append((cx + sign * float(dx), y0 + float(py), {"left": "right", "right": "left"}[face] if mirror else face))
        return done

    def hang(self, s, x, bottom):
        self.props.append({"id": f"{self.id}_set_g{len(self.props)}", "sprite": s, "layer": "wall", "pos": {"x": r1(x), "y": bottom}, "solid": False})
        L = RULES["lights"].get(s)
        if L:
            self.lamps.append((x, 206, 206 - bottom + L["h"], L["radius"], L.get("color", "#ffbf73"), L["intensity"], True))

    # ---- finishing
    def lighting(self):
        T = RULES["times"][self.time]
        ambient = RULES["indoor_ambient"][self.time] if self.indoor else T["ambient"]
        S = []
        for i, (x, y, h, rad, col, inten, flick) in enumerate(sorted(self.lamps, key=lambda q: -q[3])[:10]):
            q = {"id": f"lamp_{i}", "at": {"x": r1(x), "y": r1(y), "h": r1(h)}, "radius": rad, "color": col, "intensity": inten, "falloff": "smooth", "glow": .4}
            if flick:
                q["flicker"] = {"amount": .1, "speed": 5, "seed": i + 1}
            S.append(q)
        return {"ambient": ambient, "influence": {"background": 1, "characters": .6, "props": 1, "foreground": 1}, "sources": S, "notes": "DRAFT."}


# ---------------------------------------------------------------- interiors
def width_of(G):
    lo = hi = 0
    for t in G["pieces"]:
        m = PIECE.match(t)
        if m[2] is not None:
            w = size(m[1].split("|")[0])[0] / 2
            lo, hi = min(lo, float(m[2]) - w), max(hi, float(m[2]) + w)
    return lo, hi


def interior(P, kind, door=None):
    """Furniture along the wall in working groups, seating in the open floor, windows over the low pieces."""
    I, R, rng = RULES["interiors"][kind], RULES["indoor_groups"], P.rng
    blocked = sorted([(door - 38, door + 38)] if door is not None else [])
    space = P.w - 28 - sum(b - a for a, b in blocked)
    names, fill, used = list(I["need"]), [], sum(width_of(R[n])[1] - width_of(R[n])[0] for n in I["need"])
    pool = []
    while True:                                 # an even room: every filler once before any comes twice
        if not pool:
            pool = rng.sample(I["fill"], len(I["fill"]))
            if len(fill) > 14:
                break
        n = pool.pop()
        w = width_of(R[n])[1] - width_of(R[n])[0]
        if used + w > space * .76:
            if not pool:
                break
            continue
        fill.append(n)
        used += w
    ends = [n for n in names if R[n].get("rank") == "end"]
    mids = [n for n in names if R[n].get("rank") == "middle"]
    rest = [n for n in names if n not in ends + mids] + fill
    rng.shuffle(rest)
    rng.shuffle(ends)
    order = ends[:1] + rest[:len(rest) // 2] + mids + rest[len(rest) // 2:] + ends[1:]
    if rng.random() < .5:
        order.reverse()
    n = len(order)
    slack = max(0, space - used)
    cuts = [rng.uniform(.6, 1.5) for _ in range(n + 1)]
    x, gaps = 14.0, []
    for i, g in enumerate(order):
        lo, hi = width_of(R[g])
        gap = slack * cuts[i] / sum(cuts)
        a = x + gap
        for b0, b1 in blocked:
            if a < b1 and a + hi - lo > b0:
                gaps.append((x, b0))
                a = x = b1 + 4
        if a + hi - lo > P.w - 8:
            continue
        gaps.append((x, a))
        P.group(R[g], a - lo)
        x = a + hi - lo
    gaps.append((x, P.w - 14))
    # windows where the wall is free above the furniture, lamps between them
    tall = [(q["x"] - q["w"] / 2, q["x"] + q["w"] / 2) for q in P.rects if q["y"] < 236 and q["y"] - q["h"] < 178]
    tall += [(q["pos"]["x"] - 24, q["pos"]["x"] + 24) for q in P.props if q.get("layer") == "wall"] + blocked
    want, hung = I["windows"], []
    if want:
        step = P.w / want
        for i in range(want):
            spots = sorted((abs(c - (i + .5) * step), c) for c in range(34, int(P.w) - 33, 4)
                           if all(c + 25 < a or c - 25 > b for a, b in tall) and all(abs(c - q) > 80 for q in hung))
            if spots:
                hung.append(spots[0][1])
                P.hang("imp_set_shutters_closed" if P.time == "night" else "imp_set_shutters_open", spots[0][1], 168)
    for s in I["wall"]:
        for goal in (P.w * .25, P.w * .75):
            spots = [c for c in range(20, int(P.w) - 19, 4) if all(c + 12 < a or c - 12 > b for a, b in tall) and all(abs(c - q) > 36 for q in hung)]
            if spots:
                c = min(spots, key=lambda c: abs(c - goal))
                hung.append(c)
                P.hang(s, c, 152)
    # open floor
    isl, room = list(I["islands"]), P.w - 90
    rng.shuffle(isl)
    want = isl[:max(1, round(room / 125))]
    for i, g in enumerate(want):
        cx = 45 + room * (i + .5) / len(want)
        for _ in range(40):
            lo, hi = width_of(R[g])
            x, y = cx + rng.uniform(-34, 34), (276 if i % 2 else 308) + rng.uniform(-5, 7)
            if x + lo > 8 and x + hi < P.w - 8 and P.group(R[g], x, y):
                break
    return P


# ---------------------------------------------------------------- outdoors
def trees(P, flora, spans, rows=((196, 206),), density=1.0):
    """Trees in stands: neighbours of one kind, uneven spacing, undergrowth at their feet."""
    F, rng = RULES["flora"][flora], P.rng
    for lo, hi in rows:
        for a, b in spans:
            x, kin, run = a + rng.uniform(5, 40), rng.choice(F["trees"]), 0
            while x < b:
                if run >= 2 or rng.random() < .35:
                    kin, run = rng.choice([t for t in F["trees"] if t != kin]), 0
                y, w = rng.uniform(lo, hi), size(kin)[0]
                if not P.clash(kin, x, y, .62):
                    P.add(kin, x, y, flip=rng.random() < .5, scale=round(rng.uniform(.8, 1), 2))
                    run += 1
                    for _ in range(rng.choice((0, 1, 2))):
                        s, ux, uy = rng.choice(F["small"] + F["low"]), x + rng.uniform(-.4, .4) * w, y + rng.uniform(3, 16)
                        if 5 < ux < P.w - 5 and not P.clash(s, ux, uy):
                            P.add(s, ux, uy, solid=False, flip=rng.random() < .5)
                x += w * rng.uniform(.45, 1.0) / density


def verge(P, flora, n):
    """Low growth in patches, never on the trail or in a doorway."""
    F, rng = RULES["flora"][flora], P.rng
    for _ in range(n):
        cx, cy, kin = rng.uniform(20, P.w - 20), rng.choice((rng.uniform(218, 268), rng.uniform(318, 336))), rng.sample(F["low"], min(2, len(F["low"])))
        for _ in range(rng.randint(2, 5)):
            x, y, s = cx + rng.gauss(0, 20), cy + rng.gauss(0, 5), rng.choice(kin)
            if 8 < x < P.w - 8 and 206 < y < 337 and not 274 < y < 314 and not P.clash(s, x, y):
                P.add(s, x, y, solid=False, flip=rng.random() < .5)


def ground(P, kind):
    O = RULES["outdoors"][kind]
    P.trail = O.get("trail")
    P.ground = O["ground"]


def fits(P, a, b):
    return a >= 6 and b <= P.w - 6 and all(b <= c or a >= d for c, d in P.lots)


def building(P, name, door_x=None, left=None):
    """A building with the work of its people around it. Returns its span, or None."""
    L, rng = RULES["lots"][name], P.rng
    s = L["building"]
    w, _ = size(s)
    part = RULES["doors"][s]
    x = door_x - (part - .5) * w if door_x is not None else left + w / 2
    if not fits(P, x - w / 2, x + w / 2):
        return None
    if door_x is None and name in P.ruined:                       # nothing opens here any more: what is left of the walls
        P.ruined.remove(name)
        at = x - w * .42
        for r in RULES["ruin_row"]:
            q = P.pick(r)
            qw = size(q)[0]
            if at + qw < x + w / 2:
                P.add(q, at + qw / 2, 238 + rng.uniform(-6, 6), flip=rng.random() < .5)
            at += qw * rng.uniform(.86, 1.05)
        P.lots.append((x - w / 2, x + w / 2))
        return x - w / 2, x + w / 2
    y = 240 if door_x is not None else 240 + rng.uniform(-5, 2)
    door = x + (part - .5) * w
    P.add(s, x, y)
    P.doors.append(door)
    P.lots.append((x - w / 2, x + w / 2))
    P.built.append({"lot": name, "door": r1(door), "inside": L["inside"]})
    P.bg.append({"sprite": "wld_decal_patch_dirt", "pos": {"x": r1(door - 44), "y": 298}})
    a, b = x - w / 2, x + w / 2
    side = 1 if door < x else -1                                 # the yard is on the side away from the door
    for q in L["front"]:
        q = P.pick(q)
        for f in (.36, .28, -.3, .42):
            px, py = x + side * f * w, 240 + 18
            if not P.clash(q, px, py):
                P.add(q, px, py, flip=side < 0)
                break
    c = b + 4 if side > 0 else a - 4
    for q in L["yard"]:
        q = P.pick(q)
        qw = size(q)[0]
        px = c + side * qw / 2
        if fits(P, min(px - qw / 2, px + qw / 2) + 1, max(px - qw / 2, px + qw / 2) - 1) and not P.clash(q, px, 244):
            P.add(q, px, 244 + rng.uniform(-3, 3), flip=side < 0)
            P.lots.append((px - qw / 2, px + qw / 2))
            c += side * (qw + rng.uniform(5, 14))
    a, b = min(a, c), max(b, c)
    for t in L["people"]:
        dx, py, face = t.split(",")
        P.people.append((x + side * float(dx), float(py), face))
    return a, b


def settlement(P, kind, lots=None, doors=()):
    """Trades and the inn around the square, homes further out, farms at the edge; gaps widen with the distance."""
    O, rng = RULES["outdoors"][kind], P.rng
    ground(P, kind)
    P.lots, P.built = [], []
    want = list(lots or O["lots"])
    P.ruined = rng.sample(want, round(P.damage * .7 * len(want)))
    for x, label, lot in doors:                                   # existing doors first: a building goes behind the door
        name = lot or next((n for n, L in RULES["lots"].items() if any(k in label.lower() for k in L["words"])), None)
        if name and building(P, name, door_x=x):
            if name in want:
                want.remove(name)
        else:                                                     # no room for a house: a side lane leads there
            P.bg.append({"sprite": "wld_path_straight_path", "pos": {"x": r1(x - 40), "y": 284}})
            P.keep.append((x - 30, x + 30, 196, 282))
            P.lots.append((x - 34, x + 34))
    S = RULES["squares"][O["square"]]
    half = S["span"] / 2
    spots = [c for c in range(int(half) + 10, int(P.w - half) - 9, 10) if fits(P, c - half, c + half)]
    cx = min(spots, key=lambda c: abs(c - P.w * rng.uniform(.42, .58))) if spots else P.w / 2
    if spots:
        P.group(S, cx)
        P.lots.append((cx - half, cx + half))
        P.bg.append({"sprite": "wld_decal_patch_dirt", "pos": {"x": r1(cx - 44), "y": 300}})
    else:
        half = 0
    want.sort(key=lambda n: -RULES["lots"][n]["rank"] + rng.uniform(-.08, .08))
    edge, side, stuck = {1: cx + half, -1: cx - half}, rng.choice((1, -1)), set()
    while want and len(stuck) < 2:
        far = min(1, abs(edge[side] - cx) / (P.w / 2))
        gap = O["gap"][0] + (O["gap"][1] - O["gap"][0]) * far * rng.uniform(.7, 1.2)
        placed = False
        for name in want[:3]:                                    # the next in rank that fits the space left
            w = size(RULES["lots"][name]["building"])[0]
            a = edge[side] + side * gap
            for _ in range(60):
                lo = a if side > 0 else a - w
                if fits(P, lo, lo + w):
                    break
                a += side * 12
            else:
                continue
            got = building(P, name, left=lo)
            if got:
                want.remove(name)
                edge[side] = got[1] if side > 0 else got[0]
                placed = True
                break
        if not placed:
            stuck.add(side)
        side = -side if -side not in stuck else side
    free = open_spans(P)
    for a, b in free:                                             # fences close the yards, trees stand behind them
        s = rng.choice(O["fence"])
        s = RULES["damage_swaps"].get(s, s) if rng.random() < P.damage else s
        w = size(s)[0] - 2
        n = int((b - a - 8) // w)
        if 1 <= n <= 5 and rng.random() < .75:
            x0 = (a + b - n * w) / 2 + w / 2
            for i in range(n):
                if not P.clash(s, x0 + i * w, 226, .4):
                    P.add(s, x0 + i * w, 226)
    trees(P, O["trees"], [(a - 20, b + 20) for a, b in free if b - a > 30] + [(-20, 50), (P.w - 50, P.w + 20)], density=.8 if O["trees"] != "few" else .5)
    lit = []
    houses = [(q["x"] - q["w"] / 2, q["x"] + q["w"] / 2) for q in P.rects if q["w"] > 180 and 230 < q["y"] < 246]
    for i in range(int(P.w / 330)):
        s, goal = O["street"][i % len(O["street"])] if O["street"] else None, 330 * (i + .5)
        spots = [x for x in range(int(goal) - 130, int(goal) + 131, 10) if s and 20 < x < P.w - 20 and all(abs(x - q) > 190 for q in lit)
                 and all(x + 18 < a or x - 18 > b for a, b in houses) and not P.clash(s, x, 254)]
        if spots:
            lit.append(min(spots, key=lambda x: abs(x - goal)))
            P.add(s, lit[-1], 254)
    verge(P, O["trees"], int(P.w / (75 if O["trees"] != "few" else 170)))
    P.dropped = want
    return P


def open_spans(P):
    out, x = [], 0
    for a, b in sorted(P.lots) + [(P.w, P.w)]:
        if a - x > 24:
            out.append((x, a))
        x = max(x, b)
    return out


def camp(P, kind):
    """Shared fires and the kitchen in the middle, sleeping places around them, wagons and drill at the edge."""
    O, G, rng = RULES["outdoors"][kind], RULES["camp_groups"], P.rng
    ground(P, kind)
    P.lots, P.built, P.dropped = [], [], []
    names = sorted(O["groups"], key=lambda n: -G[n]["rank"] + rng.uniform(-.1, .1))
    drill = kind == "garrison"
    L, Rr = [], []
    for i, n in enumerate(names):
        (Rr if i % 2 else L).append(n)
    order = L[::-1] + Rr
    if drill:                                                     # soldiers pitch their tents in one straight row
        row = [n for n in order if n == "infantry_tent"]
        order = [n for n in order if n != "infantry_tent"]
        k = rng.choice((1, len(order) - 1))
        order[k:k] = row
    widths = {n: width_of(G[n]) for n in order}
    while order and sum(widths[n][1] - widths[n][0] for n in order) + O["gap"][0] * len(order) > P.w - 70:
        drop = min(order, key=lambda n: G[n]["rank"])
        order.remove(drop)
        P.dropped.append(drop)
    slack = P.w - 70 - sum(widths[n][1] - widths[n][0] for n in order)
    cuts = [1 if drill else rng.uniform(.5, 1.6) for _ in range(len(order) + 1)]
    x = 35.0
    if O.get("rampart"):
        rx, i = 0.0, 0
        while rx < P.w:
            s = O["rampart"][i % len(O["rampart"])]
            if rng.random() < P.damage * .5:
                s = "imp_ruin_broken_palisade"
            w = size(s)[0] - 11
            P.add(s, rx + w / 2, 212, note=False)
            rx, i = rx + w, i + 1
    for c, n in zip(cuts, order):
        lo, hi = widths[n]
        x += slack * c / sum(cuts)
        P.group(G[n], x - lo, y0=0 if drill else rng.uniform(-3, 5), mirror=not drill and rng.random() < .4)
        P.lots.append((x, x + hi - lo))
        x += hi - lo
    for i, s in enumerate(O.get("far", [])):
        P.props.insert(0, {"id": f"{P.id}_set_far{i}", "sprite": s, "pos": {"x": r1(P.w * (i + rng.uniform(.3, .7)) / len(O["far"])), "y": 191}, "solid": False, "scale": .6,
                           "haze": {"color": "#c3c9cf", "amount": .34}})
    if not drill:
        trees(P, O["trees"], [(-20, 90), (P.w - 90, P.w + 20)] + [(a, b) for a, b in open_spans(P) if b - a > 60], density=.7)
    for i in range(4):
        x = P.w * (i + .5) / 4 + (0 if drill else rng.uniform(-30, 30))
        s = O["street"][0]
        if not P.clash(s, x, 258):
            P.add(s, x, 258)
    verge(P, O["trees"], int(P.w / (190 if drill else 95)))
    return P


def wild(P, kind, fight=False):
    """Dense at the ends, open in the middle, one landmark off centre; the way through stays clear."""
    O, rng = RULES["outdoors"][kind], P.rng
    ground(P, kind)
    P.lots, P.built, P.dropped = [], [], []
    for x, s in zip((P.w * rng.uniform(.28, .38), P.w * rng.uniform(.64, .74)), rng.sample(O["landmarks"], 2)):
        if not P.clash(s, x, 252):
            P.add(s, x, 252)
            P.rects[-1]["w"] += 14
    if O.get("cliffs"):
        x = rng.uniform(-60, 40)
        while x < P.w:
            s = rng.choice(RULES["cliffs"])
            w = size(s)[0]
            if not P.clash(s, x + w / 2, 206, .8):
                P.add(s, x + w / 2, 206, flip=rng.random() < .5)
            x += w * rng.uniform(.8, 1.0) if rng.random() < .75 else w + rng.uniform(60, 170)
    d, gap = O["density"], O.get("open", .22) * P.w
    mid = P.w * rng.uniform(.42, .58)
    trees(P, O["trees"], [(-30, P.w + 30)], rows=((194, 202),), density=d)
    trees(P, O["trees"], [(-20, mid - gap / 2), (mid + gap / 2, P.w + 20)], rows=((214, 236),), density=d * .5)
    for _ in range(int(P.w / 170 * O.get("rocks", .6))):
        s, x, y = rng.choice(RULES["rocks"]), rng.uniform(30, P.w - 30), rng.choice((rng.uniform(216, 256), rng.uniform(320, 335)))
        if not (fight and y > 250) and not P.clash(s, x, y):
            P.add(s, x, y)
    verge(P, O["trees"], int(P.w / 60 * min(1.2, d + .3)))
    for x, s in ((36, "wld_fg_foreground_fern"), (P.w - 44, "wld_fg_tall_grasses")):
        if kind != "rocky_pass" and not P.redress:
            P.props.append({"id": f"{P.id}_set_g{len(P.props)}", "sprite": s, "pos": {"x": x, "y": 358}, "solid": False})
    return P


# ---------------------------------------------------------------- can it be played, does it look planned
def reach(room, walk=None):
    """Points of the room the hero cannot get to from its first spawn, and the walkable share of the floor."""
    F, W, step = room["floor"], room["size"]["w"], 6
    top, bot = walk or F.get("walk_top") or F.get("top", 190) + 6, F.get("bottom", 340) - 2
    solid = [q["footprint"] for q in room.get("props", []) if q.get("solid") and q.get("footprint") and not q.get("if")]
    solid += [{"x": c["x"], "y": c["y"], "w": c["w"], "h": c["d"]} for c in room.get("colliders", []) if not c.get("if") and "d" in c]
    nx, ny = int(W // step) + 1, int((bot - top) // step) + 1
    free = [[True] * nx for _ in range(ny)]
    for f in solid:                                               # the cells whose middle the hero's feet cannot stand on
        for j in range(ny):
            if f["y"] - 1 < top + j * step < f["y"] + f["h"] + HERO[1]:
                for i in range(max(0, int((f["x"] - HERO[0]) // step)), min(nx, int((f["x"] + f["w"] + HERO[0]) // step) + 2)):
                    if f["x"] - HERO[0] < i * step < f["x"] + f["w"] + HERO[0]:
                        free[j][i] = False
    near = lambda x, y, dx, dy: [(j, i) for j in range(ny) for i in range(nx) if abs(i * step - x) <= dx and abs(top + j * step - y) <= dy and free[j][i]]  # noqa: E731
    spawns = room.get("spawns") or {}
    if not spawns:
        return [], 1.0
    s = next(iter(spawns.values()))
    st = near(s["x"], s["y"], 14, 14)
    if not st:
        return ["the first spawn"], 0
    seen, todo = {st[0]}, deque(st[:1])
    while todo:
        j, i = todo.popleft()
        for a, b in ((j + 1, i), (j - 1, i), (j, i + 1), (j, i - 1)):
            if 0 <= a < ny and 0 <= b < nx and free[a][b] and (a, b) not in seen:
                seen.add((a, b))
                todo.append((a, b))
    goals = [(f"spawn {k}", v["x"], v["y"], 10, 12) for k, v in spawns.items()]
    for k in ("exits", "triggers"):
        for e in room.get(k) or []:
            if a := e.get("area"):
                goals.append((f"{k[:-1]} {e.get('id')}", a["x"] + a["w"] / 2, a["y"] + a["h"] / 2, a["w"] / 2 + 3, a["h"] / 2 + 4))
    goals += [(f"person {n['id']}", n["pos"]["x"], n["pos"]["y"], 34, 44) for n in room.get("npcs") or [] if n.get("dialogue")]
    lost = [n for n, x, y, dx, dy in goals if not any(q in seen for q in near(x, y, dx, dy))]
    return lost, len(seen) / (nx * ny)


@functools.cache
def atlas_mb(path):
    from PIL import Image
    with Image.open(ROOT / path) as im:
        return im.width * im.height * 4 / 1e6


def memory(room):
    """Decoded MB of the kit atlases a room draws from (people and heroes come on top)."""
    kits = registry.art()["kits"]
    used = {KIT[s]["im"] for s in [q.get("sprite") for q in room.get("props", []) + room.get("background", [])] if s in KIT}
    return sum(atlas_mb(kits[i]["image"].split("#")[0]) for i in used)


def review(room):
    """Findings of a room: (severity, text)."""
    F = []
    lost, share = reach(room)
    F += [("error", f"cannot be reached: {n}") for n in lost]
    if share < .45:
        F.append(("warning", f"only {share:.0%} of the floor can be walked"))
    P = [q for q in room.get("props", []) if q.get("sprite") in KIT and q.get("layer") != "wall" and not q.get("on_top") and not q.get("anim") and not q.get("elev")]
    n = Counter(q["sprite"] for q in P)
    for s, c in n.items():
        if c > 4 and KIT[s]["w"] > 60 and not any(k in s for k in ("tree", "palisade", "wall", "fence", "mattress", "bench", "tent_infantry")):
            F.append(("warning", f"{s} stands here {c} times"))
    big = [q for q in P if KIT[q["sprite"]]["w"] > 40]
    for i, a in enumerate(big):
        for b in big[i + 1:]:
            wa, wb = size(a["sprite"])[0], size(b["sprite"])[0]
            if "wld_" not in a["sprite"] + b["sprite"] and "imp_fort" not in a["sprite"] and abs(a["pos"]["y"] - b["pos"]["y"]) < 6 and (wa + wb) / 2 - abs(a["pos"]["x"] - b["pos"]["x"]) > .4 * min(wa, wb):
                F.append(("warning", f"{a['id']} and {b['id']} stand in each other"))
    mb = memory(room)
    if mb > 260:
        F.append(("warning", f"kits take {mb:.0f} MB decoded (budget of a whole scene: 384)"))
    return F


# ---------------------------------------------------------------- a plan becomes a room
def compose(P, kind, room):
    """Write the plan into the room's look: background, camera, floor, props, light."""
    T = RULES["times"][P.time]
    keep = [q for q in room.get("props", []) if not q["id"].startswith((f"{P.id}_bg_", f"{P.id}_set_"))]
    room["props"] = keep
    roomkit.dress(room, "timber" if P.indoor else "field", sky=T["sky"])
    if P.indoor and P.w > 420:                                    # a post under every joint of the beams that is free
        for x in range(295, int(P.w) - 30, 292):
            busy = [p[0] for p in P.people if p[1] < 245] + [q["pos"]["x"] for q in P.props if q.get("layer") == "wall"]
            if not P.clash("tsd_post", x, 208, .3) and all(abs(x - b) > 34 for b in busy):
                P.add("tsd_post", x, 208, solid=False)
    if not P.indoor:
        bg = [b for b in room["background"] if not b.get("floor") and b["sprite"] != "wld_decal_trail_dirt"]
        room["background"] = bg + [{"sprite": P.ground, "floor": True}] + P.bg
        if P.trail:
            room["background"].append({"sprite": P.trail, "pos": {"x": 0, "y": TRAIL}, "repeat_x": True})
        room["camera"] = {**room["camera"], "zoom": 1}
        room["ambient"] = {"wind": {"x": 8, "gust_every": [10, 16]}, "emitters": P.plumes[:3] + ([{"preset": "leaves", "rate": .6, "cap": 6}] if P.trees_near else [])}
    shell = [q for q in room["props"] if q["id"].startswith(f"{P.id}_set_")]
    room["props"] = shell + P.props + keep
    room["lighting"] = P.lighting()
    return room


def loosen(room):
    """Take away solid scenery, nearest to the camera first, until everything can be reached."""
    gone = []
    while reach(room)[0]:
        S = [q for q in room["props"] if q.get("solid") and "_set_g" in q["id"] and q["pos"]["y"] > WALK + 2]
        if not S:
            break
        q = max(S, key=lambda q: q["pos"]["y"])
        gone.append(q["id"])
        room["props"] = [p for p in room["props"] if p["id"] != q["id"] and (p.get("on_top") or {}).get("of") != q["id"] and p["id"] != q["id"] + "_flame"]
    return gone


def plan(kind, rid, seed, w=None, tight=0, time="day", damage=0.0, keep=(), doors=(), lots=None, fight=False, redress=False, door=None):
    """One attempt at a place."""
    rng = random.Random(f"{seed}/{rid}/{kind}")
    indoor = not outdoors(kind)
    R = (RULES["interiors"] if indoor else RULES["outdoors"])[kind]
    if w is None:
        w = rng.randrange(R["width"][0], R["width"][1] + 1, 20)
        if not indoor and "lots" in R:
            need = sum(size(RULES["lots"][n]["building"])[0] for n in lots or R["lots"])
            yards = sum(size(q.split("|")[0])[0] + 10 for n in lots or R["lots"] for q in RULES["lots"][n]["yard"])
            need += yards + sum(R["gap"]) / 2 * len(lots or R["lots"]) + RULES["squares"][R["square"]]["span"] + 120
            w = max(R["width"][0], int(-(-need * (1 - tight) // 20) * 20))
        elif not indoor and "groups" in R:
            need = sum(width_of(RULES["camp_groups"][n])[1] - width_of(RULES["camp_groups"][n])[0] + sum(R["gap"]) / 2 for n in R["groups"])
            w = max(w, int(-(-(need + 70) // 20) * 20))
    P = Room(rid, w, rng, time, damage, indoor)
    P.keep, P.redress, P.trees_near = list(keep), redress, not indoor and R["trees"] != "few"
    if indoor:
        P.built = []
        interior(P, kind, door)
    elif R.get("wild"):
        wild(P, kind, fight)
    elif "groups" in R:
        camp(P, kind)
    else:
        settlement(P, kind, lots, doors)
    return P


def best(make, tries=28):
    """Plan several times and keep the plan with the fewest findings (then the one with the most in it)."""
    top = None
    for i in range(tries):
        P, room = make(i)
        gone = loosen(room)
        bad = review(room)
        score = (sum(s == "error" for s, _ in bad), len(getattr(P, "dropped", [])), len(gone) + len(bad), -len(P.rects) if P.indoor else P.w, i)
        if top is None or score < top[0]:
            top = (score, P, room, bad, gone)
        if i >= 11 and not any(top[0][:3]):
            break
    return top[1:]


def shell(rid, name, w, grid):
    return {"id": rid, "name": name, "size": {"w": w, "h": 360}, "floor": {"top": 190, "bottom": 340, "walk_top": WALK}, "camera": {"mode": "follow", "zoom": 1, "outside_fill": "#0a0709"},
            "spawns": {}, "style": {"d": "kit", "grid": grid}, "background": [], "props": [], "npcs": [], "triggers": [], "exits": []}


def people(P, kind, room, share=1.0):
    pool = RULES["people"][RULES["outdoors"][kind]["people"]] if outdoors(kind) else RULES["people"]["village"][:3]
    spots = [(x, y, f) for x, y, f in P.people if 20 < x < P.w - 20 and y <= FRONT]
    cast = P.rng.sample(pool, len(pool))
    spots = P.rng.sample(spots, min(len(spots), len(cast), max(1, round(len(spots) * share)))) if spots and pool and share else []
    for i, (x, y, f) in enumerate(spots):
        room["npcs"].append({"id": f"{P.id}_person_{i}", "character": cast[i], "name": "Villager", "pos": {"x": r1(x), "y": r1(y)}, "facing": f, "anim": "idle"})


# ---------------------------------------------------------------- a whole level
def level(brief):
    """Rooms of a brief in play order, linked at their edges; the interiors behind the doors of the buildings."""
    lid, seed, time, damage = brief["id"], brief.get("seed", 1), brief.get("time", "day"), brief.get("damage", 0)
    if not re.fullmatch(r"[a-z][a-z0-9_]*", lid):
        raise SystemExit(f"brief: id {lid!r} must be snake_case")
    for q in brief["places"]:
        if q["kind"] not in RULES["outdoors"] and q["kind"] not in RULES["interiors"]:
            raise SystemExit(f"brief: unknown kind {q['kind']!r} (./shadows generate kinds)")
        for n in q.get("buildings", []) + q.get("enter", []):
            if n not in RULES["lots"]:
                raise SystemExit(f"brief: unknown building {n!r}; known: {', '.join(RULES['lots'])}")
    rooms, notes, main = [], [], brief["places"]
    ids = [q.get("id", f"{q['kind']}_{i + 1}") for i, q in enumerate(main)]
    if len(set(ids)) != len(ids):
        raise SystemExit("brief: two places have the same id")
    for i, q in enumerate(main):
        rid, prev, nxt = ids[i], ids[i - 1] if i else None, ids[i + 1] if i + 1 < len(main) else None
        lots, enter = q.get("buildings"), q.get("enter", [])
        if enter and (not outdoors(q["kind"]) or "lots" not in RULES["outdoors"][q["kind"]]):
            raise SystemExit(f"brief: {rid}: only a settlement with buildings can have \"enter\"")
        if lots is None and enter:
            lots = list(dict.fromkeys(RULES["outdoors"][q["kind"]]["lots"] + enter))
        elif enter:
            lots = list(dict.fromkeys(lots + enter)) + [n for n in lots if lots.count(n) > 1]
        t, dmg = q.get("time", time), q.get("damage", damage)

        def make(k, q=q, rid=rid, prev=prev, nxt=nxt, lots=lots, t=t, dmg=dmg, i=i):
            P = plan(q["kind"], rid, f"{seed}.{k}", q.get("width"), .025 * (k % 14), t, dmg, lots=lots, fight=q.get("fight", False))
            title = q.get("name") or (RULES["outdoors"].get(q["kind"]) or RULES["interiors"][q["kind"]])["title"].capitalize()
            room = compose(P, q["kind"], shell(rid, title, P.w, [i, 0]))
            room["spawns"] = {"start": {"x": 60, "y": 296}, **({f"from_{prev}": {"x": 40, "y": 296}} if prev else {}), **({f"from_{nxt}": {"x": P.w - 40, "y": 296}} if nxt else {})}
            for to, x in ((prev, 0), (nxt, P.w - 12)):
                if to:
                    room["exits"].append({"id": f"to_{to}", "kind": "edge", "area": {"x": x, "y": 236, "w": 12, "h": 104}, "to_room": to, "to_spawn": f"from_{rid}"})
            return P, room

        P, room, bad, _ = best(make)
        people(P, q["kind"], room, q.get("people", 1))
        rooms.append(room)
        notes += [f"{rid}: {s}: {m}" for s, m in bad] + [f"{rid}: warning: no space for {n}" for n in getattr(P, "dropped", [])]
        for j, name in enumerate(dict.fromkeys(enter)):
            B = next((b for b in P.built if b["lot"] == name), None)
            if not B:
                notes.append(f"{rid}: error: the {name} was not placed, so nobody can enter it")
                continue
            iid, kind = f"{rid}_{name}", B["inside"]

            def inside(k, iid=iid, kind=kind, name=name, t=t, i=i, j=j, rid=rid):
                left = random.Random(f"{seed}{iid}").random() < .5
                w = random.Random(f"{seed}.{k}/{iid}").randrange(*RULES["interiors"][kind]["width"], 20)
                dx = 48 if left else w - 48
                I = plan(kind, iid, f"{seed}.{k}", w, 0, t, 0, keep=[(dx - 34, dx + 34, 200, 290)], door=dx)
                r = compose(I, kind, shell(iid, f"{name.replace('_', ' ').capitalize()}: {RULES['interiors'][kind]['title']}", w, [i, j + 1]))
                r["props"].append({"id": f"{iid}_set_door", "sprite": "imp_set_timber_door_closed", "layer": "wall", "pos": {"x": dx, "y": 198}, "solid": False})
                r["spawns"] = {"start": {"x": dx, "y": 272}, f"from_{rid}": {"x": dx, "y": 272}}
                r["exits"] = [{"id": f"to_{rid}", "kind": "door", "area": {"x": dx - 26, "y": 236, "w": 52, "h": 22}, "to_room": rid, "to_spawn": f"from_{iid}", "label": "Outside"}]
                return I, r

            I, r, bad, _ = best(inside)
            people(I, kind, r, .5)
            rooms.append(r)
            notes += [f"{iid}: {s}: {m}" for s, m in bad]
            room["exits"].append({"id": f"to_{iid}", "kind": "door", "area": {"x": r1(B["door"] - 26), "y": 236, "w": 52, "h": 22}, "to_room": iid, "to_spawn": f"from_{rid}", "label": name.replace("_", " ").capitalize()})
            room["spawns"][f"from_{iid}"] = {"x": B["door"], "y": 268}
        loosen(room)
    hero = brief.get("hero", "evan")
    L = {"format": "shadows2d.level/1", "id": lid, "title": brief.get("title", lid.replace("_", " ").capitalize()), "status": "draft", "region": "empire", "summary": brief.get("summary", "Generated layout."),
         "player": {"party": [hero], "hero": hero, "start_room": ids[0], "start_spawn": "start"}, "rooms": rooms,
         "notes": f"Layout by tools/worldgen.py, seed {seed}. No story content; ordinary level data, hand-owned from here on."}
    return L, notes


# ---------------------------------------------------------------- new scenery for a room that exists
def story(room):
    """Floor that belongs to the story: where people stand, arrive, act and fight. Scenery keeps out of it."""
    Z = [(v["x"] - 16, v["x"] + 16, v["y"] - 14, v["y"] + 22) for v in (room.get("spawns") or {}).values()]
    Z += [(n["pos"]["x"] - 16, n["pos"]["x"] + 16, n["pos"]["y"] - 8, n["pos"]["y"] + 26) for n in room.get("npcs") or []]
    for k in ("exits", "triggers"):
        for e in room.get(k) or []:
            a = e.get("area")
            if a and (a["w"] < 140 or e.get("on") == "interact"):
                Z.append((a["x"] - 4, a["x"] + a["w"] + 4, a["y"], a["y"] + a["h"] + 14))
    for e in room.get("encounters") or []:
        for wave in e.get("waves") or []:
            for s in wave.get("spawns") or []:
                if "x" in (s.get("pos") or {}):
                    Z.append((s["pos"]["x"] - 26, s["pos"]["x"] + 26, s["pos"]["y"] - 18, s["pos"]["y"] + 24))
    own = (f"{room['id']}_bg_", f"{room['id']}_set_")
    for q in room.get("props") or []:
        if not q["id"].startswith(own):
            w, h = size(q["sprite"]) if q.get("sprite") in KIT else (40, 24)
            Z.append((q["pos"]["x"] - w / 2 - 3, q["pos"]["x"] + w / 2 + 3, q["pos"]["y"] - max(12, min(h + 16, 56)), q["pos"]["y"] + 24))
    return Z


def redress(old, kind, seed, time="day", damage=0.0):
    own = (f"{old['id']}_bg_", f"{old['id']}_set_")
    fight = bool(old.get("encounters"))
    doors = [(e["area"]["x"] + e["area"]["w"] / 2, e.get("label") or e["id"], None) for e in old.get("exits") or [] if e.get("kind") == "door"]

    def make(k):
        room = json.loads(json.dumps(old))
        P = plan(kind, old["id"], f"{seed}.{k}", old["size"]["w"], 0, time, damage, keep=story(old), doors=doors if outdoors(kind) else (), fight=fight, redress=True)
        for q in P.props:                                         # borrowed scenery never changed how a room plays; only what the hero would walk through blocks
            if fight and q.get("solid"):
                q["solid"] = False
                q.pop("footprint", None)
                q.pop("height", None)
        return P, compose(P, kind, room)

    P, room, bad, gone = best(make)
    for k in ("npcs", "triggers", "exits", "spawns", "encounters", "size", "id", "name"):
        assert room.get(k) == old.get(k), f"redress changed {k}"
    assert [q for q in room["props"] if not q["id"].startswith(own)] == [q for q in old.get("props", []) if not q["id"].startswith(own)], "redress changed a story prop"
    return room, bad


# ---------------------------------------------------------------- command line
def save(L, folder, pictures=True, tag=""):
    folder.mkdir(parents=True, exist_ok=True)
    f = folder / f"{L['id']}{tag}.level.json"
    f.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f)
    if pictures:
        for r in L["rooms"]:                                      # one process a room: decoded atlases are large
            q = subprocess.run([sys.executable, str(ROOT / "tools/render_room.py"), str(f), r["id"], "--no-hero", "-o", str(folder / f"{r['id']}{tag}.png")], capture_output=True, text=True)
            print("\n".join([q.stdout.strip()] + [f"  {m}" for m in q.stderr.splitlines() if not m.startswith("NOTE")]).strip())
    return f


def master(level_id):
    f = ROOT / f"content/levels/{level_id}/{level_id}.level.json"
    if not f.is_file():
        raise SystemExit(f"no level {level_id}")
    return f, json.loads(f.read_text(encoding="utf-8"))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("kinds")
    p = sub.add_parser("place")
    p.add_argument("kind")
    p.add_argument("--id")
    p.add_argument("--buildings", help="comma separated, e.g. inn,smithy,cottage,cottage")
    p.add_argument("--variants", type=int, default=1)
    v = sub.add_parser("level")
    v.add_argument("brief", type=Path)
    d = sub.add_parser("redress")
    d.add_argument("level")
    d.add_argument("room")
    d.add_argument("--kind", required=True)
    d.add_argument("--force", action="store_true", help="also replace scenery an earlier dress or generate command put there")
    for q in (p, d):
        q.add_argument("--seed", type=int, default=1)
        q.add_argument("--time", default="day", choices=list(RULES["times"]))
        q.add_argument("--damage", type=float, default=0, help="0 whole to 1 ruined")
    for q in (p, v, d):
        q.add_argument("--no-pictures", action="store_true")
    for q in (v, d):
        q.add_argument("--apply", action="store_true", help="write into content/levels")
    c = sub.add_parser("check")
    c.add_argument("level")
    c.add_argument("room", nargs="?")
    a = ap.parse_args(argv)
    kinds = {**RULES["interiors"], **RULES["outdoors"]}
    if a.cmd == "kinds":
        print("Interiors:   " + ", ".join(RULES["interiors"]) + "\nSettlements: " + ", ".join(k for k, o in RULES["outdoors"].items() if not o.get("wild")) + "\nWilderness:  "
              + ", ".join(k for k, o in RULES["outdoors"].items() if o.get("wild")) + "\nBuildings:   " + ", ".join(RULES["lots"]) + "\nTimes:       " + ", ".join(RULES["times"]))
        return 0
    if getattr(a, "kind", None) and a.kind not in kinds:
        raise SystemExit(f"unknown kind {a.kind!r}; known: {', '.join(kinds)}")
    if a.cmd == "check":
        _, L = master(a.level)
        n = 0
        for r in L["rooms"]:
            if a.room in (None, r["id"]):
                F = review(r)
                n += sum(s == "error" for s, _ in F)
                print(f"{r['id']}: " + ("fine" if not F else "") + "".join(f"\n  {s}: {m}" for s, m in F))
        return 1 if n else 0
    if a.cmd in ("place", "level"):
        if a.cmd == "level":
            briefs = [json.loads(a.brief.read_text(encoding="utf-8"))]
        else:
            q = {"id": a.id or a.kind, "kind": a.kind, **({"buildings": a.buildings.split(",")} if a.buildings else {})}
            briefs = [{"id": f"gen_{q['id']}", "seed": a.seed + i, "time": a.time, "damage": a.damage, "places": [q]} for i in range(a.variants)]
        bad = False
        for b in briefs:
            L, notes = level(b)
            for n in notes:
                bad |= ": error: " in n
                print("  " + n)
            save(L, OUT / L["id"], pictures=not a.no_pictures, tag=f"_s{b['seed']}" if len(briefs) > 1 else "")
        if a.cmd == "level" and a.apply:
            f = ROOT / f"content/levels/{L['id']}/{L['id']}.level.json"
            if bad:
                raise SystemExit("not applied: fix the errors above first")
            if f.exists():
                raise SystemExit(f"not applied: {guard.rel(f)} exists; a level is generated once and edited from then on (use redress for its rooms)")
            guard.atomic_write(f, json.dumps(L, indent=1, ensure_ascii=False) + "\n")
            print(f"written: {guard.rel(f)}. Now: python tools/validate.py && python tools/build_registry.py")
        return 1 if bad else 0
    f, L = master(a.level)
    i = next((i for i, r in enumerate(L["rooms"]) if r["id"] == a.room), None)
    if i is None:
        raise SystemExit(f"{a.level} has no room {a.room}; it has: {', '.join(r['id'] for r in L['rooms'])}")
    old = L["rooms"][i]
    if old.get("painted") or old["floor"].get("top") != 190 or old["floor"].get("bottom") != 340:
        raise SystemExit(f"{a.room} is a painted plate or has its own floor; the generator only dresses kit rooms (floor 190 to 340)")
    if not a.force and any(q["id"].startswith(f"{a.room}_set_") for q in old.get("props", [])):
        raise SystemExit(f"{a.room} was dressed already; --force replaces that scenery")
    new, bad = redress(old, a.kind, a.seed, a.time, a.damage)
    for s, m in bad:
        print(f"  {s}: {m}")
    folder = OUT / f"{a.level}__{a.room}"
    if not a.no_pictures:
        save({**L, "rooms": [old]}, folder, tag="_before")
    save({**L, "rooms": [new]}, folder, pictures=not a.no_pictures, tag="_after")
    if a.apply:
        if any(s == "error" for s, _ in bad):
            raise SystemExit("not applied: fix the errors above first")
        L["rooms"][i] = new
        guard.atomic_write(f, json.dumps(L, indent=1, ensure_ascii=False) + "\n")
        unit = f"room:{a.room}"
        if (guard.ownership(f).get(unit) or {}).get("policy") == "generated":
            guard.adopt(f"{guard.rel(f)}#{unit}", "scenery by tools/worldgen.py")
        print(f"written: {guard.rel(f)} (room {a.room}). Now: python tools/validate.py")
    return 0


if __name__ == "__main__":
    sys.exit(main())
