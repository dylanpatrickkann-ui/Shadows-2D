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
        im, (ax, ay) = fog.load_sprite('SPR:evan:idle0')
        self.assertEqual((ax, ay), (56, 108))
        self.assertEqual(im.size, (112, 112))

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


if __name__ == '__main__':
    unittest.main()
