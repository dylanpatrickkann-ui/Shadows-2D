#!/usr/bin/env python3
"""Split the single-file prototype (index.html) into repo files.

Usage:
  python tools/extract_prototype.py path/to/index.html [--apply]

What it does
  1. Every embedded image (data:image/...;base64) is written to
     art/atlases/prototype/<name>.<ext>, named after the variable/key it was assigned to.
  2. engine/prototype/index.html      the original, untouched (runs as before)
     engine/prototype/index.code.html  same file with each image replaced by
                                       "@asset:art/atlases/prototype/<file>", small enough
                                       to read and edit
  3. Every top-level `const|let|var NAME = {...}` / `[...]` larger than 1 KB is written to
     build/prototype_extract/constants/NAME.json (or NAME.js if it isn't strict JSON).
  4. With --apply, the known level constants are copied to their content/ homes:
       L1 -> content/levels/level1_errand/level1_errand.level.json
       L2 -> content/levels/level2_breakfast/level2_breakfast.level.json
       L1DLG / L2DLG / other *DLG* -> content/levels/<level>/dialogue/<id>.dialogue.json
     Anything it can't place is listed in build/prototype_extract/REPORT.md.

Re-running is safe: files are overwritten from the same source.
"""
import base64
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = ROOT / "art" / "atlases" / "prototype"
OUT = ROOT / "build" / "prototype_extract"
ENGINE = ROOT / "engine" / "prototype"

IMG_RE = re.compile(r"data:image/(png|jpeg|jpg|webp|gif|svg\+xml);base64,([A-Za-z0-9+/=\s\\]+)")
NAME_BEFORE = re.compile(r"""([A-Za-z_$][\w$]*)["']?\s*[:=]\s*(?:atob\()?["'`]$""")
DECL_RE = re.compile(r"(?:^|[;\n}])\s*(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*", re.M)

LEVEL_HOMES = {"L1": "level1_errand", "L2": "level2_breakfast", "L0": "prologue_party", "PROLOGUE": "prologue_party"}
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
        before = html[max(0, m.start() - 120):m.start()]
        nm = NAME_BEFORE.search(before)
        name = nm.group(1) if nm else "image"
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
    report.append(f"## Images ({len(images)})\n" + "\n".join(f"- `{f}` {n:,} bytes" for f, n in images) + "\n")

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
        if len(txt) < 1024:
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

    # ---- 4. place into content/
    placed, unplaced = [], []
    if apply:
        for name, data in consts.items():
            up = name.upper()
            if up in LEVEL_HOMES and isinstance(data, dict):
                lid = data.get("id") or LEVEL_HOMES[up]
                home = ROOT / "content" / "levels" / lid
                home.mkdir(parents=True, exist_ok=True)
                (home / f"{lid}.level.json").write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
                placed.append(f"{name} -> content/levels/{lid}/{lid}.level.json")
            elif "DLG" in up:
                base = up.replace("DLG", "").rstrip("_") or "L1"
                lid = LEVEL_HOMES.get(base)
                if isinstance(consts.get(base), dict):
                    lid = consts[base].get("id", lid)
                dialogs = data if isinstance(data, list) else ([data] if isinstance(data, dict) and "nodes" in data else
                                                               [dict(v, id=v.get("id", k)) for k, v in data.items() if isinstance(v, dict)])
                if not lid:
                    unplaced.append(f"{name}: unknown level")
                    continue
                d = ROOT / "content" / "levels" / lid / "dialogue"
                d.mkdir(parents=True, exist_ok=True)
                for dl in dialogs:
                    if isinstance(dl, dict) and dl.get("id"):
                        (d / f"{dl['id']}.dialogue.json").write_text(json.dumps(dl, indent=2, ensure_ascii=False), encoding="utf-8")
                        placed.append(f"{name}[{dl['id']}] -> content/levels/{lid}/dialogue/{dl['id']}.dialogue.json")
                    else:
                        unplaced.append(f"{name}: a dialogue without id")
            else:
                unplaced.append(f"{name}: no rule (left in build/prototype_extract/constants/)")
        report.append("## Placed in content/\n" + ("\n".join(f"- {p}" for p in placed) or "- none") + "\n")
        report.append("## Needs a decision\n" + ("\n".join(f"- {u}" for u in unplaced) or "- none") + "\n")

    (OUT / "REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print("\n".join(report))


if __name__ == "__main__":
    main()
