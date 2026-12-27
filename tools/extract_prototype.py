#!/usr/bin/env python3
"""Split a built prototype (index.html) into repo files.

Usage:
  python tools/extract_prototype.py path/to/index.html [--apply]

What it does
  1. Every embedded image (data:image/...;base64, older single-file builds) is written to
     art/atlases/prototype/<name>.<ext>, named after the variable/key it was assigned to.
     Current builds load their artwork externally ("@asset:<path>", design/rules/asset-loading.md): those references
     are kept, the computed ASSET_INFO is emptied and the asset base marker restored.
  2. engine/prototype/index.html      the original, untouched (runs as before)
     engine/prototype/index.code.html  same file with each image replaced by
                                       "@asset:art/atlases/prototype/<file>", small enough
                                       to read and edit
  3. Every top-level `const|let|var NAME = {...}` / `[...]` larger than 1 KB is written to
     build/prototype_extract/constants/NAME.json (or NAME.js if it isn't strict JSON).
  4. With --apply, the constants listed in tools/proto_map.py are written to their master
     files (levels and dialogue in content/, atlas data in art/atlases/prototype/).
     tools/build_prototype.py injects those masters back into the engine, so edit the masters.
     Anything unmapped is listed in build/prototype_extract/REPORT.md.

Re-running is safe: files are overwritten from the same source.
"""
import base64
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from proto_map import DATA_ONLY, MAP  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "art" / "atlases" / "prototype"
OUT = ROOT / "build" / "prototype_extract"
ENGINE = ROOT / "engine" / "prototype"

IMG_RE = re.compile(r"data:image/(png|jpeg|jpg|webp|gif|svg\+xml);base64,([A-Za-z0-9+/=\s\\]+)")
NAME_BEFORE = re.compile(r"""([A-Za-z_$][\w$]*)["']?\s*[:=]\s*(?:atob\()?["'`]$""")
DECL_RE = re.compile(r"(?:^|[;\n}])\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*", re.M)

EXT = {"jpeg": "jpg", "svg+xml": "svg"}


def match_bracket(s, i):
    """s[i] is '{' or '['. Return index after the matching bracket, skipping strings/comments."""
    pairs = {"{": "}", "[": "]", "(": ")"}
    stack = [pairs[s[i]]]
    j = i + 1
    n = len(s)
    while j < n and stack:
        c = s[j]
        if c in "\"'`":
            q = c
            j += 1
            while j < n and s[j] != q:
                if s[j] == "\\":
                    j += 1
                elif q == "`" and s[j] == "$" and j + 1 < n and s[j + 1] == "{":
                    j = match_bracket(s, j + 1) - 1
                j += 1
        elif c == "/" and j + 1 < n and s[j + 1] == "/":
            j = s.find("\n", j)
            if j < 0:
                return n
        elif c == "/" and j + 1 < n and s[j + 1] == "*":
            j = s.find("*/", j + 2) + 1
            if j <= 0:
                return n
        elif c in pairs:
            stack.append(pairs[c])
        elif c in ")]}":
            if stack and c == stack[-1]:
                stack.pop()
        j += 1
    return j


# Short variable names in the prototype -> asset file names.
FRIENDLY = {"evan": "evan_atlas", "alex": "alex_atlas", "npc": "npc_atlas", "NS": "npc_atlas", "EVX": "evan_attacks",
            "CHK": "chuck", "PIM": "haven_props", "HIM": "haven_env_atlas", "KIM": "haven_kit_atlas",
            "DRN": "drone"}
SRC_RE = re.compile(r"""([A-Za-z_$][\w$]*)\.src\s*=\s*\\?["']$""")
META_RE = re.compile(r"""META\.(\w+)\s*,\s*\\?["']$""")
CALL_RE = re.compile(r"""([A-Za-z_$][\w$]*)\s*[:=]\s*loadAtlas\($""")


def image_name(html, start):
    """Name an embedded image after what it's assigned to."""
    before = html[max(0, start - 200):start]
    for rx in (SRC_RE, META_RE):
        m = rx.search(before)
        if m:
            return FRIENDLY.get(m.group(1), m.group(1))
    # inline loadAtlas({...}, 'data:...'): name after the variable holding the call
    j = html.rfind("loadAtlas(", max(0, start - 20000), start)
    if j >= 0 and start - j < 20000:
        m = CALL_RE.search(html[max(0, j - 60):j + len("loadAtlas(")])
        if m and html[j + 10] == "{":
            return FRIENDLY.get(m.group(1), m.group(1))
    m = NAME_BEFORE.search(before[-120:])
    return FRIENDLY.get(m.group(1), m.group(1)) if m else "image"


def unmark_painted_assets(level):
    """Inverse of build_prototype.mark_painted_assets: level masters keep plain repo paths."""
    def plain(v):
        return v[len("@asset:"):] if isinstance(v, str) and v.startswith("@asset:") else v
    for room in level.get("rooms", []):
        for prop in room.get("props", []):
            if prop.get("composite"):
                prop["composite"]["image"] = plain(prop["composite"]["image"])
        painting = room.get("painted")
        if painting:
            for layer in [painting, *painting.get("layers", [])]:
                layer["image"] = plain(layer["image"])


def js_to_json(txt):
    """Best effort: strict JSON first, then strip trailing commas / comments."""
    try:
        return json.loads(txt)
    except Exception:
        pass
    t = re.sub(r"/\*.*?\*/", "", txt, flags=re.S)
    t = re.sub(r"(?m)^\s*//.*$", "", t)
    t = re.sub(r",(\s*[}\]])", r"\1", t)
    try:
        return json.loads(t)
    except Exception:
        return None


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    src = Path(sys.argv[1])
    apply = "--apply" in sys.argv
    html = src.read_text(encoding="utf-8")
    report = [f"# Prototype extract\n\nSource: `{src.name}` ({len(html):,} bytes)\n"]

    # ---- 1. images
    ASSET_DIR.mkdir(parents=True, exist_ok=True)
    used, by_payload, pieces, last = {}, {}, [], 0
    images = []
    for m in IMG_RE.finditer(html):
        kind, payload = m.group(1), re.sub(r"[\s\\]", "", m.group(2))
        name = image_name(html, m.start())
        if payload in by_payload:
            fname = by_payload[payload]
        else:
            k = used.get(name, 0)
            used[name] = k + 1
            fname = f"{name}{'' if k == 0 else '_' + str(k + 1)}.{EXT.get(kind, kind)}"
            data = base64.b64decode(payload + "=" * (-len(payload) % 4))
            (ASSET_DIR / fname).write_bytes(data)
            by_payload[payload] = fname
            images.append((fname, len(data)))
        pieces.append(html[last:m.start()])
        pieces.append(f"@asset:art/atlases/prototype/{fname}")
        last = m.end()
    pieces.append(html[last:])
    code = "".join(pieces)
    # external-asset builds: ASSET_INFO is recomputed by tools/build_prototype.py; a --dist page has an empty asset base
    m = re.search(r"const ASSET_INFO=\s*", code)
    if m and code[m.end()] == "{":
        code = code[:m.end()] + "{}" + code[match_bracket(code, m.end()):]
    code = code.replace("/*@asset_base*/''", "/*@asset_base*/'../../'")
    report.append(f"## Images ({len(images)})\n" + "\n".join(f"- `{f}` {n:,} bytes" for f, n in images) + "\n")

    # shared modules inlined by tools/build_prototype.py fold back into their /*@include path*/ markers
    code = re.sub(r"/\*@include-begin ([\w./-]+)\*/\n[\s\S]*?\n/\*@include-end \1\*/", lambda m: f"/*@include {m.group(1)}*/", code)

    # ---- 2. engine copies
    ENGINE.mkdir(parents=True, exist_ok=True)
    if src.resolve() != (ENGINE / "index.html").resolve():
        shutil.copyfile(src, ENGINE / "index.html")
    (ENGINE / "index.code.html").write_text(code, encoding="utf-8")
    report.append(f"## Engine\n- `engine/prototype/index.html` (original)\n- `engine/prototype/index.code.html` ({len(code):,} bytes, images replaced)\n")

    # ---- 3. constants
    cdir = OUT / "constants"
    if cdir.exists():
        shutil.rmtree(cdir)
    cdir.mkdir(parents=True)
    consts = {}
    for m in DECL_RE.finditer(code):
        name, k = m.group(1), m.end()
        while k < len(code) and code[k] in " \t\r\n":
            k += 1
        if k >= len(code) or code[k] not in "{[":
            continue
        end = match_bracket(code, k)
        txt = code[k:end]
        if len(txt) < 1024 and name not in MAP:
            continue
        data = js_to_json(txt)
        if data is not None:
            (cdir / f"{name}.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
            consts[name] = data
        else:
            (cdir / f"{name}.js").write_text(txt, encoding="utf-8")
    jsfiles = sorted(p.name for p in cdir.glob("*.js"))
    report.append("## Constants\n" + "\n".join(f"- `{n}.json`" for n in sorted(consts)) +
                  ("\n" + "\n".join(f"- `{n}` (not strict JSON; kept as JS)" for n in jsfiles) if jsfiles else "") + "\n")

    # ---- 4. write masters (see tools/proto_map.py)
    placed, unplaced = [], []
    if apply:
        for name, data in consts.items():
            if isinstance(data, dict) and data.get("format") == "shadows2d.level/1":
                unmark_painted_assets(data)
            if name not in MAP:
                unplaced.append(f"{name}: not mapped in tools/proto_map.py (left in build/prototype_extract/constants/)")
                continue
            kind, rel, *opt = MAP[name]
            suffix = opt[0] if opt else "dialogue"
            target = ROOT / rel
            if kind == "call":
                placed.append(f"{name}: worked out from {rel} by tools/registry.py (not written back)")
                continue
            if name in DATA_ONLY:
                placed.append(f"{name}: data-only master {rel} kept (engine copy has comments stripped)")
                continue
            if kind == "file":
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                placed.append(f"{name} -> {rel}")
            else:
                target.mkdir(parents=True, exist_ok=True)
                for did, dl in data.items():
                    dl = {"id": did, **{k: v for k, v in dl.items() if k != "id"}}
                    prev = target / f"{did}.dialogue.json"
                    if prev.is_file() and "_layout" not in dl:   # keep the editor-only node layout (never in the page)
                        try:
                            lay = json.loads(prev.read_text(encoding="utf-8")).get("_layout")
                        except ValueError:
                            lay = None
                        if lay:
                            dl["_layout"] = lay
                    (target / f"{did}.dialogue.json").write_text(json.dumps(dl, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                    placed.append(f"{name}[{did}] -> {rel}/{did}.dialogue.json")
        for js in jsfiles:
            unplaced.append(f"{js}: JavaScript, not JSON; still lives only in the engine code")
        report.append("## Masters written\n" + ("\n".join(f"- {p}" for p in placed) or "- none") + "\n")
        report.append("## Still only in the engine\n" + ("\n".join(f"- {u}" for u in unplaced) or "- none") + "\n")

    (OUT / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
