#!/usr/bin/env python3
"""Generate ai_context/: a small, retrieval-friendly index of the repo for ChatGPT and Claude.

Usage:
  python tools/build_ai_context.py                  # registries, packs, INDEX.md and changed previews
  python tools/build_ai_context.py --no-previews    # text only (seconds)
  python tools/build_ai_context.py --select rose,level3_arkham_park   # previews only for these ids
  python tools/build_ai_context.py --force          # rebuild every preview
  python tools/build_ai_context.py --check          # exit 1 if a text file in ai_context/ is out of date
  python tools/build_ai_context.py --out /tmp/ctx   # write somewhere else (tests)

Builds on the gpt-pack pipeline rather than replacing it: ids come from tools/build_registry.py, formats from
tools/schemas.py and tools/validate.py, runtime asset groups from tools/build_prototype.py, room previews from
tools/render_room.py. Nothing outside the output folder is written; originals and runtime art are only read.

Statuses are kept apart on purpose (ai_context/ASSISTANT_PROTOCOL.md):
  approval            only from explicit records (PROVENANCE.json, art/character_art_registry.json, a handoff
                      manifest); a file that merely exists is "not_recorded", never "approved"
  resolution          atlas density (res) and any recorded upgrade handoff
  slicing             whether frames are cut (named atlas cells, a frames/library manifest, an extraction manifest)
  atlas_packing       whether the packed runtime image exists
  engine_integration  whether index.code.html loads it, and which levels use it
Outputs are deterministic (sorted, no timestamps). Previews are regenerated only when the sha256 of their inputs
changes (ai_context/manifest.json).
"""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))
import build_prototype as BP  # noqa: E402
from build_registry import build_registry  # noqa: E402
from proto_map import MAP  # noqa: E402
from schemas import SCHEMAS  # noqa: E402
from validate import TYPES  # noqa: E402

GEN_VERSION = 1          # bump to force every preview to rebuild
IMG = {".png", ".webp", ".jpg", ".jpeg", ".gif"}
ATL = "art/atlases/prototype"
APPROVAL_VOCAB = ["approved", "approved_source", "design_approved", "frame_approved", "integrated", "provisional_alpha",
                  "candidate", "canonical_reference", "library", "reference_only", "supplementary", "superseded",
                  "archived", "not_imported", "unverified", "not_recorded"]
CFG = json.loads((TOOLS / "ai_context_config.json").read_text(encoding="utf-8"))
PV = CFG["previews"]


# ---------------------------------------------------------------- small helpers
def rel(p):
    return Path(p).resolve().relative_to(ROOT).as_posix()


def jload(path):
    return json.loads((ROOT / path).read_text(encoding="utf-8"))


_SHA = {}


def sha256(path):
    if path not in _SHA:
        h = hashlib.sha256()
        with open(ROOT / path, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        _SHA[path] = h.hexdigest()
    return _SHA[path]


def fp(*parts):
    """Fingerprint of preview inputs (strings / file hashes)."""
    h = hashlib.sha256(f"v{GEN_VERSION}".encode())
    for p in parts:
        h.update(str(p).encode())
        h.update(b"\0")
    return h.hexdigest()[:16]


def repo_files():
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT,
                             capture_output=True, check=True).stdout.decode()
        files = [f for f in out.split("\0") if f and (ROOT / f).is_file()]
    except (OSError, subprocess.CalledProcessError):
        files = [rel(p) for p in ROOT.rglob("*") if p.is_file() and ".git" not in p.parts]
    return sorted(f for f in files if not f.startswith(("ai_context/", "build/")))


def dims(path):
    return list(BP.image_size(ROOT / path))


def strings(v):
    if isinstance(v, str):
        yield v
    elif isinstance(v, dict):
        for k, x in v.items():
            if not str(k).startswith("_"):
                yield from strings(x)
    elif isinstance(v, list):
        for x in v:
            yield from strings(x)


def dumps(obj):
    """Readable, diff-friendly JSON: small flat objects and short lists stay on one line."""
    def enc(o, ind):
        flat = json.dumps(o, ensure_ascii=False)
        if not isinstance(o, (dict, list)) or len(flat) + ind <= 150 or (
                isinstance(o, list) and all(not isinstance(x, (dict, list)) for x in o)) or (
                isinstance(o, dict) and len(flat) <= 400 and all(
                    not isinstance(v, (dict, list)) or (isinstance(v, list) and all(not isinstance(x, (dict, list)) for x in v))
                    for v in o.values())):
            return flat
        pad = " " * (ind + 1)
        if isinstance(o, list):
            return "[\n" + ",\n".join(pad + enc(x, ind + 1) for x in o) + "\n" + " " * ind + "]"
        return "{\n" + ",\n".join(pad + json.dumps(k, ensure_ascii=False) + ": " + enc(v, ind + 1)
                                   for k, v in o.items()) + "\n" + " " * ind + "}"
    return enc(obj, 0) + "\n"


def anim_base(name):
    return re.sub(r"\d+$", "", name.split("__")[-1]) or name


def short(v, n=160):
    if not v:
        return None
    s = v if isinstance(v, str) else json.dumps(v, ensure_ascii=False, sort_keys=True)
    return s[:n]


def rec_chars(r):
    """Character ids of a lifecycle record (character_id, or character_id_pair for paired actors)."""
    c = r.get("character_id") or r.get("character_id_pair") or []
    return [c] if isinstance(c, str) else list(c)


def mb(n):
    return round(n / 1e6, 2)


# ---------------------------------------------------------------- engine facts
def engine_facts():
    code = (ROOT / "engine/prototype/index.code.html").read_text(encoding="utf-8")
    injected, _ = BP.inject(code)
    paths = sorted(set(BP.ASSET_RE.findall(injected)) - {"<repo"})
    missing = [a for a in paths if not (ROOT / a).is_file()]
    info = {a: [(ROOT / a).stat().st_size, *BP.image_size(ROOT / a)] for a in paths if a not in missing}
    groups = BP.groups(injected, info)

    def body(start, end):
        i = code.find(start)
        j = code.find(end, i + 1) if i >= 0 else -1
        return code[i:j] if i >= 0 and j > i else ""
    conds = sorted(set(re.findall(r"case'(\w+)'", body("function cond(c)", "function runEffects"))))
    effects = sorted(set(re.findall(r"k==='(\w+)'", body("function runEffects", "// ---------- skateboard")))
                     | set(re.findall(r"k==='(\w+)'", body("function cfxEffect(k,v)", "return false}"))))   # character framework effects
    steps = sorted(set(re.findall(r"k==='(\w+)'", body("function scriptStep", "\n// One-shot cinematic camera step")))
                   - set(effects))   # script steps (scriptStep; updScript/scriptRun drive it since Phase 5)
    charmap = dict(re.findall(r"(\w+):'(\w+)'", body("const CHARMAP=", "};")))
    lazy_sheets = re.findall(r"^\s*(\w+):\{meta:'(\w+)',src:'@asset:([^']+)'[^}]*?(?:replaces:'(\w+)')?",
                             body("const LAZY_SHEETS=", "function ensureSheet"), re.M)
    lazy_casts = dict(re.findall(r"(\w+):'@asset:([^']+)'", body("const LAZY_CASTS=", "const CASTSET=")))
    level_keys = dict(re.findall(r"(\w+):'(\w+)'", body("const LEVEL_BY_ID=", "};")))
    m = re.search(r"const W=(\d+),H=(\d+)", code)
    return {"code": code, "info": info, "missing": missing, "groups": groups, "conditions": conds,
            "effects": effects, "script_steps": steps, "charmap": charmap, "lazy_casts": lazy_casts,
            "lazy_sheets": [{"key": k, "meta": mt, "src": s, "replaces": r or None} for k, mt, s, r in lazy_sheets],
            "level_keys": level_keys, "logical": [int(m.group(1)), int(m.group(2))] if m else None}


def documented_vocab():
    """(listed conditions, listed effects, every `name` mentioned in the content-format / cinematics docs)."""
    t = (ROOT / "design/rules/content-format.md").read_text(encoding="utf-8")
    t2 = t + (ROOT / "design/rules/cinematics.md").read_text(encoding="utf-8") \
        if (ROOT / "design/rules/cinematics.md").is_file() else t

    def section(h):
        m = re.search(rf"## {h}[^\n]*\n(.*?)(?=\n- |\n## )", t, re.S)
        return set(re.findall(r"`(\w+)`", m.group(1))) if m else set()
    mentioned = set(re.findall(r"`(\w+)`", t2)) | set(re.findall(r'\{"(\w+)"', t2))
    return section("Conditions"), section("Effects"), mentioned


# ---------------------------------------------------------------- approval evidence (explicit records only)
def norm_status(raw):
    if not raw:
        return "not_recorded"
    r = str(raw).strip()
    if r in APPROVAL_VOCAB:
        return r
    low = r.lower()
    if "not independently verified" in low:
        return "unverified"
    for v in ("superseded", "not_imported", "reference_only", "provisional_alpha", "design_approved",
              "frame_approved", "archived", "candidate"):
        if v in low:
            return v
    if low.startswith("approved") or "author-approved" in low or "approved" in low.split()[:3]:
        return "approved"
    return "other"


def approval_index():
    """sha256 -> evidence; built only from files that record a decision."""
    idx = {}

    def put(sha, status, src, note=None, **extra):
        if not sha:
            return
        e = {"approval": norm_status(status), "evidence": src}
        if status and norm_status(status) in ("other", "unverified", "approved") and str(status) != e["approval"]:
            e["note"] = str(status)[:160]
        if note:
            e["note"] = str(note)[:160]
        e.update({k: v for k, v in extra.items() if v})
        if sha not in idx or idx[sha]["approval"] == "not_recorded":
            idx[sha] = e
    for p in sorted((ROOT / "art").rglob("PROVENANCE.json")):
        src = rel(p)

        def walk(o):
            if isinstance(o, dict):
                if "sha256" in o and isinstance(o["sha256"], str):
                    put(o["sha256"], o.get("status") or o.get("approval") or o.get("source_status"), src,
                        frame_status=o.get("frame_status"), runtime_status=o.get("runtime_status"))
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)
        walk(json.loads(p.read_text(encoding="utf-8")))
    reg = jload("art/character_art_registry.json")
    for cid, b in reg.get("canonical_bibles", {}).items():
        put(b.get("sha256"), "canonical_reference", "art/character_art_registry.json#canonical_bibles." + cid,
            note=f"approved {b.get('approved')}" if b.get("approved") else None)
    for r in reg.get("records", []):
        srcs = r.get("candidate_sources") or ([r["candidate_source"]] if r.get("candidate_source") else [])
        for s in srcs:
            if isinstance(s, dict):
                put(s.get("sha256"), r.get("status"), "art/character_art_registry.json#" + r["id"],
                    note=short(r.get("approval")))
    if (ROOT / "manifest.json").is_file():   # current handoff at the repo root (START_HERE.md)
        hm = jload("manifest.json")
        for s in hm.get("sheets", []) + hm.get("portraits", []) + hm.get("references", []):
            if isinstance(s, dict) and s.get("sha256"):
                put(s["sha256"], "approved", "START_HERE.md + manifest.json",
                    note="handoff master named 'approved' in START_HERE.md; integration pending", target=s.get("target"))
    return idx


def extraction_refs(files):
    """source path -> request manifests that cut it (slicing evidence)."""
    refs = defaultdict(set)
    srcs = {f for f in files if f.startswith(("art/source/", "art/reference/")) or re.match(r"art/[^/]+\.png$", f)}
    names = defaultdict(set)
    for s in srcs:
        names[Path(s).name].add(s)
    for f in files:
        if not (f.startswith("art/requests/") and f.endswith(".json")):
            continue
        t = (ROOT / f).read_text(encoding="utf-8", errors="replace")
        for s in srcs:
            if s in t:
                refs[s].add(f)
        for n in re.findall(r'"([^"/]+\.(?:png|webp|jpg))"', t):
            for s in names.get(n, ()):
                if Path(f).stem.split(".")[0].split("_")[0] in s:
                    refs[s].add(f)
    return refs


# ---------------------------------------------------------------- content model
def load_levels():
    out = {}
    for p in sorted((ROOT / "content/levels").glob("*/*.level.json")):
        if p.parent.name in CFG["skip_levels"] or p.name.startswith("_"):
            continue
        L = json.loads(p.read_text(encoding="utf-8"))
        out[L["id"]] = (rel(p), L)
    return out


def region_of(level_id=None, name=None):
    for r, c in CFG["regions"].items():
        if level_id and level_id in c.get("levels", []):
            return r
        if name and any(name.startswith(px) for px in c.get("kit_prefixes", [])):
            return r
    return "unassigned"


def load_dialogues():
    out = {}
    for p in sorted((ROOT / "content").rglob("*.dialogue.json")):
        if p.name.startswith("_"):
            continue
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            continue
        lvl = p.parts[p.parts.index("levels") + 1] if "levels" in p.parts else None
        nodes = d.get("nodes", {})
        nodes = nodes if isinstance(nodes, dict) else {n.get("id", str(i)): n for i, n in enumerate(nodes)}
        speakers, lines, sets, reads = Counter(), 0, set(), set()
        for n in nodes.values():
            if not isinstance(n, dict):
                continue
            if n.get("speaker"):
                speakers[n["speaker"]] += len(n.get("lines", []))
            lines += len(n.get("lines", []))
        for path, k, v in walk_kv(d):
            if k == "set_flag" and isinstance(v, str):
                sets.add(v)
            if k in ("flag", "not_flag") and isinstance(v, str):
                reads.add(v)
        out[d.get("id", p.stem.split(".")[0])] = {
            "file": rel(p), "level": lvl, "title": d.get("title"), "nodes": len(nodes), "lines": lines,
            "entry_rules": len(d.get("entry", []) or []), "speakers": dict(sorted(speakers.items())),
            "sets_flags": sorted(sets), "reads_flags": sorted(reads)}
    return out


def walk_kv(obj, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if str(k).startswith("_"):
                continue
            yield path + "/" + k, k, v
            yield from walk_kv(v, path + "/" + k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from walk_kv(v, f"{path}[{i}]")


def tracker():
    rows = {}
    with open(ROOT / "TRACKER.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            rows.setdefault(r["id"], {k: r[k] for k in ("type", "written", "art_requested", "art_in", "integrated",
                                                        "tested") if r.get(k)})
    return rows


# ---------------------------------------------------------------- atlases / animations
def atlas_path(src):
    return rel(ROOT / ATL / src) if (ROOT / ATL / src).exists() else (Path(ATL) / src).as_posix()


def anims_of(m):
    if m.get("anims"):
        return {k: len(v) for k, v in m["anims"].items()}
    c = Counter(anim_base(n) for n in m.get("names", []))
    return dict(c)


def build_packages(meta, eng, approvals, files_set):
    """One package per atlas_meta entry: the runtime animation atlases."""
    used_by = defaultdict(set)
    for lv, assets in eng["groups"]["levels"].items():
        for a in assets:
            used_by[a].add(lv)
    for lv, rooms in eng["groups"].get("cinematics", {}).items():
        for r, assets in rooms.items():
            for a in assets:
                used_by[a].add(lv)
    group_of = {}
    for g in ("shared", "cached", "level_scoped"):
        for a in eng["groups"].get(g, []):
            group_of.setdefault(a, g)
    reg = jload("art/character_art_registry.json")
    rec_by_atlas = defaultdict(list)
    for r in reg["records"]:
        a = (r.get("normalized_outputs") or {}).get("atlas")
        if a:
            rec_by_atlas[a].append(r)
    handoff_targets = {s.get("target") for s in (jload("manifest.json").get("sheets", [])
                                                  if (ROOT / "manifest.json").is_file() else [])}
    pk = {}
    for k, m in meta.items():
        path = atlas_path(m["src"])
        exists = path in files_set
        res = m.get("res") or 1
        cw = m.get("cw") or m["cell"]
        actors = {a: anims_of(v) for a, v in sorted((m.get("chars") or {}).items())}
        recs = rec_by_atlas.get(path, [])
        rec_status = sorted({r["status"] for r in recs})
        owner_ids = sorted({c for r in recs for c in rec_chars(r)})
        evidence = approvals.get(sha256(path)) if exists else None
        if rec_status:
            approval = {"approval": rec_status[0] if len(rec_status) == 1 else "mixed", "records": [r["id"] for r in recs],
                        "statuses": rec_status, "evidence": "art/character_art_registry.json"}
        elif evidence:
            approval = evidence
        else:
            actor_status = sorted({norm_status(v.get("status")) for v in (m.get("chars") or {}).values() if v.get("status")})
            approval = ({"approval": actor_status[0] if len(actor_status) == 1 else "mixed", "statuses": actor_status,
                         "evidence": f"{ATL}/atlas_meta.json#{k}.chars[].status"} if actor_status
                        else {"approval": "not_recorded"})
        loaded = path in eng["info"]
        tier = "hd" if res >= 4 else ("2x" if res == 2 else "legacy_1x")
        pk[k] = {
            "key": k, "atlas": path, "meta": f"{ATL}/atlas_meta.json#{k}",
            "pixels": dims(path) if exists else None, "bytes": (ROOT / path).stat().st_size if exists else None,
            "sha256": sha256(path) if exists else None,
            "cell": [cw, m["cell"]], "res": res, "logical_cell": [round(cw / res, 2), round(m["cell"] / res, 2)],
            "anchor": [m.get("ax"), m.get("ay")], "cols": m.get("cols"), "frames": len(m.get("names", [])),
            "anims": anims_of(m) if not actors else {}, "actors": actors,
            "lazy_levels": m.get("lazy_levels"), "registry_owners": owner_ids,
            "shared_codes": sorted({n.split("_")[0] for n in m.get("names", []) if re.match(r"^[a-z]+\d+_", n)}) or None,
            "status": {
                "approval": approval,
                "resolution": {"tier": tier, "density": res,
                               "upgrade": "handoff_pending" if (tier != "hd" and k in handoff_targets) else "none_recorded"},
                "slicing": "sliced" if m.get("names") else "not_sliced",
                "atlas_packing": "packed" if exists else "missing_file",
                "engine_integration": {"state": "loaded" if loaded else "not_loaded", "group": group_of.get(path),
                                       "levels": sorted(used_by.get(path, []))},
            }}
    return pk


def char_links(cid, packages, charmap, npc_sprites):
    """Package keys (and actor keys inside casts) that show this character."""
    out = []
    for k, p in sorted(packages.items()):
        if k == cid or k.startswith(cid + "_") or cid in p["registry_owners"]:
            out.append((k, None))
        for a in p["actors"]:
            toks = a.split("_")
            if a == cid or a.startswith(cid + "_") or a == "g_" + cid or (a.startswith("pair_") and cid in toks):
                out.append((k, a))
    code = charmap.get(cid)
    if code and code in packages:
        out.append((code, None))
    elif code and "npc" in packages:
        out.append(("npc", code))
    atl = (npc_sprites.get(cid) or {}).get("atlas")
    if isinstance(atl, str):
        for k, p in packages.items():
            if Path(p["atlas"]).stem == atl and (k, None) not in out and not any(x[0] == k for x in out):
                if not p["actors"] and not p.get("shared_codes"):   # not a shared multi-actor sheet (npc_atlas)
                    out.append((k, None))
    return sorted(set(out), key=lambda x: (x[0], x[1] or ""))


# ---------------------------------------------------------------- previews
def pil():
    from PIL import Image, ImageDraw, ImageFont
    return Image, ImageDraw, ImageFont


def font(size):
    _, _, ImageFont = pil()
    for f in ("DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "Arial.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            continue
    return ImageFont.load_default()


def save_webp(img, out, quality):
    out.parent.mkdir(parents=True, exist_ok=True)
    buf = io.BytesIO()
    img.save(buf, "WEBP", quality=quality, method=6)
    out.write_bytes(buf.getvalue())


_ATLAS_CACHE = {}


def atlas_img(path):
    Image, _, _ = pil()
    if path not in _ATLAS_CACHE:
        _ATLAS_CACHE[path] = Image.open(ROOT / path).convert("RGBA")
    return _ATLAS_CACHE[path]


def frame_crop(meta_entry, idx):
    m = meta_entry
    cw, ch = m.get("cw") or m["cell"], m["cell"]
    r, c = divmod(idx, m["cols"])
    return (c * cw, r * ch, c * cw + cw, r * ch + ch)


def character_sheet(cid, title, links, meta, portraits, out):
    """Labelled contact sheet: one tile per animation (first frame), same logical scale, feet on one baseline."""
    Image, ImageDraw, _ = pil()
    tw, th = PV["character_tile"]
    tiles = []
    for k, actor in links:
        m = meta[k]
        names = m.get("names", [])
        if actor and m.get("chars"):
            an = m["chars"][actor].get("anims") or {}
            seq = [(a, fr) for a, fr in an.items() if fr]
            ax, ay = m["ax"], m["ay"]
        elif actor:   # npc_atlas code prefix
            seq = defaultdict(list)
            for n in names:
                if n.startswith(actor + "_"):
                    seq[anim_base(n[len(actor) + 1:])].append(n)
            seq = list(seq.items())
            ax, ay = m["ax"], m["ay"]
        else:
            if m.get("anims"):
                seq = [(a, fr) for a, fr in m["anims"].items() if fr]
            else:
                g = defaultdict(list)
                for n in names:
                    g[anim_base(n)].append(n)
                seq = list(g.items())
            ax, ay = m["ax"], m["ay"]
        seen = set()
        for a, fr in seq[:PV["character_max_frames_per_package"]]:
            first = fr[0]
            if first not in names or first in seen:
                continue
            seen.add(first)
            tiles.append((f"{(actor or k)}:{a}", len(fr), k, names.index(first), ax, ay))
    tiles = tiles[:PV["character_max_tiles"]]
    ports = portraits[:12]
    if not tiles and not ports:
        return False
    cols = min(8, max(1, len(tiles))) if tiles else 8
    rows = -(-len(tiles) // cols) if tiles else 0
    ps = PV["portrait_tile"]
    W = max(cols * tw, 8 * (ps + 4))
    H = 34 + rows * (th + 18) + ((ps + 22) if ports else 0)
    sheet = Image.new("RGB", (W, H), (34, 36, 42))
    d = ImageDraw.Draw(sheet)
    d.text((8, 8), title, fill=(235, 235, 235), font=font(16))
    f = font(11)
    for i, (label, n, k, idx, ax, ay) in enumerate(tiles):
        m = meta[k]
        im = atlas_img(atlas_path(m["src"])).crop(frame_crop(m, idx))
        res = m.get("res") or 1
        s = 1.5 / res   # logical px x1.5
        im = im.resize((max(1, round(im.width * s)), max(1, round(im.height * s))), Image.LANCZOS)
        x0, y0 = (i % cols) * tw, 34 + (i // cols) * (th + 18)
        d.rectangle([x0 + 1, y0, x0 + tw - 2, y0 + th], fill=(48, 51, 59))
        px, py = x0 + tw // 2 - round(ax * s), y0 + th - 8 - round(ay * s)
        tile = Image.new("RGBA", (tw - 2, th), (0, 0, 0, 0))
        tile.paste(im, (px - x0 - 1, py - y0), im)
        sheet.paste(tile, (x0 + 1, y0), tile)
        d.line([x0 + 6, y0 + th - 8, x0 + tw - 8, y0 + th - 8], fill=(90, 96, 110))
        d.text((x0 + 4, y0 + th + 2), f"{label[:26]} ×{n}", fill=(220, 220, 220), font=f)
    if ports:
        P = jload(f"{ATL}/portraits.json")
        pim = atlas_img(atlas_path(P["src"]))
        y0 = 34 + rows * (th + 18) + 4
        for i, (expr, cell_i) in enumerate(ports):
            r, c = divmod(cell_i, P["cols"])
            pw, ph = P["cell"] if isinstance(P["cell"], list) else (P["cell"], P["cell"])
            cr = pim.crop((c * pw, r * ph, (c + 1) * pw, (r + 1) * ph))
            cr = cr.resize((round(ps * pw / ph), ps), Image.LANCZOS)
            x0 = 4 + i * (ps + 4)
            sheet.paste(cr, (x0, y0), cr)
            d.text((x0, y0 + ps + 2), expr[:15], fill=(220, 220, 220), font=f)
    save_webp(sheet, out, PV["character_quality"])
    return True


def environment_preview(path, title, out):
    Image, ImageDraw, _ = pil()
    im = Image.open(ROOT / path).convert("RGBA")
    w = min(PV["environment_max_width"], im.width)
    im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
    bg = Image.new("RGB", (w, im.height + 26), (34, 36, 42))
    checker = Image.new("RGB", (w, im.height), (60, 62, 70))
    bg.paste(checker, (0, 26))
    bg.paste(im, (0, 26), im)
    ImageDraw.Draw(bg).text((6, 5), title, fill=(235, 235, 235), font=font(13))
    save_webp(bg, out, PV["environment_quality"])


def render_room(level, room, out):
    Image, ImageDraw, _ = pil()
    with tempfile.TemporaryDirectory() as td:
        png = Path(td) / "room.png"
        r = subprocess.run([sys.executable, str(TOOLS / "render_room.py"), level, room, "-o", str(png)], cwd=ROOT,
                           capture_output=True, text=True, timeout=PV["render_timeout_s"])
        if r.returncode != 0 or not png.is_file():
            return f"exit {r.returncode}: " + (r.stderr.strip().splitlines() or ["no output (killed? render_room can use >2 GB)"])[-1][:200]
        im = Image.open(png).convert("RGB")
    w = min(PV["room_max_width"], im.width)
    im = im.resize((w, max(1, round(im.height * w / im.width))), Image.LANCZOS)
    save_webp(im, out, PV["room_quality"])
    return None


def scene_sheet(level, title, rooms, outdir, out):
    """Labelled grid of a level's room previews, each fitted into the same box."""
    Image, ImageDraw, _ = pil()
    tw, th = PV["scene_tile_width"], round(PV["scene_tile_width"] * 0.5625)
    thumbs = []
    for rid in rooms:
        p = outdir / f"{safe(level)}__{safe(rid)}.webp"
        if p.is_file():
            im = Image.open(p).convert("RGB")
            im.thumbnail((tw, th), Image.LANCZOS)
            thumbs.append((rid, im))
    if not thumbs:
        return False
    cols = min(4, len(thumbs))
    rows = -(-len(thumbs) // cols)
    sheet = Image.new("RGB", (cols * (tw + 4) + 4, 30 + rows * (th + 20)), (34, 36, 42))
    d = ImageDraw.Draw(sheet)
    d.text((6, 7), title, fill=(235, 235, 235), font=font(15))
    for i, (rid, t) in enumerate(thumbs):
        x, y = 4 + (i % cols) * (tw + 4), 30 + (i // cols) * (th + 20)
        d.rectangle([x, y, x + tw - 1, y + th - 1], fill=(48, 51, 59))
        sheet.paste(t, (x + (tw - t.width) // 2, y + (th - t.height) // 2))
        d.text((x + 2, y + th + 3), rid, fill=(220, 220, 220), font=font(11))
    save_webp(sheet, out, 72)
    return True


def safe(s):
    return re.sub(r"[^A-Za-z0-9_.-]", "-", s)


# ---------------------------------------------------------------- markdown helpers
def table(head, rows):
    if not rows:
        return "_none_\n"
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in rows:
        out.append("| " + " | ".join(str(x).replace("|", "/").replace("\n", " ") for x in r) + " |")
    return "\n".join(out) + "\n"


def status_line(st):
    a = st["approval"]
    ei = st["engine_integration"]
    return (f"approval **{a['approval']}** · resolution {st['resolution']['tier']} (x{st['resolution']['density']}"
            f"{', upgrade ' + st['resolution']['upgrade'] if st['resolution']['upgrade'] != 'none_recorded' else ''}) · "
            f"slicing {st['slicing']} · packing {st['atlas_packing']} · engine {ei['state']}"
            + (f" ({ei['group']})" if ei.get("group") else ""))


# ---------------------------------------------------------------- main build
def build(out, previews=True, select=None, force=False, jobs=2, log=print):
    files = repo_files()
    files_set = set(files)
    eng = engine_facts()
    meta = jload(f"{ATL}/atlas_meta.json")
    approvals = approval_index()
    ext_refs = extraction_refs(files)
    reg = build_registry()
    levels = load_levels()
    dialogues = load_dialogues()
    trk = tracker()
    packages = build_packages(meta, eng, approvals, files_set)
    portraits = jload(f"{ATL}/portraits.json").get("chars", {})
    art_reg = jload("art/character_art_registry.json")
    recs_by_char = defaultdict(list)
    for r in art_reg["records"]:
        for c in rec_chars(r):
            recs_by_char[c].append(r)
    T = {}   # text outputs: relative path -> str

    # ---- characters
    people = {}
    for e in reg["characters"]:
        people[e["id"]] = {"kind": "hero", **e}
    for e in reg["npcs"]:
        people.setdefault(e["id"], {"kind": "npc", **e})
    for cid in recs_by_char:
        people.setdefault(cid, {"kind": "art_only", "id": cid, "name": cid, "file": None})
    npc_sprites = {}
    for cid, p in people.items():
        if p.get("file"):
            npc_sprites[cid] = (jload(p["file"]).get("sprites") or {}) if isinstance(jload(p["file"]).get("sprites"), dict) else {}
    appear = defaultdict(set)
    for lid, (lf, L) in levels.items():
        for c in (L.get("player") or {}).get("party", []):
            appear[c].add(lid)
        for r in L.get("rooms", []):
            for n in r.get("npcs", []) or []:
                for key in ("character", "id"):
                    if isinstance(n.get(key), str):
                        appear[n[key]].add(lid)
    spoken = defaultdict(lambda: [0, set()])
    for did, d in dialogues.items():
        for s, n in d["speakers"].items():
            spoken[s][0] += n
            spoken[s][1].add(did)
            if d["level"]:
                appear[s].add(d["level"])
    chars_out, char_links_map = [], {}
    for cid in sorted(people):
        if cid.startswith("_") or cid == "__ID__":
            continue
        p = people[cid]
        links = char_links(cid, packages, eng["charmap"], npc_sprites)
        char_links_map[cid] = links
        recs = recs_by_char.get(cid, [])
        ap = Counter(r["status"] for r in recs)
        chars_out.append({
            "id": cid, "name": p.get("name"), "kind": p["kind"], "file": p.get("file"),
            "bio": f"design/characters/{cid}.md" if (ROOT / f"design/characters/{cid}.md").is_file() else None,
            "levels": sorted(appear.get(cid, [])), "dialogue_lines": spoken[cid][0] if cid in spoken else 0,
            "packages": sorted({k for k, _ in links}), "art_records": dict(sorted(ap.items())),
            "portraits": len(portraits.get(cid, {})), "tracker": trk.get(cid),
            "pack": f"ai_context/characters/{cid}.md",
            "preview": f"ai_context/previews/characters/{cid}.webp"})
    T["registry/characters.json"] = dumps({"format": "shadows2d.ai_characters/1", "characters": chars_out})

    # ---- animations (one entry per runtime animation atlas)
    T["registry/animations.json"] = dumps({
        "format": "shadows2d.ai_animations/1",
        "_notes": "cell/anchor are atlas px; logical_cell = cell/res (the engine draws in 960x544 logical space). "
                  "anims: name -> frame count. actors: shared cast atlases, actor -> {anim: frames}.",
        "atlases": {k: {x: v for x, v in p.items() if x != "status"} for k, p in sorted(packages.items())}})

    # ---- assets
    runtime = []
    kit_imgs = {}
    for a in sorted(eng["info"]):
        b, w, h = eng["info"][a]
        g = next((gn for gn in ("shared", "cached", "level_scoped") if a in eng["groups"].get(gn, [])), None)
        lv = sorted(l for l, xs in eng["groups"]["levels"].items() if a in xs)
        lv += sorted(l for l, rs in eng["groups"].get("cinematics", {}).items() for xs in rs.values() if a in xs and l not in lv)
        pkg = sorted(k for k, p in packages.items() if p["atlas"] == a)
        if a.startswith(ATL + "/") and not pkg:
            kit_imgs[a] = sorted(set(lv))
        runtime.append({"path": a, "bytes": b, "pixels": [w, h], "decoded_mb": mb(w * h * 4), "sha256": sha256(a),
                        "group": g, "levels": sorted(set(lv)), "meta": pkg or None,
                        "approval": (approvals.get(sha256(a)) or {"approval": "not_recorded"})["approval"]})
    sources = []
    for f in files:
        if Path(f).suffix.lower() not in IMG:
            continue
        if not (f.startswith(("art/source/", "art/reference/", "art/rooms/")) or re.match(r"art/[^/]+\.\w+$", f)):
            continue
        ev = approvals.get(sha256(f), {"approval": "not_recorded"})
        sources.append({"path": f, "bytes": (ROOT / f).stat().st_size, "pixels": dims(f), "sha256": sha256(f),
                        "approval": ev["approval"], **({"evidence": ev["evidence"]} if "evidence" in ev else {}),
                        **({"note": ev["note"]} if ev.get("note") else {}),
                        "slicing": ("manifest_defined" if f in ext_refs else "not_recorded"),
                        **({"cut_by": sorted(ext_refs[f])} if f in ext_refs else {}),
                        "runtime": f in eng["info"]})
    libs = defaultdict(lambda: {"files": 0, "bytes": 0, "images": 0, "manifests": []})
    for f in files:
        if f.startswith("art/sheets/"):
            k = "/".join(f.split("/")[:3])
            L = libs[k]
            L["files"] += 1
            L["bytes"] += (ROOT / f).stat().st_size
            L["images"] += Path(f).suffix.lower() in IMG
            if Path(f).name in ("frames.json", "library.json") or f.endswith("frame_report.json"):
                L["manifests"].append(f)
    for k, L in libs.items():
        h = hashlib.sha256()
        for f in files:
            if f.startswith(k + "/"):
                h.update(f.encode() + sha256(f).encode())
        L["content_sha256"] = h.hexdigest()
        L["slicing"] = "sliced" if L["manifests"] or L["images"] else "empty"
    T["registry/assets_runtime.json"] = dumps({
        "format": "shadows2d.ai_assets_runtime/1",
        "_notes": "Every file the engine loads (@asset: in engine/prototype/index.code.html after injection). group: "
                  "shared (boot), cached (hero outfit sheets), level_scoped (decoded only in its levels). approval only "
                  "from explicit records.",
        "totals": {"files": len(runtime), "mb": mb(sum(r["bytes"] for r in runtime)),
                   "decoded_mb": round(sum(r["decoded_mb"] for r in runtime), 1)},
        "missing": eng["missing"], "assets": runtime})
    T["registry/assets_source.json"] = dumps({
        "format": "shadows2d.ai_assets_source/1",
        "_notes": "Originals (art/source, art/reference, art/rooms, handoff masters at art/*.png). Never edited. approval "
                  "comes from PROVENANCE.json / character_art_registry.json / the root handoff manifest by sha256; "
                  "not_recorded means no decision is on file (it does NOT mean rejected or approved).",
        "totals": {"files": len(sources), "mb": mb(sum(s["bytes"] for s in sources)),
                   "by_approval": dict(sorted(Counter(s["approval"] for s in sources).items()))},
        "assets": sources})
    T["registry/art_libraries.json"] = dumps({
        "format": "shadows2d.ai_art_libraries/1",
        "_notes": "art/sheets/<library>: normalised crops and frames, summarised per folder (content_sha256 covers every file).",
        "libraries": {k: libs[k] for k in sorted(libs)}})

    # ---- art status (separate tracks per package)
    T["registry/art_status.json"] = dumps({
        "format": "shadows2d.ai_art_status/1",
        "_notes": "Five independent tracks per runtime animation atlas. Never read approval from file existence. "
                  "Character-level lifecycle records: art/character_art_registry.json (requested -> candidate -> "
                  "design_approved -> frame_approved -> integrated -> superseded).",
        "packages": {k: p["status"] for k, p in sorted(packages.items())},
        "lifecycle_records": [{"id": r["id"], "character": "+".join(rec_chars(r)), "outfit": r.get("outfit"),
                               "status": r.get("status"), "frame_status": r.get("frame_status"),
                               "runtime_status": r.get("runtime_status"), "visual_debt": len(r.get("visual_debt") or []),
                               "atlas": (r.get("normalized_outputs") or {}).get("atlas")}
                              for r in sorted(art_reg["records"], key=lambda r: r["id"])],
        "scene_animation_debt": art_reg.get("scene_animation_debt", [])})

    # ---- levels and dialogue
    lv_out = []
    for lid, (lf, L) in sorted(levels.items(), key=lambda x: (x[1][1].get("order") or 999, x[0])):
        g = eng["groups"]["levels"].get(lid, [])
        cin = eng["groups"].get("cinematics", {}).get(lid, {})
        cfiles = sorted(rel(p) for p in (ROOT / "content/levels" / Path(lf).parent.name / "cinematics").glob("*.json")) \
            if (ROOT / Path(lf).parent / "cinematics").is_dir() else []
        lv_out.append({
            "id": lid, "title": L.get("title"), "order": L.get("order"), "region": region_of(lid),
            "test": lid.startswith(CFG["test_level_prefix"]), "file": lf, "engine_key": eng["level_keys"].get(lid),
            "rooms": [r["id"] for r in L.get("rooms", [])], "party": (L.get("player") or {}).get("party"),
            "dialogues": sorted(d for d, v in dialogues.items() if v["level"] == Path(lf).parent.name),
            "cinematics": len(cfiles),
            "asset_mb": mb(sum(eng["info"][a][0] for a in g if a in eng["info"])),
            "cinematic_room_mb": {r: mb(sum(eng["info"][a][0] for a in xs if a in eng["info"])) for r, xs in sorted(cin.items())},
            "tracker": trk.get(lid), "pack": f"ai_context/scenes/{lid}.md",
            "preview": f"ai_context/previews/scenes/{lid}.webp"})
    T["registry/levels.json"] = dumps({"format": "shadows2d.ai_levels/1", "levels": lv_out})
    T["registry/dialogue.json"] = dumps({"format": "shadows2d.ai_dialogue/1",
                                         "dialogues": {k: dialogues[k] for k in sorted(dialogues)}})

    # ---- engine capabilities + drift
    doc_c, doc_e, mentioned = documented_vocab()
    authored_room_keys = Counter()
    for lid, (lf, L) in levels.items():
        for r in L.get("rooms", []):
            authored_room_keys.update(k for k in r if not k.startswith("_"))
    unref = sorted(k for k in authored_room_keys if not re.search(rf"[.'\"]{re.escape(k)}\b", eng["code"]))
    caps = {
        "format": "shadows2d.ai_engine_capabilities/1",
        "_notes": "Read from engine/prototype/index.code.html (cond, runEffects, updScript, LAZY_*, LEVEL_BY_ID), "
                  "tools/validate.py TYPES and tools/schemas.py. The engine is the source of truth; docs drift is listed.",
        "logical_canvas": eng["logical"], "render_scale_rule": "design/rules/render-scale.md",
        "conditions": eng["conditions"], "effects": eng["effects"], "script_steps": eng["script_steps"],
        "content_types": {k: {"type": v[0], "required": v[1]} for k, v in sorted(TYPES.items())},
        "schemas": {k: v[0] for k, v in sorted(SCHEMAS.items())},
        "levels_installed": dict(sorted(eng["level_keys"].items())),
        "lazy_casts": dict(sorted(eng["lazy_casts"].items())), "lazy_sheets": eng["lazy_sheets"],
        "master_injection": {k: v[1] for k, v in MAP.items()},
        "drift": {
            "conditions_undocumented": sorted(set(eng["conditions"]) - doc_c - mentioned),
            "conditions_not_in_summary_list": sorted(set(eng["conditions"]) - doc_c),
            "conditions_documented_not_in_engine": sorted(doc_c - set(eng["conditions"])),
            "effects_undocumented": sorted(set(eng["effects"]) - doc_e - mentioned),
            "effects_not_in_summary_list": sorted(set(eng["effects"]) - doc_e),
            "effects_documented_not_in_engine": sorted(doc_e - set(eng["effects"])),
            "room_keys_not_found_in_engine_code": unref,
            "missing_engine_assets": eng["missing"]}}
    T["registry/engine_capabilities.json"] = dumps(caps)

    drift = []
    d = caps["drift"]
    ack = CFG.get("acknowledged_drift", {})
    for k, v in d.items():
        open_ = [x for x in v if x not in ack]
        if open_:
            drift.append((k, ", ".join(open_)))
        for x in v:
            if x in ack:
                drift.append((f"{k} (acknowledged)", f"{x}: {ack[x]}"))
    for c in chars_out:
        p = people[c["id"]]
        if not p.get("file"):
            continue
        sp = npc_sprites.get(c["id"]) or {}
        atl = sp.get("atlas") if isinstance(sp, dict) else None
        if (atl in (None, "TODO")) and c["packages"]:
            drift.append((f"{p['file']}: sprites.atlas", f"'{atl}' but runtime packages exist: {', '.join(c['packages'])}"))
        elif isinstance(atl, str) and atl not in ("TODO",) and not any(
                Path(x["atlas"]).stem == atl or k == atl for k, x in packages.items()):
            drift.append((f"{p['file']}: sprites.atlas", f"'{atl}' matches no atlas_meta entry"))
    for k, p in sorted(packages.items()):
        if p["status"]["engine_integration"]["state"] == "not_loaded":
            drift.append((f"atlas_meta.json#{k}", f"{p['atlas']} is not loaded by the engine"))
    unused = sorted(f for f in files if f.startswith(ATL + "/") and Path(f).suffix.lower() in IMG and f not in eng["info"]
                    and not any(p["atlas"] == f for p in packages.values()))
    if unused:
        drift.append(("art/atlases/prototype images not loaded", ", ".join(unused)))
    T["DRIFT.md"] = ("# Implementation vs. specification drift\n\nGenerated by `tools/build_ai_context.py`. The engine "
                     "code and files on disk are the truth; fix the doc or master named on the left, never the generated "
                     "output. Heuristic rows (room keys) may be notes fields.\n\n"
                     + table(["where", "finding"], drift))

    # ---- character packs
    for c in chars_out:
        cid = c["id"]
        p = people[cid]
        links = char_links_map[cid]
        L = [f"# {c['name'] or cid} (`{cid}`) — character context\n",
             f"Kind: {c['kind']} · master: `{c['file']}`" + (f" · bio: `{c['bio']}`" if c["bio"] else "")
             + (f" · speaker: `{p.get('speaker')}`" if p.get("speaker") else ""), "",
             f"Levels: {', '.join(c['levels']) or '—'} · spoken lines: {c['dialogue_lines']}"
             + (f" · tracker: {', '.join(f'{k}={v}' for k, v in c['tracker'].items())}" if c["tracker"] else ""), "",
             f"Preview (labelled contact sheet, lightweight): `ai_context/previews/characters/{cid}.webp`", ""]
        bible = art_reg.get("canonical_bibles", {}).get(cid)
        if bible:
            L += [f"Canonical art reference (full resolution; fetch only for detailed art direction): `{bible['path']}` "
                  f"sha256 `{bible['sha256'][:16]}…`" + (f" approved {bible['approved']}" if bible.get("approved") else ""), ""]
        L += ["## Runtime art packages (separate status tracks)\n"]
        rows = []
        for k, actor in links:
            pk = packages[k]
            an = pk["actors"].get(actor) if actor and pk["actors"] else pk["anims"]
            if actor and not pk["actors"]:   # npc_atlas code
                an = dict(Counter(anim_base(n[len(actor) + 1:]) for n in meta[k]["names"] if n.startswith(actor + "_")))
            frames = sum((an or {}).values())
            rows.append([f"`{k}`" + (f" → `{actor}`" if actor else ""), f"`{pk['atlas']}`",
                         f"{pk['pixels'][0]}×{pk['pixels'][1]}" if pk["pixels"] else "missing",
                         f"{pk['cell'][0]}×{pk['cell'][1]} @x{pk['res']} (logical {pk['logical_cell'][1]})",
                         frames, ", ".join(f"{a}:{n}" for a, n in sorted((an or {}).items()))[:300],
                         status_line(pk["status"])])
        L.append(table(["package", "atlas", "px", "cell", "frames", "anims (frames)", "status"], rows))
        recs = recs_by_char.get(cid, [])
        if recs:
            L += ["\n## Art lifecycle records (`art/character_art_registry.json`)\n",
                  table(["record", "outfit / package", "status", "frame / runtime", "visual debt"],
                        [[r["id"], f"{r.get('outfit') or ''} / {r.get('package') or ''}"[:120], r.get("status"),
                          f"{r.get('frame_status') or '—'} / {r.get('runtime_status') or '—'}",
                          len(r.get("visual_debt") or [])] for r in sorted(recs, key=lambda r: r["id"])])]
            debt = [f"- {r['id']}: {x}" for r in recs if r.get("status") not in ("superseded", "archived")
                    for x in (r.get("visual_debt") or [])[:4]]
            if debt:
                L += ["\nOpen visual debt (active records, first items):\n", "\n".join(debt[:16]) + "\n"]
        po = portraits.get(cid, {})
        if po:
            L += [f"\n## Portraits ({len(po)}) — `{ATL}/portraits_atlas.png`\n",
                  ", ".join(f"`{e}`" + ("*" if v.get("explicit") else "") for e, v in po.items())
                  + "\n\n(* explicit: used only when a line asks for it)\n"]
        if cid in spoken:
            L += ["\n## Dialogue\n", ", ".join(f"`{x}`" for x in sorted(spoken[cid][1])) + "\n"]
        L += ["\n## Retrieval\n",
              "- Numbers (stats, abilities): the master file above; rules in `design/rules/stats.md`. Never set them here.",
              "- Frame names: `ai_context/registry/animations.json` → the package key; full list in "
              "`art/atlases/prototype/atlas_meta.json`.",
              "- Source boards and approvals: `ai_context/registry/assets_source.json` (filter by path).\n"]
        T[f"characters/{cid}.md"] = "\n".join(L)

    # ---- scene packs
    for lv in lv_out:
        lid = lv["id"]
        lf, Lj = levels[lid]
        lines = [f"# {lv['title']} (`{lid}`) — scene context\n",
                 f"Region: {lv['region']} · order: {lv['order']} · engine key: `{lv['engine_key']}` · master: `{lf}`"
                 + (" · TEST LEVEL" if lv["test"] else ""), "",
                 f"Party: {', '.join(lv['party'] or [])} · start: {(Lj.get('player') or {}).get('start_room')} · "
                 f"tracker: {', '.join(f'{k}={v}' for k, v in (lv['tracker'] or {}).items()) or '—'}", ""]
        for k in ("summary", "goal"):
            if isinstance(Lj.get(k), str):
                lines.append(f"**{k.title()}:** {Lj[k][:600]}\n")
        brief = Path(lf).parent / "brief.md"
        docs = [brief.as_posix()] if (ROOT / brief).is_file() else []
        docs += sorted(f for f in files if f.startswith(("design/levels/", "design/gdd/briefs/")) and f.endswith(".md")
                       and (lid in f or lid.split("_", 1)[-1] in Path(f).stem))[:8]
        lines += ["Design docs: " + (", ".join(f"`{x}`" for x in docs) or "—"), "",
                  f"Preview: `ai_context/previews/scenes/{lid}.webp` (all rooms); per room "
                  f"`ai_context/previews/rooms/{safe(lid)}__<room>.webp`\n", "## Rooms\n"]
        rows = []
        for r in Lj.get("rooms", []):
            sz = r.get("size") or {}
            npcs = [n.get("character") or n.get("id") for n in r.get("npcs", []) or []]
            exits = [x.get("to_room") or x.get("to") or x.get("target") or x.get("to_level") for x in r.get("exits", []) or []]
            pt = r.get("painted") if isinstance(r.get("painted"), dict) else (r.get("painting") if isinstance(r.get("painting"), dict) else {})
            plate = pt.get("image") or pt.get("plate") or pt.get("src")
            plate = f"`{plate[7:] if str(plate).startswith('@asset:') else plate}`" if plate else ""
            rows.append([f"`{r['id']}`", r.get("name", ""), f"{sz.get('w', '?')}×{sz.get('h', '?')}" if sz else "",
                         ", ".join(str(x) for x in npcs if x)[:160], ", ".join(str(x) for x in exits if x)[:120],
                         f"{len(r.get('props', []) or [])}/{len(r.get('triggers', []) or [])}",
                         "cinematic" if r.get("hide_hero") else "", plate or ""])
        lines.append(table(["room", "name", "size", "npcs", "exits", "props/triggers", "", "painted plate"], rows))
        g = eng["groups"]["levels"].get(lid, [])
        lines += [f"\n## Runtime art loaded for this level ({lv['asset_mb']} MB on disk, plus shared boot art)\n",
                  table(["asset", "px", "MB", "approval"],
                        [[f"`{a}`", "×".join(map(str, eng["info"][a][1:])), mb(eng["info"][a][0]),
                          (approvals.get(sha256(a)) or {"approval": "not_recorded"})["approval"]]
                         for a in g if a in eng["info"]])]
        if lv["cinematic_room_mb"]:
            lines += ["\nCinematic rooms (extra, decoded only while shown): "
                      + ", ".join(f"`{r}` +{m} MB" for r, m in lv["cinematic_room_mb"].items()) + "\n"]
        lines += ["\n## Dialogue\n", table(["id", "nodes", "lines", "speakers", "sets flags"],
                                          [[f"`{d}`", dialogues[d]["nodes"], dialogues[d]["lines"],
                                            ", ".join(dialogues[d]["speakers"])[:120],
                                            ", ".join(dialogues[d]["sets_flags"])[:160]] for d in lv["dialogues"]])]
        who = sorted({c["id"] for c in chars_out if lid in c["levels"]})
        lines += ["\n## Characters (packs in `ai_context/characters/`)\n", ", ".join(f"`{x}`" for x in who) or "—", "",
                  "## Retrieval\n", "- Edit the master JSON above (and dialogue under its folder), never "
                  "`engine/prototype/index.html`.", "- Room render at game scale: `python tools/render_room.py "
                  f"{lid} <room> -o out.png`.", "- Formats and allowed effects: `ai_context/registry/engine_capabilities.json`.\n"]
        T[f"scenes/{lid}.md"] = "\n".join(lines)

    # ---- environments (kit / plate atlases)
    envs = []
    level_strings = {lid: {x for c in sorted((ROOT / Path(lf).parent).rglob("*.json"))   # level, dialogue, cinematics
                           for x in strings(json.loads(c.read_text(encoding="utf-8")))}
                     for lid, (lf, L) in levels.items()}
    for a in sorted(kit_imgs):
        stem = Path(a).stem
        js = next((f"{ATL}/{s_}.json" for s_ in (stem.replace("_atlas", ""), stem) if f"{ATL}/{s_}.json" in files_set), None)
        frames = (jload(js).get("frames") or {}) if js else {}
        if not frames and stem not in CFG.get("extra_environments", []):
            continue   # character variants, portraits: covered by the character packs
        names = set(frames)
        used = sorted(lid for lid, st in level_strings.items() if names & st) if names else kit_imgs[a]
        envs.append({"atlas": a, "region": region_of(name=stem), "frames": len(frames), "json": js,
                     "pixels": dims(a), "bytes": (ROOT / a).stat().st_size, "levels": sorted(set(used) | set(kit_imgs[a])),
                     "roles": dict(sorted(Counter(str(f.get("role") or f.get("kind") or "") for f in frames.values()
                                                  if isinstance(f, dict)).items())) if frames else {},
                     "preview": f"ai_context/previews/environments/{safe(stem)}.webp"})
    env_by_level = defaultdict(list)
    for e in envs:
        for lid in e["levels"]:
            env_by_level[lid].append(e)
    for lid, es in env_by_level.items():
        k = f"scenes/{lid}.md"
        if k in T:
            block = "\n## Environment kits\n\n" + table(["atlas", "frames", "preview"], [
                [f"`{e['atlas']}`", e["frames"], f"`{e['preview']}`"] for e in es])
            T[k] = T[k].replace("\n## Dialogue\n", block + "\n## Dialogue\n", 1)
    T["registry/environments.json"] = dumps({"format": "shadows2d.ai_environments/1",
                                             "_notes": "Kit, plate and FX atlases (no animation meta). Frames: the json. levels = levels whose level, "
                                                       "dialogue or cinematic JSON names one of its frames (library kits used only by "
                                                       "code, e.g. item icons or the phone UI, list none).",
                                             "environments": envs})

    # ---- prefabs (room editor object groups, content/prefabs/)
    pf = []
    for f in files:
        if f.startswith("content/prefabs/") and f.endswith(".prefab.json"):
            d = jload(f)
            objs = d.get("objects") or {}
            pf.append({"id": d.get("id"), "title": d.get("title"), "category": d.get("category"), "tags": d.get("tags") or [],
                       "file": f, "objects": {k: len(v) for k, v in objs.items() if v}, "size": d.get("size"),
                       "global_refs": len(d.get("global_refs") or []), "source": d.get("source")})
    T["registry/prefabs.json"] = dumps({"format": "shadows2d.ai_prefabs/1",
                                        "_notes": "Reusable room object groups (format shadows2d.prefab/1). Positions are relative "
                                                  "to the group origin. Placed copies are tagged _prefab {id, instance}.",
                                        "prefabs": pf})

    # ---- handoffs and open engineering work (design/handoffs/, design/infrastructure/studio_tracker.json)
    import handoff as HO
    hs = []
    for f in files:
        if f.startswith("design/handoffs/") and f.endswith(".handoff.json"):
            d = jload(f)
            comp = f.replace(".handoff.json", ".completion.json")
            errs, _ = HO.validate_handoff(d, offline=True)
            hs.append({"task_id": d.get("task_id"), "type": d.get("type"), "title": d.get("title"), "assignee": d.get("assignee"),
                       "status": "completed" if comp in files else "open", "file": f, "completion": comp if comp in files else None,
                       "example": "/examples/" in f, "valid": not errs, "scope": d.get("scope"),
                       "open_decisions": [x.get("id") for x in d.get("open_decisions") or [] if isinstance(x, dict)]})
    # character & animation framework coverage (tools/charfx.py; design/rules/character-appearance.md): which costumes,
    # animations, portraits, actions and anchors exist, what content needs, and the art still to generate (art_needed)
    try:
        import charfx
        cov = charfx.coverage()
        cov["art_needed"] = charfx.art_needed(cov)
        T["registry/character_coverage.json"] = dumps(json.loads(json.dumps(cov, default=sorted)))
    except Exception as e:   # never block the context build on a report
        T["registry/character_coverage.json"] = dumps({"format": "shadows2d.character_coverage/1", "error": str(e)})
    # cinematic director (Phase 5): findings by kind, per-cinematic actors/assets/memory, events, templates, staging
    try:
        import cinefx
        cc = cinefx.coverage()
        cc["templates"] = {k: {"title": v.get("title"), "params": v.get("params")} for k, v in cinefx.Ctx().templates.items()}
        T["registry/cinematics.json"] = dumps(json.loads(json.dumps(cc, default=sorted)))
    except Exception as e:   # never block the context build on a report
        T["registry/cinematics.json"] = dumps({"format": "shadows2d.cinematic_coverage/1", "error": str(e)})
    # narrative (Phase 6): flag and reference index, dialogue summaries (tools/flagindex.py, tools/dialoguefx.py;
    # design/rules/narrative.md). Quests and the campaign are added by tools/narrative_context.py when present.
    try:
        import narrative_context
        T["registry/narrative.json"] = dumps(narrative_context.registry())
    except Exception as e:   # never block the context build on a report
        T["registry/narrative.json"] = dumps({"format": "shadows2d.narrative_registry/1", "error": str(e)})
    tk = jload("design/infrastructure/studio_tracker.json") if "design/infrastructure/studio_tracker.json" in files else {}
    T["registry/handoffs.json"] = dumps({"format": "shadows2d.ai_handoffs/1",
                                         "_notes": "AI task handoffs (shadows2d.handoff/1) and completions; format in "
                                                   "design/infrastructure/handoffs.md. Validity here is structural; "
                                                   "`shadows handoff validate` also checks input hashes.",
                                         "handoffs": hs,
                                         "open_engineering": [{"id": i["id"], "phase": i.get("phase"), "status": i["status"], "what": i.get("what")}
                                                              for i in (tk or {}).get("items", []) if i.get("status") not in ("done", "implemented", "integrated", "tested", "verified")]})
    # ---- Phase 7B/7C: performance baseline + budgets (committed summaries) and continuation manifests
    if "design/infrastructure/perf_baseline.json" in files or "design/infrastructure/perf_budgets.json" in files:
        T["registry/performance.json"] = dumps({"format": "shadows2d.ai_performance/1",
                                               "_notes": "Measured profile summaries (tools/perf_profile.py; estimated decoded = the asset manager's count, "
                                                         "not GPU memory) and the development budgets (warnings). Re-measure with ./shadows profile campaign.",
                                               "baseline": jload("design/infrastructure/perf_baseline.json") if "design/infrastructure/perf_baseline.json" in files else None,
                                               "budgets": jload("design/infrastructure/perf_budgets.json") if "design/infrastructure/perf_budgets.json" in files else None})
    # ---- Phase 7C: engine subsystem packs (tools/context_packs.py: subsystem map + symbol index + tests + known failures)
    try:
        import context_packs
        T.update(context_packs.build_all())
    except Exception as e:   # never block the context build on a report
        T["engine/INDEX.md"] = f"# Engine subsystem packs\n\nNot generated: {e}\n"
    T["registry/continuations.json"] = dumps({"format": "shadows2d.ai_continuations/1",
                                             "continuations": [{"task_id": (jload(f) or {}).get("task_id"), "status": (jload(f) or {}).get("status"), "file": f,
                                                                "next_step": (jload(f) or {}).get("next_step")} for f in sorted(files)
                                                               if f.startswith("design/handoffs/") and f.endswith(".continuation.json")]})

    # ---- previews (incremental)
    man_path = out / "manifest.json"
    old = json.loads(man_path.read_text(encoding="utf-8")) if man_path.is_file() else {}
    oldp = old.get("previews", {})
    newp, stats = {}, Counter()
    sel = set(select or [])

    def wanted(i):
        return not sel or i in sel
    jobs_list = []   # (key, fingerprint, owner id, fn)
    failed_now = set()
    for c in chars_out:
        links = char_links_map[c["id"]]
        po = sorted(((e, v["i"]) for e, v in portraits.get(c["id"], {}).items()), key=lambda x: x[1])
        if not links and not po:
            continue
        key = f"previews/characters/{c['id']}.webp"
        f_ = fp("char", json.dumps(PV), json.dumps(links), *[packages[k]["sha256"] for k, _ in links],
                json.dumps([meta[k] for k, _ in links], sort_keys=True), json.dumps(po),
                sha256(f"{ATL}/portraits_atlas.png") if po else "")
        jobs_list.append((key, f_, c["id"], lambda c=c, links=links, po=po, key=key:
                          character_sheet(c["id"], f"{c['name']} ({c['id']}) — {len(links)} package(s)", links, meta,
                                          po, out / key)))
    for e in envs:
        key = e["preview"][len("ai_context/"):]
        f_ = fp("env", json.dumps(PV), sha256(e["atlas"]))
        jobs_list.append((key, f_, Path(e["atlas"]).stem, lambda e=e, key=key:
                          environment_preview(e["atlas"], f"{e['atlas']}  ({e['region']})", out / key) or True))
    render_src = sorted(f for f in files if f == "tools/render_room.py" or f.startswith("tools/roomrender/"))
    shared = sorted(eng["groups"].get("shared", []) + eng["groups"].get("cached", []))
    room_jobs = []
    for lv in lv_out:
        lid = lv["id"]
        lf, Lj = levels[lid]
        assets = sorted(set(eng["groups"]["levels"].get(lid, [])) | {a for xs in eng["groups"].get("cinematics", {})
                                                                      .get(lid, {}).values() for a in xs})
        base = [sha256(lf), *[sha256(x) for x in render_src], *[sha256(a) for a in assets + shared if a in eng["info"]],
                sha256(f"{ATL}/atlas_meta.json")]
        for r in Lj.get("rooms", []):
            key = f"previews/rooms/{safe(lid)}__{safe(r['id'])}.webp"
            f_ = fp("room", json.dumps(PV), *base, r["id"])
            room_jobs.append((key, f_, lid, lambda lid=lid, rid=r["id"], key=key: render_room(lid, rid, out / key)))
    if previews:
        try:
            pil()
        except ImportError:
            log("Pillow not installed: previews skipped (pip install pillow numpy)")
            previews = False

    def run(job):
        key, f_, owner, fn = job
        prev = oldp.get(key)
        if not previews or not wanted(owner):
            if prev:
                newp[key] = prev
            return
        if not force and prev and prev.get("fp") == f_ and ((out / key).is_file() or prev.get("error")):
            newp[key] = prev
            stats["unchanged"] += 1
            return
        res = fn()
        if res is True or res is None:
            if (out / key).is_file():
                newp[key] = {"fp": f_, "bytes": (out / key).stat().st_size}
                stats["built"] += 1
        elif res is False:
            stats["empty"] += 1
        else:
            newp[key] = {"fp": f_, "error": res}
            stats["failed"] += 1
            failed_now.add(key)
            log(f"  preview failed: {key}: {res}")
    for j in jobs_list:
        run(j)
    with ThreadPoolExecutor(max_workers=max(1, jobs)) as ex:
        list(ex.map(run, room_jobs))
    retry = [j for j in room_jobs if j[0] in failed_now]
    if retry:   # usually memory pressure from parallel renders: try once more, one at a time
        stats["failed"] -= len(retry)
        for j in retry:
            newp.pop(j[0], None)
            oldp.pop(j[0], None)
            run(j)
    # scene contact sheets depend on their room previews
    for lv in lv_out:
        key = f"previews/scenes/{lv['id']}.webp"
        rooms = [r for r in lv["rooms"]]
        parts = [newp.get(f"previews/rooms/{safe(lv['id'])}__{safe(r)}.webp", {}).get("fp", "") for r in rooms]
        f_ = fp("scene", *parts)
        run((key, f_, lv["id"], lambda lv=lv, key=key, rooms=rooms:
             scene_sheet(lv["id"], f"{lv['title']} ({lv['id']}) — {len(rooms)} rooms", rooms, out / "previews/rooms",
                         out / key)))
    if not sel and previews:   # drop previews of things that no longer exist
        keep = {j[0] for j in jobs_list + room_jobs} | {f"previews/scenes/{lv['id']}.webp" for lv in lv_out}
        for p in sorted((out / "previews").rglob("*.webp")) if (out / "previews").is_dir() else []:
            k = p.relative_to(out).as_posix()
            if k not in keep:
                p.unlink()
                newp.pop(k, None)
                stats["removed"] += 1
    # point packs and registries only at previews that exist
    def has(key):
        return key in newp and "error" not in newp[key]
    for c in chars_out:
        key = f"previews/characters/{c['id']}.webp"
        if not has(key):
            c["preview"] = None
            T[f"characters/{c['id']}.md"] = T[f"characters/{c['id']}.md"].replace(
                f"Preview (labelled contact sheet, lightweight): `ai_context/{key}`",
                "Preview: none (no runtime frames or portraits yet)")
    T["registry/characters.json"] = dumps({"format": "shadows2d.ai_characters/1", "characters": chars_out})
    for lv in lv_out:
        if not has(f"previews/scenes/{lv['id']}.webp"):
            lv["preview"] = None
    T["registry/levels.json"] = dumps({"format": "shadows2d.ai_levels/1", "levels": lv_out})

    # ---- INDEX.md
    text_sizes = {k: len(v.encode()) for k, v in T.items()}
    prev_bytes = sum(v.get("bytes", 0) for v in newp.values())
    by_kind = Counter(k.split("/")[1] for k in newp if "error" not in newp[k])
    idx = ["# Shadows 2D — AI context index", "",
           "Start here. Generated by `python tools/build_ai_context.py` (do not edit). Retrieval rules: "
           "[`ASSISTANT_PROTOCOL.md`](ASSISTANT_PROTOCOL.md). Project rules: `CLAUDE.md`, `README.md`.", "",
           "## What to fetch", "",
           table(["need", "file"], [
               ["one engine subsystem (code locations, entry points, interfaces, tests, known failures)", "`engine/<subsystem>.md` (list: `engine/INDEX.md`)"],
               ["one character (art, statuses, levels, portraits)", "`characters/<id>.md` + `previews/characters/<id>.webp`"],
               ["one level / scene (rooms, assets, dialogue, cast)", "`scenes/<level_id>.md` + `previews/scenes/<level_id>.webp`"],
               ["a room at game scale (lightweight)", "`previews/rooms/<level_id>__<room_id>.webp`"],
               ["an environment kit", "`previews/environments/<atlas>.webp`, frames in `registry/environments.json`"],
               ["ids ChatGPT may use", "`build/registry.json` via `python tools/build_registry.py` (gpt-pack)"],
               ["allowed conditions / effects / formats", "`registry/engine_capabilities.json`"],
               ["what is approved / sliced / packed / integrated", "`registry/art_status.json`"],
               ["exact file paths, sizes, sha256", "`registry/assets_runtime.json`, `registry/assets_source.json`"],
               ["animation frame counts", "`registry/animations.json`"],
               ["costumes, animations, portraits, actions per character; art still needed (no sheet download)",
                "`registry/character_coverage.json` (`art_needed`, `issues`); rules in design/rules/character-appearance.md"],
               ["cinematics, events, templates, staging; what each scene needs and its findings",
                "`registry/cinematics.json`; per-scene package: `python tools/cinefx.py context <id>`; rules in design/rules/cinematics.md"],
               ["flags (who sets / checks them), dialogues, quests, campaign units: compact index",
                "`registry/narrative.json`; one task's briefing: `./shadows task context --type <kind> --id <id>`; rules in design/rules/narrative.md"],
               ["docs that disagree with the code", "`DRIFT.md`"],
               ["reusable object groups (prefabs)", "`registry/prefabs.json`, files in `content/prefabs/`"],
               ["open tasks handed to an AI, and their acceptance tests", "`registry/handoffs.json`, files in `design/handoffs/`"],
               ["deliver art", "an art package (`shadows2d.art_package/1`, design/infrastructure/art_packages.md)"],
               ["propose a change to one room", "a room context zip exported from the room editor; reply with a "
                "`shadows2d.room_patch/1` (`tools/room_patch.py`, protocol section 8)"]]), "",
           "## Counts", "",
           table(["what", "n"], [["characters (heroes / npcs / art-only)",
                                  f"{len(chars_out)} ({sum(c['kind'] == 'hero' for c in chars_out)} / "
                                  f"{sum(c['kind'] == 'npc' for c in chars_out)} / {sum(c['kind'] == 'art_only' for c in chars_out)})"],
                                 ["levels (test)", f"{len(lv_out)} ({sum(l['test'] for l in lv_out)})"],
                                 ["rooms", sum(len(l['rooms']) for l in lv_out)],
                                 ["dialogues", len(dialogues)],
                                 ["runtime assets", f"{len(runtime)} ({mb(sum(r['bytes'] for r in runtime))} MB)"],
                                 ["source / reference images", f"{len(sources)} ({mb(sum(s['bytes'] for s in sources))} MB)"],
                                 ["animation atlases", len(packages)], ["environment atlases", len(envs)],
                                 ["previews", f"{sum(by_kind.values())} ({mb(prev_bytes)} MB): "
                                  + ", ".join(f"{k} {n}" for k, n in sorted(by_kind.items()))],
                                 ["drift findings", len(drift)]]), "",
           "## Characters", "",
           table(["id", "kind", "levels", "packages", "lifecycle"],
                 [[f"[`{c['id']}`](characters/{c['id']}.md)", c["kind"], ", ".join(c["levels"])[:80],
                   ", ".join(c["packages"])[:80], ", ".join(f"{k} {v}" for k, v in c["art_records"].items())]
                  for c in chars_out if c["kind"] != "npc" or c["packages"] or c["levels"]]), "",
           "## Levels", "",
           table(["order", "id", "region", "rooms", "MB"],
                 [[l["order"] if l["order"] is not None else "", f"[`{l['id']}`](scenes/{l['id']}.md)", l["region"]
                   + (" (test)" if l["test"] else ""), len(l["rooms"]), l["asset_mb"]] for l in lv_out]), "",
           "## Generated files", "",
           table(["file", "KB"], [[f"`{k}`", round(v / 1024, 1)] for k, v in sorted(text_sizes.items())
                                  if not k.startswith(("characters/", "scenes/"))]
                 + [["`characters/*.md`", round(sum(v for k, v in text_sizes.items() if k.startswith("characters/")) / 1024, 1)],
                    ["`scenes/*.md`", round(sum(v for k, v in text_sizes.items() if k.startswith("scenes/")) / 1024, 1)]]),
           ""]
    T["INDEX.md"] = "\n".join(idx)

    for k, n in text_sizes.items():
        if n > 900_000:
            log(f"  warning: {k} is {n:,} bytes; the GitHub contents API inlines files only up to 1 MB: split it")
    # ---- write
    out.mkdir(parents=True, exist_ok=True)
    written = 0
    keep_text = set(T)
    for k, v in sorted(T.items()):
        p = out / k
        p.parent.mkdir(parents=True, exist_ok=True)
        if not p.is_file() or p.read_text(encoding="utf-8") != v:
            p.write_text(v, encoding="utf-8")
            written += 1
    for sub in ("characters", "scenes", "registry", "engine"):
        for p in sorted((out / sub).glob("*")) if (out / sub).is_dir() else []:
            if p.relative_to(out).as_posix() not in keep_text:
                p.unlink()
    man = {"format": "shadows2d.ai_context_manifest/1", "generator_version": GEN_VERSION,
           "_notes": "Preview fingerprints (sha256 of inputs) for incremental builds. Text sizes in bytes.",
           "text": dict(sorted(text_sizes.items())), "previews": dict(sorted(newp.items()))}
    man_text = dumps(man)
    if not man_path.is_file() or man_path.read_text(encoding="utf-8") != man_text:
        man_path.write_text(man_text, encoding="utf-8")
        written += 1
    if out.resolve() != (ROOT / "ai_context").resolve() and (ROOT / "ai_context/ASSISTANT_PROTOCOL.md").is_file():
        shutil.copy2(ROOT / "ai_context/ASSISTANT_PROTOCOL.md", out / "ASSISTANT_PROTOCOL.md")
    return {"text_files": len(T), "text_written": written, "text_bytes": sum(text_sizes.values()),
            "previews": dict(stats), "preview_bytes": prev_bytes, "drift": len(drift)}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(ROOT / "ai_context"))
    ap.add_argument("--no-previews", action="store_true")
    ap.add_argument("--select", help="comma-separated character / level / environment ids: rebuild only their previews")
    ap.add_argument("--force", action="store_true", help="rebuild previews even if their inputs are unchanged")
    ap.add_argument("--jobs", type=int, default=2, help="parallel room renders (default 2; each can use ~2.5 GB)")
    ap.add_argument("--check", action="store_true", help="exit 1 if a generated text file is out of date (no writes)")
    a = ap.parse_args()
    out = Path(a.out).resolve()
    if a.check:
        with tempfile.TemporaryDirectory() as td:
            tmp = Path(td) / "ctx"
            if out.is_dir():
                shutil.copytree(out, tmp, ignore=shutil.ignore_patterns("previews"))
            build(tmp, previews=False, log=lambda *x: None)
            stale = []
            for p in sorted(tmp.rglob("*")):
                k = p.relative_to(tmp).as_posix()
                if p.is_file() and k != "manifest.json" and (not (out / k).is_file() or (out / k).read_bytes() != p.read_bytes()):
                    stale.append(k)
            if stale:
                print("ai_context is out of date:\n  " + "\n  ".join(stale[:40]))
                sys.exit(1)
            print("ai_context is up to date")
            return
    r = build(out, previews=not a.no_previews, select=[s.strip() for s in a.select.split(",")] if a.select else None,
              force=a.force, jobs=a.jobs)
    print(f"ai_context: {r['text_files']} text files ({r['text_bytes'] / 1024:.0f} KB, {r['text_written']} changed); "
          f"previews {r['previews'] or 'skipped'} ({r['preview_bytes'] / 1e6:.2f} MB total); drift findings {r['drift']}")


if __name__ == "__main__":
    main()
