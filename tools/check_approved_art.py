#!/usr/bin/env python3
"""Validate the processed approved art against the engine conventions.

    python tools/check_approved_art.py          # prints OK or a list of problems

Checks: source/reference hashes match the pack manifest; every sheet and candidate atlas
has 112 px cells, hard alpha (0/255), nothing below the ground row, every frame standing
on the ground row (y=107, feet anchor ay=108), idle heights at target; candidate atlases
carry every frame name of the prototype atlas they replace; portraits exist with their
recorded sizes. Also writes build/art_review/compare_prototype.png (old vs new).
"""
import hashlib, json, os, sys
import numpy as np
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
problems, notes = [], []


def P(msg):
    problems.append(msg)


def frames_of(png, names, cell, cols):
    im = np.array(Image.open(png).convert("RGBA"))
    out = {}
    for i, n in enumerate(names):
        r, k = divmod(i, cols)
        out[n] = im[r * cell:(r + 1) * cell, k * cell:(k + 1) * cell]
    return im, out


def check_cells(label, im, fr, cell, ay, expect_ground=True):
    a = im[..., 3]
    if not set(np.unique(a).tolist()) <= {0, 255}:
        P(f"{label}: alpha is not binary")
    for n, c in fr.items():
        m = c[..., 3] > 0
        if not m.any():
            P(f"{label}/{n}: empty frame"); continue
        ys = np.nonzero(m.any(1))[0]
        if ys[-1] > ay - 1:
            P(f"{label}/{n}: pixels below ground row {ay - 1}")
        if expect_ground and ys[-1] != ay - 1:
            P(f"{label}/{n}: lowest pixel at row {ys[-1]}, expected {ay - 1}")
        if ys[0] == 0:
            notes.append(f"{label}/{n}: touches top of cell")


def main():
    man = json.load(open(os.path.join(ROOT, "art/approved_assets_2026-11-28.json")))
    for a in man["assets"]:
        if hashlib.sha256(open(os.path.join(ROOT, a["path"]), "rb").read()).hexdigest() != a["sha256"]:
            P(f"{a['path']}: changed since the handoff")
    spec = json.load(open(os.path.join(ROOT, "tools/artcut/specs/approved_2026-11-28.json")))
    for sh in spec["sheets"]:
        info = json.load(open(os.path.join(ROOT, "art/sheets", sh["id"] + ".json")))
        png = os.path.join(ROOT, "art/sheets", sh["id"] + ".png")
        im, fr = frames_of(png, info["names"], info["cell"], info["cols"])
        if info["cell"] != 112 or (info["ax"], info["ay"]) != (56, 108):
            P(f"{sh['id']}: cell/anchor differ from 112 / (56,108)")
        check_cells(sh["id"], im, fr, info["cell"], info["ay"])
        if sh.get("target_h"):
            hs = [f["height_px"] for f in info["frames"] if f["anim"] == "idle"]
            med = float(np.median(hs))
            if abs(med - sh["target_h"]) > 1.5:
                P(f"{sh['id']}: idle height {med}, target {sh['target_h']}")
        for f in info["frames"]:
            if f["clipped_src_px"] > 0:
                notes.append(f"{sh['id']}/{f['name']}: {f['clipped_src_px']} source px clipped by the cell edge")
    # candidate atlases
    proto = json.load(open(os.path.join(ROOT, "art/atlases/prototype/atlas_meta.json")))
    appr = json.load(open(os.path.join(ROOT, "art/atlases/approved/atlas_meta.json")))
    evx = ["jab1_0", "jab1_1", "jab1_2", "jab1_3", "jab2_0", "jab2_1", "jab2_2", "jab2_3", "cross0", "cross1", "cross2", "cross3", "hurt0", "hurt1"]
    for key, need in (("evan", proto["evan"]["names"]), ("alex", proto["alex"]["names"]), ("evan_attacks", evx)):
        m = appr[key]
        missing = [n for n in need if n not in m["names"]]
        if missing:
            P(f"approved/{key}: missing engine names {missing}")
        if m["names"][:len(need)] != list(need):
            P(f"approved/{key}: engine names not in prototype order")
        if (m["cell"], m["ax"], m["ay"], m["cols"]) != (112, 56, 108, 16):
            P(f"approved/{key}: cell/anchor/cols differ from prototype")
        im, fr = frames_of(os.path.join(ROOT, "art/atlases/approved", m["src"]), m["names"], 112, 16)
        check_cells("approved/" + key, im, fr, 112, 108)
    # portraits
    pj = json.load(open(os.path.join(ROOT, "art/sheets/portraits/portraits.json")))
    for p in pj["portraits"]:
        f = os.path.join(ROOT, p["file"])
        if not os.path.exists(f):
            P(f"{p['file']}: missing")
        elif list(Image.open(f).size) != p["size"]:
            P(f"{p['file']}: size differs from portraits.json")
    compare(proto, appr)
    for n in notes:
        print("note:", n)
    if problems:
        print("\n".join("PROBLEM: " + p for p in problems))
        sys.exit(1)
    print("OK")


def compare(proto, appr):
    rows = []
    for key, names in (("evan", ["idle0", "walk2", "run4", "jump2", "cast4", "sketch2", "talk1", "draw"]),
                       ("alex", ["idle0", "walk2", "run4", "jump2", "push2", "ride0", "ollie2", "talk"])):
        for which, meta, d in (("prototype", proto, "prototype"), ("approved", appr, "approved")):
            m = meta[key]
            _, fr = frames_of(os.path.join(ROOT, "art/atlases", d, m["src"]), m["names"], 112, 16)
            strip = Image.new("RGBA", (112 * len(names), 112), (70, 70, 82, 255))
            for i, n in enumerate(names):
                c = Image.fromarray(fr[n], "RGBA")
                strip.alpha_composite(c, (112 * i, 0))
            rows.append(strip)
    out = Image.new("RGBA", (112 * 8, 112 * len(rows)), (0, 0, 0, 255))
    for i, r in enumerate(rows):
        out.alpha_composite(r, (0, 112 * i))
    os.makedirs(os.path.join(ROOT, "build/art_review"), exist_ok=True)
    out.resize((out.width * 2, out.height * 2), Image.NEAREST).save(os.path.join(ROOT, "build/art_review/compare_prototype.png"))


if __name__ == "__main__":
    main()
