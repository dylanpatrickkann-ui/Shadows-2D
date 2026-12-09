"""Fog generator and sprite merge (tools/fog.py). Python + Pillow + numpy only.

    python tests/fog/test_fog.py
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import fog  # noqa: E402


def alpha(im):
    return np.asarray(im)[..., 3].astype(int)


def premul(im):
    a = np.asarray(im.convert('RGBA'), np.float64) / 255
    a[..., :3] *= a[..., 3:4]
    return a


class FogBankTests(unittest.TestCase):
    def test_seeded_and_reproducible(self):
        a = fog.make_fog(seed=7)
        self.assertTrue((np.asarray(a) == np.asarray(fog.make_fog(seed=7))).all())
        self.assertFalse((np.asarray(a) == np.asarray(fog.make_fog(seed=8))).all())

    def test_size_and_shapes(self):
        for shape in fog.SHAPES:
            im = fog.make_fog(width=200, height=50, shape=shape)
            self.assertEqual(im.size, (200, 50))
            self.assertEqual(im.mode, 'RGBA')
            self.assertGreater(alpha(im).max(), 0, shape)

    def test_opacity_caps_alpha(self):
        for op in (.2, .5, .9):
            self.assertLessEqual(alpha(fog.make_fog(opacity=op, texture=0)).max(), round(op * 255) + 1)
        self.assertGreater(alpha(fog.make_fog(opacity=.9)).sum(), alpha(fog.make_fog(opacity=.3)).sum())

    def test_thickness_fills_more_height(self):
        def coverage(t):
            a = alpha(fog.make_fog(thickness=t, seed=3, taper=0))
            return (a > 20).sum(axis=0).mean()
        c = [coverage(t) for t in (.2, .5, .8)]
        self.assertLess(c[0], c[1])
        self.assertLess(c[1], c[2])
        self.assertLess(abs(c[1] / 96 - .5), .15)  # mean filled height tracks thickness

    def test_bank_sits_on_the_bottom_with_soft_top(self):
        a = alpha(fog.make_fog(height=100, thickness=.5, taper=0, texture=0, billow=0, puffs=0))
        self.assertEqual(a[:30].max(), 0)           # nothing in the top 30%
        self.assertGreater(a[70:90].mean(), 120)    # dense in the lower body
        mid = a[:, 100]
        self.assertGreater(len(np.unique(mid[40:60])), 4)  # gradual edge, not a hard line

    def test_tile_is_seamless(self):
        a = alpha(fog.make_fog(width=300, tile=True, seed=5)).astype(float)
        seam = np.abs(a[:, 0] - a[:, -1]).mean()
        inner = np.abs(np.diff(a, axis=1)).mean()
        self.assertLess(seam, inner * 3 + 1)

    def test_levels_quantise(self):
        self.assertLessEqual(len(np.unique(alpha(fog.make_fog(levels=5)))), 5)

    def test_bad_values_rejected(self):
        with self.assertRaises(ValueError):
            fog.make_fog(shape='cloud')
        with self.assertRaises(ValueError):
            fog.make_fog(opacity=1.5)


class MergeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = fog.make_fog(width=320, height=150, thickness=.6, opacity=.8, seed=2, taper=0)

    def test_fog_untouched_away_from_sprites(self):
        im, placed = fog.merge(self.bank, [{'src': 'haven_lamp_01', 'at': (100, 146), 'opacity': .7, 'embed': .5}])
        x, y, w, h = placed[0]['box']
        d = np.abs(premul(im) - premul(self.bank)) * 255
        d[y:y + h, x:x + w] = 0
        self.assertLess(d.max(), 1)

    def test_plain_sprite_is_unchanged(self):
        sprite, _ = fog.load_sprite('haven_lamp_01')
        im, placed = fog.merge(self.bank, [{'src': 'haven_lamp_01', 'at': (100, 146), 'opacity': 1, 'fade': 0,
                                            'haze': 0, 'embed': 0}])
        x, y, w, h = placed[0]['box']
        s = np.asarray(sprite)[..., 3] == 255
        self.assertTrue((np.asarray(im)[y:y + h, x:x + w][s] == np.asarray(sprite)[s]).all())

    def test_transparency_and_embedding(self):
        def sprite_alpha(**kw):
            spec = dict({'src': 'haven_lamp_01', 'at': (100, 146), 'opacity': 1, 'fade': 0, 'haze': 0, 'embed': 0}, **kw)
            im, placed = fog.merge(fog.make_fog(width=320, height=150, opacity=0.001), [spec])
            x, y, w, h = placed[0]['box']
            return alpha(im)[y:y + h, x:x + w].astype(float)
        full = sprite_alpha()
        self.assertGreater(full.sum(), sprite_alpha(opacity=.5).sum() * 1.8)
        faded = sprite_alpha(fade=.5)
        self.assertLess(faded[-10:].sum(), full[-10:].sum() * .1)       # bottom dissolves
        self.assertGreater(faded[:20].sum(), full[:20].sum() * .95)      # top stays

    def test_embed_veils_sprite_without_extra_fog(self):
        def region(embed):
            im, placed = fog.merge(self.bank, [{'src': 'haven_lamp_01', 'at': (160, 146), 'opacity': 1, 'fade': 0,
                                                'haze': 0, 'embed': embed}])
            x, y, w, h = placed[0]['box']
            return np.asarray(im)[y:y + h, x:x + w].astype(float), (x, y, w, h)
        front, box = region(0)
        veiled, _ = region(1)
        sprite, _ = fog.load_sprite('haven_lamp_01')
        s = np.asarray(sprite)[..., 3] == 255
        fc = fog.fog_color(premul(self.bank)) * 255
        # with all fog in front, opaque sprite pixels move toward the fog colour where the bank is dense
        d0 = np.abs(front[s][:, :3] - fc).mean()
        d1 = np.abs(veiled[s][:, :3] - fc).mean()
        self.assertLess(d1, d0)

    def test_haze_pulls_toward_fog_colour(self):
        sprite, _ = fog.load_sprite('haven_lamp_01')
        px = premul(sprite)
        c = np.array([.6, .66, .75])
        hazed = fog.transparency(px, haze=1, haze_color=c)
        a = px[..., 3] > 0
        self.assertTrue(np.allclose(hazed[a][:, :3] / hazed[a][:, 3:4], c, atol=1e-6))

    def test_character_frames_anchor_at_feet(self):
        # the cell at the atlas's native resolution, with the feet anchor in the same pixels: (56, 108) of a 112 px
        # logical cell, i.e. (224, 432) of the res-4 illustrated Evan cell (448 px); res recorded for merge()
        from roomrender.engine import Engine
        res = Engine().atlases['SPR:evan']['meta'].get('res', 1)
        im, (ax, ay) = fog.load_sprite('SPR:evan:idle0')
        self.assertEqual(im.info.get('res', 1), res)
        self.assertEqual(im.size, (112 * res, 112 * res))
        self.assertEqual((ax, ay), (56 * res, 108 * res))

    def test_unknown_sprite_is_an_error(self):
        for src in ('no_such_frame_01', 'SPR:evan:nope', 'NOPE:x', 'missing.png'):
            with self.assertRaises(ValueError):
                fog.load_sprite(src)

    def test_sprite_spec(self):
        d = fog.parse_sprite_spec('SPR:evan:idle0@10,20,opacity=.5,fade_from=top,flip', {'embed': .3})
        self.assertEqual((d['src'], d['at'], d['opacity'], d['fade_from'], d['flip'], d['embed']),
                         ('SPR:evan:idle0', (10.0, 20.0), .5, 'top', True, .3))


class CliTests(unittest.TestCase):
    def test_bank_merge_preview(self):
        with tempfile.TemporaryDirectory() as td:
            td = Path(td)
            tool = str(ROOT / 'tools/fog.py')
            run = lambda *a: subprocess.run([sys.executable, tool, *a], capture_output=True, text=True, timeout=300)  # noqa: E731
            p = run('bank', '--width', '240', '--height', '80', '--variants', '2', '-o', str(td / 'b.png'))
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertTrue((td / 'b_v1.png').is_file() and (td / 'b_v2.png').is_file())
            meta = json.loads((td / 'b_v2.fog.json').read_text())
            self.assertEqual(meta['seed'], 2)
            p = run('merge', str(td / 'b_v1.png'), '--sprite', 'haven_lamp_01@60,78', '-o', str(td / 'm.png'))
            self.assertEqual(p.returncode, 0, p.stderr)
            with Image.open(td / 'm.png') as im:
                self.assertEqual(im.size, (240, 80))
            p = run('preview', 'level3_arkham_park', 'outskirts', str(td / 'm.png'), '--at', '400,300', '-o', str(td / 'p.png'))
            self.assertEqual(p.returncode, 0, p.stderr)
            with Image.open(td / 'p.png') as im:
                self.assertEqual(im.size, (1877, 544))
            p = run('merge', str(td / 'b_v1.png'), '--sprite', 'nope@1,1', '-o', str(td / 'x.png'))
            self.assertEqual(p.returncode, 1)
            self.assertIn('nope', p.stderr)


class FogAtlasAndRoomFogTests(unittest.TestCase):
    """Engine fog art (fog_atlas) and room "fog" layers in the Pillow port (tools/roomrender/scene.py)."""

    def test_atlas_is_reproducible_from_its_request(self):
        spec = json.loads((ROOT / 'art/requests/fog_atlas.json').read_text())
        with tempfile.TemporaryDirectory() as td:
            png, js, frames = fog.build_atlas(ROOT / 'art/requests/fog_atlas.json', root=Path(td))
            with Image.open(png) as a, Image.open(ROOT / spec['atlas']) as b:
                self.assertTrue((np.asarray(a) == np.asarray(b)).all(), 'fog_atlas.png is stale: run python tools/fog.py atlas')
            self.assertEqual(json.loads(js.read_text())['frames'], json.loads((ROOT / spec['json']).read_text())['frames'])

    def test_atlas_wired_into_engine(self):
        from roomrender.engine import Engine
        E = Engine()
        spec = json.loads((ROOT / 'art/requests/fog_atlas.json').read_text())
        self.assertEqual(E.ENV_FILES[spec['im']], spec['atlas'])
        for name in spec['frames']:
            self.assertEqual(E.HENV['frames'][name]['im'], spec['im'], name)

    def test_presets_are_valid(self):
        import render_room
        from schemas import SCHEMAS
        from roomrender.engine import Engine
        frames = Engine().HENV['frames']
        names = sorted(q.stem for q in (ROOT / 'tools/fog_presets').glob('*.json'))
        self.assertTrue({'light_mist', 'ground_fog', 'rolling_banks', 'whiteout'} <= set(names))
        try:
            import jsonschema
        except ImportError:
            jsonschema = None
        for n in names:
            f = render_room.load_fog(n)
            if jsonschema:
                jsonschema.validate(f, SCHEMAS['room_fog'][1])
            for L in f['layers']:
                self.assertIn(L['sprite'], frames, n)
        with self.assertRaises(ValueError):
            render_room.load_fog('no_such_preset')

    def render(self, fog=None, **kw):
        import render_room
        with tempfile.TemporaryDirectory() as td:
            out, r = render_room.render('level3_arkham_park', 'outskirts', Path(td) / 'o.png', fog=fog, **kw)
            with Image.open(out) as im:
                return np.asarray(im.convert('RGB')).astype(int), r

    def test_room_fog_front_back_and_drift(self):
        base, r = self.render()
        hx, hy = int(r.p.x), int(r.sy(r.p.z, 0))
        # the hero's own drawn pixels (render with and without the hero), not a fixed box: the illustrated Evan has gaps
        # (between the legs, around the arms) where a box would sample the background, and back fog rightly shows there
        bare, _ = self.render(hero=False)
        near = np.zeros(base.shape[:2], bool)
        near[hy - 80:hy - 8, hx - 40:hx + 40] = True   # above the feet: the shadow below lies on the floor, where back fog belongs
        hero = near & (np.abs(base - bare).max(axis=2) > 24)
        self.assertGreater(hero.sum(), 200, 'hero not found in the render')
        floor = (slice(hy - 30, hy), slice(hx + 40, hx + 140))
        changed = lambda a, b, box: (np.abs(a[box] - b[box]).max(axis=-1) > 6).mean()  # noqa: E731
        back, _ = self.render({'layers': [{'sprite': 'fog_bank_near_01', 'depth': 'back', 'y': 340}]})
        front, _ = self.render({'layers': [{'sprite': 'fog_bank_near_01', 'depth': 'front', 'y': 340}]})
        self.assertGreater(changed(base, back, floor), .8)
        self.assertLess(changed(base, back, hero), .05)
        self.assertGreater(changed(base, front, hero), .5)
        sheet, _ = self.render({'layers': [{'sprite': 'fog_sheet_screen_01', 'depth': 'front', 'repeat_y': True}]})
        self.assertGreater((np.abs(base - sheet).max(axis=2) > 6)[150:].mean(), .97)   # covers the whole room
        a, _ = self.render({'layers': [{'sprite': 'fog_bank_mid_01', 'depth': 'front', 'speed': 20}]}, time=0)
        b, _ = self.render({'layers': [{'sprite': 'fog_bank_mid_01', 'depth': 'front', 'speed': 20}]}, time=1)
        region = (slice(400, 510), slice(1000, 1800))   # inside the bank (default y = floor bottom), clear of characters
        self.assertGreater((np.abs(a[region] - b[region]).max(axis=2) > 6).mean(), .05)

    def test_camera_view_is_game_frame(self):
        img, r = self.render('rolling_banks', camera=True, camera_x=700)
        self.assertEqual(img.shape[:2], (544, 960))
        self.assertEqual(r.V.ox, -round(700 - 480))

    def test_animate(self):
        with tempfile.TemporaryDirectory() as td:
            out, r, n = fog.animate('level2_breakfast', 'diner', Path(td) / 'a.gif', fog='ground_fog', seconds=.2, fps=10, scale=.25)
            with Image.open(out) as im:
                self.assertEqual(n, 2)
                self.assertEqual(getattr(im, 'n_frames', 1), 2)


if __name__ == '__main__':
    unittest.main()
