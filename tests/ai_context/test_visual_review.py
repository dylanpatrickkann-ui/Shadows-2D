#!/usr/bin/env python3
"""Tests for the visual review gallery (tools/visual_review.py).

Run:  python tests/ai_context/test_visual_review.py            (the last class needs Playwright and Chrome; skipped without)
Writes only to temporary folders; the repo's ai_context/ and art/ are not touched.
"""
import copy
import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import visual_review as V  # noqa: E402

QUIET = lambda *a: None  # noqa: E731


def picture(seed):
    """A 1920x1088 WebP that differs clearly per seed."""
    import random
    from PIL import Image, ImageDraw
    r, im = random.Random(seed), Image.new("RGB", (1920, 1088), (20, 20, 30))
    d = ImageDraw.Draw(im)
    for _ in range(30):
        x, y = r.randrange(1700), r.randrange(900)
        d.rectangle([x, y, x + 200, y + 150], fill=tuple(r.randrange(256) for _ in range(3)))
    b = io.BytesIO()
    im.save(b, "WEBP", quality=80)
    return b.getvalue()


class FakeCamera:
    """Stands in for the browser: pictures depend on the shot and `look`; `broken` shots raise."""
    look, broken, taken, boots = "a", set(), [], True

    def __enter__(self):
        if not FakeCamera.boots:
            raise RuntimeError("chrome did not start")
        return self

    def __exit__(self, *a):
        pass

    def shot(self, spec):
        FakeCamera.taken.append(spec["file"])
        if spec["file"] in FakeCamera.broken:
            raise RuntimeError("Page.evaluate: Error: cannot stage this\n at x")
        n = 2 if spec["kind"] == "cinematic" else 1
        return {"images": [picture(f"{spec['file']}{i}{FakeCamera.look}") for i in range(n)]}


def level(lid, *rooms, test=False):
    items = []
    for r in rooms:
        base = {"key": lid, "hero": "evan", "room": r}
        items.append({"key": f"{lid}/{r}", "kind": "room", "room": r, "title": r, "content": "c1", "overview": None, "shots": [{**base, "kind": "room", "file": r, "label": "On arrival"}]})
    items.append({"key": f"{lid}/{rooms[0]}/cinematic/cine_{lid}", "kind": "cinematic", "room": rooms[0], "title": "c", "content": "c1",
                  "shots": [{"key": lid, "hero": "evan", "room": rooms[0], "kind": "cinematic", "id": "x", "file": f"cinematic--cine_{lid}", "label": "Cinematic"}]})
    return {"id": lid, "title": lid.title(), "order": "1", "test": test, "file": f"content/levels/{lid}/{lid}.level.json", "items": items}


class Gallery(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out = self.tmp / "ai_context/gallery"
        self.levels = [level("alpha", "yard", "hall"), level("beta", "dock")]
        self.fps = {"alpha": "1", "beta": "1"}
        self.when = "2026-01-01T00:00:00Z"
        FakeCamera.look, FakeCamera.broken, FakeCamera.taken, FakeCamera.boots = "a", set(), [], True
        for p in (mock.patch.object(V, "WORK", self.tmp / "build"), mock.patch.object(V, "discover", lambda eng: copy.deepcopy(self.levels)),
                  mock.patch.object(V, "level_fingerprint", lambda lv, e, f: self.fps[lv["id"]]), mock.patch.object(V, "commit_date", lambda: self.when),
                  mock.patch.object(V.G, "engine_facts", dict), mock.patch.object(V.G, "repo_files", list)):
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(shutil.rmtree, self.tmp, True)

    def render(self, **k):
        FakeCamera.taken = []
        return V.render(out=self.out, log=QUIET, camera=FakeCamera, **{"pages": True, **k})

    def upload(self, first=100):
        pages = sorted(p.name for p in (self.tmp / "build/full").glob("*.html"))
        V.publish([{"name": n, "id": first + i, "size": 2_000_000, "run": 7} for i, n in enumerate(pages)], self.out)
        return pages

    def thumbs(self):
        return {p.relative_to(self.out).as_posix(): p.read_bytes() for p in (self.out / "thumbs").rglob("*.webp")}

    def state(self):
        return V.load_state(self.out)

    def test_incremental_and_stable_names(self):
        self.render()
        self.assertEqual(sorted(self.thumbs()), ["thumbs/alpha/cinematic--cine_alpha--1.webp", "thumbs/alpha/cinematic--cine_alpha--2.webp", "thumbs/alpha/hall.webp",
                                                 "thumbs/alpha/yard.webp", "thumbs/beta/cinematic--cine_beta--1.webp", "thumbs/beta/cinematic--cine_beta--2.webp", "thumbs/beta/dock.webp"])
        self.assertEqual(self.upload(), ["visual-review--alpha.html", "visual-review--beta.html"])
        rep = self.render()
        self.assertEqual((rep["captured"], FakeCamera.taken), (0, []), "unchanged inputs capture nothing")
        before = self.thumbs()
        self.fps["beta"], FakeCamera.look = "2", "b"
        rep = self.render()
        self.assertEqual(rep["full"], ["beta"])
        self.assertTrue(all("dock" in f or "beta" in f for f in FakeCamera.taken), FakeCamera.taken)
        self.assertEqual(sorted(before), sorted(self.thumbs()), "names stay stable when pictures change")
        self.assertEqual({k for k, v in self.thumbs().items() if before[k] != v}, {k for k in before if "/beta/" in k})

    def test_local_run_without_uploads_is_incremental(self):
        self.render(pages=False)
        self.assertEqual(self.render(pages=False)["captured"], 0)
        self.assertEqual(self.render()["full"], ["alpha", "beta"], "CI then makes the pages nobody uploaded yet")

    def test_engine_change_that_looks_the_same_writes_nothing(self):
        self.render()
        self.upload()
        before, full = self.thumbs(), self.state()["levels"]["alpha"]["full"]
        self.fps["alpha"] = "2"
        self.when = "2026-02-01T00:00:00Z"
        rep = self.render()
        self.assertEqual((rep["changed"], rep["full"]), ([], []))
        self.assertEqual(before, self.thumbs())
        self.assertEqual(self.state()["levels"]["alpha"]["full"], full, "the page that still matches stays linked")
        self.assertTrue(all(i["changed"].startswith("2026-01") for i in self.state()["items"].values()), "an engine change is not a content change")

    def test_recent_first(self):
        self.render()
        self.upload()
        self.levels[1]["items"][0]["content"], self.when = "c2", "2026-03-05T00:00:00Z"
        self.fps["beta"] = "2"
        self.render()
        t = (self.out / "README.md").read_text()
        recent, lv = t.split("## Recent changes")[1].split("## Levels")
        self.assertTrue(recent.index("· dock") < recent.index("· yard") and "5 Mar 2026" in recent)
        self.assertLess(lv.index("Beta"), lv.index("Alpha"))

    def test_failure_keeps_the_last_good_picture(self):
        self.render()
        self.upload()
        before = self.thumbs()
        self.fps["alpha"], FakeCamera.look, FakeCamera.broken = "2", "b", {"yard", "cinematic--cine_alpha"}
        rep = self.render()
        after = self.thumbs()
        self.assertEqual({f["shot"] for f in rep["failed"]}, {"yard", "cinematic--cine_alpha"})
        self.assertEqual(before["thumbs/alpha/yard.webp"], after["thumbs/alpha/yard.webp"])
        self.assertIn("thumbs/alpha/cinematic--cine_alpha--2.webp", after)
        self.assertNotEqual(before["thumbs/alpha/hall.webp"], after["thumbs/alpha/hall.webp"], "the rest still refreshes")
        self.assertIn("last good version", (self.out / "levels/alpha.md").read_text())
        self.assertEqual(rep["full"], [], "an incomplete page never replaces a complete one")
        self.assertIn("cannot stage this", (self.tmp / "build/report.md").read_text())
        FakeCamera.broken = set()
        rep = self.render()
        self.assertIn("yard", FakeCamera.taken, "failures are tried again without an input change")
        self.assertNotIn("last good version", (self.out / "levels/alpha.md").read_text())

    def test_browser_that_never_starts_changes_no_picture(self):
        self.render()
        self.upload()
        before, links = self.thumbs(), {k: v["full"] for k, v in self.state()["levels"].items()}
        self.fps, FakeCamera.boots = {"alpha": "2", "beta": "2"}, False
        rep = self.render()
        self.assertEqual(before, self.thumbs())
        self.assertEqual(links, {k: v["full"] for k, v in self.state()["levels"].items()})
        self.assertEqual((len(rep["failed"]), rep["full"], rep["removed"]), (5, [], []))

    def test_obsolete_previews_go_and_nothing_else(self):
        self.render()
        self.upload()
        outside = self.tmp / "art/atlases/prototype/evan_atlas.webp"
        other = self.tmp / "ai_context/previews/rooms/alpha__hall.webp"
        for p in (outside, other):
            p.parent.mkdir(parents=True)
            p.write_bytes(b"canonical")
        self.levels[0]["items"] = [i for i in self.levels[0]["items"] if i["room"] != "hall"]
        self.levels.pop()
        self.fps["alpha"] = "2"
        rep = self.render()
        self.assertEqual(rep["removed"], ["thumbs/alpha/hall.webp", "thumbs/beta/cinematic--cine_beta--1.webp", "thumbs/beta/cinematic--cine_beta--2.webp", "thumbs/beta/dock.webp"])
        self.assertFalse((self.out / "levels/beta.md").exists())
        self.assertTrue(outside.is_file() and other.is_file())

    def test_superseded_artifacts(self):
        self.render()
        self.upload(100)
        self.fps["beta"], FakeCamera.look = "2", "b"
        self.render()
        mine = lambda i, n, b="main", **k: {"id": i, "name": n, "workflow_run": {"head_branch": b}, **k}  # noqa: E731
        arts = [mine(100, "visual-review--alpha.html"), mine(101, "visual-review--beta.html"), mine(200, "visual-review--beta.html"), mine(5, "shadows2d-prototype"),
                mine(6, "visual-review--beta.html", "feature"), mine(7, "visual-review--beta.html", expired=True)]
        self.assertEqual(V.superseded(arts, "main", self.out), [200], "before the new link is published the old page is still the live one")
        self.upload(200)
        self.assertEqual(V.superseded(arts, "main", self.out), [101])

    def test_failed_upload_is_retried_and_keeps_the_old_link(self):
        self.render()
        self.upload(100)
        self.fps["beta"], FakeCamera.look = "2", "b"
        self.render()
        V.publish([], self.out)
        self.assertEqual(self.state()["levels"]["beta"]["full"]["id"], 101)
        self.assertEqual(self.render()["full"], ["beta"])
        self.upload(300)
        self.assertEqual(self.render()["captured"], 0)

    def test_every_link_in_the_index_resolves(self):
        self.render()
        self.upload()
        for md in [self.out / "README.md", *(self.out / "levels").glob("*.md")]:
            t = md.read_text()
            for target in re.findall(r"\]\(([^)]+)\)", t):
                if target.startswith("http") or "design/" in target or "/scenes/" in target:
                    continue
                path, _, frag = target.partition("#")
                f = (md.parent / path).resolve() if path else md
                self.assertTrue(f.is_file(), f"{md.name}: {target}")
                if frag and path:
                    self.assertIn(f'<a id="{frag}"></a>', f.read_text())

    def test_expired_page_is_not_offered(self):
        self.render()
        self.upload()
        st = self.state()
        st["levels"]["alpha"]["full"]["expires"] = "2020-01-01T00:00:00Z"
        V.save(st, self.out)
        t = (self.out / "levels/alpha.md").read_text()
        self.assertNotIn("Open full-resolution", t)
        self.assertIn("Run the workflow", t)


class Repository(unittest.TestCase):
    def test_discovery_covers_the_content(self):
        found = V.discover(V.G.engine_facts())
        keys = {i["key"] for lv in found for i in lv["items"]}
        want = set()
        for p in (ROOT / "content/levels").glob("*/*.level.json"):
            if p.parent.name.startswith("_"):
                continue
            L = json.loads(p.read_text(encoding="utf-8"))
            for r in L["rooms"]:
                want |= {f"{L['id']}/{r['id']}"} | {f"{L['id']}/{r['id']}/encounter/{e['id']}" for e in r.get("encounters") or []}
            for c in p.parent.glob("cinematics/*.cinematic.json"):
                C = json.loads(c.read_text(encoding="utf-8"))
                want.add(f"{L['id']}/{C['room']}/cinematic/{C['id']}")
        self.assertEqual(want, keys)
        names = [(lv["id"], s["file"]) for lv in found for i in lv["items"] for s in i["shots"]]
        self.assertEqual(len(names), len(set(names)), "every shot has its own file name")

    def test_uploader(self):
        if not shutil.which("node"):
            self.skipTest("node not installed")
        with tempfile.TemporaryDirectory() as td:
            d = Path(td)
            (d / "build/visual_review/full").mkdir(parents=True)
            (d / "tools").mkdir()
            shutil.copy(ROOT / "tools/ai_context_config.json", d / "tools")
            for n in "ab":
                (d / f"build/visual_review/full/visual-review--{n}.html").write_text("x" * 10)
            js = ("import {uploadPages} from " + json.dumps((ROOT / "tools/review/upload.mjs").as_uri()) + ";let w=0;const client={uploadArtifact:async(n,f,r,o)=>{"
                  "if(!o.skipArchive||o.retentionDays!==30||f.length!==1)throw Error('options');if(n.includes('--a'))throw Error('network');return{id:9}}};"
                  "await uploadPages({core:{warning:()=>w++,info(){}},run:5,client});if(w!==1)process.exit(3)")
            subprocess.run(["node", "--input-type=module", "-e", js], cwd=d, check=True)
            self.assertEqual(json.loads((d / "build/visual_review/links.json").read_text()), [{"name": "visual-review--b.html", "id": 9, "size": 10, "run": 5}])


class RealEngine(unittest.TestCase):
    def test_capture(self):
        try:
            import playwright  # noqa: F401
        except ImportError:
            self.skipTest("Playwright not installed")
        if not (V.os.environ.get("CHROME_EXECUTABLE") or V.which("google-chrome") or V.which("chromium")):
            self.skipTest("Chrome not installed")
        from PIL import Image
        specs = {s["file"]: s for lv in V.discover(V.G.engine_facts()) if lv["id"] in ("level1_errand", "level6_infiltration", "act2_a5_mireval") for i in lv["items"] for s in i["shots"]}
        with V.Camera() as cam:
            for f, n in (("market_crossing", 1), ("new_innsmouth_station", 1), ("encounter--first_drone", 1), ("encounter--a5_q4_run", 1), ("cinematic--steamworks_station", 3)):
                r = cam.shot(specs[f])
                self.assertEqual(len(r["images"]), n, f)
                self.assertEqual(Image.open(io.BytesIO(r["images"][0])).size, (1920, 1088))
                V.thumb(r["images"][0])
            a, b = (V.thumb(cam.shot(specs[f])["images"][0]) for f in ("market_crossing", "encounter--first_drone"))
            self.assertFalse(V.same_picture(a, b), "the encounter picture shows the fight, not the empty room")
            self.assertTrue(V.same_picture(a, V.thumb(cam.shot(specs["market_crossing"])["images"][0])), "captures repeat")
            with self.assertRaises(Exception):
                cam.shot({**specs["market_crossing"], "room": "nowhere"})
            self.assertTrue(cam.shot(specs["market_crossing"])["images"], "the page survives a failed shot")


if __name__ == "__main__":
    unittest.main()
