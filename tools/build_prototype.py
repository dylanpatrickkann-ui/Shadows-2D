#!/usr/bin/env python3
"""Rebuild the playable prototype from its readable code copy and the repo's master files.

Usage:
  python tools/build_prototype.py                    # engine/prototype/index.html, artwork loaded from the repo
  python tools/build_prototype.py --dist build/dist  # self-contained folder: index.html + only the artwork it uses
  python tools/build_prototype.py --dist build/dist --optimize   # the same art in fewer bytes (tools/delivery.py)
  python tools/build_prototype.py --report           # also write build/prototype_assets.json (asset groups, sizes)

1. Reads engine/prototype/index.code.html.
2. Replaces each constant listed in tools/proto_map.py (levels, dialogue, atlases, props, and the v4
   CHARS/CLASSES/ABILITIES/UTILITIES/ENEMIES/RULES/CAMPAIGN data) with the current master file(s):
   content/levels/... and art/atlases/prototype/... So: edit the level/dialogue JSON in content/, not the engine copy.
3. Checks that every "@asset:<path>" exists and records its size and pixel dimensions in ASSET_INFO. Artwork is NOT
   embedded: the engine's asset manager (AM, design/rules/asset-loading.md) fetches ASSET_BASE + path at run time.
   In the repo build ASSET_BASE is "../../" (engine/prototype/ -> repo root); in a --dist build it is "".
4. Writes the page. Play it over HTTP from the folder that holds the artwork:
     python -m http.server 8000     # in the repo root, then open http://localhost:8000/engine/prototype/index.html
     (or, for a dist folder:  cd build/dist && python -m http.server 8000  ->  http://localhost:8000/)
"""
import argparse
import json
import re
import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import atlas_trim  # noqa: E402
import lean_checkout  # noqa: E402
from proto_map import DATA_ONLY, MAP  # noqa: E402
from extract_prototype import match_bracket  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine" / "prototype"
ASSET_RE = re.compile(r"@asset:([\w./-]+)")
BASE_TOKEN = "/*@asset_base*/'../../'"
# The page carries code and data only. Anything near GitHub's 100 MB file limit means artwork is being embedded again.
PAGE_LIMIT = 16_000_000


def strip_notes(v):
    """Also drop "notes": the Act II levels and the quest masters document themselves at length; the page needs none of it."""
    if isinstance(v, dict):
        return {k: strip_notes(x) for k, x in v.items() if not k.startswith("_") and k != "notes"}
    if isinstance(v, list):
        return [strip_notes(x) for x in v]
    return v


def strip_enemy_text(enemies):
    """Designer text of the enemy files that nothing in the engine reads (summary, art to-do, lore pointers)."""
    out = {}
    for k, e in enemies.items():
        e = {a: b for a, b in e.items() if a not in ("lore", "look", "bestiary_family")}
        for part, drop in (("behaviour", "summary"), ("sprites", "todo")):
            if isinstance(e.get(part), dict):
                e[part] = {a: b for a, b in e[part].items() if a != drop}
        out[k] = e
    return out


def strip_comments(v):
    """Drop "_"-prefixed comment keys so the engine copy stays small."""
    if isinstance(v, dict):
        return {k: strip_comments(x) for k, x in v.items() if not k.startswith("_")}
    if isinstance(v, list):
        return [strip_comments(x) for x in v]
    return v


def master_value(kind, rel, suffix="dialogue"):
    p = ROOT / rel
    if kind == "file":
        return json.loads(p.read_text(encoding="utf-8"))
    if kind == "glob":
        files = sorted(f for d in sorted(ROOT.glob(rel)) for f in d.glob(f"*.{suffix}.json") if not f.name.startswith("_"))
        return {d["id"]: d for d in (json.loads(f.read_text(encoding="utf-8")) for f in files)}
    return {d["id"]: d for d in (json.loads(f.read_text(encoding="utf-8"))
                                 for f in sorted(p.glob(f"*.{suffix}.json")) if not f.name.startswith("_"))}


def mark_painted_assets(level):
    """Route authored room images through the asset manager like atlas images."""
    for room in level.get("rooms", []):
        for prop in room.get("props", []):
            if composite := prop.get("composite"):
                composite["image"] = "@asset:" + composite["image"]
        painting = room.get("painted")
        if painting:
            for layer in [painting, *painting.get("layers", [])]:
                layer["image"] = "@asset:" + layer["image"]


def _cine_transform(name):
    """Authoring cinematics (timelines, templates, staging, markers, macro steps) and events are compiled by tools/cinefx.py,
    the same code the validator and the Studio use. Legacy cinematics pass through unchanged."""
    def f(value):
        import cinefx
        return cinefx.runtime_cinematics(value) if name == "CINE" else cinefx.runtime_events(value)
    return f


def _quests(value):
    """Only implemented quests reach the game; planning records stay design data (design/rules/narrative.md)."""
    return {k: v for k, v in value.items() if v.get("status", "implemented") == "implemented"}


TRANSFORMS = {"CINE": _cine_transform("CINE"), "EVENTS": _cine_transform("EVENTS"), "QUESTS": _quests}


INCLUDE_RE = re.compile(r"/\*@include ([\w./-]+)\*/")


def expand_includes(code):
    """Inline shared modules (e.g. engine/shared/charfx.js) at their /*@include path*/ markers. The begin/end comments
    let extract_prototype.py fold them back into the marker."""
    def one(m):
        rel = m.group(1)
        body = (ROOT / rel).read_text(encoding="utf-8")
        if "</script" in body:
            raise SystemExit(f"{rel}: contains </script>, cannot be inlined")
        return f"/*@include-begin {rel}*/\n{body}\n/*@include-end {rel}*/"
    return INCLUDE_RE.sub(one, code)


def inject(code):
    done = []
    for name, (kind, rel, *opt) in MAP.items():
        m = re.search(rf"(?:const|let|var)\s+{re.escape(name)}\s*=\s*", code)
        if not m:
            print(f"  warn: constant {name} not found in index.code.html")
            continue
        k = m.end()
        end = match_bracket(code, k)
        value = master_value(kind, rel, *opt)
        if name in TRANSFORMS:
            value = TRANSFORMS[name](value)
        if isinstance(value, dict) and value.get("format") == "shadows2d.level/1":
            mark_painted_assets(value)
        if name in DATA_ONLY:
            value = strip_comments(value)
        if name == "ENEMIES":
            value = strip_enemy_text(value)
        if name in ("A2LV", "A2LVDLG", "QUESTS"):
            value = strip_notes(value)
        if kind == "dir" and (opt[0] if opt else "dialogue") == "dialogue" and isinstance(value, dict):
            value = {k: {kk: vv for kk, vv in d.items() if kk != "_layout"} for k, d in value.items()}   # editor-only node positions (Studio Dialogue tab)
        code = code[:k] + json.dumps(value, ensure_ascii=False, separators=(",", ":")) + code[end:]
        done.append(name)
    return expand_includes(code), done


def image_size(p):
    """(width, height) from the file header (PNG, WebP, JPEG, GIF) without an imaging library."""
    b = p.read_bytes()[:1 << 16]
    if b[:8] == b"\x89PNG\r\n\x1a\n":
        return struct.unpack(">II", b[16:24])
    if b[:4] == b"RIFF" and b[8:12] == b"WEBP":
        c = b[12:16]
        if c == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            return (v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1
        if c == b"VP8X":
            return int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1
        if c == b"VP8 ":
            return int.from_bytes(b[26:28], "little") & 0x3FFF, int.from_bytes(b[28:30], "little") & 0x3FFF
    if b[:6] in (b"GIF87a", b"GIF89a"):
        return struct.unpack("<HH", b[6:10])
    if b[:2] == b"\xff\xd8":
        i = 2
        while i < len(b) - 9:
            if b[i] != 0xFF:
                i += 1
                continue
            mk, ln = b[i + 1], int.from_bytes(b[i + 2:i + 4], "big")
            if mk in (0xC0, 0xC1, 0xC2):
                h, w = struct.unpack(">HH", b[i + 5:i + 9])
                return w, h
            i += 2 + ln
    return 0, 0


def asset_info(code):
    paths = sorted(set(ASSET_RE.findall(code)))
    missing = [a for a in paths if not (ROOT / a).is_file()]
    if missing:
        raise SystemExit("Missing assets:\n  " + "\n  ".join(missing))
    return {a: [(ROOT / a).stat().st_size, *image_size(ROOT / a)] for a in paths}


def groups(code, info):
    """Static view of the runtime groups (for reports and the dist manifest; the engine decides at run time):
    shared (boot), cached (hero outfit sheets), per level, and per cinematic room (rooms with hide_hero)."""
    lazy_sheets = set(re.findall(r"src:'@asset:([^']+)'", code[code.find("const LAZY_SHEETS="):code.find("function ensureSheet")]))
    casts = dict(re.findall(r"(\w+):'@asset:([^']+)'", code[code.find("const LAZY_CASTS="):code.find("const CASTSET=")]))
    kits = {}
    for k, src in re.findall(r"\['(\w+)','@asset:([^']+)'\]", code):   # the KITS_12 [k, src] loop
        kits[k] = src
    for src, k in re.findall(r"AM\.img\('@asset:([^']+)','level'\);KITS_12\.push\(\{k:'(\w+)'", code):
        kits[k] = src
    frame_kit = {}
    for k, src in kits.items():
        j = json.loads((ROOT / "art/atlases/prototype" / f"{k}.json").read_text(encoding="utf-8"))
        for n in j.get("frames", {}):
            frame_kit[n] = src
    meta = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    char_cast = {c: casts[k] for k in casts for c in meta.get(k, {}).get("chars", {})}
    cines = master_value("glob", "content/levels/*/cinematics", "cinematic")
    out = {"levels": {}, "cinematics": {}}

    def strings(v):
        if isinstance(v, str):
            yield v
        elif isinstance(v, dict):
            for x in v.values():
                yield from strings(x)
        elif isinstance(v, list):
            for x in v:
                yield from strings(x)

    def needs(obj):
        s = set()
        for v in strings(obj):
            if v in frame_kit:
                s.add(frame_kit[v])
            if v in char_cast:
                s.add(char_cast[v])
            if v.startswith("@asset:"):
                s.add(v[7:])
            elif (ROOT / v).suffix in (".png", ".webp", ".jpg") and v in info:
                s.add(v)
        return s
    for name, (kind, rel, *_) in MAP.items():
        if kind != "file" or not rel.endswith(".level.json"):
            continue
        L = json.loads((ROOT / rel).read_text(encoding="utf-8"))
        lv, cine_rooms = L["id"], {}
        base = set()
        for r in L.get("rooms", []):
            n = needs(r) | set().union(*[needs(c) for c in cines.values() if c.get("room") == r["id"]] or [set()])
            (cine_rooms.__setitem__(r["id"], n) if r.get("hide_hero") else base.update(n))
        for k, A in meta.items():
            if k in casts and lv in (A.get("lazy_levels") or []):
                base.add(casts[k])
        out["levels"][lv] = sorted(base)
        if cine_rooms:
            out["cinematics"][lv] = {r: sorted(v - base) for r, v in cine_rooms.items()}
    painted = set()
    for kind, rel, *_ in MAP.values():   # painted plates / composites, as authored in the level masters
        if kind == "file" and rel.endswith(".level.json"):
            L = json.loads((ROOT / rel).read_text(encoding="utf-8"))
            mark_painted_assets(L)
            painted |= {v[7:] for v in strings(L) if v.startswith("@asset:")}
    scoped = set(casts.values()) | set(kits.values()) | painted
    out["shared"] = sorted(a for a in info if a not in scoped and a not in lazy_sheets)
    out["cached"] = sorted(lazy_sheets)
    out["level_scoped"] = sorted(a for a in info if a in scoped)
    return out


def mb(paths, info):
    return sum(info[p][0] for p in paths if p in info) / 1e6


def decoded_mb(paths, info):
    return sum(info[p][1] * info[p][2] * 4 for p in paths if p in info) / 1e6


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--dist", help="write a self-contained folder (index.html + used artwork) here")
    ap.add_argument("--optimize", action="store_true", help="with --dist: verified lossless WebP for PNG art, content-named files, gzip page")
    ap.add_argument("--report", action="store_true", help="write build/prototype_assets.json and print group sizes")
    a = ap.parse_args()
    code = (ENGINE / "index.code.html").read_text(encoding="utf-8")
    code, done = inject(code)
    if BASE_TOKEN not in code:
        raise SystemExit("asset base marker not found in index.code.html (AM block)")
    info = asset_info(code)
    lean_checkout.refresh(info)
    m = re.search(r"const ASSET_INFO=\s*", code)
    code = code[:m.end()] + json.dumps(info, separators=(",", ":")) + code[match_bracket(code, m.end()):]
    trim, stale = atlas_trim.refresh()   # transparent padding of every character cell; rescans only changed atlases
    m = re.search(r"const ATLAS_TRIM=\s*", code)
    code = code[:m.end()] + json.dumps(atlas_trim.runtime_table(trim), separators=(",", ":")) + code[match_bracket(code, m.end()):]
    if stale:
        print(f"Trim table refreshed for {', '.join(stale)}")
    print(f"Injected from masters: {', '.join(done) or 'none'}")
    if len(code.encode("utf-8")) > PAGE_LIMIT:
        raise SystemExit(f"page is {len(code.encode('utf-8')):,} bytes (limit {PAGE_LIMIT:,}): artwork must stay external "
                         "(@asset: references, design/rules/asset-loading.md), not data: URLs")
    total = sum(v[0] for v in info.values())
    if a.dist:
        dist = Path(a.dist).resolve()
        if dist.exists():
            shutil.rmtree(dist)
        dist.mkdir(parents=True)
        packed = {}
        if a.optimize:   # lossless WebP, content-named files, precompressed page (tools/delivery.py)
            import delivery
            packed, rep = delivery.pack(list(info), dist)
            m = re.search(r"const ASSET_INFO=\s*", code)   # 4th element: the delivered file (AM.url)
            code = code[:m.end()] + json.dumps({p: [*v, packed[p]] for p, v in info.items()}, separators=(",", ":")) + code[match_bracket(code, m.end()):]
            total = rep["delivered_bytes"]
            print(f"Optimised delivery: {rep['source_bytes']:,} -> {total:,} bytes, {rep['png_to_lossless_webp']} PNG as verified lossless WebP, {rep['files']} files")
        for p in [] if packed else info:
            (dist / p).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / p, dist / p)
        page = code.replace(BASE_TOKEN, "/*@asset_base*/''")   # artwork sits next to index.html
        if packed:
            print(f"index.html.gz: {delivery.gzip_page(page, dist):,} bytes")
        (dist / "index.html").write_text(page, encoding="utf-8")
        (dist / "asset_manifest.json").write_text(json.dumps({"format": "shadows2d.asset_manifest/1", "assets": info, **({"files": packed} if packed else {}),
                                                             "groups": groups(code, info)}, indent=1) + "\n")
        (dist / "README.txt").write_text("Shadows 2D prototype.\nServe this folder over HTTP and open index.html, e.g.\n"
                                         "  python -m http.server 8000   ->   http://localhost:8000/\n"
                                         "(Opening index.html straight from disk does not work: browsers block file:// image loads for canvases.)\n")
        print(f"Wrote {dist} (index.html {len(page.encode()):,} bytes + {len(info)} assets, {total:,} bytes)")
    else:
        (ENGINE / "index.html").write_text(code, encoding="utf-8")
        print(f"Wrote engine/prototype/index.html ({len(code.encode('utf-8')):,} bytes; {len(info)} assets, "
              f"{total:,} bytes, loaded from the repo at run time)")
    if a.report:
        g = groups(code, info)
        rep = {"page_bytes": len(code.encode()), "asset_bytes": total, "assets": len(info), "shared_mb": round(mb(g["shared"], info), 2),
               "shared_decoded_mb": round(decoded_mb(g["shared"], info), 1), "cached_mb": round(mb(g["cached"], info), 2),
               "levels": {lv: {"mb": round(mb(p, info), 2), "decoded_mb": round(decoded_mb(p, info), 1), "assets": p} for lv, p in g["levels"].items()},
               "cinematic_rooms": {lv: {r: {"mb": round(mb(p, info), 2), "assets": p} for r, p in rs.items()} for lv, rs in g["cinematics"].items()}}
        out = ROOT / "build" / "prototype_assets.json"
        out.parent.mkdir(exist_ok=True)
        out.write_text(json.dumps(rep, indent=1) + "\n")
        print(f"shared {rep['shared_mb']} MB (decoded {rep['shared_decoded_mb']} MB), cached hero sheets {rep['cached_mb']} MB")
        for lv, v in rep["levels"].items():
            extra = "; ".join(f"{r} +{x['mb']} MB" for r, x in rep["cinematic_rooms"].get(lv, {}).items() if x["mb"])
            print(f"  {lv:24s} {v['mb']:6.2f} MB" + (f"   cinematic rooms: {extra}" if extra else ""))
        print(f"Wrote {out.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
