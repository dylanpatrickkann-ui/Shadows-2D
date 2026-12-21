"""Engine data for the room renderer, read from the repository (no browser, no build step).

Masters come from the same files tools/build_prototype.py injects (tools/proto_map.py); engine constants
(PROPR, CHARMAP, ROOMSTYLE, per-level room styles, image wiring) are parsed from engine/prototype/index.code.html,
so the renderer follows the engine instead of keeping its own copies.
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
        self.PROPR = jslit.const(c, 'PROPR')
        self.CHARMAP = jslit.const(c, 'CHARMAP')
        self.NPCGEST = jslit.const(c, 'NPCGEST')
        self.ROOMSTYLE = jslit.const(c, 'ROOMSTYLE')
        self.DAYFLOOR = jslit.const(c, 'DAYFLOOR')
        self.BK = jslit.const(c, 'BK')
        self.PAL = jslit.const(c, 'PAL')
        self.LEVEL_BY_ID = jslit.const(c, 'LEVEL_BY_ID')
        self.CAM_HEADROOM = int(_need(re.search(r'const CAM_HEADROOM=(\d+)', c), 'CAM_HEADROOM').group(1))
        self.LSCALE = int(_need(re.search(r"(?:const|let) LSCALE=(?:LFX\.q==='high'\?)?(\d+)", c), 'LSCALE').group(1))
        self.INTERIOR_KINDS = set(re.findall(r'^\s+(\w+)\(R\)\{', c[c.index('const INTERIOR={'):c.index('function drawLamp')], re.M))
        # masters
        self.META = self.master('META')
        self.PROPMAP = self.master('PROPMAP')
        self.HENV = self.master('HENV')
        hkit = self.master('HKIT')
        for k in ('frames', 'types', 'facades', 'floors'):
            self.HENV.setdefault(k, {}).update(hkit.get(k, {}))
        merged = re.findall(r'Object\.assign\(HENV\.frames,(\w+)\.frames', c)
        _need(merged, 'Object.assign(HENV.frames, ...) atlas merges')
        # 2026-12-04 kits merged in a loop: for(const J of[HSKP,HSKK,...])Object.assign(HENV.frames,J.frames||{})
        for grp in re.findall(r'for\(const J of\[([\w,]+)\]\)Object\.assign\(HENV\.frames,J\.frames', c):
            merged += grp.split(',')
        merged = [m for m in merged if m != 'J']   # the loop variable itself
        for name in merged:
            self.HENV['frames'].update(self.master(name).get('frames', {}))
        self.PERC = self.master('PERC')
        # environment atlas images, in ENVIMG order (frame "im" indexes this list)
        # images come from the engine's asset manager (AM.img, design/rules/asset-loading.md)
        srcs = dict(re.findall(r"const (\w+)=AM\.img\('@asset:([^']+)'\)", c))
        order = _need(re.search(r'const ENVIMG=\(\)=>\[([^\]]+)\]', c), 'ENVIMG').group(1).split(',')
        # kits registered in KITS_12 (im 12+), in push order: inline {...im.src=...;KITS_12.push} and the [k, src] loop
        kits12 = re.findall(r"const im=AM\.img\('@asset:([^']+)','level'\);KITS_12\.push", c)
        for grp in re.findall(r"for\(const\[k,src\]of\[(.*?)\]\)\{const im=AM\.img\(src,'level'\);KITS_12\.push", c, re.S):
            kits12 += re.findall(r"'@asset:([^']+)'", grp)
        self.ENV_FILES = [srcs[n.strip()] for n in order if not n.strip().startswith('...')] + kits12
        self.PROPS_FILE = srcs['PIM']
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
        """The {style:{room:{...}}} options the engine passes to buildLevel for this level."""
        if not const_name:
            return {}
        m = re.search(r'buildLevel\(' + re.escape(const_name) + r'([,)])', self.code)
        if not m:
            return {}
        if m.group(1) == ')':
            return {}
        start = m.end()
        while self.code[start] != '{':
            start += 1
        return jslit.parse(jslit.balanced(self.code, start)).get('style', {})

    # ---------- atlases (engine loadAtlas sites) ----------
    def _atlases(self):
        """name -> {'file', 'meta'} for every character atlas the engine loads; keys mirror SPR/NS/NSH/EVX/CHK."""
        c, M = self.code, self.META
        out = {}
        spr = _need(re.search(r'const SPR=\{(.*?)\},NS=loadAtlas\(META\.(\w+),', c), 'SPR')
        for k, mk, f in re.findall(r"(\w+):loadAtlas\(META\.(\w+),'@asset:([^']+)'\)", spr.group(1)):
            out['SPR:' + k] = {'file': f, 'meta': M[mk]}
        # The normal game selects the second Evan atlas in its optional 2x comparison.
        evan_default = re.search(r"evan:EVAN_2X\?loadAtlas\([^)]*\):loadAtlas\(META\.(\w+),'@asset:([^']+)'\)", spr.group(1))
        if evan_default:
            meta, path = evan_default.groups()
            out['SPR:evan'] = {'file': path, 'meta': M[meta]}
        out['NS'] = {'file': re.search(r",NS=loadAtlas\(META\.\w+,'@asset:([^']+)'\)", c).group(1), 'meta': M[spr.group(2)]}
        for k, f in re.findall(r"if\(META\.(\w+)\)SPR\.\1=loadAtlas\(META\.\1,'@asset:([^']+)'\)", c):
            if k in M:
                out['SPR:' + k] = {'file': f, 'meta': M[k]}
        nsh = _need(re.search(r"const NSH=\{(\w+):loadAtlas\(META\.(\w+),'@asset:([^']+)'\)\}", c), 'NSH')
        out['NSH:' + nsh.group(1)] = {'file': nsh.group(3), 'meta': M[nsh.group(2)]}
        for k, f in re.findall(r"if\(META\.(\w+)\)NSH\.\1=loadAtlas\(META\.\1,'@asset:([^']+)'\)", c):
            if k in M:
                out['NSH:' + k] = {'file': f, 'meta': M[k]}
        for k, f in re.findall(r"if\(META\.(\w+)\)\{const A=META\.\1,SS=loadAtlas\(A,'@asset:([^']+)'\);for\(const c in A\.chars\)", c):
            if k not in M:
                continue
            A = M[k]
            for ch, spec in A['chars'].items():
                self.META[ch] = dict(spec, cell=A['cell'], ax=A['ax'], ay=A['ay'])
                out['NSH:' + ch] = {'file': f, 'meta': A}
        # Same cast format loaded with loadSharedAtlas(A, base, illustrated) (level5_cast, hospital_escape_cast): the
        # engine cuts the frames named in A.illustrated.names from the second atlas and everything else from the base.
        # Ambient actors (commuters, staff, ...) use base frames only; actors with illustrated frames (Evan's scene
        # actors) are not mirrored here, as before, rather than drawn from the wrong sheet.
        for k, f in re.findall(r"if\(META\.(\w+)\)\{const A=META\.\1,SS=loadSharedAtlas\(A,'@asset:([^']+)','@asset:[^']+'\);for\(const c in A\.chars\)", c):
            if k not in M:
                continue
            A = M[k]
            illustrated = set((A.get('illustrated') or {}).get('names') or [])
            for ch, spec in A['chars'].items():
                frames = {fr for seq in (spec.get('anims') or {}).values() for fr in seq}
                if frames & illustrated:
                    continue
                self.META[ch] = dict(spec, cell=A['cell'], ax=A['ax'], ay=A['ay'])
                out['NSH:' + ch] = {'file': f, 'meta': A}
        for name in ('EVX', 'CHK'):
            m = re.search(r'const ' + name + r"=loadAtlas\(META\.(\w+),'@asset:([^']+)'\)", c)
            if m:                                  # atlas_meta entry (EVX: evan_attacks)
                out[name] = {'file': m.group(2), 'meta': M[m.group(1)]}
                continue
            m = _need(re.search(r'const ' + name + r"=loadAtlas\((\{.*?\}),'@asset:([^']+)'\)", c), name)
            out[name] = {'file': m.group(2), 'meta': jslit.parse(m.group(1))}
        # Level 5 companion Alex plays the hero hoodie frames (engine: NSH.alex_companion=SPR.alex)
        if 'SPR:alex' in out and 'alex_companion' in (M.get('level5_cast') or {}).get('chars', {}) and M['alex'].get('anims'):
            A = M['alex']
            self.META['alex_companion'] = dict(M['level5_cast']['chars']['alex_companion'], cell=A['cell'], ax=A['ax'], ay=A['ay'],
                                               anims=dict(idle=A['anims']['idle'], walk=A['anims']['walk'], talk=['talk0'], interact=['interact']),
                                               fps=dict(idle=5, walk=10, talk=1))
            out['NSH:alex_companion'] = out['SPR:alex']
        if 'SPR:rose' in out and 'NSH.rose=SPR.rose' in c:
            out['NSH:rose'] = out['SPR:rose']
        # Evan as an NPC plays his hero frames (engine: NSH.evan_companion=SPR.evan)
        if 'SPR:evan' in out and 'NSH.evan_companion=SPR.evan' in c:
            A = out['SPR:evan']['meta']
            self.META['evan_companion'] = dict(cell=A['cell'], ax=A['ax'], ay=A['ay'], fps=dict(idle=5, walk=10, talk=6),
                                               anims=dict(idle=['idle%d' % i for i in range(7)], walk=['walk%d' % i for i in range(8)], talk=['talk%d' % i for i in range(6)]))
            out['NSH:evan_companion'] = out['SPR:evan']
        # Cast atlases loaded per level (LAZY_CASTS, tools/build_board_atlas.py): every actor's NSH entry is the shared sheet
        casts = re.search(r'const LAZY_CASTS=\{(.*?)\};', c, re.S)
        for k, f in re.findall(r"(\w+):'@asset:([^']+)'", casts.group(1) if casts else ''):
            if k not in M:
                continue
            A = M[k]
            for ch, spec in A['chars'].items():
                self.META[ch] = dict(spec, cell=A['cell'], cw=A.get('cw', A['cell']), ax=A['ax'], ay=A['ay'])
                out['NSH:' + ch] = {'file': f, 'meta': A}
        # Lazily loaded sheets (LAZY_SHEETS: Alex's outfits, scene actions and illustrated NPC replacements)
        lazy = re.search(r'const LAZY_SHEETS=\{(.*?)\};', c, re.S)
        for k, mk, f, rest in re.findall(r"(\w+):\{meta:'(\w+)',src:'@asset:([^']+)',([^}]*)\}", lazy.group(1) if lazy else ''):
            if mk not in M:
                continue
            into = re.search(r"into:'(\w+)'", rest).group(1)
            merge = re.search(r"merge:'(\w+)'", rest)
            repl = re.search(r"replaces:'(\w+)'", rest)
            if into == 'NSH' and repl:
                out['NSH:' + repl.group(1)] = {'file': f, 'meta': M[mk]}
                self.META[repl.group(1)] = M[mk]
            elif not merge:
                out['SPR:' + k] = {'file': f, 'meta': M[mk]}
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
