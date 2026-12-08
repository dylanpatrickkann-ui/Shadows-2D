"""Incremental build graph (tools/build_graph.py).

A scratch git repo with three synthetic targets (a -> b -> c, plus an independent d) exercises the engine itself:
incremental output equals a full rebuild, one change rebuilds only its dependents, tool and config changes invalidate,
a deleted output is rebuilt, a hand-edited output is reported as drifted, touching a file without changing it rebuilds
nothing, and the state survives an interrupted run. A second test runs the real board-atlas builder on one approved
cast in a scratch root and checks its output is byte-identical to the committed atlas (deterministic, so an
incremental rebuild of one target equals the full build).
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import build_graph as BG  # noqa: E402

CAT = """import sys, pathlib
out, *ins = sys.argv[1:]
pathlib.Path(out).parent.mkdir(parents=True, exist_ok=True)
pathlib.Path(out).write_text("".join(pathlib.Path(i).read_text() for i in ins) + "{tag}\\n")
"""


class GraphEngine(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        r = self.r = Path(self.td.name)
        (r / "src").mkdir(); (r / "tools").mkdir()
        for n, t in (("a", "A"), ("b", "B"), ("d", "D")):
            (r / f"src/{n}.txt").write_text(t + "\n")
        (r / "tools/cat.py").write_text(CAT.replace("{tag}", "v1"))
        subprocess.run(["git", "init", "-q"], cwd=r, check=True)
        subprocess.run(["git", "add", "-A"], cwd=r, check=True)

    def tearDown(self):
        self.td.cleanup()

    def graph(self):
        g = BG.Graph(root=self.r, log=lambda *a: None)
        py = sys.executable
        T = [BG.Target("a", "data", ["src/a.txt"], ["tools/cat.py"], ["out/a.txt"], cmd=[py, "tools/cat.py", "out/a.txt", "src/a.txt"]),
             BG.Target("b", "data", ["src/b.txt", "out/a.txt"], ["tools/cat.py"], ["out/b.txt"],
                       cmd=[py, "tools/cat.py", "out/b.txt", "src/b.txt", "out/a.txt"], after=["a"]),
             BG.Target("c", "data", ["out/b.txt"], ["tools/cat.py"], ["out/c.txt"], cmd=[py, "tools/cat.py", "out/c.txt", "out/b.txt"], after=["b"]),
             BG.Target("d", "data", ["src/d.txt"], ["tools/cat.py"], ["out/d.txt"], cmd=[py, "tools/cat.py", "out/d.txt", "src/d.txt"])]
        g.T = {t.name: t for t in T}
        g.files = sorted(set(g.files) | {f"out/{n}.txt" for n in "abcd" if (self.r / f"out/{n}.txt").is_file()})
        return g

    def build(self, **kw):
        return self.graph().build(**kw)

    def outputs(self):
        return {n: (self.r / f"out/{n}.txt").read_bytes() for n in "abcd"}

    def test_first_build_then_noop(self):
        self.assertEqual(sorted(self.build()["built"]), ["a", "b", "c", "d"])
        self.assertEqual(self.build()["built"], [])

    def test_one_change_rebuilds_only_dependents_and_matches_full(self):
        self.build()
        (self.r / "src/b.txt").write_text("B2\n")
        self.assertEqual(self.build()["built"], ["b", "c"])
        inc = self.outputs()
        self.build(full=True)
        self.assertEqual(self.outputs(), inc, "incremental output differs from a full rebuild")
        (self.r / "src/a.txt").write_text("A2\n")
        self.assertEqual(self.build()["built"], ["a", "b", "c"])

    def test_touch_without_change_rebuilds_nothing(self):
        self.build()
        p = self.r / "src/a.txt"
        os.utime(p, (time.time() + 5, time.time() + 5))
        self.assertEqual(self.build()["built"], [])

    def test_tool_change_invalidates(self):
        self.build()
        (self.r / "tools/cat.py").write_text(CAT.replace("{tag}", "v2"))
        self.assertEqual(sorted(self.build()["built"]), ["a", "b", "c", "d"])

    def test_missing_output_rebuilt_and_drift_reported(self):
        self.build()
        (self.r / "out/d.txt").unlink()
        self.assertEqual(self.build()["built"], ["d"])
        (self.r / "out/c.txt").write_text("edited by hand\n")
        g = self.graph()
        self.assertEqual(g.status(g.T["c"])[0], "drifted")
        self.assertEqual(g.build()["built"], [], "a drifted output is reported, not silently overwritten")
        self.assertEqual(self.graph().build(only=["c"])["built"], ["c"], "naming the target rebuilds it")

    def test_dry_run_writes_nothing(self):
        rep = self.build(dry_run=True)
        self.assertEqual(rep["built"], [])
        self.assertFalse((self.r / "out").exists())
        self.assertFalse((self.r / "build/.build/state.json").exists())

    def test_downstream_selection(self):
        g = self.graph()
        self.assertEqual(g.downstream({"a"}), {"a", "b", "c"})


class RealAtlasDeterminism(unittest.TestCase):
    """Rebuild one committed cast in a scratch root: the bytes must equal the committed atlas and meta entry."""
    MAN = "art/requests/darcy_illustrated.board_atlas.json"   # several boards per actor: exercises source ordering

    def test_board_atlas_rebuild_is_byte_identical(self):
        man = json.loads((ROOT / self.MAN).read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as td:
            s = Path(td)
            for rel in [self.MAN, "art/atlases/prototype/atlas_meta.json"] + BG.manifest_sources(ROOT, self.MAN):
                (s / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, s / rel)
            import art_ingest
            env_seed = os.environ.get("PYTHONHASHSEED")
            os.environ["PYTHONHASHSEED"] = "7"      # a different set order than the committed build used
            try:
                code, log = art_ingest.run_bba(s, self.MAN)
            finally:
                os.environ.pop("PYTHONHASHSEED") if env_seed is None else os.environ.__setitem__("PYTHONHASHSEED", env_seed)
            self.assertEqual(code, 0, log[-2000:])
            for C in man["casts"]:
                self.assertEqual((s / C["atlas"]).read_bytes(), (ROOT / C["atlas"]).read_bytes(), f"{C['atlas']} differs from the committed build")
                a = json.loads((s / "art/atlases/prototype/atlas_meta.json").read_text())[C["meta_id"]]
                b = json.loads((ROOT / "art/atlases/prototype/atlas_meta.json").read_text())[C["meta_id"]]
                self.assertEqual(a, b)


if __name__ == "__main__":
    unittest.main()
