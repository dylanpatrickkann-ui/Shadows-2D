"""Browser-free room renderer (tools/render_room.py). Python + Pillow + numpy only; no Chromium, no network.

    python tests/render_room/test_render_room.py

Parity with the real engine is checked separately (needs Playwright): python tools/render_room_parity.py --all
"""
import json
import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tools'))
import render_room  # noqa: E402
from roomrender.engine import Engine  # noqa: E402
from roomrender.scene import Renderer  # noqa: E402

BLOCKER = textwrap.dedent('''
    import importlib.abc, os, runpy, socket, subprocess, sys
    class Block(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name.split('.')[0] in ('playwright', 'pyppeteer', 'selenium', 'websockets', 'requests', 'urllib3'):
                raise ImportError('blocked: ' + name)
    sys.meta_path.insert(0, Block())
    def no(*a, **k):
        raise RuntimeError('blocked: browser/network/subprocess')
    socket.socket = socket.create_connection = subprocess.Popen = os.system = no
    for n in ('execv', 'execve', 'execvp', 'execvpe', 'posix_spawn', 'posix_spawnp', 'fork'):
        if hasattr(os, n):
            setattr(os, n, no)
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name='__main__')
''')


class RenderRoomTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.dir = Path(cls.tmp.name)

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def render(self, level, room, name, **kw):
        out, r = render_room.render(level, room, self.dir / name, **kw)
        with Image.open(out) as im:
            return np.asarray(im.convert('RGB')).astype(int), r

    def test_wide_room_is_whole_room_at_game_scale(self):
        img, r = self.render('level3_arkham_park', 'outskirts', 'out.png')
        # 1280 level units x K (220/150) = 1877 px, legacy camera: zoom 1, 544 px tall
        self.assertEqual(img.shape[:2], (544, 1877))
        self.assertEqual(r.reports, [])
        bare, _ = self.render('level3_arkham_park', 'outskirts', 'bare.png', hero=False)
        diff = np.abs(img - bare).max(axis=2) > 0
        ys, xs = np.where(diff)
        self.assertTrue(len(xs), 'hero not drawn')
        # player at the arrival spawn: x=64 -> 94 px; y=270 -> feet at 300+(270-190)*K = 417 px (shadow reaches 421)
        self.assertLess(abs(np.median(xs) - 94), 6)
        self.assertLess(abs(ys.max() - 421), 3)
        # both ends rendered: the right-hand facade and lamp exist past one screen width
        self.assertGreater(img[:300, 1800:].std(), 10)
        self.assertGreater(img[:300, :80].std(), 10)

    def test_larger_room_gives_larger_image(self):
        img, _ = self.render('level3_arkham_park', 'boulevard', 'blvd.png')
        # 1440 level units x K = 2112 px wide. Since the approved crown tower reveal (design/levels/arkham_crown_reveal.md,
        # approved source art/source/2026-12-02_arkham_crown_tower_v1.png) the boulevard's camera bounds hold the tall
        # tower plate: y -1760.68, h 2117.05 level units -> ceil(2117.05 x K) = 3105 px tall (was 544 before the reveal).
        self.assertEqual(img.shape[:2], (3105, 2112))

    def test_camera_room_uses_bounds_and_zoom(self):
        img, r = self.render('level2_breakfast', 'diner', 'diner.png')
        # bounds 800 x 340 level units at zoom 2: ceil(1173.3*2) x ceil(498.7*2)
        self.assertEqual(img.shape[:2], (998, 2347))
        self.assertEqual(r.reports, [])
        self.assertEqual(r.spawn, 'arrival')

    def test_seated_state_puts_evan_in_the_booth(self):
        stand, _ = self.render('level2_breakfast', 'diner', 'stand.png')
        seat, r = self.render('level2_breakfast', 'diner', 'seat.png', seated=True)
        self.assertIsNotNone(r.activeHeroSeat())
        d = np.abs(stand - seat).max(axis=2) > 0
        ys, xs = np.where(d)
        # changes only where standing Evan was (left) and in Chuck's booth (diner_chuck_standard_booth, x=635 -> 1862 px)
        booth = (xs > 1650) & (xs < 2000)
        self.assertGreater(booth.sum(), 500)
        self.assertTrue(((xs < 500) | booth).all())

    def test_missing_art_is_reported_not_skipped(self):
        doc = json.loads((ROOT / 'content/levels/level3_arkham_park/level3_arkham_park.level.json').read_text())
        room = next(r for r in doc['rooms'] if r['id'] == 'outskirts')
        room['props'].append({'id': 'mystery', 'sprite': 'no_such_sprite_01', 'label': 'mystery thing', 'pos': {'x': 500, 'y': 250}, 'solid': True})
        room['npcs'].append({'id': 'stranger', 'character': 'no_such_character', 'pos': {'x': 300, 'y': 250}})
        r = Renderer(Engine(), doc)
        r.setup('outskirts')
        r.draw()
        text = '\n'.join(r.reports)
        self.assertIn('outskirts', text)
        self.assertIn('prop mystery', text)
        self.assertIn('no_such_sprite_01', text)
        self.assertIn('npc stranger', text)

    def test_unknown_room_lists_rooms(self):
        with self.assertRaises(ValueError) as e:
            render_room.render('level3_arkham_park', 'nowhere', self.dir / 'x.png')
        self.assertIn('outskirts', str(e.exception))

    def test_runs_without_browser_network_or_subprocesses(self):
        script = self.dir / 'blocked.py'
        script.write_text(BLOCKER)
        out = self.dir / 'blocked.png'
        p = subprocess.run([sys.executable, '-I', str(script), str(ROOT / 'tools/render_room.py'), 'level3_arkham_park',
                            'outskirts', '-o', str(out)], capture_output=True, text=True,
                           env={'PATH': '/nonexistent', 'PLAYWRIGHT_BROWSERS_PATH': '/nonexistent', 'HOME': str(self.dir)},
                           cwd=str(self.dir), timeout=300)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(Path(p.stdout.strip()), out.resolve())
        with Image.open(out) as im:
            self.assertEqual(im.size, (1877, 544))

    def test_deterministic(self):
        a, _ = self.render('level2_breakfast', 'diner', 'a.png', time=1.25)
        b, _ = self.render('level2_breakfast', 'diner', 'b.png', time=1.25)
        self.assertTrue((a == b).all())


if __name__ == '__main__':
    unittest.main()
