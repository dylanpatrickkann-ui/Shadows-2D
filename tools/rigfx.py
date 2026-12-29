#!/usr/bin/env python3
"""Modular figures (content/rigs/): checks, pictures, and the still sheet the page previews them with.

    python tools/rigfx.py check
    python tools/rigfx.py sheet out.png [--people crew_warren,crew_drunk] [--scale 3]     every motion, key by key
    python tools/rigfx.py bake [--check]                                                 art/atlases/prototype/<cast>_atlas.webp + atlas_meta entry

The game (engine/godot/view/puppet.gd) moves the parts itself; the page only shows each person standing. Same arithmetic in both.
"""
import argparse
import json
import math
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
RIGS = ROOT / "content/rigs"
ATL = ROOT / "art/atlases/prototype"
CELL, ANCHOR, RES = (72, 88), (36, 82), 4
SWAP = {"nl": "fl", "fl": "nl", "na": "fa", "fa": "na", "nt": "ft", "ft": "nt", "nh": "fh", "fh": "nh"}
SKIN = {"forearm_near", "forearm_far", "hand_near", "hand_far", "foot_near", "foot_far"}      # matched to the head, which keeps its own colour
BARE = {"arm_near", "arm_far", "torso"}          # skin too, on the builds without a shirt


def tint_of(rig, man, part):
    if part in SKIN or (part in BARE and man["build"] in rig["shirtless"]):
        return man.get("skin")
    return man.get("cloth") if part in ("pelvis", "thigh_near", "thigh_far", "calf_near", "calf_far") else None


def load():
    rigs = {d["id"]: d for d in (json.loads(p.read_text(encoding="utf-8")) for p in sorted(RIGS.glob("*.rig.json")))}
    sets = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(RIGS.glob("*.people.json"))]
    return rigs, sets


def frames():
    out = {}
    for p in sorted(ATL.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8"))
        if isinstance(d, dict) and isinstance(d.get("frames"), dict) and d.get("atlas"):
            out |= {n: {**f, "atlas": d["atlas"]} for n, f in d["frames"].items()}
    return out


def keys_of(m):
    K = m["keys"]
    return K + [{SWAP.get(k, k): v for k, v in q.items()} for q in K] if m.get("mirror_half") else K


def rot(v, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return v[0] * c - v[1] * s, v[0] * s + v[1] * c


def add(a, b):
    return a[0] + b[0], a[1] + b[1]


def place(F, rig, man, k):
    """[(part, frame name, x, y, turn in degrees)] in paint order, the feet at 0, 0; and the joints that have to meet"""
    pre = f"{rig['prefix']}{man['build']}_"
    A = lambda part: F[pre + part]["anchors"]            # noqa: E731
    lean, at, joints = k.get("lean", 0), {}, []
    waist = (0.0, 0.0)
    e = rot(A("torso")["end"], lean)
    neck = (-e[0], -e[1])
    at["torso"] = (pre + "torso", neck, lean)
    at["pelvis"] = (pre + "pelvis", waist, lean * .35)
    head = f"{rig['prefix']}head_{man['head']}"
    turn = lean * .5 + k.get("head", 0)
    at["head"] = (head, neck, turn)
    if man.get("hat"):
        at["hat"] = (f"{rig['prefix']}{man['hat']}", add(neck, rot(F[head]["anchors"]["brow"], turn)), turn)

    def limb(part, frm, p, ang):
        q = A(part)["end"]
        r = math.degrees(math.atan2(q[0], q[1])) - ang
        at[frm] = (pre + part, p, r)
        end = add(p, rot(q, r))
        joints.append((frm, p, end))
        return end
    soles = []
    for side, arm, leg, hand, toe in (("near", "na", "nl", "nh", "nt"), ("far", "fa", "fl", "fh", "ft")):
        up, fore = k.get(arm, [0, 8])
        w = limb(f"forearm_{side}", f"forearm_{side}", limb(f"arm_{side}", f"arm_{side}", add(neck, rot(A("torso")[f"shoulder_{side}"], lean)), up), fore)
        limb(f"hand_{k.get(hand, 'open')}", f"hand_{side}", w, fore)
        th, ca = k.get(leg, [0, 0])
        a = limb(f"calf_{side}", f"calf_{side}", limb(f"thigh_{side}", f"thigh_{side}", add(waist, rot(A("pelvis")[f"hip_{side}"], lean * .35)), th), ca)
        q = A(f"foot_{side}")
        at[f"foot_{side}"] = (pre + f"foot_{side}", a, -k.get(toe, 0))
        soles += [add(a, rot((x, q["sole"][1]), -k.get(toe, 0))) for x in (-2, q["end"][0])]
    T = k.get("turn", 0)
    if T:                 # lying down: the whole figure turned about its waist, resting on whatever is lowest
        at = {n: (f, rot(p, T), r + T) for n, (f, p, r) in at.items()}
        joints = [(n, rot(a, T), rot(b, T)) for n, a, b in joints]
        soles = [(p[0], p[1] + 4) for n in at for p in [at[n][1]]]
    down = max(s[1] for s in soles) + k.get("y", 0)
    return [(n, at[n][0], at[n][1][0], at[n][1][1] - down, at[n][2]) for n in rig["order"] if n in at], [(n, (a[0], a[1] - down), (b[0], b[1] - down)) for n, a, b in joints]


def tinted(im, col):
    if not col:
        return im
    c = Image.new("RGBA", im.size, col)
    a = im.getchannel("A")
    out = ImageChops.multiply(im, c)
    out.putalpha(a)
    return out


class Painter:
    def __init__(self):
        self.F, self.cache = frames(), {}

    def cut(self, n):
        if n not in self.cache:
            f = self.F[n]
            if f["atlas"] not in self.cache:
                self.cache[f["atlas"]] = Image.open(ATL / f["atlas"]).convert("RGBA")
            r = f.get("res", 1)
            self.cache[n] = self.cache[f["atlas"]].crop((f["x"], f["y"], round(f["x"] + f["w"] * r), round(f["y"] + f["h"] * r)))
        return self.cache[n]

    def draw(self, canvas, rig, man, k, x, y, s):
        s *= man.get("scale", 1)
        for part, n, px, py, turn in place(self.F, rig, man, k)[0]:
            f, im = self.F[n], self.cut(n)
            im = tinted(im, tint_of(rig, man, part))
            if part.endswith("_far"):
                g = round(255 * rig.get("far_shade", 1))
                im = tinted(im, (g, g, g, 255))
            z, c, q = s / f["res"], math.cos(math.radians(turn)), math.sin(math.radians(turn))
            X, Y = x + px * s, y + py * s
            ox, oy = f["pivot"][0] * f["res"], f["pivot"][1] * f["res"]
            R = int(max(f["w"], f["h"]) * s * 1.5) + 4         # inverse map around the joint
            m = (c / z, q / z, ox - (c * R + q * R) / z, -q / z, c / z, oy - (-q * R + c * R) / z)
            big = 3                                            # drawn large and reduced: clean edges
            m2 = (m[0] / big, m[1] / big, m[2], m[3] / big, m[4] / big, m[5])
            t = im.transform((2 * R * big, 2 * R * big), Image.AFFINE, m2, resample=Image.BICUBIC).resize((2 * R, 2 * R), Image.BOX)
            canvas.alpha_composite(t, (max(0, round(X - R)), max(0, round(Y - R))), (max(0, -round(X - R)), max(0, -round(Y - R))))


def check():
    rigs, sets = load()
    F, bad = frames(), []
    for S in sets:
        rig = rigs.get(S["rig"])
        if rig is None:
            bad.append(f"{S['id']}: no rig {S['rig']}")
            continue
        for pid, man in S["people"].items():
            need = [f"{rig['prefix']}head_{man['head']}"] + ([f"{rig['prefix']}{man['hat']}"] if man.get("hat") else []) + [h["frame"] for h in man.get("hold", {}).values() if h.get("frame")]
            bad += [f"{pid}: no frame {n}" for n in need if n not in F]
            if man["build"] not in rig["builds"]:
                bad.append(f"{pid}: no build {man['build']}")
    for rig in rigs.values():
        for name, m in rig["motions"].items():
            for k in keys_of(m):
                if not k.get("t", 0) > 0 or set(k) - {"t", "lean", "head", "turn", "y", *SWAP}:
                    bad.append(f"{rig['id']}.{name}: bad key {k}")
                for b in rig["builds"]:
                    parts, joints = place(F, rig, {"build": b, "head": "tousled"}, k)
                    J = {n: (a, c) for n, a, c in joints}
                    for up, low in (("arm", "forearm"), ("forearm", "hand"), ("thigh", "calf")):
                        for s in ("near", "far"):
                            a, c = J[f"{up}_{s}"][1], J[f"{low}_{s}"][0]
                            if math.dist(a, c) > .01:
                                bad.append(f"{rig['id']}.{name}: {low}_{s} is off its joint")
    return bad


def sheet(out, who, s):
    rigs, sets = load()
    P = Painter()
    people = {k: v for S in sets for k, v in S["people"].items() if not who or k in who}
    rig = next(iter(rigs.values()))
    rows = [(n, keys_of(m)) for n, m in rig["motions"].items()]
    w, h = int(76 * s), int(92 * s)
    M = list(people.items())
    im = Image.new("RGBA", (w * max(len(M), max(len(k) for _, k in rows)), h * (len(rows) + 1)), (116, 122, 128, 255))
    d = ImageDraw.Draw(im)
    for i, (n, man) in enumerate(M):
        P.draw(im, rig, man, rig["motions"]["idle"]["keys"][0], (i + .5) * w, h * .94, s)
        d.text((i * w + 4, 4), n, fill="white")
    for j, (n, K) in enumerate(rows):
        for i, k in enumerate(K):
            P.draw(im, rig, M[j % len(M)][1], k, (i + .5) * w, (j + 1.94) * h, s)
        d.text((4, (j + 1) * h + 4), n, fill="white")
        d.line((0, (j + 1.94) * h, im.width, (j + 1.94) * h), fill=(255, 255, 255, 90))
    im.convert("RGB").save(out)


def bake(test):
    rigs, sets = load()
    P, stale = Painter(), []
    MP = ATL / "atlas_meta.json"
    meta = json.loads(MP.read_text(encoding="utf-8"))
    for S in sets:
        rig, names, chars = rigs[S["rig"]], [], {}
        cw, ch = CELL[0] * RES, CELL[1] * RES
        im = Image.new("RGBA", (cw * len(S["people"]), ch))
        for i, (pid, man) in enumerate(S["people"].items()):
            cell = Image.new("RGBA", (cw, ch))
            P.draw(cell, rig, man, rig["motions"]["idle"]["keys"][0], ANCHOR[0] * RES, ANCHOR[1] * RES, RES)
            im.paste(cell, (i * cw, 0))
            names.append(f"{pid}__idle0")
            chars[pid] = {"anims": {"idle": [names[-1]]}, "fps": {"idle": 1}, "status": "approved", "puppet": S["id"]}
        rel = f"{S['cast']}_atlas.webp"
        ent = {"src": rel, "cell": ch, "cw": cw, "ax": ANCHOR[0] * RES, "ay": ANCHOR[1] * RES, "res": RES, "cols": len(names), "names": names, "chars": chars,
               "_notes": f"GENERATED by tools/rigfx.py from content/rigs/{S['id']}.people.json: one still of each person for the page. The game moves the parts (view/puppet.gd).", "lazy_levels": []}
        if test:
            if meta.get(S["cast"]) != ent or not (ATL / rel).exists():
                stale.append(rel)
        else:
            im.save(ATL / rel, "WEBP", lossless=True, quality=90)
            meta[S["cast"]] = ent
    if not test:
        MP.write_text(json.dumps(meta, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    return stale


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("what", choices=["check", "sheet", "bake"])
    ap.add_argument("out", nargs="?", default="rig_sheet.png")
    ap.add_argument("--people", default="")
    ap.add_argument("--scale", type=float, default=2.4)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    if a.what == "sheet":
        return sheet(a.out, [q for q in a.people.split(",") if q], a.scale)
    bad = check() if a.what == "check" else [f"{q}: out of date (python tools/rigfx.py bake)" for q in bake(a.check)]
    print("\n".join(bad) if bad else "OK")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
