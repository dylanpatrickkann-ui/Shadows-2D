"""Optimised delivery files for a dist build (tools/build_prototype.py --dist DIR --optimize). The repo's art is only read.

  * PNG -> lossless WebP when that is smaller. Every conversion is decoded again and compared with the source pixel by pixel
    (colour of invisible pixels included); a PNG with a colour profile, gamma or 16-bit samples is shipped unchanged.
  * Files are named by their content (a/<sha256>.webp), so a host can cache them forever: a new build downloads only what
    changed, and two repo paths with the same picture are one file.
  * index.html also gets a .gz neighbour for hosts that serve precompressed files.

Conversions are cached in build/cache/delivery by the source's sha256, so a repeated build does not encode again.
"""
import gzip
import hashlib
import shutil
import struct
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "build" / "cache" / "delivery"
HEADERS = "/a/*\n  Cache-Control: public, max-age=31536000, immutable\n/index.html\n  Cache-Control: no-cache\n"


def png_convertible(b):
    """True for an 8-bit (or palette) PNG without chunks that change how a browser shows its colours."""
    if b[:8] != b"\x89PNG\r\n\x1a\n" or b[24] > 8:
        return False
    i = 8
    while i < len(b):
        n, kind = struct.unpack(">I4s", b[i:i + 8])
        if kind in (b"iCCP", b"gAMA", b"cHRM", b"acTL"):
            return False
        if kind == b"IDAT":
            return True
        i += 12 + n
    return False


def webp(src):
    """Lossless WebP of a PNG, verified, or None when the PNG should be shipped as it is."""
    import numpy as np
    from PIL import Image
    Image.MAX_IMAGE_PIXELS = None
    b = src.read_bytes()
    if not png_convertible(b):
        return None
    out = CACHE / (hashlib.sha256(b).hexdigest() + ".webp")
    skip = out.with_suffix(".keep")
    if out.is_file() or skip.is_file():
        return out if out.is_file() else None
    CACHE.mkdir(parents=True, exist_ok=True)
    im = Image.open(src).convert("RGBA")
    tmp = out.with_suffix(".tmp")
    im.save(tmp, "WEBP", lossless=True, exact=True, quality=75, method=4)
    same = np.array_equal(np.asarray(im), np.asarray(Image.open(tmp).convert("RGBA")))
    if same and tmp.stat().st_size < len(b):
        tmp.replace(out)
        return out
    tmp.unlink()
    skip.touch()
    return None


def pack(paths, dist, jobs=2):
    """Write the assets into dist/a/. Returns ({repo path: delivered path}, report)."""
    with ThreadPoolExecutor(jobs) as ex:
        ready = dict(zip(paths, ex.map(lambda p: webp(ROOT / p) or ROOT / p if p.endswith(".png") else ROOT / p, paths)))
    (dist / "a").mkdir(parents=True, exist_ok=True)
    out, before, after, files = {}, 0, 0, set()
    for p, f in ready.items():
        b = f.read_bytes()
        name = f"a/{hashlib.sha256(b).hexdigest()[:20]}{f.suffix}"
        before += (ROOT / p).stat().st_size
        if name not in files:
            files.add(name)
            after += len(b)
            shutil.copyfile(f, dist / name)
        out[p] = name
    (dist / "_headers").write_text(HEADERS)
    conv = sum(p.endswith(".png") and out[p].endswith(".webp") for p in paths)
    return out, {"source_bytes": before, "delivered_bytes": after, "assets": len(paths), "files": len(files), "png_to_lossless_webp": conv}


def gzip_page(page, dist):
    (dist / "index.html.gz").write_bytes(gzip.compress(page.encode("utf-8"), 9, mtime=0))
    return (dist / "index.html.gz").stat().st_size
