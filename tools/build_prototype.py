#!/usr/bin/env python3
"""Rebuild the playable prototype from its readable code copy.

Usage:  python tools/build_prototype.py

Reads engine/prototype/index.code.html, replaces every "@asset:<path>" with the file at
<path> as a base64 data URL, and writes engine/prototype/index.html (single file, runs anywhere,
can be republished as the artifact). Edit index.code.html, never index.html directly.
"""
import base64
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine" / "prototype"
MIME = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp", "gif": "image/gif", "svg": "image/svg+xml"}


def main():
    code = (ENGINE / "index.code.html").read_text(encoding="utf-8")
    missing = []

    def inline(m):
        p = ROOT / m.group(1)
        if not p.exists():
            missing.append(m.group(1))
            return m.group(0)
        ext = p.suffix.lstrip(".").lower()
        return f"data:{MIME.get(ext, 'application/octet-stream')};base64," + base64.b64encode(p.read_bytes()).decode()

    out = re.sub(r"@asset:([\w./-]+)", inline, code)
    (ENGINE / "index.html").write_text(out, encoding="utf-8")
    print(f"Wrote engine/prototype/index.html ({len(out):,} bytes)")
    if missing:
        raise SystemExit("Missing assets: " + ", ".join(sorted(set(missing))))


if __name__ == "__main__":
    main()
