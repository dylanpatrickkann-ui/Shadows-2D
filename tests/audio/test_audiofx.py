#!/usr/bin/env python3
"""tools/audiofx.py on a small copy: what the checks catch, saving from the Studio, putting a produced file in place."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import audiofx as A  # noqa: E402


class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.TemporaryDirectory()
        r = self.r = Path(self.d.name)
        for p in ("content/sounds", "content/level_audio", "content/rules", "content/levels/skyway_bar", "content/levels/fangs_point", "audio"):
            shutil.copytree(ROOT / p, r / p)
        for f in (r / "content/level_audio").iterdir():
            if not f.name.startswith(("skyway_bar", "fangs_point")):
                f.unlink()

    def tearDown(self):
        self.d.cleanup()

    def edit(self, rel, fn):
        d = json.loads((self.r / rel).read_text())
        fn(d)
        (self.r / rel).write_text(json.dumps(d))

    def errors(self):
        return "\n".join(A.check(self.r)[0])

    def test_repository_is_clean(self):
        self.assertEqual(A.check()[0], [])
        self.assertEqual(self.errors(), "")

    def test_catches(self):
        self.edit("content/rules/audio.audio.json", lambda d: d["events"].update(jump="no_such_sound", land="mus_haven"))
        self.edit("content/sounds/step.sound.json", lambda d: d.update(status="approved"))
        self.edit("content/level_audio/skyway_bar_audio.level_audio.json", lambda d: d.update(rooms={"cellar": {}}, music="step"))
        (self.r / "audio/placeholder/dash.ogg").write_bytes(b"RIFF")
        e = self.errors()
        for q in ("unknown sound 'no_such_sound'", "'mus_haven' is music, not sfx", "placeholders, and only they", "unknown room 'cellar'", "'step' is sfx, not music", "dash.ogg is not an Ogg"):
            self.assertIn(q, e)

    def test_studio_saves_or_refuses(self):
        was = A.level_audio(self.r)["fangs_point"]
        now = A.save_level("fangs_point", was | {"music": "mus_quiet"}, was, self.r)
        self.assertEqual(now["music"], "mus_quiet")
        with self.assertRaises(ValueError):
            A.save_level("fangs_point", now, was, self.r)          # someone else saved in between
        with self.assertRaises(ValueError):
            A.save_level("fangs_point", now | {"music": "nothing"}, now, self.r)
        self.assertEqual(A.level_audio(self.r)["fangs_point"], now)

    def test_a_produced_file_replaces_the_placeholder(self):
        src = self.r / "take3.ogg"
        shutil.copy2(self.r / "audio/placeholder/jump.ogg", src)
        with patch.object(A, "ROOT", self.r):
            A.deliver("jump", [src], False)
        d = A.library(self.r)["jump"]
        self.assertEqual((d["status"], d["files"], "recipe" in d), ("delivered", ["audio/sfx/jump.ogg"], False))
        self.assertFalse((self.r / "audio/placeholder/jump.ogg").exists())
        self.assertEqual(self.errors(), "")


if __name__ == "__main__":
    unittest.main()
