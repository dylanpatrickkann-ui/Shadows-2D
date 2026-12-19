#!/usr/bin/env python3
"""Visual review gallery: phone-friendly screenshots of every level, room, cinematic and encounter, newest changes first.

    python tools/visual_review.py render                      # re-capture levels whose inputs changed; rewrite the index
    python tools/visual_review.py render --levels a,b --full  # these levels, with full-resolution pages
    python tools/visual_review.py render --force              # everything
    python tools/visual_review.py index                       # rewrite the Markdown from gallery.json (no browser)
    python tools/visual_review.py publish --links FILE        # record uploaded full-resolution pages (CI)
    python tools/visual_review.py superseded --artifacts FILE --branch B   # artifact ids nothing links to any more (CI)
    python tools/visual_review.py status                      # exit 1 if the last render had failures

Output (generated, committed): ai_context/gallery/  README.md (the page to bookmark), levels/<level>.md,
thumbs/<level>/<shot>.webp (stable names) and gallery.json (fingerprints, dates, links).
Output (never committed): build/visual_review/full/visual-review--<level>.html, one self-contained page of 1920x1088
screenshots per level, uploaded by .github/workflows/ai-context.yml as a temporary artifact; build/visual_review/report.*

Part of the AI context pipeline, not a second one: content comes from tools/build_registry.py, hashing, fingerprints and
helpers from tools/build_ai_context.py, the whole-room pictures from its previews/rooms/, the page and test hook from
tools/build_prototype.py, tools/proto_serve.py and the regression harness. Captures: tools/review/capture.js.

Two fingerprints per level/item: the render fingerprint (engine code, level files, the art the level loads) decides what is
captured again; the content fingerprint (the item's own data) decides its "changed" date, so an engine edit does not
push every room to the top. A failed capture keeps the previous picture and is reported; only files under
ai_context/gallery/thumbs/ are ever removed, and only after the content that owned them is gone.
Docs: design/infrastructure/visual_review.md.
"""
import argparse
import base64
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from shutil import which

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path[:0] = [str(TOOLS), str(ROOT / "tests/regression")]
import build_ai_context as G  # noqa: E402
import build_prototype as BP  # noqa: E402

VERSION = 1                      # bump to capture everything again
OUT = ROOT / "ai_context/gallery"
WORK = ROOT / "build/visual_review"
CFG = G.CFG["gallery"]
PREFIX = "visual-review--"       # artifact / file name prefix of the full-resolution pages
FMT = "shadows2d.visual_gallery/1"
NOW = datetime.now(timezone.utc).replace(microsecond=0)
iso = lambda d: d.isoformat().replace("+00:00", "Z")  # noqa: E731


# ---------------------------------------------------------------- discovery (content registry + level masters)
def state_flags(room):
    """Flags that change what the room shows (props, people, colliders, sprites, painted layers)."""
    found = set()

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k in ("flag", "not_flag") and isinstance(x, str):
                    found.add(x)
                else:
                    walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
    for q in (room.get("props") or []) + (room.get("npcs") or []):
        walk([q.get("if"), q.get("states"), q.get("anim_states")])
    walk([(room.get("painted") or {}).get("layers"), room.get("background")])
    return sorted(found)


def digest(*parts):
    return hashlib.sha256("\0".join(json.dumps(p, sort_keys=True, ensure_ascii=False) for p in parts).encode()).hexdigest()[:16]


def art_in(obj, info):
    return {s: G.sha256(s) for s in sorted(set(G.strings(obj))) if s in info}


def discover(eng):
    """[{id, order, title, test, file, items: [{key, kind, room, title, content, shots: [spec]}]}] for every registered level."""
    from room_editor.server import level_keys
    keys = level_keys(eng["code"])
    masters = G.load_levels()
    cines = BP.master_value("glob", "content/levels/*/cinematics", "cinematic")
    cine_level = {p.name.split(".")[0]: p.parent.parent.name for p in (ROOT / "content/levels").glob("*/cinematics/*.cinematic.json")}
    enemies = {p.name.split(".")[0]: json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "content/enemies").glob("*.enemy.json")}
    out = []
    for e in G.build_registry()["levels"]:
        if e["id"] not in masters:
            continue
        lf, L = masters[e["id"]]
        lid, pl, items = e["id"], L.get("player") or {}, []
        base = {"key": keys.get(lid) or eng["level_keys"].get(lid) or lid, "hero": pl.get("hero") or (pl.get("party") or [None])[0]}
        staged = {c.get("room") for cid, c in cines.items() if cine_level.get(cid) == lid}
        for r in L.get("rooms", []):
            rid = r["id"]
            shots = []
            if not (r.get("hide_hero") and rid in staged):     # a cinematic still: its cinematic shows it better
                shots.append({**base, "kind": "room", "room": rid, "file": G.safe(rid), "label": "On arrival"})
                fl = state_flags(r)
                if fl:
                    shots.append({**base, "kind": "room", "room": rid, "flags": fl, "file": G.safe(rid) + "--later", "label": "Later state", "optional": True})
            items.append({"key": f"{lid}/{rid}", "kind": "room", "room": rid, "title": r.get("name") or rid,
                          "content": digest({k: v for k, v in r.items() if k != "encounters"}, art_in(r, eng["info"])), "shots": shots,
                          "overview": f"previews/rooms/{G.safe(lid)}__{G.safe(rid)}.webp"})
            for en in r.get("encounters") or []:
                foes = sorted({s.get("enemy_type") for w in en.get("waves") or [] for s in w.get("spawns") or []} - {None})
                items.append({"key": f"{lid}/{rid}/encounter/{en['id']}", "kind": "encounter", "room": rid, "title": f"{en['id']} ({', '.join(foes) or 'no waves'})",
                              "content": digest(en, {k: enemies.get(k) for k in foes}),
                              "shots": [{**base, "kind": "encounter", "room": rid, "id": en["id"], "file": f"encounter--{G.safe(en['id'])}", "label": "Encounter"}]})
        for cid in sorted(c for c, lv in cine_level.items() if lv == lid and c in cines):
            c = cines[cid]
            d = ROOT / "content/levels" / lid / "dialogue" / f"{c.get('dialogue')}.dialogue.json"
            items.append({"key": f"{lid}/{c.get('room')}/cinematic/{cid}", "kind": "cinematic", "room": c.get("room"), "title": c.get("title") or cid,
                          "content": digest(c, json.loads(d.read_text(encoding="utf-8")) if d.is_file() else None),
                          "shots": [{**base, "kind": "cinematic", "room": c.get("room"), "id": cid, "file": f"cinematic--{G.safe(cid)}", "label": "Cinematic"}]})
        out.append({"id": lid, "title": L.get("title") or e["name"], "order": L.get("order"), "test": lid.startswith(G.CFG["test_level_prefix"]), "file": lf, "items": items})
    return out


def level_fingerprint(lv, eng, files):
    """Everything that can change this level's pictures: capture tool, engine, the level folder, shared content, its art."""
    g = eng["groups"]
    art = set(g["levels"].get(lv["id"], [])) | {a for xs in g.get("cinematics", {}).get(lv["id"], {}).values() for a in xs} | set(g["shared"]) | set(g["cached"])
    folder = str(Path(lv["file"]).parent) + "/"
    other = [f for f in files if f.startswith(("engine/prototype/index.code.html", "engine/shared/", "tools/review/", "content/enemies/", "content/ai/", "content/characters/",
                                               "content/costumes/", "content/actions/", "content/items/", "content/rules/", "content/props.json", folder))
             or f in ("tools/build_prototype.py", "tools/proto_map.py", "tools/cinefx.py", f"{G.ATL}/atlas_meta.json")]
    return G.fp("gallery", VERSION, json.dumps(CFG["capture"], sort_keys=True), *[f + G.sha256(f) for f in sorted(other)], *[a + G.sha256(a) for a in sorted(art)])


# ---------------------------------------------------------------- capture (real engine, headless Chrome)
def page_source():
    from harness import ANCHOR, HOOK
    code, _ = BP.inject((ROOT / "engine/prototype/index.code.html").read_text(encoding="utf-8"))
    info = BP.asset_info(code)
    m = re.search(r"const ASSET_INFO=\s*", code)
    code = code[:m.end()] + json.dumps(info, separators=(",", ":")) + code[BP.match_bracket(code, m.end()):]
    if code.count(ANCHOR) != 1:
        raise RuntimeError("engine test hook anchor not found exactly once")
    return code.replace(ANCHOR, ANCHOR + HOOK)


class Camera:
    """One browser page with the engine loaded; reopened after a crash. shot(spec) -> {"images": [bytes], ...}."""

    def __init__(self):
        self.page = None

    def __enter__(self):
        from playwright.sync_api import sync_playwright
        from proto_serve import host_args, serve
        self._serve = serve(page_source())
        self.srv = self._serve.__enter__()
        self._pw = sync_playwright()
        self.pw = self._pw.__enter__()
        self.br = self.pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"),
                                          args=["--no-sandbox", *host_args(self.srv.port)])
        return self

    def __exit__(self, *a):
        try:
            self.br.close()
        finally:
            self._pw.__exit__(*a)
            self._serve.__exit__(*a)

    def open(self):
        from harness import SEED
        from proto_serve import PAGE_URL, READY_HOOK
        self.page = self.br.new_page(viewport={"width": 1100, "height": 900})
        self.page.route("http*://**", lambda r: r.abort())
        self.page.route("http://study.test/**", lambda r: r.continue_())
        self.page.add_init_script(SEED)
        self.page.add_init_script(f"window.S2D_RENDER_SCALE={int(CFG['capture']['render_scale'])};window.requestAnimationFrame=()=>0;")
        self.page.goto(PAGE_URL, timeout=90_000)
        self.page.wait_for_function("typeof window.__ev==='function'")
        missing = self.page.evaluate(READY_HOOK)["missing"]
        if missing:
            raise RuntimeError(f"missing assets: {missing}")
        self.page.evaluate("c=>window.__ev(c)", (TOOLS / "review/capture.js").read_text(encoding="utf-8"))

    def shot(self, spec):
        if self.page is None:
            self.open()
        try:
            r = self.page.evaluate("s=>window.__review(s)", {**spec, "quality": CFG["capture"]["full_quality"]})
        except Exception:
            try:                                  # a script error leaves the page usable; a crash does not
                self.page.evaluate("1")
            except Exception:  # noqa: BLE001
                self.page = None
            raise
        r["images"] = [base64.b64decode(u.split(",", 1)[1]) for u in r["images"]]
        return r


def thumb(data):
    Image, _, _ = G.pil()
    im = Image.open(io.BytesIO(data)).convert("RGB")
    lo, hi = im.convert("L").resize((64, 36)).getextrema()
    if hi - lo < 6:
        raise RuntimeError("blank frame")
    w = CFG["thumb_width"]
    im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "WEBP", quality=CFG["thumb_quality"], method=6)
    return buf.getvalue()


def same_picture(a, b):
    """Visually identical (encoder or font noise only): the committed file is then left alone."""
    import numpy as np
    Image, _, _ = G.pil()
    x, y = (np.asarray(Image.open(io.BytesIO(q)).convert("RGB")).astype(int) for q in (a, b))
    if x.shape != y.shape:
        return False
    d = np.abs(x - y).max(axis=2)
    return bool(d.mean() < 1.5 and (d > 28).mean() < 0.001)


def full_page(lv, pictures):
    """One self-contained HTML page (opens directly in a phone browser as an un-zipped artifact)."""
    body = "".join(f'<figure id="{html.escape(n)}"><figcaption>{html.escape(cap)}</figcaption>'
                   f'<img alt="{html.escape(cap)}" decoding="async" src="data:image/webp;base64,{base64.b64encode(d).decode()}"></figure>' for n, cap, d in pictures)
    return ('<!DOCTYPE html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=8">'
            f'<title>{html.escape(lv["title"])} · full resolution</title><style>body{{margin:0;background:#14121a;color:#eee;font:16px system-ui,sans-serif}}'
            'h1{font-size:20px;margin:16px}p{margin:0 16px 16px;color:#aaa}figure{margin:0 0 28px}figcaption{padding:8px 16px}img{display:block;width:100%;height:auto}</style>'
            f'<h1>{html.escape(lv["title"])}</h1><p>1920×1088 · {iso(NOW)} · {os.environ.get("GITHUB_SHA", "local")[:7]} · pinch to zoom</p>{body}</html>')


# ---------------------------------------------------------------- state
def load_state(out=OUT):
    p = out / "gallery.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.is_file() else {"format": FMT, "levels": {}, "items": {}}


def commit_date():
    """Date of the commit being built: new or changed content is dated with it."""
    r = subprocess.run(["git", "log", "-1", "--format=%cI"], cwd=ROOT, capture_output=True, text=True)
    try:
        return iso(datetime.fromisoformat(r.stdout.strip()).astimezone(timezone.utc))
    except ValueError:
        return iso(NOW)


def live(full):
    return bool(full and full.get("expires", "") > iso(NOW))


def write(path, data, root=None):
    root = root or OUT
    assert path.resolve().is_relative_to(root.resolve()) or path.resolve().is_relative_to(WORK.resolve()), path
    path.parent.mkdir(parents=True, exist_ok=True)
    data = data.encode("utf-8") if isinstance(data, str) else data
    if not path.is_file() or path.read_bytes() != data:
        path.write_bytes(data)
        return True
    return False


# ---------------------------------------------------------------- render
def render(levels=None, force=False, full=False, pages=False, out=OUT, log=print, camera=Camera):
    """pages: the caller uploads full-resolution pages (CI), so a level whose page is missing or not uploaded yet is captured too."""
    eng = G.engine_facts()
    files = G.repo_files()
    found = discover(eng)
    ids = {lv["id"] for lv in found}
    unknown = set(levels or []) - ids
    if unknown:
        raise SystemExit(f"unknown level(s): {', '.join(sorted(unknown))}; available: {', '.join(sorted(ids))}")
    st = load_state(out)
    when = commit_date()
    old_items, items = st["items"], {}
    for lv in found:
        for it in lv["items"]:
            o = old_items.get(it["key"], {})
            items[it["key"]] = {"level": lv["id"], "kind": it["kind"], "room": it["room"], "title": it["title"], "content": it["content"],
                                "changed": o["changed"] if o.get("content") == it["content"] else when,
                                **({"overview": it["overview"]} if it.get("overview") else {}), "shots": dict(o.get("shots", {}))}
    stale = []
    for lv in found:
        o = st["levels"].get(lv["id"], {})
        lv["fp"] = level_fingerprint(lv, eng, files)
        lost = any(not (out / s["thumb"]).is_file() for it in lv["items"] for s in items[it["key"]]["shots"].values() if "thumb" in s)
        want = lv["id"] in levels if levels else (force or o.get("fp") != lv["fp"] or lost or bool(o.get("failed")) or (pages and (bool(o.get("pending")) or not o.get("full"))))
        if want:
            stale.append(lv)
    log(f"gallery: {len(found)} levels, {len(items)} items; capturing {len(stale)}: {', '.join(lv['id'] for lv in stale) or 'nothing'}")
    state = {"format": FMT, "version": VERSION, "levels": {}, "items": items}
    report = {"captured": 0, "changed": [], "kept": 0, "failed": [], "removed": [], "full": []}
    for lv in found:
        state["levels"][lv["id"]] = {"title": lv["title"], "order": lv["order"], "test": lv["test"], **{k: v for k, v in st["levels"].get(lv["id"], {}).items() if k in ("fp", "full", "failed", "pending")}}
    keep = set()

    def fail(spec, it, err):
        msg = str(err).split("\n")[0].replace("Page.evaluate: ", "")[:200]
        report["failed"].append({"item": it["key"], "shot": spec["file"], "error": msg})
        log(f"  FAILED {it['key']} [{spec['file']}]: {msg}")

    def capture(cam):
        for lv in stale:
            t0, pics, failed, differs = time.time(), [], [], False
            for it in lv["items"]:
                rec, first = items[it["key"]], None
                shots, prev = {}, rec["shots"]
                for spec in it["shots"]:
                    names = [n for n in prev if n == spec["file"] or re.fullmatch(re.escape(spec["file"]) + r"--\d", n)]
                    try:
                        if cam is None:
                            raise RuntimeError(report["browser"])
                        r = cam.shot(spec)
                        got = [(spec["file"] + (f"--{i + 1}" if len(r["images"]) > 1 else ""), d, thumb(d)) for i, d in enumerate(r["images"])]
                    except Exception as e:  # noqa: BLE001  (reported; the previous picture stays)
                        fail(spec, it, e)
                        failed.append(spec["file"])
                        for n in names:
                            shots[n] = {**prev[n], "stale": True}
                        continue
                    for i, (n, d, th) in enumerate(got):
                        if spec.get("optional") and first and same_picture(first, th):
                            continue      # the later state looks the same from here: nothing to show
                        first = first or th
                        key = f"thumbs/{G.safe(lv['id'])}/{n}.webp"
                        p = out / key
                        label = spec["label"] + (f" {i + 1}/{len(got)}" if len(got) > 1 else "")
                        if p.is_file() and same_picture(p.read_bytes(), th):
                            report["kept"] += 1
                        else:
                            write(p, th, out)
                            report["changed"].append(f"{lv['id']}/{n}")
                            differs = True
                        report["captured"] += 1
                        shots[n] = {"thumb": key, "label": label}
                        pics.append((n, f"{it['title']} — {label}", d))
                rec["shots"] = shots
            L = state["levels"][lv["id"]]
            if failed:
                L["failed"] = sorted(failed)
            else:
                L.pop("failed", None)
            L["fp"] = lv["fp"]
            if differs:
                L["pending"] = True        # its full-resolution page is out of date until publish() records a new one
            due = full or (pages and (L.get("pending") or not L.get("full")))
            if pics and due and not (failed and L.get("full")):      # an incomplete page never replaces a complete one
                name = f"{PREFIX}{G.safe(lv['id'])}.html"
                write(WORK / "full" / name, full_page(lv, pics))
                report["full"].append(lv["id"])
                L["pending"] = True
            log(f"  {lv['id']}: {len(pics)} pictures, {len(failed)} failed ({time.time() - t0:.0f}s)")

    for p in (WORK / "full").glob(PREFIX + "*.html"):
        p.unlink()
    if stale:
        try:
            with camera() as cam:
                capture(cam)
        except Exception as e:  # noqa: BLE001  the browser or the page never came up: every picture stays as it was
            report["browser"] = "browser: " + str(e).split("\n")[0][:200]
            report["failed"], report["full"] = [], []
            capture(None)
    for rec in items.values():
        keep |= {s["thumb"] for s in rec["shots"].values()}
    for p in sorted((out / "thumbs").rglob("*.webp")) if (out / "thumbs").is_dir() else []:   # pictures of content that is gone
        k = p.relative_to(out).as_posix()
        if k not in keep:
            p.unlink()
            report["removed"].append(k)
    for d in sorted((out / "thumbs").glob("*")) if (out / "thumbs").is_dir() else []:
        if d.is_dir() and not any(d.iterdir()):
            d.rmdir()
    man = out.parent / "manifest.json"      # whole-room previews come from build_ai_context: surface their failures here too
    pv = json.loads(man.read_text(encoding="utf-8")).get("previews", {}) if man.is_file() else {}
    report["overview_failed"] = [{"item": k, "error": v["error"]} for k, v in sorted(pv.items()) if "error" in v and k.startswith("previews/rooms/")]
    save(state, out)
    write_report(report)
    return report


def write_report(rep):
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "report.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    bad = rep["failed"] + rep.get("overview_failed", [])
    L = ["## Visual review gallery", "", f"{rep['captured']} pictures captured · {len(rep['changed'])} changed · {rep['kept']} identical · {len(rep['removed'])} removed · "
         f"full-resolution pages: {', '.join(rep['full']) or 'none needed'}", ""]
    if bad:
        L += [f"### ⚠ {len(bad)} rendering failure(s): the last good pictures were kept", ""] + [f"- `{f['item']}`: {f['error']}" for f in bad[:60]]
    (WORK / "report.md").write_text("\n".join(L) + "\n", encoding="utf-8")


# ---------------------------------------------------------------- Markdown index (GitHub renders it; works in the app and any browser)
def day(s):
    return f"{int(s[8:10])} {['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][int(s[5:7]) - 1]} {s[:4]}"


KIND = {"room": "Room", "cinematic": "Cinematic", "encounter": "Encounter"}
anchor = lambda s: re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")  # noqa: E731


def save(state, out=OUT):
    write(out / "gallery.json", G.dumps(state), out)
    index(state, out)


def index(state, out=OUT):
    repo = f"https://github.com/{G.CFG['repository']}"
    run = f"{repo}/actions/workflows/ai-context.yml"
    items, levels = state["items"], state["levels"]
    by = {lid: [(k, r) for k, r in items.items() if r["level"] == lid] for lid in levels}
    newest = {lid: max([r["changed"] for _, r in xs] or [""]) for lid, xs in by.items()}
    has = lambda r: next(iter(r["shots"].values()), None)  # noqa: E731
    order = sorted(levels, key=lambda l: (newest[l], not levels[l]["test"], l), reverse=True)
    bad = sum(bool(s.get("stale")) for r in items.values() for s in r["shots"].values())
    missing = [k for k, r in items.items() if not r["shots"] and not r.get("overview")]
    page = lambda lid: f"levels/{G.safe(lid)}.md"  # noqa: E731
    R = ["# Visual review", "", "Every level, room, cinematic and encounter at gameplay scale, newest changes first. Generated; do not edit.", ""]
    if bad or missing:
        R += [f"> ⚠ {bad} picture(s) could not be refreshed and show the last good version" + (f"; {len(missing)} item(s) have no picture yet" if missing else "") + f". [Run log]({run})", ""]
    R += ["**Jump to:** [recent changes](#recent-changes) · [levels](#levels) · [test levels](#test-levels)", "", "## Recent changes", ""]
    recent = sorted(((k, r) for k, r in items.items() if has(r) and not levels[r["level"]]["test"]), key=lambda x: x[0])
    recent.sort(key=lambda x: x[1]["changed"], reverse=True)
    shown, per = [], {}
    for k, r in recent:                      # a big commit should not fill the page with one level
        if per.get((r["level"], r["changed"]), 0) < CFG["recent_per_level"] and len(shown) < CFG["recent_items"]:
            per[(r["level"], r["changed"])] = per.get((r["level"], r["changed"]), 0) + 1
            shown.append((k, r))
    for k, r in shown:
        R += [f"**[{levels[r['level']]['title']}]({page(r['level'])}#{anchor(k)}) · {r['title']}**  ", f"{KIND[r['kind']]} · {day(r['changed'])}", "",
              f"[![{r['title']}]({has(r)['thumb']})]({page(r['level'])}#{anchor(k)})", ""]
    for name, test in (("Levels", False), ("Test levels", True)):
        R += [f"## {name}", ""]
        for lid in order:
            if levels[lid]["test"] != test:
                continue
            n = {k: sum(r["kind"] == k for _, r in by[lid]) for k in KIND}
            counts = ", ".join(f"{v} {k}{'s' if v != 1 else ''}" for k, v in n.items() if v)
            R.append(f"- **[{levels[lid]['title']}]({page(lid)})** · {day(newest[lid]) if newest[lid] else '—'}<br>{counts}" + (" · ⚠" if levels[lid].get("failed") else ""))
        R.append("")
    R += ["## About", "", f"Full-resolution pages are temporary: they open in the browser (GitHub sign-in needed) and expire after {CFG['full_retention_days']} days. "
          f"To refresh one, [open the workflow]({run}), tap **Run workflow** and enter the level id. How it works: "
          "[visual_review.md](../../design/infrastructure/visual_review.md).", ""]
    write(out / "README.md", "\n".join(R), out)
    pages = set()
    for lid in levels:
        L, P = levels[lid], [f"# {levels[lid]['title']}", "", f"`{lid}` · [← all levels](../README.md) · [scene notes](../../scenes/{lid}.md)", ""]
        f = L.get("full")
        P += [f"**[Open full-resolution screenshots]({f['url']})** ({f['mb']} MB, until {day(f['expires'])})" if live(f) else
              f"Full resolution: not available right now. [Run the workflow]({run}) with level `{lid}` to make it.", ""]
        rooms = {}
        for k, r in by[lid]:
            rooms.setdefault(r["room"], []).append((k, r))
        for rid in sorted(rooms, key=lambda q: max(r["changed"] for _, r in rooms[q]), reverse=True):
            for k, r in sorted(rooms[rid], key=lambda x: (["room", "encounter", "cinematic"].index(x[1]["kind"]), x[0])):
                P += [f'<a id="{anchor(k)}"></a>', "", f"{'##' if r['kind'] == 'room' else '###'} {r['title']}", "",
                      f"{KIND[r['kind']]} `{k.split('/')[-1]}` · changed {day(r['changed'])}", ""]
                for s in r["shots"].values():
                    P += [f"{s['label']}" + (" · ⚠ last good version, the latest render failed" if s.get("stale") else ""), "", f"![{r['title']}, {s['label']}](../{s['thumb']})", ""]
                if r.get("overview") and (out.parent / r["overview"]).is_file():
                    P += ["<details><summary>Whole room</summary>", "", f"![{r['title']}, whole room](../../{r['overview']})", "", "</details>", ""]
                elif not r["shots"]:
                    P += ["_No picture yet: rendering failed (see the run log)._", ""]
        write(out / page(lid), "\n".join(P), out)
        pages.add(G.safe(lid) + ".md")
    for p in (out / "levels").glob("*.md") if (out / "levels").is_dir() else []:
        if p.name not in pages:
            p.unlink()


# ---------------------------------------------------------------- CI: links to uploaded pages, superseded artifacts
def publish(links, out=OUT):
    """links: [{name, id, size, run}] of pages uploaded by this run. Levels without a new page keep their link."""
    st = load_state(out)
    byname = {f"{PREFIX}{G.safe(l)}.html": l for l in st["levels"]}
    for a in links:
        lid = byname.get(a["name"])
        if lid:
            st["levels"][lid].pop("pending", None)
            st["levels"][lid]["full"] = {"id": a["id"], "url": f"https://github.com/{os.environ.get('GITHUB_REPOSITORY', G.CFG['repository'])}/actions/runs/{a['run']}/artifacts/{a['id']}",
                                         "mb": round(a["size"] / 1e6, 1), "built": iso(NOW), "expires": iso(NOW + timedelta(days=CFG["full_retention_days"]))}
    save(st, out)


def superseded(artifacts, branch, out=OUT):
    """Ids of this gallery's own artifacts on this branch that the published index no longer links to."""
    used = {L["full"]["id"] for L in load_state(out)["levels"].values() if L.get("full")}
    return [a["id"] for a in artifacts if re.fullmatch(re.escape(PREFIX) + r"[\w.-]+\.html", a["name"]) and a["id"] not in used and not a.get("expired")
            and (a.get("workflow_run") or {}).get("head_branch") == branch]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render", help="capture what changed and rewrite the gallery")
    r.add_argument("--levels", default="", help="comma-separated level ids (default: every level whose inputs changed)")
    r.add_argument("--force", action="store_true", help="capture every level")
    r.add_argument("--full", action="store_true", help="make the full-resolution page of every captured level, changed or not")
    r.add_argument("--pages", action="store_true", help="also make the pages that are missing or out of date (CI, which uploads them)")
    r.add_argument("--strict", action="store_true", help="exit 1 when anything failed (the gallery is still written)")
    sub.add_parser("index", help="rewrite the Markdown pages from gallery.json")
    p = sub.add_parser("publish", help="record uploaded full-resolution pages")
    p.add_argument("--links", required=True)
    s = sub.add_parser("superseded", help="print artifact ids that can be deleted")
    s.add_argument("--artifacts", required=True)
    s.add_argument("--branch", required=True)
    sub.add_parser("status", help="exit 1 if the last render had failures")
    a = ap.parse_args()
    if a.cmd == "status":
        rep = json.loads((WORK / "report.json").read_text(encoding="utf-8"))
        bad = rep["failed"] + rep["overview_failed"]
        for f in bad:
            print(f"::error::{f['item']}: {f['error']}")
        print(f"{len(bad)} rendering failure(s)")
        sys.exit(1 if bad else 0)
    if a.cmd == "render":
        rep = render([x.strip() for x in a.levels.split(",") if x.strip()], a.force, a.full, a.pages)
        bad = len(rep["failed"]) + len(rep["overview_failed"])
        print(f"gallery: {rep['captured']} captured, {len(rep['changed'])} changed, {len(rep['removed'])} removed, {bad} failed; full pages: {', '.join(rep['full']) or 'none'}")
        sys.exit(1 if a.strict and bad else 0)
    elif a.cmd == "index":
        save(load_state())
    elif a.cmd == "publish":
        publish(json.loads(Path(a.links).read_text(encoding="utf-8")))
    else:
        for i in superseded(json.loads(Path(a.artifacts).read_text(encoding="utf-8")), a.branch):
            print(i)


if __name__ == "__main__":
    main()
