#!/usr/bin/env python3
"""Check that regenerated art matches the committed art.

PNGs are compared by decoded RGBA pixels (size, mode and every pixel), not by bytes: a different
Pillow/zlib build re-encodes identical pixels into different PNG bytes, which is not a change to the
art. Any other file (e.g. atlas_meta.json) is compared byte for byte, as `git diff --exit-code` did.

    python tools/check_art_unchanged.py art/atlases/prototype/evan_diner_atlas.png art/atlases/prototype/atlas_meta.json

Exit 0 when every path matches HEAD (or --ref), 1 otherwise. Never writes anything.
"""
import argparse
import io
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def committed(path, ref):
    r = subprocess.run(['git', 'show', f'{ref}:{path}'], cwd=ROOT, capture_output=True)
    return r.stdout if r.returncode == 0 else None


def png_pixels(data):
    from PIL import Image
    im = Image.open(io.BytesIO(data))
    im.load()
    return im.size, im.convert('RGBA').tobytes()


def compare(path, ref):
    old = committed(path, ref)
    p = ROOT / path
    if old is None:
        return f'{path}: not in {ref}'
    if not p.exists():
        return f'{path}: missing from the working tree'
    new = p.read_bytes()
    if new == old:
        return None
    if path.lower().endswith('.png'):
        (s0, px0), (s1, px1) = png_pixels(old), png_pixels(new)
        if s0 != s1:
            return f'{path}: size {s0} -> {s1}'
        if px0 != px1:
            n = sum(1 for i in range(0, len(px0), 4) if px0[i:i + 4] != px1[i:i + 4])
            return f'{path}: {n} pixel(s) differ'
        return None  # same pixels, different encoding
    return f'{path}: content differs'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('paths', nargs='+')
    ap.add_argument('--ref', default='HEAD')
    a = ap.parse_args(argv)
    bad = [m for m in (compare(x, a.ref) for x in a.paths) if m]
    for m in bad:
        print('CHANGED', m)
    if not bad:
        print(f'OK: {len(a.paths)} file(s) match {a.ref} (PNG compared by pixels)')
    return 1 if bad else 0


if __name__ == '__main__':
    sys.exit(main())
