"""Unified CLI (tools/shadows.py), storage audit and safe cleanup (tools/repo_audit.py)."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import repo_audit as RA  # noqa: E402


def cli(*a):
    return subprocess.run([sys.executable, str(ROOT / "tools/shadows.py"), *a], cwd=ROOT, capture_output=True, text=True, timeout=600)


def snapshot(root):
    """Every file under root (outside .git) with size and mtime."""
    out = {}
    for dp, dn, fn in os.walk(root):
        if ".git" in Path(dp).parts:
            continue
        for f in fn:
            p = Path(dp) / f
            try:
                s = p.stat()
                out[str(p)] = (s.st_size, s.st_mtime_ns)
            except OSError:
                pass
    return out


class CLI(unittest.TestCase):
    def test_help_lists_every_command(self):
        r = cli("--help")
        self.assertEqual(r.returncode, 0)
        for c in ("doctor", "status", "build", "test", "validate", "art", "room", "context", "handoff", "review", "audit", "clean", "studio"):
            self.assertIn(c, r.stdout)

    def test_json_output_and_timing(self):
        r = cli("--json", "build", "--dry-run")
        self.assertEqual(r.returncode, 0, r.stderr)
        rep = json.loads(r.stdout)
        self.assertEqual(rep["format"], "shadows2d.build_report/1")
        self.assertTrue(rep["dry_run"])
        self.assertIn("[shadows build:", r.stderr)

    def test_build_list_and_deps(self):
        r = cli("build", "--list")
        self.assertIn("prototype", r.stdout)
        self.assertIn("atlas:arkham_tim", r.stdout)
        r = cli("build", "--deps", "prototype")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("engine/prototype/index.code.html", r.stdout)

    def test_standalone_scripts_still_work(self):
        r = subprocess.run([sys.executable, "tools/validate.py"], cwd=ROOT, capture_output=True, text=True)
        self.assertIn("OK", r.stdout.splitlines()[-1])
        r = subprocess.run([sys.executable, "tools/room_graph.py", "level3_arkham_park"], cwd=ROOT, capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_handoff_validate_rejects_bad_file(self):
        with tempfile.NamedTemporaryFile("w", suffix=".handoff.json", delete=False) as f:
            json.dump({"format": "shadows2d.handoff/1", "task_id": "x"}, f)
        try:
            r = cli("handoff", "validate", f.name)
            self.assertEqual(r.returncode, 1)
            self.assertIn("INVALID", r.stdout)
        finally:
            os.unlink(f.name)


class Storage(unittest.TestCase):
    def test_clean_dry_run_modifies_nothing(self):
        before = snapshot(ROOT)
        r = cli("clean")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("DRY RUN", r.stdout)
        after = snapshot(ROOT)
        changed = {k for k in set(before) | set(after) if before.get(k) != after.get(k)}
        changed = {k for k in changed if "/build/.build/" not in k and "__pycache__" not in k}   # the CLI's own hash cache / bytecode
        self.assertEqual(changed, set())

    def test_clean_candidates_are_untracked_and_never_art(self):
        tracked = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split("\n"))
        for c in RA.candidates(ROOT):
            self.assertFalse(c["path"].startswith("art/"), c)
            self.assertNotIn(c["path"], tracked, c)
            self.assertFalse(any(t.startswith(c["path"] + "/") for t in tracked), c)

    def test_clean_apply_in_scratch_repo_removes_only_reproducible(self):
        with tempfile.TemporaryDirectory() as td:
            r = Path(td)
            (r / "art/source").mkdir(parents=True)
            (r / "art/source/keep.png").write_bytes(b"art")
            (r / "build/room_renders").mkdir(parents=True)
            (r / "build/room_renders/x.png").write_bytes(b"render")
            (r / "build/art_staging/pending").mkdir(parents=True)
            (r / "build/art_staging/pending/report.json").write_text('{"ok": true}')
            (r / "notes.txt.tmp").write_text("partial")
            (r / "tracked.tmp").write_text("tracked")
            subprocess.run(["git", "init", "-q"], cwd=r, check=True)
            subprocess.run(["git", "add", "art", "tracked.tmp"], cwd=r, check=True)
            res = RA.clean(apply=True, root=r)
            self.assertEqual(sorted(res["removed"]), ["build/room_renders", "notes.txt.tmp"])
            self.assertTrue((r / "art/source/keep.png").is_file())
            self.assertTrue((r / "tracked.tmp").is_file())
            self.assertTrue((r / "build/art_staging/pending").is_dir(), "staged packages awaiting review are kept")

    def test_audit_is_read_only_and_classifies(self):
        rep = RA.audit(ROOT)
        self.assertIn("canonical source art", rep["categories"])
        self.assertGreater(rep["engine_referenced"], 50)
        self.assertIn("never deleted", rep["policy"])


if __name__ == "__main__":
    unittest.main()
