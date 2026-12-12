#!/usr/bin/env python3
"""Imperial EDK scale validation sheet (offline, real atlases): Evan's live standing frame beside representative small,
medium and large props, plus seated/prone character frames placed on the furniture anchors from the kit metadata.

    python tools/imperial_scale_check.py [--atlases DIR] [--out design/levels/imperial_edk/scale_check.jpg] [--zoom 3]

Everything is drawn at logical size x zoom (one uniform scale, aspect preserved), feet/bottoms on one ground line, as the
engine draws kit props (bottom-centre at pos). The in-engine counterpart is room `imp_scale` in test_imperial.
"""
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
A = sys.argv[1:]
ATL = Path(A[A.index('--atlases') + 1]) if '--atlases' in A else ROOT / 'art/atlases/prototype'
OUT = Path(A[A.index('--out') + 1]) if '--out' in A else ROOT / 'design/levels/imperial_edk/scale_check.jpg'
Z = float(A[A.index('--zoom') + 1]) if '--zoom' in A else 3.0
META = json.loads((ROOT / 'art/atlases/prototype/atlas_meta.json').read_text())
FR = {}
for p in sorted(ATL.glob('imp_*_kit.json')):
    K = json.loads(p.read_text())
    for n, f in K['frames'].items():
        FR[n] = (f, ATL / K['atlas'])
_img = {}


def img(path):
    if path not in _img:
        _img[path] = Image.open(path).convert('RGBA')
    return _img[path]


def kit(n):
    f, p = FR[n]
    w, h = round(f['w'] * f['res']), round(f['h'] * f['res'])
    c = img(p).crop((f['x'], f['y'], f['x'] + w, f['y'] + h))
    return c.resize((max(1, round(f['w'] * Z)), max(1, round(f['h'] * Z))), Image.LANCZOS), f


def cast(meta_id, name, char=None):
    """A character frame at logical scale; returns (image, anchor x, anchor y) in zoomed px (feet/hip anchor)."""
    M = META[meta_id]
    if isinstance(M.get('illustrated'), dict) and name in M['illustrated'].get('names', []):
        M = M['illustrated']          # the illustrated (live) version of a legacy cast
    res = M.get('res', 1)
    i = M['names'].index(name) if 'names' in M else int(name)
    cw, ch = M.get('cw', M['cell']), M['cell']
    col, row = i % M['cols'], i // M['cols']
    src = ROOT / 'art/atlases/prototype' / M['src']
    c = img(src).crop((col * cw, row * ch, col * cw + cw, row * ch + ch))
    s = Z / res
    return c.resize((round(cw * s), round(ch * s)), Image.LANCZOS), M['ax'] * s, M['ay'] * s


def bbox_alpha(im):
    return im.getchannel('A').point(lambda v: 255 if v > 40 else 0).getbbox()


def main():
    lineup = ['imp_drink_ceramic_cup', 'imp_drink_wine_bottle', 'imp_cook_jug_and_cup', 'imp_store_barrel_closed', 'imp_store_crate_closed',
              'imp_furn_round_stool', 'imp_furn_wooden_chair', 'imp_furn_rustic_table', 'imp_light_torch_post', 'imp_store_sack_tied',
              'imp_tent_small_wedge', 'imp_tent_family_wall', 'imp_tent_round_pavilion', 'imp_vehicle_covered_refugee_wagon',
              'imp_fort_palisade_straight', 'imp_fort_palisade_gate_closed', 'imp_fort_watchtower', 'imp_banner_infantry_standard',
              'imp_shelter_plank_cabin']
    ev, eax, eay = cast('evan', '0') if 'names' not in META['evan'] else cast('evan', META['evan']['names'][0])
    items = [('Evan (live, 68 px)', ev, eax, eay)]
    for n in lineup:
        if n not in FR:
            print('missing', n)
            continue
        im, f = kit(n)
        items.append((n[4:], im, im.width / 2, im.height))
    gap = int(10 * Z)
    W = sum(it[1].width for it in items) + gap * (len(items) + 1)
    ground = int(260 * Z)
    H = ground + int(40 * Z)
    sheet = Image.new('RGBA', (W, H + int(200 * Z)), (214, 208, 196, 255))
    d = ImageDraw.Draw(sheet)
    x = gap
    for label, im, ax, ay in items:
        sheet.alpha_composite(im, (int(x), int(ground - ay)))
        if label.startswith('Evan'):
            evx = x
        d.text((x, ground + 6), label[:22], fill=(30, 30, 30))
        x += im.width + gap
    d.line((0, ground, W, ground), fill=(90, 80, 70), width=2)
    for m in (1, 2, 3, 4, 5):                      # metre ticks at 38.86 px/m
        y = ground - m * 68 / 1.75 * Z
        d.line((0, y, int(14 * Z), y), fill=(120, 40, 40), width=2)
        d.text((int(16 * Z), y - 6), f'{m} m', fill=(120, 40, 40))
    # anchor tests: seated and prone character frames on the furniture anchors (second row)
    g2 = H + int(150 * Z)
    x = gap
    tests = [('imp_furn_long_bench', 'seat_1', ('study_hero_scene_cast', 'evan_scene_b__lounge_seat')),
             ('imp_furn_wooden_chair', 'seat_0', ('study_hero_scene_cast', 'evan_scene_b__lounge_seat')),
             ('imp_furn_slatted_bench', 'seat_1', ('study_hero_scene_cast', 'evan_scene_b__lounge_seat')),
             ('imp_bed_folding_cot', 'hip', ('level5_cast', 'evan_scene__floor1')),
             ('imp_med_imperial_cot', 'hip', ('level5_cast', 'evan_scene__floor1')),
             ('imp_med_treatment_table', 'hip', ('level5_cast', 'evan_scene__floor1')),
             ('imp_med_stretcher', 'hip', ('level5_cast', 'evan_scene__floor1'))]
    for n, an, (mid, fname) in tests:
        if n not in FR:
            print('missing', n)
            continue
        im, f = kit(n)
        sheet.alpha_composite(im, (int(x), int(g2 - im.height)))
        a = (f.get('anchors') or {}).get(an)
        try:
            c, cax, cay = cast(mid, fname)
        except (KeyError, ValueError) as e:
            print('no frame', mid, fname, e)
            c = None
        if a and c:
            bb = bbox_alpha(c)
            px, py = x + a[0] * Z, g2 - im.height + a[1] * Z
            if an == 'hip':          # prone frame: body centre on the hip anchor, underside on the mattress line
                ox, oy = px - (bb[0] + bb[2]) / 2, py - bb[3] + (bb[3] - bb[1]) * .25
            else:                    # seated frame: its feet anchor sits at the furniture's feet line, pelvis near the seat
                ox, oy = px - cax, g2 - cay
            sheet.alpha_composite(c, (int(ox), int(oy)))
            d.ellipse((px - 4, py - 4, px + 4, py + 4), outline=(0, 160, 200), width=2)
        d.text((x, g2 + 6), f'{n[4:]} [{an}]', fill=(30, 30, 30))
        x += im.width + gap * 3
    d.line((0, g2, W, g2), fill=(90, 80, 70), width=2)
    sheet.convert('RGB').save(OUT, quality=85) if OUT.suffix == '.jpg' else sheet.convert('RGB').save(OUT)
    print(OUT, sheet.size)


if __name__ == '__main__':
    main()
