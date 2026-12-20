"""Python port of the engine's room composition (buildLevel + draw), rendered with roomrender.canvas.

Mirrors engine/prototype/index.code.html function by function (names kept: buildLevel, addProp, hEnvBg, hBuilding,
kitBg, drawProp, drawNpc, drawHero, applyLighting ...). Differences are deliberate and limited to full-room output:
  * one frame covers the whole room: camera rooms show their bounds at the room zoom, legacy rooms are room width x H
  * parallax sky layers are drawn as at camera x=0 and extended to the room width (a still has no single camera)
  * no HUD, prompts, name tags, bubbles, dialogue box, menus, perception/Sanity overlays or editor guides
Anything the port cannot draw, or any missing art, is reported through Renderer.report (room, object, feature).
"""
import json
import math

from .canvas import Canvas, Gradient, Unsupported

PI = math.pi


def jround(x):
    """JavaScript Math.round."""
    return math.floor(x + 0.5)


def rnd(seed):
    s = [seed]

    def f():
        s[0] = (s[0] * 16807) % 2147483647
        return s[0] / 2147483647
    return f


def hex_rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


class O(dict):
    """dict with attribute access (engine objects)."""
    __getattr__ = dict.get

    def __setattr__(self, k, v):
        self[k] = v


class Renderer:
    def __init__(self, engine, level_doc, level_path=None, flags=None, time=0.0, seat=False, hero=True):
        self.E = E = engine
        self.L = level_doc
        self.W, self.H, self.FT, self.D, self.K, self.FY0 = E.W, E.H, E.FT, E.D, E.K, E.FY0
        self.HF = E.HENV['frames'].get
        self.t = float(time)
        self.reports = []
        self.notes = []
        self.const = E.level_constant(level_path) if level_path else None
        self.style = E.level_style(self.const)
        player = level_doc.get('player', {})
        party = player.get('party') or ['evan']
        self.HERO = player.get('hero') or party[0]
        self.S = O(flags=dict(flags or {}), marks=player.get('marks') or 0, inv=[], party=list(party), heroSeat=None)
        self.dlg = []
        self.want_seat = seat
        self.show_hero = hero
        self.ROOMS = self.buildLevel(level_doc)
        self._env_ok = all(E.picture(f) is not None for f in E.ENV_FILES)
        self.PIM = E.picture(E.PROPS_FILE)
        self._pgr = {}

    # ---------- reporting ----------
    def report(self, obj, feature):
        msg = 'room %s, %s: %s' % (self.rk, obj, feature)
        if msg not in self.reports:
            self.reports.append(msg)

    def note(self, msg):
        if msg not in self.notes:
            self.notes.append(msg)

    # ---------- coordinates ----------
    def jx(self, x):
        return x * self.K

    def jz(self, y):
        return (y - self.FY0) * self.K

    def sy(self, z, y):
        return self.FT + z - y

    # ---------- level build (buildLevel / addProp) ----------
    def roomCam(self, r):
        c = r.get('camera')
        if not isinstance(c, dict):
            return None
        try:
            z = float(c.get('zoom'))
        except (TypeError, ValueError):
            z = 0
        b = c.get('bounds') or {'x': 0, 'y': 0, 'w': r['size']['w'], 'h': r['size']['h']}
        jx, jz, FT = self.jx, self.jz, self.FT
        return O(zoom=z if z > 0 and math.isfinite(z) else 1, mode='follow' if c.get('mode') == 'follow' else 'fixed',
                 fill=c.get('outside_fill') or '#0b0910',
                 center=O(x=jx(c['center']['x']), y=FT + jz(c['center']['y'])) if c.get('center') else None,
                 b=O(x0=jx(b['x']), x1=jx(b['x'] + b['w']), y0=FT + jz(b['y']), y1=FT + jz(b['y'] + b['h'])))

    def roomPainting(self, config):
        if not config:
            return None
        image = self.E.picture(config['image'])
        layers = []
        for layer in config.get('layers') or []:
            layers.append(O(layer, image=self.E.picture(layer['image']), src=layer['image']))
        return O(image=image, src=config['image'], lighting=bool(config.get('lighting')),
                 top=self.sy(self.jz(config['top']), 0), height=self.jx(config['height']), layers=layers)

    def roomLight(self, r, R):
        c = r.get('lighting')
        if not isinstance(c, dict):
            return None
        out = []
        for s in c.get('sources') or []:
            if s.get('enabled') is False or s.get('attach') or s.get('negative'):   # LightFX: off until scripted, follows an entity, or darkens
                continue
            P = next((q for q in R.props if q.id == s.get('prop')), None) if s.get('prop') else None
            o = s.get('at') or {}
            jxp = (P.jxp if P else 0) + (o.get('x') or 0)
            jyp = (P.jyp if P else 0) + (o.get('y') or 0)
            tb = self.propBase(P, R) if P and P.top else None
            out.append(O(id=s.get('id'), prop=s.get('prop'),
                         x=tb['x'] + (o.get('x') or 0) * self.K if tb else self.jx(jxp),
                         z=0 if tb else self.jz(jyp),
                         h=self.FT - (tb['y'] - (o.get('h') or 0) * self.K) if tb else (o.get('h') or 0) * self.K,
                         r=s['radius'] * self.K, col=hex_rgb(s.get('color') or '#ffffff'),
                         i=s.get('intensity', 1) if s.get('intensity') is not None else 1,
                         fall=s.get('falloff') or 'smooth', aspect=s.get('aspect') or 1, on_if=s.get('on_if'),
                         glow=s.get('glow') or 0, flicker=s.get('flicker')))
        return O(ambient=hex_rgb(c.get('ambient') or '#ffffff'), sources=out, layered=c.get('influence') or None)

    def roomFog(self, r):
        """Room "fog" layers (engine roomFog; design/rules/room-fog.md)."""
        f = r.get('fog')
        if not isinstance(f, dict):
            return None
        fl = r.get('floor') or {}
        fb = fl['bottom'] if fl.get('bottom') is not None else self.FY0 + 150
        layers = []
        for i, L in enumerate(f.get('layers') or []):
            layers.append(O(id=L.get('id') or 'fog_%d' % i, sprite=L.get('sprite'), depth='front' if L.get('depth') == 'front' else 'back',
                            yb=self.FT + self.jz(L['y'] if L.get('y') is not None else fb), x0=self.jx(L.get('x') or 0),
                            vx=(L.get('speed') or 0) * self.K, par=L['parallax'] if L.get('parallax') is not None else 1,
                            alpha=L['alpha'] if L.get('alpha') is not None else 1, ry=bool(L.get('repeat_y')),
                            bob=(L.get('bob') or 0) * self.K, bobT=L.get('bob_period') or 8, cond=L.get('if')))
        v = f.get('veil')
        veil = O(col=v.get('color') or '#c9d0d6', a=v['alpha'] if v.get('alpha') is not None else .15,
                 depth='back' if v.get('depth') == 'back' else 'front') if v else None
        return O(layers=layers, veil=veil)

    def drawFog(self, depth):
        R, V, ctx, t = self.room, self.V, self.ctx, self.t
        F = R.fog
        left, top = (V.vx - V.ox) / V.zoom, (V.vy - V.oy) / V.zoom
        vw, vh = V.vw / V.zoom, V.vh / V.zoom
        for L in F.layers:
            if L.depth != depth or (L.cond and not self.cond(L.cond)):
                continue
            f = self.HF(L.sprite)
            if not f:
                self.report('fog layer ' + str(L.id), 'sprite %r not found in any atlas (the game skips it)' % L.sprite)
                continue
            ox = L.x0 + L.vx * t + left * (1 - L.par)
            y = jround(L.yb - f['h'] + math.sin(t * 2 * PI / L.bobT) * L.bob)
            x = jround(left + ((ox - left) % f['w']) - f['w'])
            ctx.save()
            if L.alpha != 1:
                ctx.globalAlpha = L.alpha
            while x < left + vw:
                if L.ry:
                    yy = y - math.ceil((y - top) / f['h']) * f['h']
                    while yy < top + vh:
                        self.hBlit(ctx, L.sprite, x, yy)
                        yy += f['h']
                else:
                    self.hBlit(ctx, L.sprite, x, y)
                x += f['w']
            ctx.restore()
        if F.veil and F.veil.depth == depth:
            ctx.save()
            ctx.globalAlpha = F.veil.a
            ctx.fillStyle = F.veil.col
            ctx.fillRect(left, top, vw, vh)
            ctx.restore()

    def roomMotion(self, r):
        bg = r.get('background') or []
        if not any(e and e.get('motion') for e in bg):
            return None
        bm = r.get('background_motion') or {}
        jx, jz, FT = self.jx, self.jz, self.FT

        def rect(q):
            w, h, y1 = jround(jx(q['w'])), jround(jx(q['h'])), jround(FT + jz(q['y']))
            return O(x=jround(jx(q['x'])), y=y1 - h, w=w, h=h)
        masks = {k: [rect(q) for q in (v or [])] for k, v in (bm.get('masks') or {}).items()}
        order, layers, seg = [], [], []
        for e in bg:
            if not e.get('motion'):
                seg.append(e)
                continue
            order.append(O(seg=seg))
            seg = []
            m = e['motion']
            v = m.get('velocity') or {}
            ps = e.get('pos') or {'x': 0, 'y': self.FY0}
            L = O(i=len(layers), id=m.get('id') or e.get('sprite') or ('layer_%d' % len(layers)),
                  sprite=e.get('sprite') if e.get('sprite') and not e.get('placeholder') else None,
                  ph_spec=e.get('placeholder'),
                  size=O(w=max(1, jround(jx(e['size']['w']))), h=max(1, jround(jx(e['size']['h'])))) if e.get('size') else None,
                  x0=jx(ps['x']), yb=FT + jz(ps['y']), tf=m.get('travel_factor', 1) if m.get('travel_factor') is not None else 1,
                  cf=m.get('camera_factor') or 0, cfy=m.get('camera_factor_y') or 0,
                  vx=(v.get('x') or 0) * self.K, vy=(v.get('y') or 0) * self.K, rx=m.get('repeat_x') is not False,
                  ry=bool(m.get('repeat_y')), gap=jx(m.get('gap') or 0), ph0=jx(m.get('initial_phase') or 0),
                  mask=m.get('mask'), alpha=m.get('alpha', 1) if m.get('alpha') is not None else 1)
            layers.append(L)
            order.append(O(layer=L))
        order.append(O(seg=seg))
        return O(masks=masks, layers=layers, order=order,
                 ax=jx(bm['camera_anchor_x']) if bm.get('camera_anchor_x') is not None else jround(jx(r['size']['w'])) / 2,
                 ay=FT + jz(bm['camera_anchor_y']) if bm.get('camera_anchor_y') is not None else None)

    def addProp(self, R, pr):
        E, jx, jz = self.E, self.jx, self.jz
        m = E.PROPMAP.get(pr.get('label')) if pr.get('label') is not None else None
        m = m or {'parts': [], 'block': 'crate'}
        cx, zf = jx(pr['pos']['x']), jz(pr['pos']['y'])
        sw = sh = 0
        for part in m['parts']:
            q = E.PROPR.get('%s_%s' % (part[0], part[1]))
            if q:
                sw = max(sw, q[2] * m['s'])
                sh = max(sh, q[3] * m['s'])
        ef = self.HF(pr['sprite']) if pr.get('sprite') else None
        oldH = pr['height'] * self.K if pr.get('height') is not None else (m.get('h') or jround((sh + (m.get('pole') or 0)) * .85) or 40)
        if ef:
            sw, sh = ef['w'], ef['h']
        w = m.get('w') or (jx(pr.get('w') or 0) if m.get('block') else max(16, sw * .9))
        dep = 40 if m.get('block') else 28
        top = pr.get('on_top')
        P = O(visualScale=pr.get('scale', 1) if pr.get('scale') is not None else 1, tags=pr.get('tags') or [],
              id=pr.get('id'), cond=pr.get('if'), hid=bool(pr.get('hidden')), elev=(pr.get('elev') or 0) * self.K,
              jxp=pr['pos']['x'], jyp=pr['pos']['y'], layer=pr.get('layer'), states=pr.get('states'),
              top=O(of=top['of'], dx=jx(top.get('x') or 0), inset=(top.get('inset') or 0) * self.K) if top else None,
              wy=self.FT + jz(pr['pos']['y']), label=pr.get('label'), cx=cx,
              zf=zf + (4 if pr.get('depth_offset') is None else jx(pr['depth_offset'])),
              sortOff=jx(pr.get('sort_offset') or 0), m=m, sw=sw, sh=sh, solid=pr.get('solid'),
              env=pr['sprite'] if ef else None, wall=bool(ef) and ef.get('role') in ('entrance', 'door'),
              ambientMotion=None if pr.get('solid') or not pr.get('ambient_motion') else
              dict(pr['ambient_motion'], x0=cx, e0=(pr.get('elev') or 0) * self.K),
              rot=None, alpha=None, src=pr)
        R.props.append(P)
        fp = pr.get('footprint')
        if pr.get('solid') and fp:
            R.blocks.append(O(k='prop' if (ef or m['parts']) else (m.get('block') or 'prop'), x=jx(fp['x']), z=jz(fp['y']),
                              w=jx(fp['w']), d=fp['h'] * self.K, h=oldH, prop=P))
        elif pr.get('solid'):
            R.blocks.append(O(k='prop' if ef else (m.get('block') or 'prop'), x=cx - w / 2, z=max(0, zf + 4 - dep), w=w,
                              d=min(dep, zf + 4), h=oldH, prop=P))

    def buildLevel(self, L):
        E, jx, jz, FT = self.E, self.jx, self.jz, self.FT
        rooms = {}
        for r in L['rooms']:
            self.rk = r['id']
            st = dict(E.ROOMSTYLE.get(r['id']) or {'d': 'res', 'grid': [0, 0]})
            st.update(self.style.get(r['id']) or {})
            if r.get('style'):
                st.update(r['style'])
                st.update(self.style.get(r['id']) or {})
            bg = r.get('background') or []
            sk = next((b for b in bg if self.HF(b.get('sprite')) and self.HF(b['sprite']).get('role') == 'sky'), None)
            fc = next((b for b in bg if b.get('sprite') in E.HENV['facades']), None)
            fl = r['floor']['tile'] if r.get('floor') and r['floor'].get('tile') in E.HENV['floors'] else None
            env = O(sky=sk and sk['sprite'], par=sk['parallax'] if sk else .25, facade=fc['sprite'], floor=fl,
                    grade=r.get('grade')) if fc else None
            R = O(id=r['id'], name=r.get('name'), d=st.get('d'), w=jround(jx(r['size']['w'])), jw=r['size']['w'],
                  blocks=[], props=[], npcs=[], spawns={}, env=env, things=[self.buildInteraction(o) for o in r.get('interactions') or []],
                  exits=r.get('exits') or [], encounters=r.get('encounters') or [], camCfg=self.roomCam(r),
                  painting=self.roomPainting(r.get('painted')), src=r)
            fl_ = r.get('floor') or {}
            R.floorY = [FT + jz(fl_['top'] if fl_.get('top') is not None else self.FY0),
                        FT + jz(fl_['bottom'] if fl_.get('bottom') is not None else self.FY0 + 150)]
            for k, s in (r.get('spawns') or {}).items():
                R.spawns[k] = O(x=jx(s['x']), z=jz(s['y']))
            for pr in r.get('props') or []:
                self.addProp(R, pr)
            for c in r.get('colliders') or []:
                R.blocks.append(O(k='collider', id=c.get('id'), x=jx(c['x']), z=jz(c['y']), w=jx(c['w']), d=jx(c['d']),
                                  h=jx(c['h']), art=c.get('art')))
            for n in r.get('npcs') or []:
                code = n.get('sprite') or ('sheet' if ('NSH:%s' % n.get('character')) in E.atlases else
                                           E.CHARMAP.get(n.get('character')) or 'x7')
                o = O(id=n.get('id'), x=jx(n['pos']['x']), z=jz(n['pos']['y']), name=n.get('name') or n.get('character') or '',
                      face=1 if n.get('facing') == 'right' else -1, y=jx(n.get('elevation') or 0), talks=0,
                      sortOff=jx(n.get('sort_offset') or 0), code=code, sit=bool(n.get('booth_prop')) or code == 'chuck' or bool(n.get('seated_pose')),
                      seatedPose=n.get('seated_pose'), idleAnim=n.get('idle_anim'), dance=bool(n.get('dance')),
                      shade=bool(n.get('shade')), boothProp=n.get('booth_prop'),
                      visualScale=n.get('scale', 1) if n.get('scale') is not None else 1, character=n.get('character'),
                      clipBelow=None if n.get('clip_below') is None else self.sy(jz(n['clip_below']), 0),
                      cond=n.get('if'), resting=bool(n.get('resting')), anim=n.get('anim'), src=n)
                o.src_face = o.face
                if code == 'sheet':
                    o.sheet = n.get('character')
                    o.anim = n.get('anim') or 'idle'
                    o.animStates = n.get('anim_states')
                R.npcs.append(o)
            tops = [P for P in R.props if P.top]
            for i, P in enumerate(tops):
                B = next((q for q in R.props if q.id == P.top.of), None)
                if B:
                    P.zf = B.zf + .001 * (i + 1)
            R.enemyScale = r.get('enemy_scale', 1)
            R.heroScale = r.get('hero_scale', 1) if r.get('hero_scale') is not None else 1
            R.heroOutfit, R.heroSprite, R.heroScene = r.get('hero_outfit'), r.get('hero_sprite'), r.get('hero_scene')
            R.heroSeating, R.hideHero, R.bg = r.get('hero_seating'), bool(r.get('hide_hero')), bg
            R.lightCfg = self.roomLight(r, R)
            R.motion = self.roomMotion(r)
            R.fog = self.roomFog(r)
            rooms[r['id']] = R
        return rooms

    def buildInteraction(self, o):
        return O(k=o.get('kind'), x=self.jx(o['pos']['x']), z=self.jz(o['pos']['y']), label=o.get('label'),
                 painted=o.get('kind') != 'note', to=o.get('to_room'))

    # ---------- conditions ----------
    def cond(self, c):
        if not c:
            return True
        k, v = next(iter(c.items()))
        S = self.S
        if k == 'flag':
            return bool(S.flags.get(v))
        if k == 'not_flag':
            return not S.flags.get(v)
        if k == 'marks_gte':
            return S.marks >= v
        if k == 'marks_lt':
            return S.marks < v
        if k == 'inventory_empty':
            return (len(S.inv) == 0) == v
        if k == 'has_item':
            return any(i == v for i in S.inv)
        if k == 'not_item':
            return not any(i == v for i in S.inv)
        if k == 'in_party':
            return v in S.party
        if k == 'all':
            return all(self.cond(x) for x in v)
        if k == 'any':
            return any(self.cond(x) for x in v)
        if k == 'not':
            return not self.cond(v)
        if k == 'sanity_lte':
            return False  # fresh start: full Sanity
        return True

    def lightOn(self, L):
        return self.cond(L.on_if)

    # ---------- environment atlas helpers ----------
    def hPart(self, g, n, sx, sy_, sw, sh, dx, dy):
        f = self.HF(n)
        if not f or sw <= 0 or sh <= 0:
            return
        r = f.get('res', 1)   # high-density kit frames (tools/build_board_atlas.py): source rect in atlas px, w/h logical
        g.drawImage(self.E.env_image(f.get('im') or 0), f['x'] + sx * r, f['y'] + sy_ * r, sw * r, sh * r, jround(dx), jround(dy), sw, sh)

    def hBlit(self, g, n, x, y):
        f = self.HF(n)
        if f:
            self.hPart(g, n, 0, 0, f['w'], f['h'], x, y)
        else:
            self.report('sprite ' + str(n), 'frame not found in any environment atlas')

    def hTileX(self, g, n, x0, x1, y):
        f = self.HF(n)
        if not f:
            return self.report('sprite ' + str(n), 'frame not found in any environment atlas')
        x = x0
        while x < x1:
            self.hPart(g, n, 0, 0, min(f['w'], x1 - x), f['h'], x, y)
            x += f['w']

    def hTileXY(self, g, n, x0, y0, x1, y1):
        f = self.HF(n)
        if not f:
            return self.report('sprite ' + str(n), 'frame not found in any environment atlas')
        y = y1 - f['h']
        while y > y0 - f['h']:
            s = max(0, y0 - y)
            x = x0
            while x < x1:
                self.hPart(g, n, 0, s, min(f['w'], x1 - x), f['h'] - s, x, y + s)
                x += f['w']
            y -= f['h']

    def hVSlice(self, g, n, cx, y0, y1):
        f = self.HF(n)
        if not f:
            return self.report('sprite ' + str(n), 'frame not found in any environment atlas')
        t, b = f.get('sl') or [0, 0]
        mid = f['h'] - t - b
        x = jround(cx - f['w'] / 2)
        self.hPart(g, n, 0, 0, f['w'], min(t, y1 - y0), x, y0)
        y = y0 + t
        while y < y1 - b:
            h = min(mid, y1 - b - y)
            self.hPart(g, n, 0, t, f['w'], h, x, y)
            y += h
        self.hPart(g, n, 0, f['h'] - b, f['w'], b, x, y1 - b)

    def hBuilding(self, g, b, propAnchors):
        HF, FT = self.HF, self.FT
        T = dict(self.E.HENV['types'].get(b['type']) or {})
        if not T:
            self.report('facade building type ' + str(b['type']), 'type not in haven_env/haven_kit types')
        T.update(b)
        x0, x1, base = b['x'], b['x'] + b['w'], FT
        bandH = HF(T['band'])['h'] if T.get('band') else 0
        corH = HF(T['cornice'])['h']
        gTop = base - T['ground_h']
        top = gTop - T['floors'] * (bandH + T['upper_h'])
        corY = top - corH
        self.hTileXY(g, T['wall'], x0, corY + 4, x1, gTop)
        self.hTileXY(g, T.get('ground_wall') or T['wall'], x0, gTop, x1, base)
        if T.get('plinth'):
            self.hTileX(g, T['plinth'], x0, x1, base - HF(T['plinth'])['h'])
        anchors = [{'f': a['f'], 'x': a['x']} for a in T.get('anchors') or []] + [a for a in propAnchors if x0 < a['x'] < x1]
        an = []
        for a in anchors:
            w = HF(a['f'])['w']
            an.append({'f': a['f'], 'l': jround(a['x'] - w / 2), 'r': jround(a['x'] - w / 2) + w})
        an.sort(key=lambda a: a['l'])
        spans, s0 = [], x0 + T['margin']
        for a in an:
            spans.append([s0, a['l'] - T['module_gap']])
            s0 = a['r'] + T['module_gap']
        spans.append([s0, x1 - T['margin']])
        cyc = T['ground_cycle']

        def iw(it):
            return HF(it)['w'] if isinstance(it, str) else it['gap']
        ci = T.get('seed') or 0
        for a, c in spans:
            seq, w = [], 0
            for _ in range(len(cyc) * 4):
                it = cyc[ci % len(cyc)]
                if w + iw(it) > c - a:
                    break
                seq.append(it)
                w += iw(it)
                ci += 1
            while seq and not isinstance(seq[-1], str):
                w -= seq.pop()['gap']
            x = a + math.floor((c - a - w) / 2)
            for it in seq:
                if isinstance(it, str):
                    self.hBlit(g, it, x, base - HF(it)['h'])
                x += iw(it)
        for a in an:
            self.hBlit(g, a['f'], a['l'], base - HF(a['f'])['h'])
        yb = gTop
        for k in range(T['floors']):
            self.hTileX(g, T['band'], x0, x1, yb - bandH)
            sBot = yb - bandH
            sTop = sBot - T['upper_h']
            n = math.floor((x1 - x0 - 2 * T['margin']) / T['bay'])
            bx0 = x0 + math.floor((x1 - x0 - n * T['bay']) / 2)
            for j in range(n):
                wn = T['upper_cycle'][(j + k + (T.get('seed') or 0)) % len(T['upper_cycle'])]
                f = HF(wn)
                self.hBlit(g, wn, bx0 + j * T['bay'] + math.floor((T['bay'] - f['w']) / 2), sBot - T['sill'] - f['h'])
            for j in range(n + 1):
                self.hVSlice(g, T['pilaster'], bx0 + j * T['bay'], sTop, sBot)
            yb = sTop
        self.hTileX(g, T['cornice'], x0 - 3, x1 + 3, corY)
        if T.get('crest'):
            f = HF(T['crest'])
            cx = T['crest_x'] if T.get('crest_x') is not None else jround((x0 + x1) / 2)
            self.hBlit(g, T['crest'], cx - math.floor(f['w'] / 2), corY - f['h'] + 4)
        for r in T.get('roof') or []:
            f = HF(r['f'])
            self.hBlit(g, r['f'], r['x'] - math.floor(f['w'] / 2), corY - f['h'] + 3)
        for fx in T.get('fixtures') or []:
            f = HF(fx['f'])
            self.hBlit(g, fx['f'], fx['x'] - math.floor(f['w'] / 2), base - fx['y'] - f['h'])
        g.fillStyle = 'rgba(24,20,30,.28)'
        g.fillRect(x0, corY, 3, base - corY)
        g.fillRect(x1 - 3, corY, 3, base - corY)

    def hFloor(self, g, w, tile, seed):
        F = self.E.HENV['floors'][tile]
        v = F['variants']
        f = self.HF(v[0])
        r = [seed & 0xffffffff]

        def rr():
            r[0] = (r[0] * 1664525 + 1013904223) & 0xffffffff
            return r[0] / 4294967296
        D, FT = self.D, self.FT
        z = 0
        while z < D:
            x = 0
            while x < w:
                n = v[math.floor(rr() * len(v))]
                self.hPart(g, n, 0, 0, min(f['w'], w - x), min(f['h'], D - z), x, FT + z)
                x += f['w']
            z += f['h']
        ao = g.createLinearGradient(0, FT, 0, FT + F['back_shadow'])
        ao.addColorStop(0, 'rgba(30,24,34,.30)')
        ao.addColorStop(1, 'rgba(30,24,34,0)')
        g.fillStyle = ao
        g.fillRect(0, FT, w, F['back_shadow'])
        dp = g.createLinearGradient(0, FT, 0, FT + D)
        dp.addColorStop(0, 'rgba(40,36,50,.10)')
        dp.addColorStop(1, 'rgba(255,248,236,.06)')
        g.fillStyle = dp
        g.fillRect(0, FT, w, D)

    def hInterior(self, g, F, w):
        HF, base = self.HF, self.FT
        self.hTileXY(g, F['wall'], 0, 0, w, base)
        for wn in F.get('windows') or []:
            x0 = jround(wn['x'] - wn['w'] / 2)
            y1 = base - 88
            y0 = y1 - 128
            oc = F.get('window_view') == 'overcast'
            sk = g.createLinearGradient(0, y0, 0, y1)
            sk.addColorStop(0, '#9aa4ad' if oc else '#a9cce4')
            sk.addColorStop(.7, '#c3c8cc' if oc else '#e7eef0')
            sk.addColorStop(1, '#cfd1cf' if oc else '#f3e6cc')
            g.fillStyle = sk
            g.fillRect(x0, y0, wn['w'], y1 - y0)
            rr = rnd(wn['x'])
            g.fillStyle = 'rgba(110,118,128,.8)' if oc else 'rgba(150,170,186,.75)'
            x = x0
            while x < x0 + wn['w']:
                bw = 14 + rr() * 26
                bh = 30 + rr() * 70
                g.fillRect(x, y1 - bh, bw, bh)
                x += bw + 3
            g.fillStyle = 'rgba(255,252,240,.28)'
            g.beginPath()
            g.moveTo(x0 + 10, y0)
            g.lineTo(x0 + 40, y0)
            g.lineTo(x0 + 12, y1)
            g.lineTo(x0 - 18 + 10, y1)
            g.fill()
            g.fillStyle = '#b8893c'
            g.fillRect(x0 - 4, y0 - 4, wn['w'] + 8, 4)
            g.fillRect(x0 - 4, y1, wn['w'] + 8, 5)
            g.fillRect(x0 - 4, y0, 4, y1 - y0)
            g.fillRect(x0 + wn['w'], y0, 4, y1 - y0)
            g.fillRect(x0 + wn['w'] / 2 - 1, y0, 3, y1 - y0)
            g.fillStyle = '#e9c97a'
            g.fillRect(x0 - 4, y0 - 4, wn['w'] + 8, 1)
            if F.get('window_transom'):
                f = HF(F['window_transom'])
                self.hBlit(g, F['window_transom'], jround(wn['x'] - f['w'] / 2), y0 - 4 - f['h'])
        y = base
        if F.get('wainscot_fill'):
            q = F['wainscot_fill']
            y -= q['h']
            g.fillStyle = q['color']
            g.fillRect(0, y, w, q['h'])
            g.fillStyle = 'rgba(0,0,0,.22)'
            g.fillRect(0, base - 6, w, 6)
            x = 10
            while x < w:
                g.fillStyle = 'rgba(0,0,0,.18)'
                g.fillRect(x, y + 10, q['panel'] - 16, q['h'] - 22)
                g.fillStyle = 'rgba(255,220,200,.10)'
                g.fillRect(x, y + 10, q['panel'] - 16, 2)
                g.fillStyle = '#b8893c'
                g.fillRect(x + q['panel'] - 12, y + 6, 2, q['h'] - 12)
                x += q['panel']
        for t_ in F.get('wainscot') or []:
            f = HF(t_)
            y -= f['h']
            self.hTileX(g, t_, 0, w, y)
        if F.get('rail'):
            self.hTileX(g, F['rail'], 0, w, y - HF(F['rail'])['h'])
        if F.get('crown'):
            self.hTileX(g, F['crown'], 0, w, 0)
        for it in F.get('wall_items') or []:
            f = HF(it['f'])
            if not f or f.get('role') != 'neon':
                continue
            cx, cy = it['x'], base - it['y'] - f['h'] / 2
            gr = g.createRadialGradient(cx, cy, 4, cx, cy, f['w'] * .9)
            gr.addColorStop(0, 'rgba(255,200,140,.30)')
            gr.addColorStop(1, 'rgba(255,200,140,0)')
            g.fillStyle = gr
            g.fillRect(cx - f['w'], cy - f['w'], f['w'] * 2, f['w'] * 2)
        for it in F.get('wall_items') or []:
            f = HF(it['f'])
            if not f:
                self.report('wall item ' + it['f'], 'frame not found in any environment atlas')
                continue
            self.hBlit(g, it['f'], jround(it['x'] - f['w'] / 2), base - it['y'] - f['h'])
        if F.get('shelf'):
            s = F['shelf']
            g.fillStyle = '#3a3640'
            g.fillRect(s['x0'], base - s['y'], s['x1'] - s['x0'], 6)
            g.fillStyle = '#c4984a'
            g.fillRect(s['x0'], base - s['y'], s['x1'] - s['x0'], 2)
            for it in F.get('shelf_items') or []:
                f = HF(it['f'])
                self.hBlit(g, it['f'], jround(it['x'] - f['w'] / 2), base - s['y'] - f['h'])

    def hGrade(self, c, G):
        if not G:
            return c
        o = Canvas(c.width, c.height)
        o.filter = 'saturate(%s) brightness(%s)' % (G.get('saturate', 1) if G.get('saturate') is not None else 1,
                                                    G.get('brightness', 1) if G.get('brightness') is not None else 1)
        o.drawImage(c, 0, 0)
        o.filter = 'none'
        if G.get('tint') and G.get('tint_alpha'):
            o.globalAlpha = G['tint_alpha']
            o.globalCompositeOperation = 'source-atop'
            o.fillStyle = G['tint']
            o.fillRect(0, 0, o.width, o.height)
            o.globalCompositeOperation = 'source-over'
            o.globalAlpha = 1
        return o

    def hDecal(self, g, d):
        x, b = d['x'], self.FT - 4
        h = d.get('h') or 110
        u = h / 110
        if d.get('kind') == 'graffiti_hooded':
            g.save()
            g.fillStyle = '#141217'
            g.strokeStyle = '#141217'
            g.lineCap = 'round'
            for i in range(8):
                a = -2.95 + i * .2
                ln = (38 + (i % 3) * 12) * u
                sx, sy_ = x - 10 * u, b - (64 - i * 2) * u
                ex, ey = sx + math.cos(a) * ln, sy_ + math.sin(a) * ln
                g.lineWidth = (2.6 - (i % 2) * .8) * u
                g.beginPath()
                g.moveTo(sx, sy_)
                g.quadraticCurveTo(sx + math.cos(a + .5) * ln * .55, sy_ + math.sin(a + .5) * ln * .55, ex, ey)
                g.stroke()
                g.lineWidth = 1
                for j in range(2, 7):
                    tt = j / 7
                    px, py = sx + (ex - sx) * tt, sy_ + (ey - sy_) * tt
                    bl = (7 - j) * 1.3 * u
                    g.beginPath()
                    g.moveTo(px, py)
                    g.lineTo(px + math.cos(a - 1.1) * bl, py + math.sin(a - 1.1) * bl)
                    g.moveTo(px, py)
                    g.lineTo(px + math.cos(a + 1.1) * bl, py + math.sin(a + 1.1) * bl)
                    g.stroke()
            g.beginPath()
            g.moveTo(x - 4 * u, b - 104 * u)
            g.quadraticCurveTo(x + 12 * u, b - 100 * u, x + 12 * u, b - 84 * u)
            g.lineTo(x + 16 * u, b - 62 * u)
            g.lineTo(x + 20 * u, b)
            g.lineTo(x - 26 * u, b)
            g.lineTo(x - 18 * u, b - 60 * u)
            g.quadraticCurveTo(x - 20 * u, b - 96 * u, x - 4 * u, b - 104 * u)
            g.fill()
            g.fillStyle = '#2a2630'
            g.beginPath()
            g.ellipse(x + 3 * u, b - 86 * u, 6 * u, 8 * u, 0, 0, 7)
            g.fill()
            g.fillStyle = '#141217'
            g.lineWidth = 7 * u
            g.beginPath()
            g.moveTo(x + 10 * u, b - 66 * u)
            g.lineTo(x + 44 * u, b - 70 * u)
            g.stroke()
            g.beginPath()
            g.arc(x + 48 * u, b - 70 * u, 5 * u, 0, 7)
            g.fill()
            g.lineWidth = 1.2
            for dx, dy, l in ((-14, -30, 12), (-4, -18, 9), (9, -24, 11), (26, -66, 7)):
                g.beginPath()
                g.moveTo(x + dx * u, b + dy * u)
                g.lineTo(x + dx * u, b + (dy + l) * u)
                g.stroke()
            g.restore()
        elif d.get('kind') == 'study_flyer':
            g.save()
            fx, fy = x + 48 * u, b - 70 * u
            g.translate(fx, fy)
            g.rotate(-.06)
            w, hh = 28 * u, 38 * u
            g.fillStyle = 'rgba(0,0,0,.25)'
            g.fillRect(-w / 2 + 2, -hh / 2 + 2, w, hh)
            g.fillStyle = '#efece4'
            g.fillRect(-w / 2, -hh / 2, w, hh)
            g.fillStyle = '#2f7f86'
            g.fillRect(-w / 2, -hh / 2, w, 8 * u)
            g.fillStyle = '#fff'
            g.fillRect(-1.5 * u, -hh / 2 + 1.5 * u, 3 * u, 5 * u)
            g.fillRect(-2.5 * u, -hh / 2 + 2.5 * u, 5 * u, 3 * u)
            g.fillStyle = '#2b2a30'
            g.font = '700 %spx Barlow, sans-serif' % max(5, 4.2 * u)
            g.textAlign = 'center'
            g.fillText('MEDICAL', 0, -hh / 2 + 15 * u)
            g.fillText('STUDY', 0, -hh / 2 + 20 * u)
            g.fillStyle = 'rgba(43,42,48,.55)'
            for i in range(4):
                g.fillRect(-w / 2 + 4 * u, -hh / 2 + 24 * u + i * 3 * u, w - 8 * u - (i % 2) * 6 * u, 1)
            for i in range(5):
                g.fillRect(-w / 2 + 3 * u + i * 5 * u, hh / 2 - 6 * u, 1, 5 * u)
            g.fillStyle = 'rgba(225,215,170,.8)'
            g.fillRect(-w / 2 - 2, -hh / 2 - 2, 7, 4)
            g.fillRect(w / 2 - 5, -hh / 2 - 2, 7, 4)
            g.restore()
        else:
            self.report('facade decal at x=%s' % x, 'decal kind %r is not drawn by the engine' % d.get('kind'))

    def hEnvBg(self, R):
        W, H, FT, D, HF = self.W, self.H, self.FT, self.D, self.HF
        w = max(R.w or W, W)
        c = Canvas(w, H)
        F = self.E.HENV['facades'].get(R.env.facade)
        anchors = [{'f': P.env, 'x': jround(P.cx)} for P in R.props if P.wall]
        if F and F.get('kind') == 'interior':
            self.hInterior(c, F, w)
        elif F:
            for b in F['buildings']:
                self.hBuilding(c, b, anchors)
        if R.env.floor:
            self.hFloor(c, w, R.env.floor, len(R.id) * 7919)
        if F and F.get('kind') == 'interior':
            for wn in F.get('windows') or []:
                g2 = c.createLinearGradient(0, FT, 0, FT + D)
                g2.addColorStop(0, 'rgba(210,220,228,.10)' if F.get('window_view') == 'overcast' else 'rgba(255,236,190,.22)')
                g2.addColorStop(1, 'rgba(255,236,190,0)')
                c.fillStyle = g2
                c.beginPath()
                c.moveTo(wn['x'] - wn['w'] / 2, FT)
                c.lineTo(wn['x'] + wn['w'] / 2, FT)
                c.lineTo(wn['x'] + wn['w'] / 2 + 70, FT + D)
                c.lineTo(wn['x'] - wn['w'] / 2 + 70, FT + D)
                c.fill()
        if F:
            for d in F.get('decor') or []:
                f = HF(d['f'])
                if not f:
                    self.report('facade %s decor %s' % (R.env.facade, d['f']), 'frame not found in any environment atlas')
                    continue
                self.hBlit(c, d['f'], d['x'] - math.floor(f['w'] / 2), FT + (d.get('dy') or 0) - f['h'])
        o = self.hGrade(c, R.env.grade)
        if F:
            for d in F.get('decals') or []:
                self.hDecal(o, d)
        o.fillStyle = '#2b2622'
        o.fillRect(0, FT + D, w, H - FT - D)
        o.fillStyle = '#46403a'
        o.fillRect(0, FT + D, w, 4)
        return o

    def hSky(self, R, width):
        FT = self.FT
        f = self.HF(R.env.sky)
        c = Canvas(width, FT)
        self.hPart(c, R.env.sky, 0, 0, min(f['w'], c.width), min(f['h'], FT), 0, 0)
        if c.width > f['w']:
            self.hPart(c, R.env.sky, 0, 0, c.width - f['w'], min(f['h'], FT), f['w'], 0)
        if c.width > 2 * f['w']:
            self.report('sky ' + R.env.sky, 'room wider than two sky frames; engine repeats only once')
        G = R.env.grade
        if not G:
            return c
        o = self.hGrade(c, G)
        if G.get('fog'):
            fg = o.createLinearGradient(0, FT * .25, 0, FT)
            fg.addColorStop(0, 'rgba(0,0,0,0)')
            fg.addColorStop(1, G.get('fog_color') or '#c9d0d6')
            o.globalAlpha = G['fog']
            o.fillStyle = fg
            o.fillRect(0, 0, o.width, FT)
            o.globalAlpha = 1
        return o

    def skyFor(self, R, width):
        FT = self.FT
        c = Canvas(width, FT)
        g = c
        warm = R.d == 'dist'
        gr = g.createLinearGradient(0, 0, 0, FT)
        gr.addColorStop(0, '#8fb4d6' if warm else '#86aed0')
        gr.addColorStop(.75, '#f1d9b8' if warm else '#dde6ea')
        gr.addColorStop(1, '#f4caa0' if warm else '#efe4d2')
        g.fillStyle = gr
        g.fillRect(0, 0, c.width, FT)
        rr = rnd(len(R.id) * 131 + 7)
        g.fillStyle = 'rgba(255,250,240,.55)'
        for _ in range(5):
            x = rr() * c.width
            y = 20 + rr() * 70
            g.beginPath()
            g.ellipse(x, y, 60 + rr() * 80, 8 + rr() * 6, 0, 0, 7)
            g.fill()
        x = -10
        while x < c.width:
            w = 26 + rr() * 50
            h = 90 + rr() * 150
            g.fillStyle = '#9fb1c0' if rr() < .5 else '#93a6b6'
            g.fillRect(x, FT - h, w, h)
            if rr() < .25:
                g.beginPath()
                g.moveTo(x + w / 2, FT - h - 30)
                g.lineTo(x + w * .2, FT - h)
                g.lineTo(x + w * .8, FT - h)
                g.fill()
            g.fillStyle = 'rgba(235,245,250,.35)'
            wy = FT - h + 8
            while wy < FT - 6:
                g.fillRect(x + 3, wy, w - 6, 2)
                wy += 9
            x += w + 6 + rr() * 10
        return c

    def drawDayBg(self, R):
        W, H, FT, D, jx = self.W, self.H, self.FT, self.D, self.jx
        d = R.d
        w = R.w or W
        c = Canvas(w, H)
        g = c
        rr = rnd(len(R.id) * 977 + 31)

        def win(x, y, ww, hh, lit):
            g.fillStyle = '#5f7f96'
            g.fillRect(x, y, ww, hh)
            g.fillStyle = 'rgba(255,236,190,.55)' if lit else 'rgba(220,240,255,.35)'
            g.fillRect(x + 2, y + 2, ww * .45, hh - 4)
            g.fillStyle = 'rgba(0,0,0,.12)'
            g.fillRect(x, y + hh - 3, ww, 3)
        if d == 'res':
            x = -10
            while x < w:
                bw = 170 + rr() * 120
                bh = 200 + rr() * 70
                y = FT - bh
                g.fillStyle = '#c3beb6' if rr() < .5 else '#b5b2ad'
                g.fillRect(x, y, bw, bh)
                g.fillStyle = 'rgba(0,0,0,.08)'
                g.fillRect(x + bw - 10, y, 10, bh)
                wy = y + 18
                while wy < FT - 60:
                    wx = x + 14
                    while wx < x + bw - 34:
                        win(wx, wy, 24, 28, rr() < .2)
                        if rr() < .3:
                            g.fillStyle = '#8d8a86'
                            g.fillRect(wx - 4, wy + 28, 32, 4)
                        wx += 38
                    wy += 40
                g.fillStyle = '#8f8b86'
                g.fillRect(x, FT - 40, bw, 40)
                g.fillStyle = '#7a7672'
                g.fillRect(x, FT - 42, bw, 3)
                x += bw + 8
        if d in ('mkt', 'dist'):
            x, i = -10, 0
            aw = ['#d4553b', '#2f8f9d', '#e3b23c', '#7c5ca8'] if d == 'mkt' else ['#9c3b2f', '#3f6b4f', '#c98a3a']
            while x < w:
                bw = 200 + rr() * 90
                bh = 210 + rr() * 40
                y = FT - bh
                g.fillStyle = ('#b0644c' if rr() < .5 else '#a35a44') if d == 'dist' else ('#d6cfc4' if rr() < .5 else '#c9c2b6')
                g.fillRect(x, y, bw, bh)
                if d == 'dist':
                    g.fillStyle = 'rgba(0,0,0,.1)'
                    by = y + 6
                    while by < FT:
                        g.fillRect(x, by, bw, 1)
                        by += 8
                wx = x + 16
                while wx < x + bw - 40:
                    win(wx, y + 20, 30, 34, d == 'dist' and rr() < .4)
                    wx += 46
                sf = FT - 110
                g.fillStyle = '#3b4651'
                g.fillRect(x + 10, sf, bw - 20, 104)
                win(x + 18, sf + 10, bw - 36, 80, True)
                g.fillStyle = aw[i % len(aw)]
                g.beginPath()
                g.moveTo(x + 4, sf - 16)
                g.lineTo(x + bw - 4, sf - 16)
                g.lineTo(x + bw + 6, sf + 12)
                g.lineTo(x - 6, sf + 12)
                g.fill()
                g.fillStyle = 'rgba(255,255,255,.25)'
                s = x
                while s < x + bw:
                    g.fillRect(s, sf - 16, 10, 28)
                    s += 24
                if d == 'mkt':
                    sc = ['#38e1ff', '#ff4fb0', '#ffe14f', '#8dff7a'][i % 4]
                    g.fillStyle = '#1d2530'
                    g.fillRect(x + bw / 2 - 50, sf - 62, 100, 30)
                    g.fillStyle = sc
                    g.font = '700 15px Oswald, sans-serif'
                    g.textAlign = 'center'
                    g.fillText(['FRESH', 'DATA·FIX', 'NOODLES', 'CHARGE'][i % 4], x + bw / 2, sf - 41)
                    g.globalAlpha = .25
                    g.fillRect(x + bw / 2 - 56, sf - 66, 112, 38)
                    g.globalAlpha = 1
                x += bw + 6
                i += 1
        if d == 'cross':
            x = -10
            while x < w:
                bw = 150 + rr() * 110
                bh = 140 + rr() * 70
                g.fillStyle = '#bdb8b0' if rr() < .5 else '#c9c3ba'
                g.fillRect(x, FT - bh, bw, bh)
                wy = FT - bh + 14
                while wy < FT - 50:
                    wx = x + 12
                    while wx < x + bw - 28:
                        win(wx, wy, 20, 22, False)
                        wx += 34
                    wy += 34
                x += bw + 60 + rr() * 80
            sx = jx(680) - 70
            g.fillStyle = '#6e7378'
            g.fillRect(sx, FT - 190, 140, 190)
            g.fillStyle = '#e3b23c'
            for i in range(7):
                g.save()
                g.beginPath()
                g.rect(sx, FT - 200, 140, 12)
                g.clip()
                g.fillRect(sx + i * 24 - 8, FT - 200, 12, 12)
                g.restore()
            g.fillStyle = '#1f2328'
            g.fillRect(sx, FT - 200, 140, 2)
            g.fillStyle = '#d0d4d8'
            g.font = '700 13px Oswald, sans-serif'
            g.textAlign = 'center'
            g.fillText('SERVICE · AUTHORIZED', sx + 70, FT - 176)
        if d == 'yard':
            g.fillStyle = '#8a8781'
            g.fillRect(0, FT - 230, w, 230)
            g.fillStyle = 'rgba(0,0,0,.08)'
            for x in range(0, w, 64):
                g.fillRect(x, FT - 230, 2, 230)
            for y in range(FT - 230, FT, 48):
                g.fillRect(0, y, w, 2)
            for i in range(4):
                y = FT - 200 + i * 34
                pg = g.createLinearGradient(0, y, 0, y + 14)
                pg.addColorStop(0, '#b7a07a')
                pg.addColorStop(1, '#6f5a3c')
                g.fillStyle = pg
                g.fillRect(0, y, w, 14)
            for x in range(120, w, 260):
                g.fillStyle = '#55585c'
                g.fillRect(x, FT - 120, 70, 50)
                g.fillStyle = '#3a3d40'
                for s in range(5):
                    g.fillRect(x + 6, FT - 114 + s * 9, 58, 4)
            g.fillStyle = '#e3b23c'
            for x in range(0, w, 40):
                g.fillRect(x, FT - 14, 20, 6)
        if d == 'diner':
            g.fillStyle = '#efe2c8'
            g.fillRect(0, 0, w, FT)
            g.fillStyle = '#8a2f2f'
            g.fillRect(0, FT - 90, w, 90)
            g.fillStyle = '#c0c4c8'
            g.fillRect(0, FT - 94, w, 6)
            for x in range(60, w - 120, 230):
                g.fillStyle = '#d8cdb4'
                g.fillRect(x - 6, 60, 152, 130)
                sg = g.createLinearGradient(x, 66, x + 140, 186)
                sg.addColorStop(0, '#cfe6f2')
                sg.addColorStop(1, '#f7e3b5')
                g.fillStyle = sg
                g.fillRect(x, 66, 140, 118)
                g.fillStyle = '#d8cdb4'
                g.fillRect(x + 68, 66, 4, 118)
                g.fillStyle = 'rgba(255,240,200,.18)'
                g.beginPath()
                g.moveTo(x, 184)
                g.lineTo(x + 140, 184)
                g.lineTo(x + 200, FT + 120)
                g.lineTo(x + 40, FT + 120)
                g.fill()
            g.fillStyle = '#2a2a2a'
            g.fillRect(jx(330) - 90, 118, 180, 56)
            g.fillStyle = '#f3e9d2'
            g.font = '700 14px Oswald, sans-serif'
            g.textAlign = 'center'
            g.fillText('EGGS · TOAST · COFFEE', jx(330), 142)
            g.fillText('BREAKFAST ALL DAY', jx(330), 162)
            for x in range(140, w, 260):
                g.fillStyle = '#3a3a3a'
                g.fillRect(x, 0, 2, 30)
                g.fillStyle = '#e9b65a'
                g.beginPath()
                g.arc(x + 1, 34, 10, PI, 0)
                g.fill()
                g.fillStyle = 'rgba(255,214,140,.15)'
                g.beginPath()
                g.arc(x + 1, 40, 46, 0, 7)
                g.fill()
        f1, f2 = self.E.DAYFLOOR[d]
        fg = g.createLinearGradient(0, FT, 0, FT + D)
        fg.addColorStop(0, f2)
        fg.addColorStop(1, f1)
        g.fillStyle = fg
        g.fillRect(0, FT, w, D)
        if d == 'diner':
            for z in range(0, D, 22):
                x = ((z // 22) % 2) * 22
                while x < w:
                    g.fillStyle = 'rgba(30,30,34,.55)'
                    g.fillRect(x, FT + z, 22, 22)
                    x += 44
        else:
            g.fillStyle = 'rgba(60,56,52,.22)'
            for z in range(0, D, 28):
                g.fillRect(0, FT + z, w, 2)
            for z in range(0, D, 28):
                for x in range((z * 2) % 56, w, 56):
                    g.fillRect(x, FT + z, 2, 28)
            g.fillStyle = '#d9d4cc'
            g.fillRect(0, FT, w, 5)
            if d == 'cross':
                g.fillStyle = 'rgba(245,242,236,.75)'
                for z in range(30, D - 10, 26):
                    g.fillRect(jx(430), FT + z, 180, 13)
        g.fillStyle = '#2b2622'
        g.fillRect(0, FT + D, w, H - FT - D)
        g.fillStyle = '#46403a'
        g.fillRect(0, FT + D, w, 4)
        return c

    # ---------- interiors ----------
    def roomShell(self, R, o):
        w = math.ceil(R.w)
        c = Canvas(w, self.H)
        g = c
        b = R.camCfg.b if R.camCfg else O(y0=self.FT - 110, y1=self.FT + self.D)
        y0, y1, f0, f1 = jround(b.y0), jround(b.y1), jround(R.floorY[0]), jround(R.floorY[1])
        g.fillStyle = o['wall']
        g.fillRect(0, y0, w, f0 - y0)
        g.fillStyle = o['stripe']
        for x in range(3, w, 14):
            g.fillRect(x, y0, 5, f0 - y0)
        lt = g.createLinearGradient(0, y0, 0, f0)
        lt.addColorStop(0, 'rgba(0,0,0,.28)')
        lt.addColorStop(1, 'rgba(255,240,210,.06)')
        g.fillStyle = lt
        g.fillRect(0, y0, w, f0 - y0)
        g.fillStyle = o['trim']
        g.fillRect(0, y0, w, 5)
        g.fillRect(0, f0 - 6, w, 6)
        g.fillStyle = 'rgba(0,0,0,.3)'
        g.fillRect(0, y0 + 5, w, 1)
        g.fillRect(0, f0 - 7, w, 1)
        g.fillStyle = o['floor']
        g.fillRect(0, f0, w, f1 - f0)
        g.fillStyle = o['plank']
        y, i = f0, 0
        while y < f1:
            g.fillRect(0, y, w, 1)
            for x in range((i * 29) % 58, w, 58):
                g.fillRect(x, y, 1, 8)
            y += 8
            i += 1
        fl = g.createLinearGradient(0, f0, 0, f1)
        fl.addColorStop(0, 'rgba(0,0,0,.22)')
        fl.addColorStop(1, 'rgba(255,240,210,.05)')
        g.fillStyle = fl
        g.fillRect(0, f0, w, f1 - f0)
        g.fillStyle = '#17111a'
        g.fillRect(0, f1, w, y1 - f1)
        g.fillRect(0, y0, w, 2)
        g.fillRect(0, y0, 2, y1 - y0)
        g.fillRect(w - 2, y0, 2, y1 - y0)
        return O(c=c, g=g, w=w, f0=f0, f1=f1, y0=y0)

    def pDoor(self, g, x, f0, wd, ht, col, open_=False):
        g.fillStyle = '#2a1e18'
        g.fillRect(x - 3, f0 - ht - 3, wd + 6, ht + 3)
        g.fillStyle = '#120c10' if open_ else col
        g.fillRect(x, f0 - ht, wd, ht)
        if not open_:
            g.fillStyle = 'rgba(0,0,0,.18)'
            g.fillRect(x + 4, f0 - ht + 6, wd - 8, ht * .38)
            g.fillRect(x + 4, f0 - ht * .5, wd - 8, ht * .42)
            g.fillStyle = '#d8b56a'
            g.fillRect(x + wd - 7, f0 - ht * .5, 3, 3)

    def pFrame(self, g, x, y, w, h, inner):
        g.fillStyle = '#2a1e18'
        g.fillRect(x - 2, y - 2, w + 4, h + 4)
        g.fillStyle = inner
        g.fillRect(x, y, w, h)

    def interior_bedroom(self, R):
        s = self.roomShell(R, {'wall': '#4a5a66', 'stripe': '#46555f', 'trim': '#c9b48e', 'floor': '#7a5638', 'plank': '#5f4029'})
        g, f0 = s.g, s.f0
        wx, wy, ww, wh = 110, f0 - 80, 48, 32
        self.pFrame(g, wx, wy, ww, wh, '#2b3a5c')
        sk = g.createLinearGradient(0, wy, 0, wy + wh)
        sk.addColorStop(0, '#3a4a7a')
        sk.addColorStop(1, '#d08a5a')
        g.fillStyle = sk
        g.fillRect(wx, wy, ww, wh)
        g.fillStyle = '#1d1830'
        for x, h in ((0, 10), (7, 16), (14, 8), (20, 20), (29, 12), (36, 17), (42, 9)):
            g.fillRect(wx + x, wy + wh - h, 6, h)
        g.fillStyle = '#f0d08a'
        for x, y in ((9, 22), (22, 16), (23, 22), (38, 20)):
            g.fillRect(wx + x, wy + y, 1, 1)
        g.fillStyle = '#c9b48e'
        g.fillRect(wx + ww / 2 - 1, wy, 2, wh)
        g.fillRect(wx - 4, wy + wh + 2, ww + 8, 3)
        g.fillStyle = '#8e8a7e'
        for y in range(wy, wy + wh - 2, 3):
            g.fillRect(wx, y, ww, 2)
        g.fillStyle = '#5e5a52'
        g.fillRect(wx, wy + wh - 3, ww, 2)
        self.pFrame(g, 18, f0 - 90, 28, 38, '#d0703c')
        g.fillStyle = '#21182b'
        g.beginPath()
        g.arc(32, f0 - 74, 9, 0, 7)
        g.fill()
        g.fillStyle = '#efe6dc'
        g.fillRect(22, f0 - 60, 20, 3)
        self.pFrame(g, 54, f0 - 96, 22, 30, '#2f8f8a')
        g.fillStyle = '#efe6dc'
        g.fillRect(58, f0 - 91, 14, 9)
        g.fillStyle = '#21182b'
        g.fillRect(58, f0 - 78, 14, 2)
        g.fillRect(58, f0 - 74, 10, 2)
        self.pFrame(g, 90, f0 - 62, 10, 8, '#b8a888')
        g.fillStyle = '#d8a070'
        g.fillRect(92, f0 - 60, 2, 4)
        g.fillStyle = '#e8c860'
        g.fillRect(96, f0 - 60, 2, 4)
        self.pDoor(g, 170, f0, 36, 80, '#8a6440')
        g.fillStyle = '#21182b'
        g.fillRect(163, f0 - 34, 5, 32)
        g.fillStyle = '#d0703c'
        g.fillRect(164, f0 - 33, 3, 30)
        g.fillStyle = '#e8e0d0'
        g.fillRect(162, f0 - 30, 7, 2)
        g.fillRect(162, f0 - 8, 7, 2)
        cy = jround(self.sy(self.jz(226), 0))
        g.fillStyle = '#3a5a8a'
        g.fillRect(28, cy - 3, 18, 5)
        g.fillStyle = '#c8c0b0'
        g.fillRect(40, cy - 1, 14, 4)
        g.fillStyle = '#8a2a3a'
        g.fillRect(34, cy - 5, 9, 3)
        return s.c

    def interior_hall(self, R):
        s = self.roomShell(R, {'wall': '#6a5a4a', 'stripe': '#655546', 'trim': '#d8c8a0', 'floor': '#6e4a30', 'plank': '#563824'})
        g, w, f0, jx, jz = s.g, s.w, s.f0, self.jx, self.jz
        ry = jround(self.sy(jz(210), 0))
        g.fillStyle = '#7a3040'
        g.fillRect(40, ry, w - 80, jround(self.sy(jz(232), 0)) - ry)
        g.fillStyle = '#a8505a'
        g.fillRect(40, ry, w - 80, 2)
        self.pDoor(g, jround(jx(41)), f0, 34, 80, '#8a6440')
        self.pDoor(g, jround(jx(170)), f0, 34, 80, '#7a5a3a')
        self.pDoor(g, jround(jx(300)), f0, 34, 80, '#7a5a3a')
        self.pDoor(g, jround(jx(470)), f0, 40, 84, '#5a3a2a')
        g.fillStyle = 'rgba(240,200,120,.5)'
        g.fillRect(jround(jx(470)) + 12, f0 - 76, 16, 10)
        for x in (110, 240, 370, 420):
            self.pFrame(g, jround(jx(x)), f0 - 70, 24, 18, '#9a8a6a' if x % 20 else '#5a7a8a')
        return s.c

    def nightView(self, g, e):
        jx, jz, FT = self.jx, self.jz, self.FT
        x, y = jround(jx(e['pos']['x'])), jround(FT + jz(e['pos']['y']))
        ew, eh = jround(jx(e['size']['w'])), jround(jx(e['size']['h']))
        g.save()
        g.beginPath()
        g.rect(x, y - eh, ew, eh)
        g.clip()
        sk = g.createLinearGradient(0, y - eh, 0, y)
        sk.addColorStop(0, '#090b22')
        sk.addColorStop(.7, '#1e1a44')
        sk.addColorStop(1, '#3a2a5a')
        g.fillStyle = sk
        g.fillRect(x, y - eh, ew, eh)
        f = e.get('sprite') and self.HF(e['sprite'])
        if f:
            sx, by = x + jround(jx(e.get('sprite_x') or 0)), y + jround(jx(e.get('sprite_drop') or 0))
            xx = sx
            while xx < x + ew:
                self.hBlit(g, e['sprite'], xx, by - f['h'])
                xx += f['w']
            if sx > x:
                self.hBlit(g, e['sprite'], sx - f['w'], by - f['h'])
        else:
            if e.get('sprite'):
                self.report('night view sprite ' + e['sprite'], 'frame not found; engine draws code towers instead')
            Rn = rnd(x * 31 + y)
            for i in range(0, ew, 6):
                bh = jround(eh * (.3 + Rn() * .45))
                g.fillStyle = '#14122a'
                g.fillRect(x + i, y - bh, 5, bh)
                g.fillStyle = 'rgba(255,200,110,.75)'
                for _ in range(3):
                    if Rn() < .5:
                        g.fillRect(x + i + 1 + math.floor(Rn() * 3), y - bh + 3 + math.floor(Rn() * (bh - 5)), 1, 1)
        g.restore()

    def phImg(self, spec, w, h):
        key = json.dumps([spec, w, h], sort_keys=True)
        if key in self._pgr:
            return self._pgr[key]
        c = Canvas(w, h)
        g = c
        R = rnd((spec.get('seed') or 7) * 7919 + w)
        col = spec.get('color') or '#405060'
        kind = spec.get('kind')

        def ph_rgb(hx, a=None):
            cc = hex_rgb(hx or '#808080')
            return 'rgba(%d,%d,%d,%s)' % (jround(cc[0] * 255), jround(cc[1] * 255), jround(cc[2] * 255), 1 if a is None else a)
        TAU = 2 * PI
        if kind == 'sky':
            gr = g.createLinearGradient(0, 0, 0, h)
            gr.addColorStop(0, col)
            gr.addColorStop(1, spec.get('color2') or '#c08a6a')
            g.fillStyle = gr
            g.fillRect(0, 0, w, h)
            g.fillStyle = 'rgba(255,240,220,.6)'
            i = 0
            while i < w * h / 900:
                g.fillRect(math.floor(R() * w), math.floor(R() * h * .5), 1, 1)
                i += 1
        elif kind == 'hills':
            k1 = 1 + math.floor(R() * 2)
            k2 = 3 + math.floor(R() * 3)
            s1, s2 = R() * TAU, R() * TAU
            g.fillStyle = col
            g.beginPath()
            g.moveTo(0, h)
            for x in range(w + 1):
                g.lineTo(x, h * .45 - math.sin(TAU * k1 * x / w + s1) * h * .22 - math.sin(TAU * k2 * x / w + s2) * h * .08)
            g.lineTo(w, h)
            g.fill()
        elif kind == 'buildings':
            x = 0
            while x < w:
                bw = min(w - x, 8 + math.floor(R() * 18))
                bh = math.floor(h * (.35 + R() * .6))
                g.fillStyle = col
                g.fillRect(x, h - bh, bw, bh)
                g.fillStyle = ph_rgb(spec.get('lit') or '#f0c070', .85)
                y = h - bh + 3
                while y < h - 3:
                    xx = x + 2
                    while xx < x + bw - 2:
                        if R() < .3:
                            g.fillRect(xx, y, 1, 2)
                        xx += 4
                    y += 5
                x += bw + 1
        elif kind == 'trees':
            n = max(1, jround(w / 18))
            for i in range(n):
                tx = math.floor((i + .5) * w / n + (R() - .5) * 6)
                th = math.floor(h * (.5 + R() * .5))
                g.fillStyle = spec.get('trunk') or '#2a2018'
                g.fillRect(tx - 1, h - th * .35, 2, th * .35)
                g.fillStyle = col
                g.beginPath()
                g.moveTo(tx, h - th)
                g.lineTo(tx + 7, h - th * .3)
                g.lineTo(tx - 7, h - th * .3)
                g.fill()
        elif kind == 'poles':
            g.fillStyle = col
            g.fillRect(1, 0, 3, h)
            g.fillRect(0, 4, 6, 2)
            g.strokeStyle = ph_rgb(col, .8)
            g.lineWidth = 1
            g.beginPath()
            g.moveTo(5, 6)
            g.quadraticCurveTo(w / 2, 14, w, 6)
            g.stroke()
        elif kind == 'clouds':
            for i in range(3):
                cx = math.floor((i + .3 + R() * .4) * w / 3)
                cy = math.floor(h * (.3 + R() * .4))
                rw = 6 + R() * 12
                g.fillStyle = ph_rgb(col, .55)
                g.beginPath()
                g.ellipse(cx, cy, rw, rw * .4, 0, 0, TAU)
                g.ellipse(cx + rw * .5, cy - 2, rw * .6, rw * .35, 0, 0, TAU)
                g.fill()
        elif kind == 'mist':
            for x in range(w):
                a = (.18 + .14 * math.sin(TAU * 2 * x / w) + .08 * math.sin(TAU * 5 * x / w + 1)) * (spec.get('alpha', 1) if spec.get('alpha') is not None else 1)
                gr = g.createLinearGradient(0, 0, 0, h)
                gr.addColorStop(0, ph_rgb(col, 0))
                gr.addColorStop(.6, ph_rgb(col, a))
                gr.addColorStop(1, ph_rgb(col, a * .4))
                g.fillStyle = gr
                g.fillRect(x, 0, 1, h)
        else:
            g.fillStyle = col
            g.fillRect(0, 0, w, h)
        self._pgr[key] = c
        return c

    def phStatic(self, g, e, R):
        P = e['placeholder']
        w = math.ceil(R.w)
        jx, jz, FT = self.jx, self.jz, self.FT
        if P.get('kind') == 'frames':
            M = R.motion and R.motion.masks.get(P.get('mask'))
            if not M:
                return
            tk = max(1, jround(jx(P.get('thickness') or 2)))
            g.fillStyle = P.get('color') or '#c9b48e'
            for q in M:
                g.fillRect(q.x - tk, q.y - tk, q.w + 2 * tk, tk)
                g.fillRect(q.x - tk, q.y + q.h, q.w + 2 * tk, tk * 2)
                g.fillRect(q.x - tk, q.y, tk, q.h)
                g.fillRect(q.x + q.w, q.y, tk, q.h)
            return
        if P.get('kind') == 'floor':
            f0, f1 = (jround(v) for v in R.floorY)
            g.fillStyle = P.get('color') or '#4a3a30'
            g.fillRect(0, f0, w, f1 - f0)
            g.fillStyle = P.get('line') or 'rgba(0,0,0,.18)'
            for y in range(f0 + 6, f1, 8):
                g.fillRect(0, y, w, 1)
            return
        ps = e.get('pos') or {'x': 0, 'y': self.FY0}
        sz = e.get('size') or {'w': R.jw, 'h': 100}
        x, yb = jround(jx(ps['x'])), jround(FT + jz(ps['y']))
        ew, eh = jround(jx(sz['w'])), jround(jx(sz['h']))
        g.fillStyle = P.get('color') or '#3a3040'
        g.fillRect(x, yb - eh, ew, eh)
        if P.get('stripe'):
            g.fillStyle = P['stripe']
            g.fillRect(x, yb - jround(eh * .32), ew, max(1, jround(jx(P.get('stripe_h') or 4))))

    def kitBg(self, R, seg=None):
        jx, jz, FT = self.jx, self.jz, self.FT
        w = math.ceil(R.w)
        c = Canvas(w, self.H)
        g = c
        b = R.camCfg.b if R.camCfg else O(y0=0, y1=self.H)
        f0, f1 = (jround(v) for v in R.floorY)
        lst = seg['list'] if seg else (R.motion.order[0].seg if R.motion else R.bg)
        if not seg:
            g.fillStyle = '#17111a'
            g.fillRect(0, jround(b.y0), w, jround(b.y1 - b.y0))
        for e in lst:
            if e.get('placeholder'):
                self.phStatic(g, e, R)
                continue
            if e.get('exterior') == 'night':
                self.nightView(g, e)
                continue
            if e.get('exterior'):
                x, y = jround(jx(e['pos']['x'])), jround(FT + jz(e['pos']['y']))
                ew, eh = jround(jx(e['size']['w'])), jround(jx(e['size']['h']))
                sk = g.createLinearGradient(0, y - eh, 0, y)
                sk.addColorStop(0, '#3a4a7a' if e['exterior'] == 'dusk' else '#9fb8d0')
                sk.addColorStop(1, '#d08a5a' if e['exterior'] == 'dusk' else '#e8dcc0')
                g.fillStyle = sk
                g.fillRect(x, y - eh, ew, eh)
                g.fillStyle = '#4a4a58'
                for i in range(0, ew, 5):
                    bh = jround(eh * (.25 + ((i * 37) % 11) / 30))
                    g.fillRect(x + i, y - bh, min(4, ew - i), bh)
                g.fillStyle = '#2a2630'
                g.fillRect(x, y - 3, ew, 1)
                g.fillRect(x, y - eh * .45, ew, 1)
                continue
            f = self.HF(e.get('sprite'))
            if not f:
                self.report('background entry %s' % (e.get('sprite') or json.dumps(e)[:60]), 'frame not found in any environment atlas (engine skips it)')
                continue
            if e.get('floor'):
                y = f0
                while y < f1:
                    x = 0
                    while x < w:
                        self.hPart(g, e['sprite'], 0, 0, min(f['w'], w - x), min(f['h'], f1 - y), x, y)
                        x += f['w']
                    y += f['h']
                continue
            x0, yb = jround(jx(e['pos']['x'])), jround(FT + jz(e['pos']['y']))
            for r_ in range(e.get('rows') or 1):
                yr = yb - r_ * f['h']
                if e.get('repeat_x'):
                    x1 = jround(jx(e['to_x']) if e.get('to_x') is not None else w)
                    x = x0
                    while x < x1:
                        self.hPart(g, e['sprite'], 0, 0, min(f['w'], x1 - x), f['h'], x, yr - f['h'])
                        x += f['w']
                else:
                    self.hBlit(g, e['sprite'], x0, yr - f['h'])
        if (seg['last'] if seg else not R.motion):
            g.fillStyle = '#17111a'
            g.fillRect(0, f1, w, jround(b.y1) - f1)
            g.fillRect(0, jround(b.y0), w, 2)
            g.fillRect(0, jround(b.y0), 2, jround(b.y1 - b.y0))
            g.fillRect(w - 2, jround(b.y0), 2, jround(b.y1 - b.y0))
        return c

    def drawBg(self, R):
        if R.d in self.E.INTERIOR_KINDS:
            return {'kit': self.kitBg, 'bedroom': self.interior_bedroom, 'hall': self.interior_hall}[R.d](R)
        if R.env:
            return self.hEnvBg(R)
        if R.d in self.E.DAYFLOOR:
            return self.drawDayBg(R)
        self.report('background', "legacy palette backdrop (style d=%r, engine drawBg) is not ported; nothing drawn" % R.d)
        return None

    def drawPainting(self, pt):
        ctx = self.ctx
        if pt.image is None:
            return self.report('painted plate ' + pt.src, 'image file missing')
        scale = pt.height / pt.image.height
        ctx.drawImage(pt.image, 0, pt.top, pt.image.width * scale, pt.height)
        for layer in pt.layers:
            if layer.image is None:
                self.report('painted layer ' + layer.src, 'image file missing')
                continue
            if self.cond(layer.get('if')):
                ctx.drawImage(layer.image, layer['x'] * scale, pt.top + layer['y'] * scale,
                              layer.image.width * scale, layer.image.height * scale)

    # ---------- motion layers (frozen at the room-entry phase) ----------
    def layerDim(self, L):
        if L.size:
            return L.size
        f = L.sprite and self.HF(L.sprite)
        return O(w=f['w'], h=f['h']) if f else None

    def paintLayer(self, L, cx, cy):
        ctx, R = self.ctx, self.room
        dm = self.layerDim(L)
        if not dm:
            return self.report('motion layer ' + str(L.id), 'no size and sprite frame not found')
        M = R.motion
        rects = (L.mask and M.masks.get(L.mask)) or [O(x=0, y=0, w=max(R.w, self.W), h=self.H)]
        if not rects:
            return
        bx0 = min(q.x for q in rects)
        bx1 = max(q.x + q.w for q in rects)
        by0 = min(q.y for q in rects)
        by1 = max(q.y + q.h for q in rects)
        per = max(1, jround(dm.w + L.gap))
        pmod = lambda a, n: ((a % n) + n) % n  # noqa: E731
        ph = L.ph0
        if L.rx:
            ph = pmod(ph, per)
        ox = L.x0 - ph + cx * L.cf
        oy = L.yb - dm.h + 0 + cy * L.cfy
        if L.rx:
            ox = bx0 + pmod(ox - bx0, per) - per
        if L.ry:
            oy = by0 + pmod(oy - by0, dm.h) - dm.h
        ox, oy = jround(ox), jround(oy)
        im = self.phImg(L.ph_spec, dm.w, dm.h) if L.ph_spec else None
        ctx.save()
        ctx.beginPath()
        for q in rects:
            ctx.rect(q.x, q.y, q.w, q.h)
        ctx.clip()
        if L.alpha != 1:
            ctx.globalAlpha = L.alpha
        y = oy
        while (y < by1) if L.ry else (y == oy):
            x = ox
            while (x < bx1) if L.rx else (x == ox):
                if x + dm.w > bx0:
                    if im:
                        ctx.drawImage(im, x, y)
                    else:
                        self.hBlit(ctx, L.sprite, x, y)
                x += per
            y += dm.h
        ctx.restore()

    def drawMotion(self):
        R, V, ctx = self.room, self.V, self.ctx
        M = R.motion
        left = (V.vx - V.ox) / V.zoom
        top = (V.vy - V.oy) / V.zoom
        cx = left + V.vw / V.zoom / 2 - M.ax
        cy = 0 if M.ay is None else top + V.vh / V.zoom / 2 - M.ay
        for i, o in enumerate(M.order):
            if not i:
                continue
            if o.layer:
                self.paintLayer(o.layer, cx, cy)
                continue
            if not o.seg and i < len(M.order) - 1:
                continue
            c = self.cached(('seg', i), lambda: self.kitBg(R, {'list': o.seg, 'last': i == len(M.order) - 1}))
            ctx.drawImage(c, 0, 0)
        self.note('animated background layers are frozen at their room-entry phase')

    # ---------- props ----------
    def propSprite(self, P):
        for st in P.states or []:
            if st.get('light'):
                if self.room.lightCfg and any(L.id == st['light'] and self.lightOn(L) for L in self.room.lightCfg.sources):
                    return st['sprite']
            elif self.cond(st.get('if')):
                return st['sprite']
        return P.env

    def propBase(self, P, Rb=None):
        R = Rb or self.room
        if P.top:
            B = next((q for q in R.props if q.id == P.top.of), None)
            bf = B and self.HF(B.env if Rb else self.propSprite(B))
            if not B or not bf:
                # engine/prototype/index.code.html propBase: this guard is commented out, so the game throws here
                return None
            return {'x': B.cx + P.top.dx, 'y': self.sy(B.zf, 0) - bf['h'] + P.top.inset}
        return {'x': P.cx, 'y': P.wy if P.layer == 'wall' else self.sy(P.zf, 0)}

    def pdesc(self, P):
        return 'prop %s' % (P.id or P.label or P.env or '?')

    def drawKitProp(self, P):
        ctx = self.ctx
        n = self.propSprite(P)
        f = self.HF(n)
        if not f:
            return self.report(self.pdesc(P), 'state sprite %r not found in any environment atlas' % n)
        b = self.propBase(P)
        if b is None:
            return self.report(self.pdesc(P), 'on_top base %r missing or has no sprite (the game throws in propBase); not drawn' % P.top.of)
        if isinstance(f.get('pivot'), list):    # numeric pivot [x, y] (logical px from the frame top-left) sits on the base (engine drawKitProp)
            b = dict(x=b['x'] - f['pivot'][0] + f['w'] / 2, y=b['y'] - f['pivot'][1] + f['h'])
        if P.rot or (P.alpha is not None and P.alpha < 1):
            ctx.save()
            ctx.globalAlpha = P.alpha if P.alpha is not None else 1
            ctx.translate(jround(b['x']), jround(b['y'] - P.elev) - f['h'] / 2)
            ctx.rotate(P.rot or 0)
            self.hBlit(ctx, n, -jround(f['w'] / 2), -jround(f['h'] / 2))
            ctx.restore()
            return
        self.hBlit(ctx, n, jround(b['x'] - f['w'] / 2), jround(b['y'] - P.elev) - f['h'])

    def drawProp(self, P):
        scale = P.visualScale if P.visualScale is not None else 1
        if scale == 1:
            return self.drawPropUnscaled(P)
        ctx = self.ctx
        ctx.save()
        ctx.translate(P.cx, P.wy - (P.elev or 0))
        ctx.scale(scale, scale)
        ctx.translate(-P.cx, -(P.wy - (P.elev or 0)))
        try:
            return self.drawPropUnscaled(P)
        finally:
            ctx.restore()

    def drawPropUnscaled(self, P):
        ctx = self.ctx
        if P.cond and not self.cond(P.cond):
            return
        if P.hid:
            return
        m = P.m
        if P.env and (P.top or P.states or P.layer == 'wall' or P.elev):
            return self.drawKitProp(P)
        if P.label == 'necklace' and not P.env:  # practice-room placeholder (utilityPropPoint)
            base = P.top and next((q for q in self.room.props if q.id == P.top.of), None)
            ax, az = (base.cx + P.top.dx, base.zf) if base else (P.cx, P.zf)
            y = self.sy(az, 8)
            ctx.save()
            ctx.strokeStyle = '#d6b76b'
            ctx.lineWidth = 2
            ctx.beginPath()
            ctx.ellipse(ax, y, 11, 5, 0, 0, PI * 2)
            ctx.stroke()
            ctx.fillStyle = '#a75b76'
            ctx.fillRect(ax - 3, y + 2, 6, 6)
            ctx.restore()
            return
        if P.env:
            if P.wall:
                return  # drawn into the facade as a ground-floor anchor
            f = self.HF(P.env)
            G = self.room.env and self.room.env.grade
            if G:
                key = P.env + json.dumps(G, sort_keys=True)
                c = self._pgr.get(key)
                if c is None:
                    b = Canvas(f['w'], f['h'])
                    self.hBlit(b, P.env, 0, 0)
                    c = self._pgr[key] = self.hGrade(b, G)
                ctx.drawImage(c, jround(P.cx - f['w'] / 2), self.sy(P.zf, 0) - f['h'])
                return
            self.hBlit(ctx, P.env, jround(P.cx - f['w'] / 2), self.sy(P.zf, 0) - f['h'])
            return
        src = P.src or {}
        if not m['parts']:
            if src.get('sprite') and src['sprite'] != 'placeholder':
                why = 'sprite %r not found in any atlas' % src['sprite']
            else:
                why = 'no sprite'
            if P.label in self.E.PROPMAP and m.get('block') and P.solid:
                pass  # drawn by drawBlock as code furniture/block (content/props.json "block")
            elif P.label in self.E.PROPMAP:
                self.report(self.pdesc(P), '%s and content/props.json %r has no parts: nothing visible in game' % (why, P.label))
            elif P.solid:
                self.report(self.pdesc(P), '%s and label %r not in content/props.json: game draws a code placeholder block (%s)'
                            % (why, P.label, m.get('block')))
            else:
                self.report(self.pdesc(P), '%s and label %r not in content/props.json: nothing visible in game' % (why, P.label))
            return
        if src.get('sprite') and src['sprite'] != 'placeholder':
            self.report(self.pdesc(P), 'sprite %r not found in any atlas; game shows the props.json %r board art instead'
                        % (src['sprite'], P.label))
        if self.PIM is None:
            return self.report(self.pdesc(P), 'haven_props.png missing')
        by = self.sy(P.zf, P.elev or 0) - (m.get('lift') or 0)
        if m.get('beacon'):
            on = math.floor(self.t * 3) % 2
            ctx.fillStyle = 'rgba(255,150,40,.32)' if on else 'rgba(255,150,40,.1)'
            ctx.beginPath()
            ctx.arc(P.cx, by - P.sh + 8, 20 if on else 13, 0, 7)
            ctx.fill()
        if m.get('pole'):
            ctx.fillStyle = '#5b6168'
            ctx.fillRect(P.cx - 3, by - m['pole'], 6, m['pole'])
        for part in m['parts']:
            r, c = part[0], part[1]
            dx = part[2] if len(part) > 2 else 0
            dy = part[3] if len(part) > 3 else 0
            q = self.E.PROPR.get('%s_%s' % (r, c))
            if not q:
                self.report(self.pdesc(P), 'props.json cell %s_%s not on the prop board' % (r, c))
                continue
            w, h = q[2] * m['s'], q[3] * m['s']
            ctx.drawImage(self.PIM, q[0], q[1], q[2], q[3], jround(P.cx - w / 2 + dx * m['s'] / .5),
                          jround(by - (m.get('pole') or 0) - h - dy * m['s'] / .5), jround(w), jround(h))

    # ---------- blocks / things ----------
    def drawLamp(self, L, top):
        ctx = self.ctx
        x, yb, yh = jround(L.x), jround(self.sy(L.z, top)), jround(self.sy(L.z, L.h))
        on = self.lightOn(L)
        ctx.fillStyle = '#2e2a26'
        ctx.fillRect(x - 4, yb - 2, 9, 2)
        ctx.fillStyle = '#4a4038'
        ctx.fillRect(x - 1, yh + 2, 2, yb - yh - 2)
        ctx.fillStyle = '#6a5a40'
        ctx.fillRect(x - 1, yh - 3, 8, 4)
        ctx.fillStyle = '#8a7450'
        ctx.fillRect(x + 1, yh - 4, 5, 1)
        ctx.fillStyle = '#fff4c8' if on else '#5a5448'
        ctx.fillRect(x + 2, yh + 1, 3, 1)

    def furn(self, b):
        ctx, sy = self.ctx, self.sy
        x, w = jround(b.x), jround(b.w)
        yt, yf, yb = jround(sy(b.z, b.h)), jround(sy(b.z + b.d, b.h)), jround(sy(b.z + b.d, 0))
        k = b.k
        F = ctx.fillRect

        def fs(c):
            ctx.fillStyle = c
        if k == 'bed':
            fs('#3b2a22'); F(x, yt - 22, 6, yb - yt + 22); fs('#5a3e2c'); F(x + 6, yf, w - 6, yb - yf); fs('#46301f'); F(x + 6, yb - 3, w - 6, 3)
            fs('#e6e1d6'); F(x + 6, yt, w - 6, yf - yt); F(x + 6, yf, w - 6, 4)
            fs('#5f7fa6'); F(x + 24, yt + 2, w - 26, yf - yt + 5); fs('#4d6a8f')
            for i in range(4):
                F(x + 30 + i * 12, yt + 4 + (i % 2) * 6, 8, 3)
            fs('#f2efe8'); F(x + 9, yt + 4, 13, yf - yt - 10); fs('rgba(0,0,0,.15)'); F(x + 9, yt + 4 + yf - yt - 12, 13, 2)
        elif k == 'desk':
            fs('#8a6a48'); F(x, yt, w, yf - yt); fs('#5e4630'); F(x, yf, w, 4); F(x + 2, yf + 4, 4, yb - yf - 4); F(x + w - 6, yf + 4, 4, yb - yf - 4); F(x + w - 22, yf + 4, 18, 14)
            fs('#d8b56a'); F(x + w - 14, yf + 10, 3, 2)
            fs('#2a2630'); F(x + 24, yt + 3, 24, 12); fs('#3e3a48'); F(x + 24, yt + 3, 24, 2); fs('#1a1820'); F(x + 26, yt + 6, 9, 7)
            fs('#4a8a5a'); F(x + 37, yt + 6, 9, 5); fs('#c8a050'); F(x + 38, yt + 7, 2, 1); F(x + 42, yt + 8, 2, 1); fs('#b8b0a0'); F(x + 28, yt + 8, 5, 3)
            fs('#8a8a9a'); F(x + 20, yt + 14, 6, 2); fs('#d0703c'); F(x + 44, yt + 15, 4, 1)
            fs('#efe9dc'); F(x + w - 12, yt + 9, 9, 6)
            for L in self.propLights(b.prop):
                self.drawLamp(L, b.h)
        elif k == 'nightstand':
            fs('#7a5a3e'); F(x, yt, w, yf - yt); fs('#5a3e2c'); F(x, yf, w, yb - yf); fs('#d8b56a'); F(x + w / 2 - 1, yf + 8, 3, 2)
            fs('#3a6a3a'); F(x + 3, yt - 8, 3, 10); F(x + 7, yt - 10, 3, 12); fs('#5a8a4a'); F(x + 11, yt - 7, 3, 9)
            fs('#e8d8a8'); F(x + w - 7, yt - 6, 5, 5)
        elif k == 'storage_box':
            fs('#4a6a7a'); F(x, yt, w, yf - yt); fs('#365060'); F(x, yf, w, yb - yf); fs('#d0703c'); F(x + 3, yf + 5, w - 6, 2); fs('rgba(255,255,255,.18)'); F(x, yt, w, 1)

    def propLights(self, P):
        if not (P and P.id and self.room.lightCfg):
            return []
        return [L for L in self.room.lightCfg.sources if L.prop == P.id]

    def drawBlock(self, b):
        ctx, sy = self.ctx, self.sy
        if b.k == 'prop' or (b.k == 'collider' and b.art != 'hospital_wall'):
            return
        if b.k in ('bed', 'desk', 'nightstand', 'storage_box'):
            return self.furn(b)
        hospital = b.art == 'hospital_wall'
        height = 26 if hospital else b.h
        top, front = ['#8d9ba9', '#556471'] if hospital else (self.E.BK.get(b.k) or self.E.BK['stone'])
        x, yt, yf, yb = b.x, sy(b.z, height), sy(b.z + b.d, height), sy(b.z + b.d, 0)
        ctx.fillStyle = front
        ctx.fillRect(x, yf, b.w, yb - yf)
        ctx.fillStyle = top
        ctx.fillRect(x, yt, b.w, yf - yt)
        ctx.fillStyle = 'rgba(255,225,190,.18)'
        ctx.fillRect(x, yt, b.w, 2)
        ctx.fillStyle = 'rgba(0,0,0,.35)'
        ctx.fillRect(x, yf, b.w, 2)
        ctx.strokeStyle = 'rgba(10,6,14,.8)'
        ctx.lineWidth = 2
        ctx.strokeRect(x + 1, yt + 1, b.w - 2, yb - yt - 2)
        ctx.lineWidth = 1
        ctx.save()
        ctx.beginPath()
        ctx.rect(x, yf, b.w, yb - yf)
        ctx.clip()
        k = b.k
        if k in ('crate', 'crates'):
            ctx.strokeStyle = 'rgba(40,24,12,.7)'
            ctx.lineWidth = 3
            ctx.beginPath()
            ctx.moveTo(x + 4, yf + 4)
            ctx.lineTo(x + b.w - 4, yb - 4)
            ctx.stroke()
            yy = yf + 12
            while yy < yb:
                ctx.fillStyle = 'rgba(40,24,12,.4)'
                ctx.fillRect(x, yy, b.w, 1)
                yy += 12
        if k == 'bin':
            ctx.fillStyle = 'rgba(255,255,255,.12)'
            xx = x + 6
            while xx < x + b.w:
                ctx.fillRect(xx, yf, 2, yb - yf)
                xx += 10
        if k in ('stone', 'step'):
            ctx.fillStyle = 'rgba(0,0,0,.25)'
            yy, i = yf + 10, 0
            while yy < yb:
                ctx.fillRect(x, yy, b.w, 1)
                xx = x + (i % 2) * 14
                while xx < x + b.w:
                    ctx.fillRect(xx, yy - 10, 1, 10)
                    xx += 28
                yy += 10
                i += 1
        if k == 'stall':
            cc = ['#7a2e2e', '#e8dcc0']
            i = 0
            while i * 16 < b.w:
                ctx.fillStyle = cc[i % 2]
                ctx.fillRect(x + i * 16, yf, 16, 12)
                i += 1
            ctx.fillStyle = 'rgba(240,170,90,.5)'
            ctx.fillRect(x + 20, yf + 22, 8, 8)
            ctx.fillRect(x + 60, yf + 22, 8, 8)
        if k == 'gate':
            ctx.fillStyle = 'rgba(0,0,0,.25)'
            yy = yf
            while yy < yb:
                ctx.fillRect(x, yy, b.w, 2)
                yy += 7
        if k == 'couch':
            ctx.fillStyle = 'rgba(0,0,0,.2)'
            xx = x + b.w / 3
            while xx < x + b.w - 4:
                ctx.fillRect(xx, yf, 2, yb - yf)
                xx += b.w / 3
        if k == 'speaker':
            ctx.fillStyle = '#4a4a56'
            ctx.beginPath()
            ctx.arc(x + b.w / 2, yf + (yb - yf) * .35, 9, 0, 7)
            ctx.arc(x + b.w / 2, yf + (yb - yf) * .75, 6, 0, 7)
            ctx.fill()
        if k == 'counter':
            ctx.fillStyle = '#6a5a48'
            ctx.fillRect(x, yf, b.w, yb - yf)
            ctx.fillStyle = '#4a3e32'
            xx = x + 4
            while xx < x + b.w:
                ctx.fillRect(xx, yf + 4, 44, yb - yf - 8)
                xx += 48
            ctx.fillStyle = '#b89560'
            xx = x + 20
            while xx < x + b.w:
                ctx.fillRect(xx, yf + 10, 8, 3)
                xx += 48
        if k == 'fridge':
            ctx.fillStyle = 'rgba(0,0,0,.2)'
            ctx.fillRect(x, yf + (yb - yf) * .35, b.w, 2)
            ctx.fillRect(x + b.w - 10, yf + 10, 3, 20)
        if k == 'tank':
            ctx.fillStyle = 'rgba(0,0,0,.2)'
            yy = yf + 8
            while yy < yb:
                ctx.fillRect(x, yy, b.w, 2)
                yy += 16
        if k == 'planter':
            ctx.fillStyle = '#3a6a3a'
            ctx.fillRect(x + 6, yt - 14, b.w - 12, 16)
        if k in ('pipes', 'pipe'):
            yy = yf + 4
            while yy < yb:
                pg = ctx.createLinearGradient(0, yy, 0, yy + 20)
                pg.addColorStop(0, '#b08a58')
                pg.addColorStop(.4, '#7a5a38')
                pg.addColorStop(1, '#3a2818')
                ctx.fillStyle = pg
                ctx.fillRect(x, yy, b.w, 20)
                yy += 26
        ctx.restore()
        if k == 'table':
            cc = ['#e83a2e', '#e83a2e', '#d8d4cc']
            for i in range(5):
                ctx.fillStyle = cc[i % 3]
                ctx.fillRect(x + 10 + i * 16, yt + 6 + (i % 2) * 10, 6, 8)
        if k == 'gate':
            ctx.fillStyle = 'rgba(0,0,0,.25)'
            yy = yt
            while yy < yf:
                ctx.fillRect(x, yy, b.w, 2)
                yy += 7

    def drawPerson(self, x, y, face, o):
        ctx = self.ctx
        ctx.save()
        ctx.translate(x, y - 44)
        ctx.scale(face * 1.25, 1.25)
        ctx.translate(-10, -9)
        ctx.fillStyle = '#232a40'
        ctx.fillRect(4, 28, 5, 16)
        ctx.fillRect(11, 28, 5, 16)
        ctx.fillStyle = o['coat']
        ctx.fillRect(2, 13, 16, 22)
        ctx.fillStyle = 'rgba(0,0,0,.2)'
        ctx.fillRect(2, 13, 4, 22)
        ctx.fillStyle = o['skin']
        ctx.fillRect(5, 2, 11, 11)
        ctx.fillStyle = '#1a1418'
        ctx.fillRect(13, 6, 2, 2)
        ctx.fillStyle = o['hair']
        ctx.fillRect(3, 0, 14, 4)
        ctx.fillRect(12, 3, 8, 2)
        ctx.restore()

    def drawThing(self, o):
        ctx = self.ctx
        if o.painted:
            return
        x, y = o.x, self.sy(o.z, 0)
        if o.k == 'tim':
            ctx.fillStyle = 'rgba(0,0,0,.3)'
            ctx.beginPath()
            ctx.ellipse(x, y, 14, 4, 0, 0, 7)
            ctx.fill()
            self.drawPerson(x, y, -1, {'coat': '#5a3b2b', 'hair': '#1e1a18', 'skin': '#c99a78'})
        elif o.k in ('sign', 'lever', 'stairs', 'ladder'):
            self.report('interaction %s' % (o.label or o.k), 'code-drawn %r interaction is not ported' % o.k)

    # ---------- characters ----------
    def paintedActorLight(self, x, y):
        R = self.room
        layered = R.lightCfg.layered if R.lightCfg else None
        lighting = R.lightCfg if layered else (R.painting and not R.painting.lighting and R.lightCfg)
        if not lighting:
            return
        mean = lambda rgb: (rgb[0] + rgb[1] + rgb[2]) / 3  # noqa: E731
        light = mean(lighting.ambient)
        for s in lighting.sources:
            if self.lightOn(s):
                dist = math.hypot(x - s.x, (y - self.sy(s.z, s.h)) / s.aspect) / s.r
                if dist < 1:
                    light += mean(s.col) * s.i * self.lightFlicker(s) * ((1 - dist) if s.fall == 'linear' else (1 - dist * dist) ** 2)
        if layered:     # LightFX layered rooms tint each character; here only the brightness of that tint
            light = 1 + (light - 1) * layered.get('characters', 1)
        self.ctx.filter = 'brightness(%.3f)' % min(1.06, light)

    def activeHeroSeat(self):
        R = self.room
        C = R.heroSeating
        if not C or self.S.heroSeat != C.get('dialogue') or self.HERO != C.get('character') or not self.dlg:
            return None
        prop = next((P for P in R.props if P.id == C.get('booth')), None)
        atlas = self.E.META.get(C.get('atlas'))
        if not prop or not atlas:
            return None
        return O(config=C, prop=prop, atlas=atlas, depth=prop.zf + atlas['seating']['depth_offset'])

    def booth_cell(self):
        F = self.E.META.get('chuck_diner', {}).get('seating')
        return F, (self.E.PROPR.get(F['booth_cell']) if F else None)

    def drawSeatedHero(self, seat):
        ctx, E = self.ctx, self.E
        C, P, A = seat.config, seat.prop, seat.atlas
        seq = A['anims']['idle']
        name = seq[math.floor(self.t * A['fps']['idle']) % len(seq)]
        frame = E.frame('NSH:' + C['atlas'], name, bool(A['seating'].get('mirror')))
        if frame is None or self.PIM is None:
            self.report('hero seat ' + C['atlas'], 'seated frame %r missing' % name)
            return False
        F, q = self.booth_cell()
        sc = P.m['s']
        left = P.cx - q[2] * sc / 2
        top = self.sy(P.zf, P.elev or 0) - q[3] * sc
        ctx.save()
        self.paintedActorLight(P.cx, top + 30)
        ctx.drawImage(frame, jround(left + A['seating']['anchor'][0] * sc - A['ax']), jround(top + A['seating']['anchor'][1] * sc - A['ay']))
        ctx.restore()
        for x, y, w, h in F['foreground']:
            ctx.drawImage(self.PIM, q[0] + x, q[1] + y, w, h, jround(left + x * sc), jround(top + y * sc), jround(w * sc), jround(h * sc))
        return True

    def heroSpriteKey(self):
        R = self.room
        if R.heroSprite and self.E.has_frame('SPR:' + R.heroSprite, 'idle0'):
            return R.heroSprite
        for rule in (self.L.get('player') or {}).get('appearance') or []:   # engine heroLook(): first matching outfit rule
            if rule.get('character', self.HERO) == self.HERO and 'outfit' in rule and self.cond(rule.get('if')):
                key = self.HERO + '_' + rule['outfit'] if rule['outfit'] else self.HERO
                if self.E.has_frame('SPR:' + key, 'idle0'):
                    return key
                break
        if self.HERO == 'rose' and R.heroOutfit == 'rose_hospital' and self.E.has_frame('SPR:rose_hospital', 'idle0'):
            return 'rose_hospital'
        return self.HERO

    def drawHero(self):
        p, R = self.p, self.room
        if p.hidden or R.hideHero:
            return
        seat = self.activeHeroSeat()
        if seat and self.drawSeatedHero(seat):
            return
        scale = R.heroScale if R.heroScale is not None else 1
        if scale == 1:
            return self.drawHeroUnscaled()
        ctx = self.ctx
        ctx.save()
        ctx.translate(p.x, self.sy(p.z, p.y))
        ctx.scale(scale, scale)
        ctx.translate(-p.x, -self.sy(p.z, p.y))
        try:
            return self.drawHeroUnscaled()
        finally:
            ctx.restore()

    def drawHeroUnscaled(self):
        ctx, p, E, R = self.ctx, self.p, self.E, self.room
        sheet = self.heroSpriteKey()
        key = 'SPR:' + sheet
        if key not in E.atlases:
            self.report('hero ' + self.HERO, 'no hero atlas; the game falls back to Evan\'s sheet')
            key = 'SPR:evan'
        n = 'idle%d' % (math.floor(self.t * 5) % 7)
        if self.dlg and self.dlg[0].get('who') == self.HERO:
            n = 'talk%d' % (math.floor(self.t * 6) % 6)
        if self.HERO == 'evan' and E.has_frame('EVX', n):
            im = E.frame('EVX', n, p.face <= 0)
        elif E.has_frame(key, n):
            im = E.frame(key, n, p.face <= 0)
        else:
            im = E.frame(key, 'idle0', p.face <= 0)
        if im is None:
            return self.report('hero ' + self.HERO, 'idle frame missing')
        FX, FY = p.x, self.sy(p.z, p.y)
        ctx.save()
        ctx.translate(jround(FX), jround(FY))
        self.paintedActorLight(FX, FY - 30)
        if R.heroOutfit == 'hospital_placeholder':
            ctx.filter = 'grayscale(1) brightness(1.55)'
        AX, AY = E.META['alex']['ax'], E.META['alex']['ay']
        ctx.drawImage(im, -AX, -AY)
        ctx.restore()

    def npcSheetFrame(self, n, talking):
        E = self.E
        A = E.META.get(n.sheet) or {}
        mode = n.anim
        for st in n.animStates or []:
            if self.cond(st.get('if')):
                mode = st['anim']
                break
        anims = A.get('anims') or {}
        if talking and (mode + '_talk') in anims:
            mode = mode + '_talk'
        elif talking and mode == 'idle':
            mode = 'talk'
        if mode not in anims:
            self.report('npc %s (%s)' % (n.id, n.sheet), 'anim %r not in its sheet; game shows idle' % mode)
        fr = anims.get(mode) or anims.get('idle')
        if not fr:
            self.report('npc %s (%s)' % (n.id, n.sheet), 'sheet has no idle anim')
            return None
        fps = (A.get('fps') or {}).get(mode) or 4
        once = mode in ('spray', 'fold') or mode in (A.get('hold_last') or [])
        i = math.floor(self.t * fps)
        name = fr[min(i, len(fr) - 1) if once else i % len(fr)]
        return E.frame('NSH:' + n.sheet, name, not (n.face > 0 or A.get('no_mirror')))

    def drawNpc(self, n):
        scale = n.visualScale if n.visualScale is not None else 1
        if scale == 1:
            return self.drawNpcUnscaled(n)
        ctx = self.ctx
        ctx.save()
        ctx.translate(n.x, self.sy(n.z, 0))
        ctx.scale(scale, scale)
        ctx.translate(-n.x, -self.sy(n.z, 0))
        try:
            return self.drawNpcUnscaled(n)
        finally:
            ctx.restore()

    def drawChuckInBooth(self, n, talking):
        ctx, E = self.ctx, self.E
        P = next((q for q in self.room.props if q.id == n.boothProp), None)
        if not P or self.PIM is None:
            if not P:
                self.report('npc ' + str(n.id), 'booth_prop %r not in room; game draws the standing sprite' % n.boothProp)
            return False
        A = E.META.get('chuck_diner')
        mode = 'talk' if talking else 'idle'
        seq = A and A['anims'].get(mode)
        frame = seq and E.frame('NSH:chuck_diner', seq[math.floor(self.t * A['fps'][mode]) % len(seq)], False)
        if not frame:
            return False
        seat, q = A['seating'], E.PROPR[A['seating']['booth_cell']]
        by = self.sy(P.zf, P.elev or 0)
        sc = P.m['s']
        left, top = P.cx - q[2] * sc / 2, by - q[3] * sc
        ctx.save()
        self.paintedActorLight(n.x, self.sy(n.z, 0) - 40)
        ctx.drawImage(frame, jround(left + seat['anchor'][0] * sc - A['ax']), jround(top + seat['anchor'][1] * sc - A['ay']))
        ctx.restore()
        for x, y, w, h in seat['foreground']:
            ctx.drawImage(self.PIM, q[0] + x, q[1] + y, w, h, jround(left + x * sc), jround(top + y * sc), jround(w * sc), jround(h * sc))
        return True

    def drawNpcUnscaled(self, n):
        ctx, E, t = self.ctx, self.E, self.t
        talking = bool(self.dlg) and self.dlg[0].get('who') == n.name
        if n.boothProp and self.drawChuckInBooth(n, talking):
            return
        AX, AY = E.META['alex']['ax'], E.META['alex']['ay']
        if n.resting:
            frame = E.frame('SPR:alex', 'land0')
            ctx.save()
            ctx.translate(n.x - 23, self.sy(n.z, 14))
            ctx.rotate(PI / 2)
            ctx.drawImage(frame, -AX, -AY)
            ctx.restore()
            return
        if n.dance and not self.nearNpc(n):
            # engine: after drawing, face flips on every frame where floor(t*.5+x) changed since t-.016 (the first
            # frame at t=0 included), so a frame at time t shows the flips of the frames before it (60 fps)
            flips = math.floor((t - 1 / 60) * .5 + n.x) - math.floor(n.x - .008) if t > 0 else 0
            n.face = n.src_face * (-1 if flips % 2 else 1)
        im = None
        mirror = not n.face > 0
        if n.sheet:
            im = self.npcSheetFrame(n, talking)
        elif n.code == 'chuck':
            mode = 'seated_talk' if talking else 'seated_idle'
            im = E.frame('CHK', mode + str(math.floor(t * 5) % 3 if talking else math.floor(t * .8) % 4), mirror)
        elif n.seatedPose:
            sp = n.seatedPose
            im = E.frame('SPR:' + sp.get('atlas', ''), sp.get('frame', ''), False)
            if im is None:
                self.report('npc ' + str(n.id), 'seated_pose %s/%s not found' % (sp.get('atlas'), sp.get('frame')))
        elif n.code and n.code[0] == 'a':
            c = n.code
            mode = 'talk' if talking else 'idle'

            def nf(m):
                k = 0
                while E.has_frame('NS', '%s_%s%d' % (c, m, k)):
                    k += 1
                return k
            rate = 6 if mode == 'talk' else 2.2
            key = '%s_%s%d' % (c, mode, math.floor(t * rate + n.x * .013) % max(1, nf(mode)))
            im = E.frame('NS', key, mirror)
        else:
            c = n.code or 'x7'
            if c[0] == 'x':
                im = E.frame('NS', c, mirror)
            else:
                mode = 'talk' if talking else (n.idleAnim or 'idle')
                fps = 4 if mode == 'dance' else 5 if mode == 'talk' else 1.3
                im = E.frame('NS', '%s_%s%d' % (c, mode, math.floor(t * fps + n.x * .013) % 2), mirror)
        if im is None:
            return self.report('npc %s (%s)' % (n.id, n.character), 'no frame for code %r; nothing drawn in game either' % n.code)
        if n.code == 'x7' and n.character not in E.CHARMAP and not n.src.get('sprite') and not n.seatedPose:
            self.report('npc %s' % n.id, 'character %r has no sheet or CHARMAP entry; game shows generic NPC x7' % n.character)
        nos = n.sheet and n.anim in ((E.META.get(n.sheet) or {}).get('no_shadow') or [])
        if n.clipBelow is None and not nos:
            ctx.fillStyle = 'rgba(0,0,0,.3)'
            ctx.beginPath()
            ctx.ellipse(n.x, self.sy(n.z, n.y or 0), 20 if n.sit else 13, 4, 0, 0, 7)
            ctx.fill()
        ctx.save()
        self.paintedActorLight(n.x, self.sy(n.z, n.y or 0) - 30)
        if n.clipBelow is not None:
            ctx.beginPath()
            ctx.rect(0, self.room.painting.top, self.room.w, n.clipBelow - self.room.painting.top)
            ctx.clip()
        breathe = jround(math.sin(t * 2 + n.x) * .6) if (n.code or 'x')[0] == 'x' and not n.sit else 0
        if n.shade:
            ctx.globalAlpha = .85
        if n.anim == 'collapsed' and not n.sheet:
            ctx.save()
            ctx.translate(jround(n.x), jround(self.sy(n.z, n.y or 0)))
            ctx.rotate(n.face * min(1, t / .4) * PI / 2)
            ctx.drawImage(im, -AX, -AY)
            ctx.restore()
        else:
            A_ = n.sheet and E.META.get(n.sheet)
            ax = A_['ax'] if A_ and A_.get('ax') is not None else AX
            ay = A_['ay'] if A_ and A_.get('ay') is not None else AY
            ctx.drawImage(im, jround(n.x - ax), jround(self.sy(n.z, n.y or 0) - ay + breathe))
        ctx.restore()

    def nearNpc(self, n):
        p = self.p
        return not p.hidden and abs(p.x - n.x) < 46 and abs(p.z - n.z) < (40 if n.sit else 26) and p.y < 40

    # ---------- collision helpers (hero placement / depth) ----------
    def solids(self):
        return [b for b in self.room.blocks if b.k != 'gate']

    @staticmethod
    def ov(x, z, b):
        return x - 10 < b.x + b.w and x + 10 > b.x and z - 6 < b.z + b.d and z + 6 > b.z

    def topUnder(self, x, z):
        g = 0
        for b in self.solids():
            if self.ov(x, z, b):
                g = max(g, b.h)
        return g

    def groundAt(self, x, z, ref):
        g = 0
        for b in self.solids():
            if self.ov(x, z, b) and ref >= b.h - 5:
                g = max(g, b.h)
        return g

    def heroKey(self):
        seat = self.activeHeroSeat()
        if seat:
            return seat.depth
        p = self.p
        k = p.z
        for b in self.solids():
            if self.ov(p.x, p.z, b) and p.y >= b.h - 6:
                k = max(k, b.z + b.d + .5)
        return k

    # ---------- lighting ----------
    def lightFlicker(self, L):
        f = L.get('flicker')
        if not f:
            return 1
        q = self.t * f.get('speed', 5) + f.get('seed', 0)
        wave = (math.sin(q) + .5 * math.sin(q * 2.31) + .25 * math.sin(q * 5.13)) / 1.75
        return 1 - max(0, min(1, f.get('amount', .2))) * (.5 + .5 * wave)

    def applyLighting(self, alpha=1.0):
        R, V, ctx, LS = self.room, self.V, self.ctx, self.E.LSCALE
        Lc = R.lightCfg
        w, h = math.ceil(V.vw / LS), math.ceil(V.vh / LS)
        lc = Canvas(w, h)
        lc.fillStyle = 'rgb(%d,%d,%d)' % tuple(jround(v * 255) for v in Lc.ambient)
        lc.fillRect(0, 0, w, h)
        lc.globalCompositeOperation = 'lighter'
        on = [L for L in Lc.sources if self.lightOn(L)]
        for L in on:
            sx, sy_ = self.w2s(L.x, self.sy(L.z, L.h))
            rr = L.r * V.zoom / LS
            if rr <= 0:
                continue
            lc.save()
            lc.translate((sx - V.vx) / LS, (sy_ - V.vy) / LS)
            lc.scale(1, L.aspect)
            g = lc.createRadialGradient(0, 0, 0, 0, 0, rr)
            for k in range(9):
                tt = k / 8
                f = 1 - tt if L.fall == 'linear' else (1 - tt * tt) * (1 - tt * tt)
                g.addColorStop(tt, 'rgb(%d,%d,%d)' % tuple(jround(255 * min(1, v * L.i * self.lightFlicker(L) * f)) for v in L.col))
            lc.fillStyle = g
            lc.fillRect(-rr, -rr, 2 * rr, 2 * rr)
            lc.restore()
        ctx.save()
        ctx.setTransform(1, 0, 0, 1, 0, 0)
        x, y, cw, ch = self.lightRect()
        ctx.beginPath()
        ctx.rect(x, y, cw, ch)
        ctx.clip()
        ctx.globalCompositeOperation = 'multiply'
        ctx.globalAlpha = min(1, alpha)
        ctx.imageSmoothingEnabled = True
        ctx.drawImage(lc, 0, 0, w, h, V.vx, V.vy, w * LS, h * LS)
        ctx.globalAlpha = 1
        ctx.globalCompositeOperation = 'lighter'
        for L in on:
            if L.glow > 0:
                sx, sy_ = self.w2s(L.x, self.sy(L.z, L.h))
                gr = 6 * V.zoom
                g = ctx.createRadialGradient(sx, sy_, 0, sx, sy_, gr)
                g.addColorStop(0, 'rgba(%d,%d,%d,%s)' % (tuple(jround(v * 255) for v in L.col) + (min(1, L.glow * self.lightFlicker(L)),)))
                g.addColorStop(1, 'rgba(0,0,0,0)')
                ctx.fillStyle = g
                ctx.fillRect(sx - gr, sy_ - gr, 2 * gr, 2 * gr)
        ctx.restore()

    def lightRect(self):
        V = self.V
        x0, y0, x1, y1 = V.vx, V.vy, V.vx + V.vw, V.vy + V.vh
        if V.cfg:
            b = V.cfg.b
            ax, ay = self.w2s(b.x0, b.y0)
            cx, cy = self.w2s(b.x1, b.y1)
            x0, y0 = max(x0, jround(ax)), max(y0, jround(ay))
            x1, y1 = min(x1, jround(cx)), min(y1, jround(cy))
        return x0, y0, max(0, x1 - x0), max(0, y1 - y0)

    def w2s(self, wx, wy):
        V = self.V
        return V.ox + V.zoom * wx, V.oy + V.zoom * wy

    # ---------- frame ----------
    def pick_spawn(self, R, spawn):
        if spawn:
            if spawn not in R.spawns:
                raise ValueError('Unknown spawn %r in room %s; available: %s' % (spawn, R.id, ', '.join(R.spawns) or 'none'))
            return spawn
        if 'arrival' in R.spawns:
            return 'arrival'
        pl = self.L.get('player') or {}
        if pl.get('start_room') == R.id and pl.get('start_spawn') in R.spawns:
            return pl['start_spawn']
        return next(iter(R.spawns), None)

    def setup(self, room_id, spawn=None):
        if room_id not in self.ROOMS:
            raise ValueError('Unknown room %r; available: %s' % (room_id, ', '.join(self.ROOMS)))
        self.rk = room_id
        R = self.room = self.ROOMS[room_id]
        self.spawn = self.pick_spawn(R, spawn)
        sp = R.spawns.get(self.spawn) if self.spawn else None
        self.p = O(x=sp.x if sp else R.w / 2, z=sp.z if sp else 100, y=0, face=1, hidden=not self.show_hero)
        if not sp and self.show_hero:
            self.note('room has no spawns; hero hidden')
            self.p.hidden = True
        self.p.y = max(self.p.y, self.topUnder(self.p.x, self.p.z))
        if self.want_seat:
            C = R.heroSeating
            if not C:
                raise ValueError('Room %s has no hero_seating; --seated needs one' % room_id)
            self.S.heroSeat = C.get('dialogue')
            self.dlg = [{'who': ''}]
        self._cache = {}
        self.set_view('full')
        return self

    def set_view(self, view='full', target=None):
        """Frame the output. 'full': the whole room (camera bounds x zoom, or max(room, screen) x H at zoom 1).
        'camera': the game's own 960x544 camera frame, following `target` (world x; default the hero) like camFrame."""
        R, W, H = self.room, self.W, self.H
        C = R.camCfg
        self.view = view
        if view == 'camera':
            tx = self.p.x if target is None else target
            if C:
                spx, spy = W / C.zoom, H / C.zoom
                axis = lambda lo, hi, span, want: (lo + hi) / 2 - span / 2 if hi - lo <= span else max(lo, min(hi - span, want))  # noqa: E731
                wx = (C.center.x if C.center else (C.b.x0 + C.b.x1) / 2) - spx / 2 if C.mode == 'fixed' and target is None else tx - spx / 2
                wy = (C.center.y if C.center else (C.b.y0 + C.b.y1) / 2) - spy / 2 if C.mode == 'fixed' else self.sy(self.p.z, 0) - 33 - spy / 2
                camX, camY = axis(C.b.x0, C.b.x1, spx, wx), axis(C.b.y0, C.b.y1, spy, wy)
                self.V = O(zoom=C.zoom, vx=0, vy=0, vw=W, vh=H, ox=-jround(camX * C.zoom), oy=-jround(camY * C.zoom),
                           legacy=False, cfg=C, lit=bool(R.lightCfg))
            else:
                camX = max(0, min((R.w or W) - W, tx - W / 2))
                self.V = O(zoom=1, vx=0, vy=0, vw=W, vh=H, ox=-jround(camX), oy=0, legacy=True, cfg=None, lit=bool(R.lightCfg))
            self.camX = camX
            self.ctx = Canvas(W, H)
            return self
        if C:
            b = C.b
            W_ = math.ceil((b.x1 - b.x0) * C.zoom)
            H_ = math.ceil((b.y1 - b.y0) * C.zoom)
            span_x, span_y = W_ / C.zoom, H_ / C.zoom
            camX = (b.x0 + b.x1) / 2 - span_x / 2 if b.x1 - b.x0 <= span_x else b.x0
            camY = (b.y0 + b.y1) / 2 - span_y / 2 if b.y1 - b.y0 <= span_y else b.y0
            self.V = O(zoom=C.zoom, vx=0, vy=0, vw=W_, vh=H_, ox=-jround(camX * C.zoom), oy=-jround(camY * C.zoom),
                       legacy=False, cfg=C, lit=bool(R.lightCfg))
        else:
            W_, H_ = max(math.ceil(R.w), self.W), self.H  # the game's frame is never narrower than the screen
            camX = 0
            self.V = O(zoom=1, vx=0, vy=0, vw=W_, vh=H_, ox=0, oy=0, legacy=True, cfg=None, lit=bool(R.lightCfg))
        self.camX = camX
        self.ctx = Canvas(W_, H_)
        return self

    def cached(self, key, make):
        if key not in self._cache:
            self._cache[key] = make()
        return self._cache[key]

    def draw(self):
        R, V, ctx, FT, W, H, D, sy = self.room, self.V, self.ctx, self.FT, self.W, self.H, self.D, self.sy
        # ambient prop motion at time t (updateAmbientProps)
        for P in R.props:
            m = P.ambientMotion
            if m:
                phase = self.t * 2 * PI / max(1, m.get('period_s') or 12) + (m.get('phase') or 0)
                P.cx = m['x0'] + math.sin(phase) * self.jx(m.get('range_x') or 0)
                P.elev = m['e0'] + math.sin(phase * 2) * (m.get('bob') or 0) * self.K
        cx = jround(self.camX)
        C = V.cfg
        full_w = max(R.w or W, W)
        ctx.save()
        if C:
            ctx.fillStyle = C.fill
            ctx.fillRect(0, 0, ctx.width, ctx.height)
            ax, ay = self.w2s(C.b.x0, C.b.y0 - self.E.CAM_HEADROOM)
            bx, by = self.w2s(C.b.x1, C.b.y1)
            x0, y0 = max(V.vx, jround(ax)), max(V.vy, jround(ay))
            x1, y1 = min(V.vx + V.vw, jround(bx)), min(V.vy + V.vh, jround(by))
            ctx.beginPath()
            ctx.rect(x0, y0, max(0, x1 - x0), max(0, y1 - y0))
            ctx.clip()
            ctx.imageSmoothingEnabled = False
        ctx.translate(V.ox, V.oy)
        if V.zoom != 1:
            ctx.scale(V.zoom, V.zoom)
        if R.d in self.E.DAYFLOOR:
            if R.d != 'diner':
                cam = self.view == 'camera'
                if R.env and R.env.sky:
                    par = R.env.par
                    width = W + math.ceil((full_w - W) * par) + 4 if cam else full_w + 4
                    sk = self.cached(('sky', width), lambda: self.hSky(R, width))
                    if par != 1 and not cam:
                        self.note('parallax sky (%s, parallax %s) drawn as at camera x=0 across the full room'
                                  % (R.env.sky, R.env.par))
                else:
                    par = .25
                    width = W + math.ceil((full_w - W) * .25) + 4 if cam else full_w + 4
                    sk = self.cached(('sky', width), lambda: self.skyFor(R, width))
                    if not cam:
                        self.note('code-drawn sky drawn at full room width (in game it is %d px wide and scrolls at 0.25)'
                                  % (W + math.ceil((full_w - W) * .25) + 4))
                ctx.drawImage(sk, cx - jround(cx * par) if cam else 0, 0)
            else:
                ctx.fillStyle = '#efe2c8'
                ctx.fillRect(cx, 0, W if self.view == 'camera' else full_w, FT)
        if R.painting:
            self.drawPainting(R.painting)
        else:
            bg = self.cached('bg', lambda: self.drawBg(R))
            if bg is not None:
                ctx.drawImage(bg, 0, 0)
        if R.motion:
            self.drawMotion()
        if R.lightCfg and R.lightCfg.layered:   # LightFX "influence" rooms: the map lights the background only (engine/shared/lightfx.js)
            if R.lightCfg.layered.get('background', 1) > .02:
                self.applyLighting(R.lightCfg.layered.get('background', 1))
            self.note('layered lighting: background map and character brightness are drawn; tint colour, zones, emissive glow and particles are not')
        for P in R.props:
            if P.layer == 'wall':
                self.drawProp(P)
        # (pits and vents only exist in code-built legacy rooms)
        for o in R.things:
            if o.k == 'hatch':
                self.report('interaction %s' % (o.label or o.k), 'code-drawn hatch is not ported')
        if R.fog:
            self.drawFog('back')
        p = self.p
        seat = self.activeHeroSeat()
        gy = max(0, self.groundAt(p.x, p.z, p.y + 1))
        if not seat and not p.hidden and not R.hideHero:
            ctx.fillStyle = 'rgba(0,0,0,.35)'
            ctx.beginPath()
            ctx.ellipse(p.x, sy(p.z, gy), 14 - min(8, (p.y - gy) * .06), 4, 0, 0, 7)
            ctx.fill()
        lst = []
        for b in R.blocks:
            lst.append((b.z + b.d, b.h, len(lst), lambda b=b: self.drawBlock(b)))
        for P in R.props:
            if P.layer != 'wall':
                lst.append((P.zf + (P.sortOff or 0), 0, len(lst), lambda P=P: self.drawProp(P)))
        for o in R.things:
            if o.k != 'hatch':
                lst.append((o.z, 0, len(lst), lambda o=o: self.drawThing(o)))
        for n in R.npcs:
            if not n.cond or self.cond(n.cond):
                lst.append((n.z + (18 if n.sit else 0) + (n.sortOff or 0), n.y or 0, len(lst), lambda n=n: self.drawNpc(n)))
        lst.append((self.heroKey(), p.y, len(lst), self.drawHero))
        lst.sort(key=lambda e: (e[0], e[1], e[2]))
        for e in lst:
            e[3]()
        if R.fog:
            self.drawFog('front')
        if R.d == 'walkway':
            ctx.fillStyle = '#2a2230'
            ctx.fillRect(0, sy(196, 40), full_w, 5)
            for x in range(8, full_w, 26):
                ctx.fillRect(x, sy(196, 40), 3, 40)
            ctx.fillStyle = 'rgba(0,0,0,.35)'
            ctx.fillRect(840, FT - 150, 120, D + 150)
        if R.d == 'apt':
            ctx.fillStyle = 'hsla(%s,80%%,60%%,.05)' % ((self.t * 40) % 360)
            ctx.fillRect(0, 0, full_w, H)
        if R.d == 'steam':
            g = ctx.createRadialGradient(p.x, sy(p.z, p.y) - 30, 60, p.x, sy(p.z, p.y) - 30, 480)
            g.addColorStop(0, 'rgba(0,0,0,0)')
            g.addColorStop(1, 'rgba(0,0,0,.5)')
            ctx.fillStyle = g
            ctx.fillRect(0, 0, full_w, H)
        if V.lit and not R.lightCfg.layered and (not R.painting or R.painting.lighting):
            self.applyLighting()
        ctx.restore()
        if R.d == 'diner':
            ctx.fillStyle = 'rgba(255,190,110,.07)'
            ctx.fillRect(0, 0, ctx.width, ctx.height)
        if R.encounters:
            self.note('encounter enemies spawn during play and are not shown')
        if (self.L.get('player') or {}).get('status') == 'drunk':
            self.note('drunk double-vision ghost (player state, 15% frame echo) is not drawn')
        perc = self.L.get('perception')
        if perc:
            self.note('perception presentation (vignette/tint/intrusions) is a play-state overlay and is not drawn')
        for msg in sorted(ctx.notes):
            self.note(msg)
        return ctx
