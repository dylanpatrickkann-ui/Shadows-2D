#!/usr/bin/env python3
"""Cut approved presentation boards into normalised engine sheets.

    python tools/cut_approved_art.py                     # every sheet in the spec
    python tools/cut_approved_art.py --only evan_base    # one sheet
    python tools/cut_approved_art.py --spec tools/artcut/specs/<file>.json

Reads art/source/* (never modified; SHA-256 checked against the pack manifest) and writes
  art/sheets/<id>.png + <id>.json   112 px cells, 16 columns, feet at (56,108), hard alpha
  build/art_review/<id>.png         2x contact sheet with baseline and anchor marks
Needs numpy, scipy, Pillow (art tools only; the content tools stay dependency-free).
"""
import argparse, hashlib, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from artcut.segment import load
from artcut.layout import find_sections
from artcut.cutter import cut_section, normalise
from artcut import recolor as recolor_mod

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEFAULT_SPEC = os.path.join(ROOT, "tools/artcut/specs/approved_2026-11-28.json")
MANIFEST = os.path.join(ROOT, "art/approved_assets_2026-11-28.json")


def sections_for(sheet, img):
    out = []
    if "grid" in sheet:
        g = sheet["grid"]
        ch, cw = g["h"] / g["rows"], g["w"]
        for r in range(g["rows"]):
            out.append((sheet["sections"][r], (4, int(r * ch) + 4, int(cw) - 4, int((r + 1) * ch) - 4)))
        return out
    regions = [(sheet["region"], sheet["sections"])] + [(e["region"], e["sections"]) for e in sheet.get("extra_regions", [])]
    for region, specs in regions:
        boxes = find_sections(img, *region)
        if len(boxes) != len(specs):
            raise SystemExit(f"{sheet['id']}: found {len(boxes)} sections in {region}, spec lists {len(specs)}: {boxes}")
        out += list(zip(specs, boxes))
    return out


def frame_names(sec, n):
    if "names" in sec:
        return list(sec["names"][:n]) + [f"todo_extra{i}" for i in range(n - len(sec["names"]))]
    a = sec["anim"]
    if n == 1 and sec.get("printed") == 1:
        return [a]
    return [f"{a}{i}" for i in range(n)]


def review_image(cells, names, cols, cell, ax, ay, title):
    z = 2
    rows = (len(cells) + cols - 1) // cols
    lab = 12
    W, H = cols * cell * z, rows * (cell * z + lab) + 24
    im = Image.new("RGB", (W, H), (40, 40, 48))
    d = ImageDraw.Draw(im)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed.ttf", 11)
        tfont = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except OSError:
        font = tfont = ImageFont.load_default()
    d.text((6, 4), title, fill=(230, 230, 230), font=tfont)
    for i, (c, n) in enumerate(zip(cells, names)):
        r, k = divmod(i, cols)
        x0, y0 = k * cell * z, 24 + r * (cell * z + lab)
        chk = np.indices((cell * z, cell * z)).sum(0) // 8 % 2
        bg = np.where(chk[..., None], np.array([92, 92, 104]), np.array([72, 72, 84])).astype(np.uint8)
        tile = Image.fromarray(bg, "RGB")
        spr = Image.fromarray(c, "RGBA").resize((cell * z, cell * z), Image.NEAREST)
        tile.paste(spr, (0, 0), spr)
        im.paste(tile, (x0, y0))
        d.line([(x0, y0 + ay * z), (x0 + cell * z - 1, y0 + ay * z)], fill=(255, 80, 80))
        d.line([(x0 + ax * z, y0 + ay * z - 6), (x0 + ax * z, y0 + ay * z + 6)], fill=(80, 255, 120))
        d.rectangle([x0, y0, x0 + cell * z - 1, y0 + cell * z - 1], outline=(30, 30, 30))
        d.text((x0 + 3, y0 + cell * z), n, fill=(220, 220, 200), font=font)
    return im


def process(sheet, spec, manifest, args):
    cell, ax, ay, cols = spec["cell"], spec["ax"], spec["ay"], spec["cols"]
    src = os.path.join(ROOT, sheet["src"])
    raw = open(src, "rb").read()
    sha = hashlib.sha256(raw).hexdigest()
    m = manifest.get(sheet["asset"])
    if m and m["sha256"] != sha:
        raise SystemExit(f"{sheet['id']}: source hash differs from manifest; refusing to process")
    img = load(src)  # in-memory copy; the source file is never written
    rc = getattr(recolor_mod, sheet["recolor"]) if sheet.get("recolor") else None
    all_frames, notes, anims = [], [], {}
    for sec, box in sections_for(sheet, img):
        opts = {"label_w": sheet.get("label_w", 0), "strip_shadow": sheet.get("strip_shadow", True), "light_bg": sheet.get("light_bg", False)}
        opts.update({k: v for k, v in sec.items() if k not in ("anim", "names", "printed", "review", "unused", "group")})
        frames, nn = cut_section(img, box, opts, matte_min=sheet.get("matte_min"), t=sheet.get("t", 14.0))
        key = sec.get("anim") or sec.get("group") or sec["names"][0].rstrip("0123456789_")
        notes += [f"{key}: {x}" for x in nn]
        names = frame_names(sec, len(frames))
        if sec.get("printed") is not None and sec["printed"] != len(frames):
            notes.append(f"{key}: board says {sec['printed']}, found {len(frames)}")
        if "names" in sec and len(sec["names"]) != len(frames):
            notes.append(f"{key}: spec names {len(sec['names'])} frames, found {len(frames)}")
        for f, n in zip(frames, names):
            # explicit name lists may mix animations (jump0..land1..talk0); group by stem
            f["name"] = n
            f["anim"] = key if "anim" in sec else (sec.get("group") or n.rstrip("0123456789").rstrip("_"))
            if rc:
                f["layer"] = rc(f["layer"])
            e = anims.setdefault(f["anim"], {"printed": sec.get("printed") if "anim" in sec else None, "found": 0, "names": []})
            e["found"] += 1
            e["names"].append(n)
            for k in ("review", "unused"):
                if k in sec:
                    e[k] = sec[k]
        all_frames += frames
    if "scale" in sheet:
        scale = sheet["scale"]
    else:
        idle = [f["h"] for f in all_frames if f["anim"] == "idle"]
        scale = sheet["target_h"] / float(np.median(idle))
    cells, meta = [], []
    for f in all_frames:
        c, clipped = normalise(f, scale, cell, ax, ay)
        cells.append(c)
        a = c[..., 3] > 0
        ys = np.nonzero(a.any(1))[0]
        x0o, y0o = f["origin"]
        bx = f["bbox"]
        meta.append({
            "name": f["name"], "anim": f["anim"],
            "source_box": [bx[0] + x0o, bx[1] + y0o, bx[2] + x0o, bx[3] + y0o],
            "height_px": int(ys[-1] - ys[0] + 1) if len(ys) else 0,
            "clipped_src_px": clipped,
        })
        if clipped:
            notes.append(f"{f['name']}: {clipped} source px fall outside the {cell}px cell")
    rows = (len(cells) + cols - 1) // cols
    atlas = np.zeros((rows * cell, cols * cell, 4), np.uint8)
    for i, c in enumerate(cells):
        r, k = divmod(i, cols)
        atlas[r * cell:(r + 1) * cell, k * cell:(k + 1) * cell] = c
    names = [f["name"] for f in all_frames]
    dup = sorted({n for n in names if names.count(n) > 1})
    if dup:
        raise SystemExit(f"{sheet['id']}: duplicate frame names {dup}")
    out_png = os.path.join(ROOT, "art/sheets", sheet["id"] + ".png")
    Image.fromarray(atlas, "RGBA").save(out_png, optimize=True)
    info = {
        "format": "shadows2d.sheet/1", "id": sheet["id"], "character": sheet["character"],
        "source": sheet["src"], "source_sha256": sha, "recolor": sheet.get("recolor"),
        "cell": cell, "ax": ax, "ay": ay, "cols": cols, "scale": round(scale, 4),
        "target_h": sheet.get("target_h"), "names": names, "anims": anims,
        "frames": meta, "notes": notes,
        "generated_by": "tools/cut_approved_art.py (spec: " + os.path.relpath(args.spec, ROOT) + ")",
    }
    json.dump(info, open(out_png[:-4] + ".json", "w"), indent=1)
    os.makedirs(os.path.join(ROOT, "build/art_review"), exist_ok=True)
    review_image(cells, names, 8, cell, ax, ay, f"{sheet['id']}  scale {scale:.3f}").save(
        os.path.join(ROOT, "build/art_review", sheet["id"] + ".png"))
    print(f"{sheet['id']}: {len(names)} frames, scale {scale:.3f}")
    for n in notes:
        print("   ", n)
    return info


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", default=DEFAULT_SPEC)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    spec = json.load(open(args.spec))
    manifest = {a["id"]: a for a in json.load(open(MANIFEST))["assets"]}
    for sheet in spec["sheets"]:
        if args.only and sheet["id"] not in args.only:
            continue
        process(sheet, spec, manifest, args)


if __name__ == "__main__":
    main()
