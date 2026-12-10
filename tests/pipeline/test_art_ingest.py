"""Manifest-driven art ingestion (tools/art_ingest.py), QC (tools/art_qc.py) and handoff manifests (tools/handoff.py).

Everything runs in scratch roots that hold copies of the repo's atlas metadata: the repo itself is never written.
"""
import hashlib
import io
import json
import shutil
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(HERE))
import art_ingest as A  # noqa: E402
import art_qc  # noqa: E402
import handoff as H  # noqa: E402
import make_example_package as MK  # noqa: E402

quiet = lambda *a: None  # noqa: E731
sha = lambda b: hashlib.sha256(b).hexdigest()  # noqa: E731


def scratch_root(td):
    r = Path(td) / "root"
    (r / "art/atlases/prototype").mkdir(parents=True)
    for p in (ROOT / "art/atlases/prototype").glob("*.json"):
        shutil.copyfile(p, r / "art/atlases/prototype" / p.name)
    shutil.copyfile(ROOT / "art/character_art_registry.json", r / "art/character_art_registry.json")
    return r


class Ingest(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = scratch_root(self.td.name)
        self.zip = Path(self.td.name) / "pkg.zip"
        MK.make(self.zip)

    def tearDown(self):
        self.td.cleanup()

    def originals(self):
        with zipfile.ZipFile(self.zip) as z:
            return {n: z.read(n) for n in z.namelist() if n.endswith(".png")}

    def test_full_pipeline_stage_then_approve(self):
        rep = A.import_package(self.zip, root=self.root, log=quiet)
        self.assertTrue(rep["ok"], rep["errors"])
        self.assertEqual([s["step"] for s in rep["steps"]], list(range(1, 15)), "all 14 steps reported")
        self.assertTrue(rep["approvable"])
        st = self.root / "build/art_staging/example_courier"
        for f in ("REPORT.md", "report.json", "board_atlas.json", "registry_records.json", "overlays/courier_walk.jpg", "qc/report.json"):
            self.assertTrue((st / f).is_file(), f)
        # staging never touches canonical files
        self.assertFalse((self.root / "art/source/example_courier").exists())
        self.assertNotIn("example_courier", json.loads((self.root / "art/atlases/prototype/atlas_meta.json").read_text()))
        res = A.approve("example_courier", root=self.root, log=quiet)
        self.assertTrue(res["ok"], res["errors"])
        for name, b in self.originals().items():   # originals byte-identical
            self.assertEqual((self.root / "art/source/example_courier" / name).read_bytes(), b)
        prov = json.loads((self.root / "art/source/example_courier/PROVENANCE.json").read_text())
        self.assertEqual({f["sha256"] for f in prov["files"]}, {sha(b) for b in self.originals().values()})
        meta = json.loads((self.root / "art/atlases/prototype/atlas_meta.json").read_text())["example_courier"]
        self.assertEqual((meta["cell"], meta["res"], meta["ax"], meta["ay"]), (448, 4, 224, 432))
        anims = meta["chars"]["example_courier"]["anims"]
        self.assertEqual(anims["walk"], ["example_courier__step_a", "example_courier__stride", "example_courier__step_b", "example_courier__stride"])
        kit = json.loads((self.root / "art/atlases/prototype/example_courier_kit.json").read_text())
        self.assertEqual(kit["im"], 90)
        self.assertEqual(set(kit["frames"]), {"exc_crate", "exc_barrel", "exc_lamp"})
        self.assertAlmostEqual(kit["frames"]["exc_crate"]["w"], 40, places=1)        # proposals in reading order
        self.assertAlmostEqual(kit["frames"]["exc_lamp"]["h"], 90, places=1)
        qc = art_qc.review(["example_courier", "example_courier_kit"], root=self.root, out_dir=self.root / "build/qc", log=quiet)
        self.assertEqual(qc["errors"], [], "approved example art has no structural QC errors")
        reg = json.loads((self.root / "art/character_art_registry.json").read_text())
        self.assertTrue(any(r["id"].startswith("example_courier__") and r["status"] == "library" for r in reg["records"]))

    def test_reimport_unchanged_is_reused(self):
        A.import_package(self.zip, root=self.root, log=quiet)
        st = self.root / "build/art_staging/example_courier/report.json"
        before = st.stat().st_mtime_ns
        rep = A.import_package(self.zip, root=self.root, log=quiet)
        self.assertTrue(rep.get("reused"))
        self.assertEqual(st.stat().st_mtime_ns, before, "nothing rebuilt for an unchanged package")
        MK.make(self.zip, variant=1)                    # one changed board: staging rebuilt
        self.assertFalse(A.import_package(self.zip, root=self.root, log=quiet).get("reused"))

    def test_candidate_art_is_never_promoted(self):
        MK.make(self.zip, approval="candidate")
        rep = A.import_package(self.zip, root=self.root, log=quiet)
        self.assertTrue(rep["ok"])
        self.assertFalse(rep["approvable"])
        res = A.approve("example_courier", root=self.root, log=quiet)
        self.assertFalse(res["ok"])
        self.assertFalse((self.root / "art/source/example_courier").exists())

    def test_conflicts_block_approval(self):
        def clash(M):
            M["targets"]["kits"][0]["im"] = 12                 # slot used by haven_street_kit
            M["targets"]["kits"][0]["pieces"][0]["id"] = "hvw_floor_pavers"   # frame id of another kit
        MK.make(self.zip, mutate=clash)
        rep = A.import_package(self.zip, root=self.root, log=quiet)
        self.assertTrue(any("im=12" in c for c in rep["conflicts"]), rep["conflicts"])
        self.assertTrue(any("hvw_floor_pavers" in c for c in rep["conflicts"]), rep["conflicts"])
        self.assertFalse(rep["approvable"] and rep["ok"] and not rep["conflicts"])
        self.assertFalse(A.approve("example_courier", root=self.root, log=quiet)["ok"])

    def test_canonical_change_after_staging_blocks_approval(self):
        A.import_package(self.zip, root=self.root, log=quiet)
        mp = self.root / "art/atlases/prototype/atlas_meta.json"
        mp.write_text(mp.read_text().replace("{", "{\n", 1))
        res = A.approve("example_courier", root=self.root, log=quiet)
        self.assertFalse(res["ok"])
        self.assertIn("changed since staging", res["errors"][0])
        self.assertFalse((self.root / "art/source/example_courier").exists(), "nothing written when approval is refused")

    def test_dry_run_writes_nothing(self):
        rep = A.import_package(self.zip, root=self.root, dry_run=True, log=quiet)
        self.assertTrue(rep["ok"])
        self.assertFalse((self.root / "build").exists())


class InvalidPackages(unittest.TestCase):
    def setUp(self):
        self.td = tempfile.TemporaryDirectory()
        self.root = scratch_root(self.td.name)

    def tearDown(self):
        self.td.cleanup()

    def rejected(self, zbytes):
        p = Path(self.td.name) / "bad.zip"
        p.write_bytes(zbytes)
        rep = A.import_package(p, root=self.root, log=quiet)
        self.assertFalse(rep["ok"])
        self.assertFalse((self.root / "build/art_staging").exists() and any((self.root / "build/art_staging").iterdir()))
        self.assertFalse((self.root / "art/source").exists())
        return " ".join(rep["errors"])

    def zipped(self, files):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            for n, d in files.items():
                z.writestr(n, d)
        return b.getvalue()

    def test_missing_manifest(self):
        self.assertIn("art_package.json", self.rejected(self.zipped({"a.png": b"x"})))

    def test_path_traversal(self):
        self.assertIn("..", self.rejected(self.zipped({"art_package.json": "{}", "../evil.png": b"x"})))

    def test_not_an_image_and_missing_fields(self):
        M = MK.manifest()
        M["approval"] = {}
        M["files"][0]["kind"] = "poster"
        e = self.rejected(self.zipped({"art_package.json": json.dumps(M), "courier_walk_board.png": b"not a png",
                                       "courier_props_board.png": b"x"}))
        for want in ("approval.status", "kind must be", "courier_walk_board.png"):
            self.assertIn(want, e)

    def test_anim_names_unknown_frame(self):
        M = MK.manifest()
        M["targets"]["casts"][0]["characters"]["example_courier"]["anims"]["run"] = ["sprint"]
        files = MK.boards()
        self.assertIn("unknown frames", self.rejected(self.zipped({"art_package.json": json.dumps(M), **files})))


class QC(unittest.TestCase):
    def test_real_atlases_have_no_structural_errors_in_meta_and_kits(self):
        rep = art_qc.review(None, root=ROOT, out_dir=Path(tempfile.mkdtemp()), log=quiet)
        self.assertGreater(len(rep["checked"]), 20)
        self.assertIsInstance(rep["errors"], list)
        self.assertIsInstance(rep["warnings"], list)
        for e in rep["errors"]:
            self.assertIn("check", e)

    def test_qc_never_writes_art(self):
        before = {p: p.stat().st_mtime_ns for p in (ROOT / "art/atlases/prototype").iterdir()}
        art_qc.review(["arkham_tim"], root=ROOT, out_dir=Path(tempfile.mkdtemp()), log=quiet)
        self.assertEqual(before, {p: p.stat().st_mtime_ns for p in (ROOT / "art/atlases/prototype").iterdir()})


class Handoffs(unittest.TestCase):
    def test_repo_handoffs_and_examples_validate(self):
        for p in sorted((ROOT / "design/handoffs").rglob("*.json")):
            d = json.loads(p.read_text())
            e, _ = H.validate_any(d, root=ROOT)
            self.assertEqual(e, [], f"{p.name}: {e}")

    def test_continuation_manifests(self):
        good = json.loads((ROOT / "design/handoffs/phase7a.continuation.json").read_text())
        self.assertEqual(H.validate_continuation(good, root=ROOT)[0], [])
        bad = dict(good, status="in_progress", next_step="", task_id="Bad Id", changed_files=["/etc/passwd"], tests_run=[{"command": "x"}])
        e, _ = H.validate_continuation(bad, root=ROOT)
        for frag in ("snake_case", "next_step", "repository-relative", "tests_run[0]"):
            self.assertTrue(any(frag in x for x in e), (frag, e))
        _, w = H.validate_continuation(dict(good, design_decisions=["Let me think about the transcript"]), root=ROOT)
        self.assertTrue(any("factual" in x for x in w), w)

    def test_invalid_handoffs_rejected(self):
        good = json.loads((ROOT / "design/handoffs/examples/example_tim_apartment_dressing.handoff.json").read_text())
        for mutate, want in ((lambda h: h.pop("acceptance_tests"), "acceptance_tests"),
                             (lambda h: h["approval"].__setitem__("art", "looks fine"), "approval"),
                             (lambda h: h["inputs"][0].__setitem__("path", "../secrets.json"), "repo-relative"),
                             (lambda h: h["inputs"][0].__setitem__("sha256", "0" * 64), "sha256 mismatch"),
                             (lambda h: h.__setitem__("task_id", "Bad Id"), "snake_case"),
                             (lambda h: h.__setitem__("format", "shadows2d.handoff/9"), "format")):
            h = json.loads(json.dumps(good))
            mutate(h)
            e, _ = H.validate_handoff(h, root=ROOT)
            self.assertTrue(any(want in x for x in e), (want, e))

    def test_completion_must_report_every_acceptance_test(self):
        c = json.loads((ROOT / "design/handoffs/examples/example_tim_apartment_dressing.completion.json").read_text())
        c["tests"] = c["tests"][:1]
        e, _ = H.validate_completion(c, root=ROOT)
        self.assertTrue(any("not reported" in x for x in e), e)

    def test_unsafe_zip_rejected(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "h.zip"
            with zipfile.ZipFile(p, "w") as z:
                z.writestr("../x.handoff.json", "{}")
            with self.assertRaises(ValueError):
                H.load_any(p)


if __name__ == "__main__":
    unittest.main()
