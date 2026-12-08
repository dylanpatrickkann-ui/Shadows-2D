#!/usr/bin/env python3
"""Automated visual quality control for runtime atlases (animation sheets, casts, kits, portraits).

    python tools/shadows.py art review                 # every atlas in art/atlases/prototype
    python tools/shadows.py art review rose arkham_tim # these atlas_meta keys / kit json stems
    python tools/shadows.py art review --anim          # also animated WebP previews of flagged animations

Two severities, kept apart on purpose:
  ERROR    definitive structural problems: missing image or alpha channel, frames or kit rects out of bounds, overlapping
           kit rects, animations naming frames that do not exist, empty frames, duplicate names, portrait cells out of
           range, textures above the hard limit.
  warning  heuristics for a human to judge: art touching the cell edge (clipping), unexpected opaque background, foot
           line away from the anchor, frame-to-frame jitter, scale changes inside an animation, repeated frames,
           atlas density below the on-screen magnification of the rooms that use it, large empty atlas area, textures
           above the soft limit.
Nothing is modified: approved art is never "fixed" to satisfy a check. Output: build/qc/report.json, REPORT.md and
annotated contact sheets (flagged frames outlined) in build/qc/sheets/. Results are cached per atlas content hash.
"""
import hashlib
import json
import math
import re
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
QC_VERSION = 3
# kit roles that are rectangular surfaces by design (no edge-background warning)
SURFACE_ROLES = {"wall", "floor", "backdrop", "plate", "sky", "trim", "mural", "poster", "sign", "screen", "door", "window",
                 "tile", "wall_decor", "ceiling", "ground", "road", "facade", "vista", "panel", "rug"}
HARD_LIMIT, SOFT_LIMIT = 16384, 8192
NON_LOOP = re.compile(r"jump|land|crouch|fall|kneel|sit|seat|lie|floor|collapse|slump|ride|ollie|push|carry|cast|attack|throw|hurt|interact|pose|pair|scene")
LOOPS = ("idle", "walk", "run", "talk")


def _np():
    import numpy as np
    return np


def load_alpha(path):
    from PIL import Image
    np = _np()
    with Image.open(path) as im:
        mode = im.mode
        has_alpha = mode in ("RGBA", "LA", "PA") or (mode == "P" and "transparency" in im.info)
        size = im.size
        a = np.asarray(im.convert("RGBA"))[..., 3] if has_alpha else None
    return mode, has_alpha, size, a


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def anims_of(m):
    if m.get("anims"):
        return {k: list(v) for k, v in m["anims"].items()}
    g = {}
    for n in m.get("names", []):
        g.setdefault(re.sub(r"\d+$", "", n.split("__")[-1]) or n, []).append(n)
    return g


def max_zoom_by_level(root):
    """Largest room camera zoom per level id (on-screen magnification the art must carry)."""
    out = {}
    for p in (Path(root) / "content/levels").glob("*/*.level.json"):
        try:
            L = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        z = [r["camera"].get("zoom", 1) for r in L.get("rooms", []) if isinstance(r.get("camera"), dict)] or [1]
        out[L.get("id")] = max(z)
    return out


def check_sheet(key, m, root, levels_zoom, level_use):
    """Findings for one atlas_meta entry (hero sheet or cast)."""
    np = _np()
    E, W, frames = [], [], {}
    src = (Path(root) / "art/atlases/prototype" / m["src"])
    if not src.is_file():
        return [dict(check="missing image", detail=str(m["src"]))], [], {}, None
    mode, has_alpha, (iw, ih), A = load_alpha(src)
    cw, ch, cols = m.get("cw") or m["cell"], m["cell"], m.get("cols") or 1
    res = m.get("res") or 1
    names = m.get("names", [])
    if not has_alpha:
        E.append(dict(check="missing alpha channel", detail=f"{m['src']} is {mode}"))
    if max(iw, ih) > HARD_LIMIT:
        E.append(dict(check="texture above hard limit", detail=f"{iw}x{ih} > {HARD_LIMIT}"))
    elif max(iw, ih) > SOFT_LIMIT:
        W.append(dict(check="texture above soft limit", detail=f"{iw}x{ih} > {SOFT_LIMIT} (some GPUs)"))
    if len(names) != len(set(names)):
        E.append(dict(check="duplicate frame names", detail=", ".join(sorted({n for n in names if names.count(n) > 1})[:8])))
    rows = math.ceil(len(names) / cols) if names else 0
    if cols * cw > iw or rows * ch > ih:
        E.append(dict(check="frames out of bounds", detail=f"{len(names)} cells of {cw}x{ch} in {cols} columns need {cols * cw}x{rows * ch}, image is {iw}x{ih}"))
    groups = {}
    if m.get("chars"):
        for actor, a in m["chars"].items():
            for an, fr in (a.get("anims") or {}).items():
                groups[f"{actor}.{an}"] = fr
    else:
        groups = anims_of(m)
    known = set(names)
    for g, fr in groups.items():
        miss = [f for f in fr if f not in known]
        if miss:
            E.append(dict(check="animation names missing frames", detail=f"{g}: {', '.join(miss[:6])}"))
    if A is None:
        return E, W, {}, (iw, ih)
    ax, ay = m.get("ax", cw / 2), m.get("ay", ch)
    stats = {}
    for i, n in enumerate(names):
        r, c = divmod(i, cols)
        x0, y0 = c * cw, r * ch
        if x0 + cw > iw or y0 + ch > ih:
            continue
        a = A[y0:y0 + ch, x0:x0 + cw]
        solid = a > 32
        if not solid.any():
            E.append(dict(check="empty frame", detail=n, frame=n)); continue
        ys, xs = np.nonzero(solid)
        bb = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]
        edge = []
        if bb[0] == 0: edge.append("left")
        if bb[1] == 0: edge.append("top")
        if bb[2] == cw: edge.append("right")
        if bb[3] == ch: edge.append("bottom")
        corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
        stats[n] = dict(bb=bb, edge=edge, opaque_corners=sum(int(v) > 250 for v in corners),
                        cx=float(xs.mean()), h=bb[3] - bb[1], foot=bb[3], hash=hashlib.md5(a.tobytes()).hexdigest())
        if edge:
            W.append(dict(check="art touches the cell edge (possible clipping)", detail=f"{n}: {', '.join(edge)}", frame=n))
        if stats[n]["opaque_corners"] >= 3:
            W.append(dict(check="unexpected opaque background", detail=f"{n}: {stats[n]['opaque_corners']} opaque corners", frame=n))
    tol = max(2, ch * .03)
    for g, fr in groups.items():
        an = g.split(".")[-1]
        fs = [f for f in fr if f in stats]
        if len(fs) < 2:
            continue
        if ay > ch * .8 and not NON_LOOP.search(an):   # feet anchored near the cell bottom
            off = [f for f in fs if abs(stats[f]["foot"] - ay) > tol]
            if off:
                W.append(dict(check="foot line away from the anchor", detail=f"{g}: {', '.join(off[:5])} (anchor y {ay}, tolerance {tol:.0f}px)", frame=off[0]))
        if any(an.startswith(l) for l in LOOPS) and not NON_LOOP.search(an):
            hs = [stats[f]["h"] for f in fs]
            if max(hs) > min(hs) * 1.15 and min(hs) > 8:
                W.append(dict(check="scale change inside an animation", detail=f"{g}: heights {min(hs)}–{max(hs)}px", frame=fs[hs.index(max(hs))]))
            jit = [(fs[i], abs(stats[fs[i]]["cx"] - stats[fs[i - 1]]["cx"])) for i in range(1, len(fs))]
            wmax = max(stats[f]["bb"][2] - stats[f]["bb"][0] for f in fs)
            bad = [f for f, d in jit if d > .18 * wmax and not an.startswith(("walk", "run"))]
            if bad:
                W.append(dict(check="frame-to-frame jitter", detail=f"{g}: {', '.join(bad[:5])} (centre moves > 18% of the width)", frame=bad[0]))
        rep = [fs[i] for i in range(1, len(fs)) if stats[fs[i]]["hash"] == stats[fs[i - 1]]["hash"]]
        if rep:
            W.append(dict(check="repeated frames (intentional hold?)", detail=f"{g}: {', '.join(rep[:5])}", frame=rep[0]))
    used = level_use.get(f"art/atlases/prototype/{m['src']}", [])
    need = max([levels_zoom.get(l, 1) for l in used] or [0]) * 2   # render scale 2
    if need and res < need * .75:
        W.append(dict(check="atlas density below on-screen magnification", detail=f"density {res} for zoom×render {need:g} in {', '.join(used)} (possible downsampling look)"))
    fill = float((A > 8).mean())
    if fill < .12 and len(names) > 4:
        W.append(dict(check="large empty atlas area", detail=f"{fill:.0%} of the atlas has art (cell size or columns too generous?)"))
    return E, W, stats, (iw, ih)


def check_kit(stem, d, root):
    np = _np()
    E, W = [], []
    atl = Path(root) / "art/atlases/prototype"
    img = next((atl / f"{stem}_atlas{e}" for e in (".png", ".webp") if (atl / f"{stem}_atlas{e}").is_file()), None) or \
        next((atl / f"{stem}{e}" for e in (".png", ".webp") if (atl / f"{stem}{e}").is_file()), None)
    if img is None:
        return [dict(check="missing image", detail=f"{stem}_atlas.*")], [], None
    mode, has_alpha, (iw, ih), A = load_alpha(img)
    if not has_alpha:
        E.append(dict(check="missing alpha channel", detail=f"{img.name} is {mode}"))
    if max(iw, ih) > HARD_LIMIT:
        E.append(dict(check="texture above hard limit", detail=f"{iw}x{ih}"))
    elif max(iw, ih) > SOFT_LIMIT:
        W.append(dict(check="texture above soft limit", detail=f"{iw}x{ih} > {SOFT_LIMIT}"))
    rects = []
    for n, f in (d.get("frames") or {}).items():
        if not isinstance(f, dict) or "w" not in f:
            continue
        x, y, w, h = f["x"], f["y"], f["w"], f["h"]
        r_ = f.get("res") or 1                      # board-atlas kits: w, h are logical; atlas px = w * res
        rw, rh = int(round(w * r_)), int(round(h * r_))
        rects.append((n, x, y, rw, rh))
        if x < 0 or y < 0 or x + rw > iw or y + rh > ih:
            E.append(dict(check="kit frame out of bounds", detail=f"{n}: {x},{y} {rw}x{rh} in {iw}x{ih}", frame=n))
        elif A is not None:
            a = A[y:y + rh, x:x + rw]
            if not (a > 32).any():
                E.append(dict(check="empty frame", detail=n, frame=n))
            else:
                op = a > 32                          # kit pieces are trimmed, so touching an edge is normal; a side
                sides = (("left", op[:, 0]), ("top", op[0, :]), ("right", op[:, -1]), ("bottom", op[-1, :]))
                edge = [s for s, line in sides if line.mean() >= .6]   # mostly opaque along its length is a background
                if len(edge) >= 3 and f.get("role", f.get("kind")) not in SURFACE_ROLES:
                    W.append(dict(check="opaque along 3+ frame edges (background left in, or a rectangular object)", detail=f"{n}: {', '.join(edge)}", frame=n))
    rects.sort(key=lambda r: (r[2], r[1]))
    for i in range(len(rects)):          # sweep for overlaps
        n1, x1, y1, w1, h1 = rects[i]
        for j in range(i + 1, len(rects)):
            n2, x2, y2, w2, h2 = rects[j]
            if y2 >= y1 + h1:
                break
            if x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1:
                E.append(dict(check="kit rects overlap", detail=f"{n1} × {n2}", frame=n1))
    if A is not None:
        fill = float((A > 8).mean())
        if fill < .2 and len(rects) > 3:
            W.append(dict(check="large empty atlas area", detail=f"{fill:.0%} of the atlas has art"))
    return E, W, (iw, ih)


def check_portraits(root):
    p = Path(root) / "art/atlases/prototype/portraits.json"
    if not p.is_file():
        return [], []
    d = json.loads(p.read_text(encoding="utf-8"))
    E, W = [], []
    img = Path(root) / "art/atlases/prototype" / d["src"]
    if not img.is_file():
        return [dict(check="missing image", detail=d["src"])], []
    mode, has_alpha, (iw, ih), A = load_alpha(img)
    cw, ch = d["cell"] if isinstance(d["cell"], list) else (d["cell"], d["cell"])
    cells = (iw // cw) * (ih // ch)
    np = _np()
    for c, ex in (d.get("chars") or {}).items():
        for e, v in ex.items():
            i = v.get("i")
            if i is None or i >= cells:
                E.append(dict(check="portrait cell out of range", detail=f"{c}.{e}: {i} (atlas has {cells})")); continue
            if A is not None:
                r, k = divmod(i, d["cols"])
                a = A[r * ch:(r + 1) * ch, k * cw:(k + 1) * cw]
                if not (a > 32).any():
                    E.append(dict(check="empty portrait", detail=f"{c}.{e}"))
                elif (a > 32).mean() < .25:
                    W.append(dict(check="portrait mostly empty (crop?)", detail=f"{c}.{e}: {(a > 32).mean():.0%} filled"))
    return E, W


def contact(path, im_path, m, flagged, title):
    """Annotated contact sheet: the flagged frames, outlined, with anchor lines."""
    from PIL import Image, ImageDraw
    cw, ch, cols = m.get("cw") or m["cell"], m["cell"], m.get("cols") or 1
    names = m["names"]
    sel = [n for n in names if n in flagged][:40]
    if not sel:
        return None
    tile = 128
    s = tile / max(cw, ch)
    sheet = Image.new("RGB", (min(8, len(sel)) * (tile + 6) + 6, 24 + math.ceil(len(sel) / 8) * (tile + 22)), (30, 32, 38))
    d = ImageDraw.Draw(sheet)
    d.text((6, 6), title, fill=(235, 235, 235))
    with Image.open(im_path) as im:
        im = im.convert("RGBA")
        for k, n in enumerate(sel):
            i = names.index(n)
            r, c = divmod(i, cols)
            cell = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch)).resize((max(1, round(cw * s)), max(1, round(ch * s))))
            x, y = 6 + (k % 8) * (tile + 6), 24 + (k // 8) * (tile + 22)
            bg = Image.new("RGBA", cell.size, (70, 74, 84, 255)); bg.alpha_composite(cell)
            sheet.paste(bg.convert("RGB"), (x, y))
            d.rectangle([x, y, x + cell.width - 1, y + cell.height - 1], outline=(255, 70, 70))
            ay = y + round(m.get("ay", ch) * s); ax = x + round(m.get("ax", cw / 2) * s)
            d.line([x, ay, x + cell.width, ay], fill=(80, 220, 120)); d.line([ax, y, ax, y + cell.height], fill=(80, 160, 255))
            d.text((x, y + cell.height + 3), n[-20:], fill=(230, 230, 230))
            for msg in flagged[n][:1]:
                d.text((x + 2, y + 2), msg[:22], fill=(255, 220, 90))
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(path, "WEBP", quality=80)
    return path


def anim_preview(path, im_path, m, frames, fps=8):
    from PIL import Image
    cw, ch, cols = m.get("cw") or m["cell"], m["cell"], m.get("cols") or 1
    out = []
    with Image.open(im_path) as im:
        im = im.convert("RGBA")
        for n in frames:
            if n not in m["names"]:
                continue
            r, c = divmod(m["names"].index(n), cols)
            cell = im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch))
            cell.thumbnail((160, 160))
            bg = Image.new("RGBA", cell.size, (60, 64, 72, 255)); bg.alpha_composite(cell); out.append(bg)
    if out:
        path.parent.mkdir(parents=True, exist_ok=True)
        out[0].save(path, "WEBP", save_all=True, append_images=out[1:], duration=int(1000 / fps), loop=0, quality=75)
        return path


def review(targets=None, root=None, out_dir=None, anim=False, log=print):
    root = Path(root or ROOT)
    out_dir = Path(out_dir or root / "build/qc")
    t0 = time.time()
    atl = root / "art/atlases/prototype"
    meta = json.loads((atl / "atlas_meta.json").read_text(encoding="utf-8")) if (atl / "atlas_meta.json").is_file() else {}
    kits = {}
    for p in sorted(atl.glob("*.json")):
        if p.name in ("atlas_meta.json", "portraits.json"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("frames"), dict):
            kits[p.stem] = d
    sel_meta = [k for k in meta if not targets or k in targets]
    sel_kits = [k for k in kits if not targets or k in targets]
    zoom = max_zoom_by_level(ROOT if not (root / "content/levels").is_dir() else root)
    use = {}
    rt = ROOT / "ai_context/registry/assets_runtime.json"
    if rt.is_file():
        for a in json.loads(rt.read_text(encoding="utf-8")).get("assets", []):
            use[a["path"]] = a.get("levels", [])
    cache_p = out_dir / "cache.json"
    try:
        cache = json.loads(cache_p.read_text(encoding="utf-8")) if cache_p.is_file() else {}
    except ValueError:
        cache = {}
    errors, warnings, sheets, checked, reused = [], [], [], [], 0
    for k in sel_meta:
        m = meta[k]
        src = atl / m["src"]
        used = sorted(use.get("art/atlases/prototype/" + m["src"], []))
        key = hashlib.sha256(("qc%d|%s|%s|%s" % (QC_VERSION, json.dumps(m, sort_keys=True), sha(src) if src.is_file() else "-", used)).encode()).hexdigest()
        c = cache.get(f"meta:{k}")
        if c and c["key"] == key and not anim:
            E, W = c["E"], c["W"]; reused += 1
        else:
            E, W, stats, size = check_sheet(k, m, root, zoom, use)
            flagged = {}
            for f in E + W:
                if f.get("frame"):
                    flagged.setdefault(f["frame"], []).append(f["check"])
            if flagged and src.is_file():
                p = contact(out_dir / "sheets" / f"{k}.webp", src, m, flagged, f"{k}: flagged frames (red), feet line green, anchor x blue")
                if p:
                    sheets.append(p.relative_to(out_dir).as_posix())
            if anim and src.is_file():
                for g, fr in (anims_of(m).items() if not m.get("chars") else []):
                    if any(f in flagged for f in fr):
                        anim_preview(out_dir / "anims" / f"{k}__{g}.webp", src, m, fr)
            cache[f"meta:{k}"] = {"key": key, "E": E, "W": W}
        errors += [dict(atlas=k, **e) for e in E]
        warnings += [dict(atlas=k, **w) for w in W]
        checked.append(k)
    for k in sel_kits:
        d = kits[k]
        img = next((atl / f"{k}_atlas{e}" for e in (".png", ".webp") if (atl / f"{k}_atlas{e}").is_file()), None)
        key = hashlib.sha256(f"qc{QC_VERSION}|{json.dumps(d, sort_keys=True)}|{sha(img) if img else '-'}".encode()).hexdigest()
        c = cache.get(f"kit:{k}")
        if c and c["key"] == key:
            E, W = c["E"], c["W"]; reused += 1
        else:
            E, W, _ = check_kit(k, d, root)
            cache[f"kit:{k}"] = {"key": key, "E": E, "W": W}
        errors += [dict(atlas=k, **e) for e in E]
        warnings += [dict(atlas=k, **w) for w in W]
        checked.append(k)
    if not targets or "portraits" in (targets or []):
        E, W = check_portraits(root)
        errors += [dict(atlas="portraits", **e) for e in E]
        warnings += [dict(atlas="portraits", **w) for w in W]
        checked.append("portraits")
    out_dir.mkdir(parents=True, exist_ok=True)
    cache_p.write_text(json.dumps(cache), encoding="utf-8")
    rep = {"format": "shadows2d.art_qc_report/1", "qc_version": QC_VERSION, "checked": checked, "errors": errors, "warnings": warnings,
           "sheets": sheets, "seconds": round(time.time() - t0, 2), "cached": reused,
           "by_check": {s: sorted({f['check'] for f in L}) for s, L in (("errors", errors), ("warnings", warnings))}}
    (out_dir / "report.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    (out_dir / "REPORT.md").write_text(markdown(rep), encoding="utf-8")
    log(summary(rep))
    return rep


def markdown(rep):
    from collections import Counter
    L = ["# Art quality control", "", f"{len(rep['checked'])} atlases checked in {rep['seconds']}s ({rep['cached']} from cache). "
         "ERRORS are structural and definitive; warnings are heuristics for a human to judge. Approved art is never altered "
         "by this tool.", "", f"## Errors ({len(rep['errors'])})", ""]
    L += [f"- **{e['atlas']}** · {e['check']}: {e['detail']}" for e in rep["errors"]] or ["none"]
    L += ["", f"## Warnings ({len(rep['warnings'])})", "", "| check | count |", "|---|---|"]
    for k, n in Counter(w["check"] for w in rep["warnings"]).most_common():
        L.append(f"| {k} | {n} |")
    L += [""] + [f"- {w['atlas']} · {w['check']}: {w['detail']}" for w in rep["warnings"][:300]]
    if rep["sheets"]:
        L += ["", "## Annotated contact sheets", ""] + [f"- `{s}`" for s in rep["sheets"]]
    return "\n".join(L) + "\n"


def summary(rep):
    from collections import Counter
    c = Counter(w["check"] for w in rep["warnings"])
    return (f"QC: {len(rep['checked'])} atlases, {len(rep['errors'])} error(s), {len(rep['warnings'])} warning(s) in {rep['seconds']}s"
            + "".join(f"\n  ERROR {e['atlas']}: {e['check']}: {e['detail']}" for e in rep["errors"][:15])
            + "".join(f"\n  warn  {k}: {n}" for k, n in c.most_common())
            + "\n  report: build/qc/REPORT.md")


if __name__ == "__main__":
    import sys
    review(sys.argv[1:] or None, anim="--anim" in sys.argv)
