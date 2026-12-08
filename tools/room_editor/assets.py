"""Asset catalog and thumbnails for the room editor's asset browser.

The catalog is read-only and built from what the engine actually loads (art/atlases/prototype/*.json kits,
atlas_meta.json animation sets, portraits.json) plus lifecycle facts from the generated AI context
(ai_context/registry/*.json). Neither the registries nor any art file is ever written here. Thumbnails are small WebP
crops cached under build/editor_cache/ (gitignored) and keyed by the atlas file's size and mtime, so browsing never
loads a full-resolution atlas into the page; placed assets are drawn by the engine from the original runtime atlas.
"""
import hashlib
import io
import json
import os
import re
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ATL = ROOT / "art/atlases/prototype"
CACHE = ROOT / "build/editor_cache/thumbs"
_lock = threading.Lock()
_catalog = {"key": None, "data": None}

BACKGROUND = {"wall", "floor", "background", "parallax", "facade", "backdrop", "sky", "panorama", "plate", "vista",
              "wall_fill", "ground_wall", "band", "cornice", "crest", "pilaster", "transom", "trim", "roof", "ceiling",
              "storefront", "structure", "column", "ground_window", "window", "platform", "stairs", "track", "awning",
              "canopy", "pier", "entrance", "door", "floor_decal", "wall_decor", "mural", "decal"}
FURNITURE = {"furniture", "seat", "desk", "bed", "cabinet", "stall", "kiosk", "partition", "counter_item", "bin",
             "planter", "tree", "plant", "railing", "bollard", "light_fixture", "wall_fixture", "fixture"}
EFFECT = {"fx", "fog", "light", "neon", "eye", "tendril", "geometry", "creature", "figure", "overlay", "mark", "ichor"}
UI = {"ui", "closeup", "handheld"}


def category(kit, role):
    if kit.endswith(("_fx", "vfx")) or kit in ("fog_atlas", "fog"):
        return "effect"
    if role in EFFECT:
        return "effect"
    if role in UI:
        return "ui"
    if role == "item":
        return "item"
    if role in BACKGROUND:
        return "background"
    if role in FURNITURE:
        return "furniture"
    return "prop"


def _jload(p):
    try:
        return json.loads(Path(p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def kit_files():
    """[(kit stem, json path, image path)] for every kit/frame-table atlas the engine can place from."""
    out = []
    for f in sorted(ATL.glob("*.json")):
        d = _jload(f)
        if not isinstance(d, dict) or not isinstance(d.get("frames"), dict):
            continue
        img = next((p for ext in (".png", ".webp") for p in [ATL / f"{f.stem}_atlas{ext}"] if p.is_file()), None)
        if img is None and f.stem.endswith("_atlas"):
            img = next((p for ext in (".png", ".webp") for p in [ATL / f"{f.stem}{ext}"] if p.is_file()), None)
        if img:
            out.append((f.stem, f, img))
    return out


def _sig():
    parts = []
    for p in sorted(ATL.glob("*.json")) + sorted((ROOT / "ai_context/registry").glob("*.json")):
        st = p.stat()
        parts.append(f"{p.name}:{st.st_size}:{st.st_mtime_ns}")
    return hashlib.sha256("|".join(parts).encode()).hexdigest()


def anims_of(m):
    if m.get("anims"):
        return {k: list(v) for k, v in m["anims"].items()}
    g = {}
    for n in m.get("names", []):
        g.setdefault(re.sub(r"\d+$", "", n.split("__")[-1]) or n, []).append(n)
    return g


def build_catalog():
    reg = lambda n: _jload(ROOT / "ai_context/registry" / n) or {}
    status = reg("art_status.json").get("packages", {})
    runtime = {a["path"]: a for a in reg("assets_runtime.json").get("assets", [])}
    chars = {c["id"]: c for c in reg("characters.json").get("characters", [])}
    envs = {e["atlas"]: e for e in reg("environments.json").get("environments", [])}
    lifecycle = reg("art_status.json").get("lifecycle_records", [])
    superseded_atlases = {r["atlas"] for r in lifecycle if r.get("status") == "superseded" and r.get("atlas")}
    active_atlases = {r["atlas"] for r in lifecycle if r.get("status") not in ("superseded", "archived") and r.get("atlas")}
    items, kits = [], {}
    for kit, jf, img in kit_files():
        d = _jload(jf)
        rel_img = img.relative_to(ROOT).as_posix()
        rt = runtime.get(rel_img, {})
        env = envs.get(rel_img, {})
        atlas_name = img.stem if img.stem.endswith("_atlas") else kit + "_atlas"
        # per-kit facts are sent once; the browser merges them into each frame item
        kits[kit] = {"atlas": atlas_name, "image": rel_img, "approval": rt.get("approval", "not_recorded"),
                     "loaded": bool(rt), "region": env.get("region")}
        for name, f in d["frames"].items():
            if not isinstance(f, dict) or "w" not in f:
                continue
            res = f.get("res") or d.get("density") or 1
            role = f.get("role") or ""
            it = {"key": f"kit:{kit}:{name}", "cat": category(kit, role), "kind": "kit_frame", "id": name, "name": name,
                  "kit": kit, "role": role, "px": [f["w"], f["h"]], "res": res}
            if f.get("tags"):
                it["tags"] = f["tags"]
            if f.get("blend"):
                it["blend"] = f["blend"]
            if name.startswith("todo_"):
                it["placeholder"] = True
            if f.get("notes"):
                it["notes"] = f["notes"][:100]
            items.append(it)
    meta = _jload(ATL / "atlas_meta.json") or {}
    for k, m in meta.items():
        st = status.get(k, {})
        src = Path(os.path.normpath(ATL / m["src"]))
        rel_src = src.relative_to(ROOT).as_posix() if src.is_relative_to(ROOT) else m["src"]
        res = m.get("res") or 1
        base = {"atlas": rel_src, "res": res, "cell": [m.get("cw") or m["cell"], m["cell"]],
                "logical_cell": [round((m.get("cw") or m["cell"]) / res, 1), round(m["cell"] / res, 1)],
                "anchor": [m.get("ax"), m.get("ay")], "approval": (st.get("approval") or {}).get("approval", "not_recorded"),
                "resolution": (st.get("resolution") or {}).get("tier"), "upgrade": (st.get("resolution") or {}).get("upgrade"),
                "engine": (st.get("engine_integration") or {}).get("state"),
                "superseded": rel_src in superseded_atlases and rel_src not in active_atlases}
        if m.get("chars"):
            for actor, a in sorted(m["chars"].items()):
                an = anims_of(a)
                items.append({"key": f"actor:{k}:{actor}", "cat": "character", "kind": "cast_actor", "id": actor,
                              "name": actor, "meta": k, "actor": actor, "anims": {x: len(v) for x, v in an.items()}, **base,
                              "approval": a.get("status") and str(a.get("status")) or base["approval"],
                              "content": chars.get(actor, {}).get("file"),
                              "placeable_npc": actor in chars})
        else:
            an = anims_of(m)
            owner = next((c for c in sorted(chars, key=len, reverse=True) if k == c or k.startswith(c + "_")), None)
            items.append({"key": f"sheet:{k}", "cat": "costume", "kind": "anim_set", "id": k, "name": k, "meta": k,
                          "owner": owner, "anims": {x: len(v) for x, v in an.items()}, **base})
    for cid, c in sorted(chars.items()):
        items.append({"key": f"char:{cid}", "cat": "character", "kind": "character", "id": cid, "name": c.get("name") or cid,
                      "char_kind": c.get("kind"), "packages": c.get("packages", []), "levels": c.get("levels", []),
                      "lifecycle": c.get("art_records", {}), "preview": c.get("preview"), "placeholder": not c.get("packages"),
                      "content": c.get("file"), "placeable_npc": bool(c.get("file"))})
    port = _jload(ATL / "portraits.json") or {}
    for cid, exprs in sorted((port.get("chars") or {}).items()):
        for e, v in exprs.items():
            items.append({"key": f"portrait:{cid}:{e}", "cat": "portrait", "kind": "portrait", "id": f"{cid}:{e}",
                          "name": f"{cid} · {e}", "char": cid, "expression": e, "index": v.get("i"),
                          "explicit": bool(v.get("explicit")), "px": port.get("cell")})
    for p in sorted((ROOT / "art/rooms").rglob("*")) if (ROOT / "art/rooms").is_dir() else []:
        if p.suffix.lower() not in (".png", ".webp", ".jpg"):
            continue
        r = p.relative_to(ROOT).as_posix()
        items.append({"key": f"plate:{r}", "cat": "background", "kind": "plate", "id": r, "name": p.stem, "image": r,
                      "approval": runtime.get(r, {}).get("approval", "not_recorded"), "loaded": r in runtime,
                      "px": runtime.get(r, {}).get("pixels")})
    cats = {}
    for it in items:
        cats[it["cat"]] = cats.get(it["cat"], 0) + 1
    return {"format": "shadows2d.editor_asset_catalog/1", "categories": cats, "kits": kits, "items": items,
            "_notes": "Read-only view of the kits, animation sets, portraits and plates the engine loads, with lifecycle "
                      "facts from ai_context/registry. Thumbnails: /api/thumb."}


def catalog():
    with _lock:
        s = _sig()
        if _catalog["key"] != s:
            _catalog["data"] = build_catalog()
            _catalog["key"] = s
        return _catalog["data"]


# ---------------------------------------------------------------- thumbnails (Pillow; cached)
def _cache_path(kind, src, extra):
    st = src.stat()
    h = hashlib.sha256(f"{kind}|{src}|{st.st_size}|{st.st_mtime_ns}|{extra}".encode()).hexdigest()[:24]
    return CACHE / f"{h}.webp"


def _open(src):
    from PIL import Image
    return Image.open(src)


def _fit(im, box):
    from PIL import Image
    im = im.convert("RGBA")
    bb = im.getbbox()
    if bb:
        im = im.crop(bb)
    im.thumbnail((box, box), Image.LANCZOS)
    return im


def _encode(im, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=80, method=4)
    out.write_bytes(buf.getvalue())
    return buf.getvalue()


def thumb_frame(kit, frame, size=96):
    size = max(32, min(int(size), 256))
    entry = next(((k, j, i) for k, j, i in kit_files() if k == kit), None)
    if not entry:
        raise ValueError("Unknown kit.")
    f = (_jload(entry[1]) or {}).get("frames", {}).get(frame)
    if not isinstance(f, dict):
        raise ValueError("Unknown frame.")
    out = _cache_path("kit", entry[2], f"{frame}|{size}")
    if out.is_file():
        return out.read_bytes()
    with _open(entry[2]) as im:
        crop = im.crop((f["x"], f["y"], f["x"] + f["w"], f["y"] + f["h"]))
        return _encode(_fit(crop, size), out)


def _meta_frames(meta_key, actor=None, anim=None):
    meta = _jload(ATL / "atlas_meta.json") or {}
    m = meta.get(meta_key)
    if not m:
        raise ValueError("Unknown animation set.")
    src = Path(os.path.normpath(ATL / m["src"]))
    if not src.is_relative_to(ROOT / "art") or not src.is_file():
        raise ValueError("Atlas image missing.")
    an = anims_of(m["chars"][actor]) if actor else anims_of(m)
    names = an.get(anim) if anim else next(iter(an.values()), [])
    if not names:
        raise ValueError("Unknown animation.")
    return m, src, names


def thumb_anim(meta_key, anim=None, actor=None, size=96):
    """Horizontal strip of an animation's frames (size x size each), cropped to the union of their opaque pixels."""
    from PIL import Image
    size = max(32, min(int(size), 192))
    m, src, names = _meta_frames(meta_key, actor, anim)
    out = _cache_path("anim", src, f"{meta_key}|{actor}|{anim}|{size}")
    if out.is_file():
        return out.read_bytes(), len(names)
    cw, ch, cols = m.get("cw") or m["cell"], m["cell"], m["cols"]
    idx = {n: i for i, n in enumerate(m["names"])}
    cells = []
    with _open(src) as im:
        im = im.convert("RGBA")
        for n in names:
            i = idx.get(n)
            if i is None:
                continue
            r, c = divmod(i, cols)
            cells.append(im.crop((c * cw, r * ch, c * cw + cw, r * ch + ch)))
    if not cells:
        raise ValueError("No frames.")
    box = None
    for c in cells:
        b = c.getbbox()
        if b:
            box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]), max(box[2], b[2]), max(box[3], b[3]))
    box = box or (0, 0, cw, ch)
    w, h = box[2] - box[0], box[3] - box[1]
    s = size / max(w, h)
    strip = Image.new("RGBA", (size * len(cells), size), (0, 0, 0, 0))
    for k, c in enumerate(cells):
        t = c.crop(box).resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
        strip.paste(t, (k * size + (size - t.width) // 2, size - t.height), t)
    return _encode(strip, out), len(cells)


def thumb_portrait(char, expr, size=96):
    p = _jload(ATL / "portraits.json") or {}
    v = (p.get("chars") or {}).get(char, {}).get(expr)
    if not v:
        raise ValueError("Unknown portrait.")
    src = ATL / p["src"]
    out = _cache_path("portrait", src, f"{char}|{expr}|{size}")
    if out.is_file():
        return out.read_bytes()
    cw, ch = p["cell"] if isinstance(p["cell"], list) else (p["cell"], p["cell"])
    r, c = divmod(v["i"], p["cols"])
    with _open(src) as im:
        crop = im.crop((c * cw, r * ch, (c + 1) * cw, (r + 1) * ch))
        return _encode(_fit(crop, size), out)


def thumb_plate(rel, size=160):
    src = Path(os.path.normpath(ROOT / rel))
    if not src.is_relative_to(ROOT / "art") or not src.is_file():
        raise ValueError("Not an art file.")
    out = _cache_path("plate", src, str(size))
    if out.is_file():
        return out.read_bytes()
    from PIL import Image
    with _open(src) as im:
        im = im.convert("RGBA")
        im.thumbnail((size * 2, size), Image.LANCZOS)
        return _encode(im, out)
