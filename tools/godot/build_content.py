#!/usr/bin/env python3
"""Export the masters for the experimental Godot runtime (engine/godot).

    python tools/godot/build_content.py            # engine/godot/data/content.json + assets.json (generated, not committed)
    python tools/godot/build_content.py --check    # fail when the generated files are out of date

There is one content pipeline: every value comes from tools/proto_map.py through the functions of tools/build_prototype.py
(same files, same transforms, same cinematic compiler), so the two engines can never read different data. No level, room or
scene is written by hand for Godot. Which levels, sheets and kits exist comes from the registries (tools/registry.py), as in the page.
"""
import argparse
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_prototype as bp  # noqa: E402
import audiofx  # noqa: E402
import registry  # noqa: E402
from proto_map import DATA_ONLY, MAP  # noqa: E402

GD = ROOT / "engine" / "godot"
VERSION = "shadows2d.godot_bundle/1"


def value_of(name):
    kind, rel, *opt = MAP[name]
    v = bp.master_value(kind, rel, *opt)
    if name in bp.TRANSFORMS:
        v = bp.TRANSFORMS[name](v)
    if name in DATA_ONLY:
        v = bp.strip_comments(v)
    if name == "ENEMIES":
        v = bp.strip_enemy_text(v)
    return v


def levels_and_dialogue(drafts=None):
    """drafts: {level id: document} used in place of the saved file (Studio preview)"""
    levels, dialogue = {}, {}
    for name in MAP:
        v = value_of(name)
        if isinstance(v, dict) and v.get("format") == "shadows2d.level/1":
            levels[v["id"]] = v
        elif isinstance(v, dict) and v:
            for d in v.values():        # a group of levels or of dialogue
                if isinstance(d, dict) and d.get("format") == "shadows2d.level/1":
                    levels[d["id"]] = d
                elif isinstance(d, dict) and str(d.get("format", "")).startswith("shadows2d.dialogue/"):
                    dialogue[d["id"]] = {k: x for k, x in d.items() if k != "_layout"}
    for i, d in (drafts or {}).items():
        levels[i] = d
    return levels, dialogue


def build(drafts=None):
    tables = registry.runtime_tables(ROOT, drafts)
    levels, dialogue = levels_and_dialogue(drafts)
    frames, facades, floors, types = registry.kit_frames(ROOT)
    names = ["CHARS", "CLASSES", "ABILITIES", "ARTTREES", "UTILITIES", "ENEMIES", "AIMOD", "RULES", "CAMPAIGN", "ITEMS", "CINE",
             "EVENTS", "QUESTS", "PORT", "COSTUMES", "SACTIONS", "PAIRED", "ATTACH", "PROPMAP", "PERC", "AMBP", "STATUSES", "FACTIONS", "ACT2R", "ALLYACT", "MEMORIES", "GFX", "KEYNAME", "ACP", "ACX", "ACFX"]
    data = {n: value_of(n) for n in names if n in MAP}
    worn = {k for c in data["COSTUMES"].values() for k in [(c.get("sheet") or {}).get("atlas"), *(c.get("sheet") or {}).get("merge", [])]}
    META = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    data["SHEETS"] = {k: {f: v for f, v in META[k].items() if not f.startswith("_")} for k in sorted(worn) if k in META}      # the sheets a costume names, for runtime/charfx.gd
    # modular figures move in this game only; the page shows the still sheet tools/rigfx.py bakes from the same files
    read = lambda ext: {d["id"]: {k: v for k, v in d.items() if not k.startswith("_")} for d in (json.loads(p.read_text(encoding="utf-8")) for p in sorted((ROOT / "content/rigs").glob(f"*.{ext}.json")))}  # noqa: E731
    data |= {"RIGS": read("rig"), "RIGPEOPLE": read("people")}
    # which points of a drawing touch a rope or a rail (casts with "contacts", tools/build_board_atlas.py); the page has no use for them
    data["CONTACTS"] = {who: ch["contacts"] for a in META.values() if isinstance(a, dict) for who, ch in (a.get("chars") or {}).items() if isinstance(ch, dict) and ch.get("contacts")}
    # sounds exist in this game only (design/rules/audio.md)
    sounds = audiofx.library(ROOT)
    data["AUDIO"] = {"sounds": {i: {k: v for k, v in d.items() if k not in ("format", "id", "name", "brief", "recipe", "source", "_notes")} for i, d in sounds.items()},
                     "rules": audiofx.rules(ROOT), "levels": audiofx.level_audio(ROOT)}
    data |= {"format": VERSION, "levels": levels, "dialogue": dialogue, "frames": frames, "facades": facades, "floors": floors, "types": types, "tables": tables}
    return data


def assets_of(data):
    text = json.dumps(data)
    paths = sorted(set(re.findall(r'"(?:@asset:)?((?:art|content)/[\w./-]+\.(?:png|webp|jpg))(?:#\w+)?"', text)))
    return {p: [(ROOT / p).stat().st_size, *bp.image_size(ROOT / p)] for p in paths if (ROOT / p).is_file()}


def pack_atlases(paths):
    """Character sheets without their empty space: data/packs/<name>.webp (lossless) + packs.json {path: [file, cell w, cell h, columns, [x, y, w, h, ox, oy] ...]}.

    The boxes are the page's own trim table (tools/atlas_trim.py), so both engines drop exactly the same transparent pixels."""
    import atlas_trim
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    out, d = {}, GD / "data" / "packs"
    d.mkdir(parents=True, exist_ok=True)
    table, _ = atlas_trim.refresh(write=False)
    made = 0
    for rel, e in table.items():
        if rel not in paths:
            continue
        cw, ch, cols, n = e["grid"]
        B = [e["boxes"][i * 4:i * 4 + 4] for i in range(n)]
        area = sum(b[2] * b[3] for b in B)
        if not area or area > 0.6 * cw * ch * cols * -(-n // cols):
            continue
        width = min(4096, max(max(b[2] for b in B), -(-int((area * 1.15) ** .5) // 8) * 8))
        x = y = row = 0
        at = [None] * n
        for i in sorted(range(n), key=lambda i: (-B[i][3], i)):      # shelves, tallest first
            w, h = B[i][2:]
            if x + w > width:
                x, y, row = 0, y + row, 0
            at[i] = (x, y)
            x, row = x + w, max(row, h)
        file = f"{Path(rel).stem}.{e['sha256'][:10]}.webp"
        if not (d / file).exists():
            im = np.asarray(Image.open(ROOT / rel).convert("RGBA"))
            page = np.zeros((y + row, width, 4), np.uint8)
            for i, (bx, by, w, h) in enumerate(B):
                if w:
                    X, Y = i % cols * cw + bx, i // cols * ch + by
                    page[at[i][1]:at[i][1] + h, at[i][0]:at[i][0] + w] = im[Y:Y + h, X:X + w]
            Image.fromarray(page).save(d / file, lossless=True, exact=True, method=2)
            made += 1
        out[rel] = [f"packs/{file}", cw, ch, cols, [[*at[i], b[2], b[3], b[0], b[1]] for i, b in enumerate(B)]]
    keep = {Path(v[0]).name for v in out.values()}
    for f in d.glob("*.webp"):
        if f.name not in keep:
            f.unlink()
    return out, made


def refresh(check=False):
    """Everything engine/godot/data holds; returns what the summary needs. check: compare only."""
    data = build()
    assets = assets_of(data)
    packs, made = pack_atlases(assets)
    (GD / "data" / ".gdignore").touch()       # read as plain files, never imported
    stale = []
    for name, v in {"content.json": data, "assets.json": assets, "packs.json": packs}.items():
        text, f = json.dumps(v, ensure_ascii=False, separators=(",", ":")), GD / "data" / name
        if not f.exists() or f.read_text(encoding="utf-8") != text:
            stale.append(name)
            if not check:
                f.write_text(text, encoding="utf-8")
    return data, assets, packs, made, stale


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    data, assets, packs, made, stale = refresh(a.check)
    if a.check and stale:
        raise SystemExit("out of date: " + ", ".join(stale) + " (python tools/godot/build_content.py)")
    print(f"Godot bundle: {len(data['levels'])} levels, {len(data['dialogue'])} dialogues, {len(data['CINE'])} cinematics, "
          f"{len(data['frames'])} kit frames, {len(assets)} images ({sum(v[0] for v in assets.values()) / 1e6:.0f} MB)"
          + f", {len(packs)} trimmed sheets" + (f" ({made} new)" if made else "") + ("; wrote " + ", ".join(stale) if stale and not a.check else "; up to date"))


if __name__ == "__main__":
    main()
