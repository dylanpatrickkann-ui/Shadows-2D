#!/usr/bin/env python3
"""Rebuild the playable prototype from its readable code copy and the repo's master files.

Usage:  python tools/build_prototype.py

1. Reads engine/prototype/index.code.html.
2. Replaces each constant listed in tools/proto_map.py (levels, dialogue, atlases, props, and the v4
   CHARS/CLASSES/ABILITIES/UTILITIES/ENEMIES/RULES/CAMPAIGN data)
   with the current master file(s): content/levels/... and art/atlases/prototype/...
   So: edit the level/dialogue JSON in content/, not the copy inside the engine.
3. Replaces every "@asset:<path>" with that file as a base64 data URL.
4. Writes engine/prototype/index.html (single file; runs anywhere; can be republished as the artifact).
"""
import base64
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from proto_map import DATA_ONLY, MAP  # noqa: E402
from extract_prototype import match_bracket  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine" / "prototype"
MIME = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp", "gif": "image/gif", "svg": "image/svg+xml"}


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
    """Route authored room images through the same bundler as atlas images."""
    for room in level.get("rooms", []):
        for prop in room.get("props", []):
            if composite := prop.get("composite"):
                composite["image"] = "@asset:" + composite["image"]
        painting = room.get("painted")
        if painting:
            for layer in [painting, *painting.get("layers", [])]:
                layer["image"] = "@asset:" + layer["image"]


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
        if isinstance(value, dict) and value.get("format") == "shadows2d.level/1":
            mark_painted_assets(value)
        if name in DATA_ONLY:
            value = strip_comments(value)
        code = code[:k] + json.dumps(value, ensure_ascii=False, separators=(",", ":")) + code[end:]
        done.append(name)
    return code, done


def main():
    code = (ENGINE / "index.code.html").read_text(encoding="utf-8")
    code, done = inject(code)
    missing = []

    def inline(m):
        p = ROOT / m.group(1)
        if not p.exists():
            missing.append(m.group(1))
            return m.group(0)
        ext = p.suffix.lstrip(".").lower()
        return f"data:{MIME.get(ext, 'application/octet-stream')};base64," + base64.b64encode(p.read_bytes()).decode()

    out = re.sub(r"@asset:([\w./-]+)", inline, code)
    if missing:
        raise SystemExit("Missing assets: " + ", ".join(sorted(set(missing))))
    (ENGINE / "index.html").write_text(out, encoding="utf-8")
    print(f"Injected from masters: {', '.join(done) or 'none'}")
    print(f"Wrote engine/prototype/index.html ({len(out.encode('utf-8')):,} bytes)")


if __name__ == "__main__":
    main()

