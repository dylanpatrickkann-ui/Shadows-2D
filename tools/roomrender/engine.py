"""Engine data for the room renderer, read from the repository (no browser, no build step).

Masters come from the same files tools/build_prototype.py injects (tools/proto_map.py); engine constants
are parsed from engine/prototype/index.code.html, and which artwork is registered comes from tools/registry.py (art/registry.json,
content/level_registry.json), so the renderer follows the engine instead of keeping its own copies.
"""
import json
import re
import sys
from pathlib import Path

from . import jslit
from .canvas import Picture

ROOT = Path(__file__).resolve().parents[2]
CODE = ROOT / 'engine' / 'prototype' / 'index.code.html'
sys.path.insert(0, str(ROOT / 'tools'))
import registry  # noqa: E402
from proto_map import MAP  # noqa: E402


class EngineChanged(Exception):
    """The engine code no longer matches what this renderer reads; update tools/roomrender."""


def _need(m, what):
    if not m:
        raise EngineChanged('could not find %s in engine/prototype/index.code.html' % what)
    return m


class Engine:
    def __init__(self, root=ROOT):
        self.root = Path(root)
        self.code = (self.root / 'engine/prototype/index.code.html').read_text(encoding='utf-8')
        c = self.code
        m = _need(re.search(r'const W=(\d+),H=(\d+),FT=(\d+),D=(\d+);', c), 'W/H/FT/D')
        self.W, self.H, self.FT, self.D = (int(x) for x in m.groups())
        m = _need(re.search(r'const K=D/(\d+),FY0=(\d+)', c), 'K/FY0')
        self.K = self.D / int(m.group(1))
        self.FY0 = int(m.group(2))
        self.reg = registry.art(self.root)
        self.levels_reg = json.loads((self.root / 'content/level_registry.json').read_text(encoding='utf-8'))
        self.PROPR = self.reg['prop_board']['cells']
        self.CHARMAP = self.reg['npc_cells']
        self.NPCGEST = self.reg['npc_gestures']
        self.ROOMSTYLE = self.levels_reg['room_styles']
        self.DAYFLOOR = jslit.const(c, 'DAYFLOOR')
        self.BK = jslit.const(c, 'BK')
        self.PAL = jslit.const(c, 'PAL')
        self.LEVEL_BY_ID = {i: registry.level_key(i, self.root) for i in registry.level_files(self.root)}
        self.CAM_HEADROOM = int(_need(re.search(r'const CAM_HEADROOM=(\d+)', c), 'CAM_HEADROOM').group(1))
        self.LSCALE = int(_need(re.search(r"(?:const|let) LSCALE=(?:LFX\.q==='high'\?)?(\d+)", c), 'LSCALE').group(1))
        self.INTERIOR_KINDS = set(re.findall(r'^\s+(\w+)\(R\)\{', c[c.index('const INTERIOR={'):c.index('function drawLamp')], re.M))
        # masters
        self.META = self.master('META')
        self.PROPMAP = self.master('PROPMAP')
        self.HENV = self.master('HENV')
        for name, J in registry.kit_data(self.root, self.reg).items():       # a later kit wins, as in the engine
            if name != 'haven_env':
                for k in ('frames', 'types', 'facades', 'floors'):
                    self.HENV.setdefault(k, {}).update(J.get(k) or {})
        self.PERC = self.master('PERC')
        # environment atlas images, in registry order (frame "im" indexes this list)
        self.ENV_FILES = [q['image'].split('#')[0] for q in self.reg['kits']]
        self.PROPS_FILE = self.reg['prop_board']['image']
        _drn = re.search(r"const DRN='@asset:([^']+)'", c)   # legacy drone strip (retired 2026-12-04; enemies are not rendered here)
        self.DRONE_FILE = _drn.group(1) if _drn else None
        # Mirror loadAtlas: crop at native density and expose logical anchors to scenes.
        for meta in self.META.values():
            density = meta.get('res', 1)
            if density > 1:
                meta['acell'] = meta['cell']
                if 'cw' in meta:                      # rectangular cells (tools/build_board_atlas.py)
                    meta['acw'] = meta['cw']
                    meta['cw'] = meta['cw'] / density
                for field in ('cell', 'ax', 'ay'):
                    meta[field] = meta[field] / density if isinstance(meta[field], float) or meta[field] % density else meta[field] // density
        self.atlases = self._atlases()
        self._pics = {}
        self.missing = []

    # ---------- masters ----------
    def master(self, name):
        kind, rel, *opt = MAP[name]
        p = self.root / rel
        if kind == 'file':
            return json.loads(p.read_text(encoding='utf-8'))
        suffix = opt[0] if opt else 'dialogue'
        return {d['id']: d for d in (json.loads(f.read_text(encoding='utf-8'))
                                     for f in sorted(p.glob('*.%s.json' % suffix)) if not f.name.startswith('_'))}

    def level_constant(self, level_path):
        """Engine constant (e.g. 'L2') whose master is this level file, or None."""
        try:
            rel = Path(level_path).resolve().relative_to(self.root).as_posix()
        except ValueError:
            return None
        for name, (kind, path, *_) in MAP.items():
            if kind == 'file' and path == rel:
                return name
        return None

    def level_style(self, const_name):
        """The {style:{room:{...}}} options the engine passes to buildLevel for this level (content/level_registry.json)."""
        if not const_name:
            return {}
        level = self.master(const_name)
        return self.levels_reg['levels'].get(level.get('id'), {}).get('style', {})

    # ---------- atlases (engine loadAtlas sites) ----------
    def _atlases(self):
        """name -> {'file', 'meta'} for every character atlas the engine loads; keys mirror SPR/NS/NSH/EVX/CHK."""
        M, R, out = self.META, self.reg, {}
        for q in R['sheets']:
            A = q.get('grid') or M.get(q['sheet'])
            if not A:
                continue
            for a in q.get('as', []):
                kind, k = a.split('.')
                out[kind if kind in ('NS', 'CHK') else kind + ':' + k] = {'file': q['image'], 'meta': A}
            if q['sheet'] == 'evan_attacks':
                out['EVX'] = {'file': q['image'], 'meta': A}
            # A sheet with an "illustrated" second atlas (loadSharedAtlas): the engine cuts the frames named there from it. Ambient actors
            # use base frames only; actors with illustrated frames (Evan's scene actors) are left out rather than drawn from the wrong sheet.
            illustrated = set((A.get('illustrated') or {}).get('names') or []) if q.get('illustrated') else set()
            for ch, spec in (A['chars'].items() if q.get('cast') else ()):
                if illustrated & {fr for seq in (spec.get('anims') or {}).values() for fr in seq}:
                    continue
                M[ch] = dict(spec, cell=A['cell'], ax=A['ax'], ay=A['ay'])
                out['NSH:' + ch] = {'file': q['image'], 'meta': A}
        # a hero as a story character plays the hero's own frames
        for k, q in R['companions'].items():
            A = out['SPR:' + q['hero']]['meta']
            base = (M.get(q.get('extends')) or {}).get('chars', {}).get(k, {})
            M[k] = dict(base, cell=A['cell'], ax=A['ax'], ay=A['ay'], anims=q['anims'], fps=q['fps'])
            out['NSH:' + k] = out['SPR:' + q['hero']]
        # casts that stream with their rooms: every actor's entry is the shared sheet
        for k, f in R['casts'].items():
            A = M[k]
            for ch, spec in A['chars'].items():
                M[ch] = dict(spec, cell=A['cell'], cw=A.get('cw', A['cell']), ax=A['ax'], ay=A['ay'])
                out['NSH:' + ch] = {'file': f, 'meta': A}
        # sheets loaded late (outfits, scene actions, illustrated replacements)
        for k, q in R['late_sheets'].items():
            if q['into'] == 'NSH' and q.get('replaces'):
                out['NSH:' + q['replaces']] = {'file': q['src'], 'meta': M[q['meta']]}
                M[q['replaces']] = M[q['meta']]
            elif not q.get('merge'):
                out['SPR:' + k] = {'file': q['src'], 'meta': M[q['meta']]}
        return out

    # ---------- images ----------
    def picture(self, rel):
        if rel not in self._pics:
            p = self.root / rel
            if not p.is_file():
                self._pics[rel] = None
                self.missing.append(rel)
            else:
                self._pics[rel] = Picture.open(p)
        return self._pics[rel]

    def frame(self, atlas_key, name, mirror=False):
        """One atlas cell as a picture (like loadAtlas's per-frame canvases); None if the atlas/frame is absent."""
        A = self.atlases.get(atlas_key)
        if not A or name not in A['meta']['names']:
            return None
        key = (atlas_key, name, mirror)
        if key not in self._pics:
            pic = self.picture(A['file'])
            if pic is None:
                self._pics[key] = None
            else:
                m = A['meta']
                i = m['names'].index(name)
                r, k = divmod(i, m['cols'])
                cell = m.get('acell', m['cell'])
                cw = m.get('acw', m.get('cw', cell))   # rectangular cells (tools/build_board_atlas.py)
                frame = pic.crop(k * cw, r * cell, cw, cell, mirror)
                frame.res = m.get('res', 1)
                self._pics[key] = frame
        return self._pics[key]

    def has_frame(self, atlas_key, name):
        A = self.atlases.get(atlas_key)
        return bool(A) and name in A['meta']['names']

    def env_image(self, im_index):
        return self.picture(self.ENV_FILES[im_index or 0])
