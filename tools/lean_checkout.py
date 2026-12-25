#!/usr/bin/env python3
"""Pattern list for a lean checkout: everything needed to play, build and test the game, without the source boards.

The repository keeps every original (about 2.1 GB checked out, three quarters of it art/source, art/sheets and art/reference images
that only the art tools read). Nothing is removed from it; a lean clone simply does not download those files:

    git clone --depth 1 --filter=blob:none --no-checkout https://github.com/dylanpatrickkann-ui/Shadows-2D && cd Shadows-2D
    git show HEAD:tools/lean_checkout.txt | git sparse-checkout set --no-cone --stdin && git checkout
    git sparse-checkout disable        # later, to fetch the rest

tools/lean_checkout.txt is generated: tools/build_prototype.py refreshes it with the runtime asset list.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "tools" / "lean_checkout.txt"
LEFT_OUT = ("art/source", "art/sheets", "art/reference", "art/rooms", "ai_context")   # their images; text and data files stay
IMAGES = ("png", "webp", "jpg", "jpeg", "gif")


def refresh(assets):
    """assets: repo paths the page loads (ASSET_INFO). Returns True when the file changed."""
    lines = ["/*", *(f"!/{d}/**/*.{x}" for d in LEFT_OUT for x in IMAGES)]
    lines += sorted("/" + a for a in assets if a.startswith(tuple(d + "/" for d in LEFT_OUT)))
    text = "\n".join(lines) + "\n"
    if OUT.is_file() and OUT.read_text(encoding="utf-8") == text:
        return False
    OUT.write_text(text, encoding="utf-8")
    return True
