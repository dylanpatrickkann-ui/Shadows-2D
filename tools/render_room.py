#!/usr/bin/env python3
"""Render a whole room to PNG from the level JSON and artwork, with Python + Pillow (no browser).

    python tools/render_room.py <level> <room> [-o out.png] [--spawn NAME] [--time SECONDS]
                                [--seated] [--flag NAME ...] [--no-hero] [--guides] [--strict]

The image covers the entire room, left edge to right edge, at the game's own scale: rooms with a camera object
are their camera bounds at the room's zoom; other rooms are the room width x 544 px at zoom 1. Camera position
never crops the output. Default is a clean art-review image: no HUD, prompts, name tags, dialogue box or guides.
NPCs stand at their authored positions and the player at the arrival spawn (or --spawn), in a fixed idle frame
(--time, default 0).

stdout: the output path. stderr: one line per unsupported feature or missing asset ("UNSUPPORTED ..."), and
notes about how the still differs from play ("NOTE ..."). --strict exits 3 when anything is unsupported or missing.
See tools/RENDER_ROOM.md. The Chromium renderer is still available as tools/render_room_browser.py.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

from roomrender.engine import Engine  # noqa: E402
from roomrender.scene import Renderer  # noqa: E402
from roomrender.guides import draw_guides  # noqa: E402


def level_path(level):
    p = Path(level)
    if p.is_file():
        return p
    p = ROOT / 'content' / 'levels' / level / (level + '.level.json')
    if not p.is_file():
        levels = sorted(q.parent.name for q in (ROOT / 'content/levels').glob('*/*.level.json') if not q.parent.name.startswith('_'))
        raise SystemExit('Render failed: unknown level %r; available: %s' % (level, ', '.join(levels)))
    return p


def render(level, room, output=None, *, spawn=None, time=0.0, seated=False, flags=(), hero=True, guides=False):
    """Render one room. Returns (output_path, renderer) — renderer.reports / renderer.notes list issues."""
    path = level_path(level)
    doc = json.loads(path.read_text(encoding='utf-8'))
    engine = Engine(ROOT)
    r = Renderer(engine, doc, path, flags={f: 1 for f in flags}, time=time, seat=seated, hero=hero)
    r.setup(room, spawn)
    canvas = r.draw()
    for rel in engine.missing:
        r.reports.append('room %s: missing image file %s' % (room, rel))
    img = canvas.to_image()
    if guides:
        img = draw_guides(img, r)
    out = Path(output) if output else ROOT / 'build' / 'room_renders' / ('%s_%s.png' % (path.stem.replace('.level', ''), room.replace(',', '_')))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert('RGB').save(out, optimize=True)
    return out, r


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('level', help='Level id (folder under content/levels) or path to a .level.json')
    p.add_argument('room', help="Room id, e.g. outskirts or '0,0'")
    p.add_argument('-o', '--output', type=Path, help='PNG path (default build/room_renders/<level>_<room>.png)')
    p.add_argument('--spawn', help='Place the player at this spawn (default: arrival, else the level start spawn, else the first)')
    p.add_argument('--time', type=float, default=0, help='Animation time in seconds for idle frames (default 0)')
    p.add_argument('--seated', action='store_true',
                   help="Show the room's hero_seating state (e.g. Evan in Chuck's booth), as during its dialogue")
    p.add_argument('--flag', action='append', default=[], help='Set a story flag before rendering (repeatable)')
    p.add_argument('--no-hero', action='store_true', help='Leave the player out')
    p.add_argument('--guides', action='store_true', help='Overlay floor band, colliders, exits, triggers, spawns and lights')
    p.add_argument('--strict', action='store_true', help='Exit 3 if any feature is unsupported or any asset is missing')
    a = p.parse_args()
    try:
        out, r = render(a.level, a.room, a.output, spawn=a.spawn, time=a.time, seated=a.seated, flags=a.flag,
                        hero=not a.no_hero, guides=a.guides)
    except (ValueError, KeyError, OSError) as e:
        p.exit(1, 'Render failed: %s\n' % e)
    for msg in r.reports:
        print('UNSUPPORTED ' + msg, file=sys.stderr)
    for msg in r.notes:
        print('NOTE ' + msg, file=sys.stderr)
    print(out.resolve())
    if a.strict and r.reports:
        sys.exit(3)


if __name__ == '__main__':
    main()
