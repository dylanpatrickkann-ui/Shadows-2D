"""Optional placement guides (render_room.py --guides), after the room editor overlay (tools/room_editor/bridge.js).

Floor band, colliders/footprints, exits, triggers, spawns, prop/NPC anchors and light radii, in the editor's colours.
"""
from PIL import Image, ImageDraw

from .canvas import get_font

COLORS = {'prop': '#72d9ff', 'npc': '#b99cff', 'spawn': '#8cff9e', 'collider': '#ff6b6b', 'trigger': '#ffcf5a',
          'exit': '#5af0ff', 'light': '#ffe9a8', 'footprint': '#ff9a4d', 'floor': '#65ed9e'}


def draw_guides(img, r):
    R = r.room
    src = R.src
    base = img.convert('RGBA')
    over = Image.new('RGBA', base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(over)
    font = get_font('11px monospace')

    def scr(x, y):
        return r.w2s(r.jx(x), r.FT + r.jz(y))

    def box(rect, color, fill=False, width=1):
        (x0, y0), (x1, y1) = scr(rect['x'], rect['y']), scr(rect['x'] + rect['w'], rect['y'] + rect['h'])
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        if fill:
            c = color.lstrip('#')
            d.rectangle([x0, y0, x1, y1], fill=tuple(int(c[i:i + 2], 16) for i in (0, 2, 4)) + (31,))
        d.rectangle([x0, y0, x1, y1], outline=color, width=width)
        return x0, y0

    def cross(x, y, color, label):
        sx, sy = scr(x, y)
        d.line([sx - 6, sy, sx + 6, sy], fill=color)
        d.line([sx, sy - 6, sx, sy + 6], fill=color)
        d.text((sx + 8, sy - 18), label, fill=color, font=font)

    if src.get('floor'):
        f = src['floor']
        box({'x': 0, 'y': f['top'], 'w': src['size']['w'], 'h': f['bottom'] - f['top']}, COLORS['floor'])
    for c in src.get('colliders') or []:
        box({'x': c['x'], 'y': c['y'], 'w': c['w'], 'h': c['d']}, COLORS['collider'], fill=True)
    for pr in src.get('props') or []:
        if pr.get('footprint'):
            box(pr['footprint'], COLORS['footprint'])
        if not pr.get('on_top'):
            cross(pr['pos']['x'], pr['pos']['y'], COLORS['prop'], pr.get('id') or pr.get('label') or pr.get('sprite', 'prop'))
    for e in src.get('exits') or []:
        if e.get('area'):
            x0, y0 = box(e['area'], COLORS['exit'])
            d.text((x0 + 3, y0 + 2), e.get('id', 'exit'), fill=COLORS['exit'], font=font)
    for t in src.get('triggers') or []:
        if t.get('area'):
            x0, y0 = box(t['area'], COLORS['trigger'], fill=True)
            d.text((x0 + 3, y0 + 2), t.get('id', 'trigger'), fill=COLORS['trigger'], font=font)
    for n in src.get('npcs') or []:
        cross(n['pos']['x'], n['pos']['y'], COLORS['npc'], n.get('id') or n.get('character') or 'npc')
    for k, s in (src.get('spawns') or {}).items():
        cross(s['x'], s['y'], COLORS['spawn'], k)
    lc = src.get('lighting')
    if isinstance(lc, dict):
        for L in R.lightCfg.sources if R.lightCfg else []:
            sx, sy = r.w2s(L.x, r.sy(L.z, L.h))
            rad = L.r * r.V.zoom
            d.ellipse([sx - rad, sy - rad * L.aspect, sx + rad, sy + rad * L.aspect], outline=COLORS['light'])
            d.text((sx + 8, sy - 18), str(L.id or 'light'), fill=COLORS['light'], font=font)
    return Image.alpha_composite(base, over)
