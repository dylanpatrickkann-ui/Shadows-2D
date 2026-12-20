"""The room renderer parses lines of index.code.html. Two things break every preview at once: a line it can no longer
read, and a kit registered in a form that shifts the kit image order. Fast; runs on every `./shadows test`."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from roomrender.engine import Engine  # noqa: E402


class EngineContract(unittest.TestCase):
    def test_engine_parses_and_every_kit_slot_names_its_own_image(self):
        files, wrong = Engine(ROOT).ENV_FILES, []
        for p in sorted((ROOT / "art/atlases/prototype").glob("*.json")):
            j = json.loads(p.read_text())
            im, atlas = j.get("im"), j.get("atlas")
            if isinstance(im, int) and atlas and (im >= len(files) or Path(files[im]).name != atlas):
                wrong.append(f"{p.stem}: im {im} is read as {files[im] if im < len(files) else 'nothing'}")
        self.assertEqual(wrong, [])


if __name__ == "__main__":
    unittest.main()
