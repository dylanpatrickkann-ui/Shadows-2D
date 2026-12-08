#!/usr/bin/env python3
"""Repository storage audit and safe cleanup (read-only unless `clean --apply`).

    python tools/shadows.py audit storage          # build/reports/storage_audit.{json,md}
    python tools/shadows.py clean                  # dry run: what could be removed (reproducible, untracked only)
    python tools/shadows.py clean --apply          # remove exactly that list

The audit classifies every tracked file (canonical source art, approved references, handoff masters, runtime assets,
generated libraries and previews, superseded art, content, code, docs), reports disk use per category, the largest
files, duplicate content hashes, which files the engine loads, which sources are needed to regenerate runtime art, and
which art looks unreferenced (archive candidates: listed, never deleted).

`clean` only ever considers untracked, reproducible artifacts (build caches, renders, staged reviews that were already
approved, __pycache__, interrupted temporary files). Tracked files, approved originals and anything under art/ are
never candidates. Git history is not touched and nothing moves to Git LFS.
"""
import json
import os
import re
import subprocess
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IMG = {".png", ".webp", ".jpg", ".jpeg", ".gif"}
TEMP_RE = re.compile(r"(^|/)(\.room-editor-[^/]*|\.gen-[^/]*|\.[^/]*\.ingest-tmp|[^/]*\.tmp)$")


def tracked(root):
    out = subprocess.run(["git", "ls-files", "-z"], cwd=root, capture_output=True).stdout.decode()
    return sorted(f for f in out.split("\0") if f and (Path(root) / f).is_file())


def classify(f, approvals, runtime, regen, superseded):
    if f in runtime:
        return "runtime (engine-loaded)"
    if f.startswith("art/source/"):
        if f in superseded:
            return "superseded art"
        return "canonical source art" if approvals.get(f) not in (None, "not_recorded") else "source art (no approval record)"
    if f.startswith("art/reference/"):
        return "approved references"
    if re.match(r"art/[^/]+\.(png|webp|jpg)$", f):
        return "handoff masters (pending integration)"
    if f.startswith("art/atlases/"):
        return "runtime atlases (not loaded)" if Path(f).suffix.lower() in IMG else "runtime metadata"
    if f.startswith("art/rooms/"):
        return "runtime atlases (not loaded)"
    if f.startswith("art/sheets/"):
        return "art libraries (portrait inputs)" if "/portraits/" in f else "art libraries (builder outputs)"
    if f.startswith(("ai_context/previews/", "tools/room_editor/screenshots/")):
        return "generated previews"
    if f.startswith("ai_context/"):
        return "generated AI context"
    if f == "engine/prototype/index.html":
        return "generated game page"
    if f.startswith("content/"):
        return "content masters"
    if f.startswith(("tools/", "tests/", "engine/", ".github/")):
        return "code and tests"
    if f.startswith("design/") and Path(f).suffix.lower() in IMG:
        return "design images"
    return "docs and other"


def audit(root=None):
    root = Path(root or ROOT)
    t0 = time.time()
    files = tracked(root)
    sizes = {f: (root / f).stat().st_size for f in files}
    src = json.loads((root / "ai_context/registry/assets_source.json").read_text()) if (root / "ai_context/registry/assets_source.json").is_file() else {"assets": []}
    rt = json.loads((root / "ai_context/registry/assets_runtime.json").read_text()) if (root / "ai_context/registry/assets_runtime.json").is_file() else {"assets": []}
    approvals = {a["path"]: a["approval"] for a in src["assets"]}
    superseded = {a["path"] for a in src["assets"] if a["approval"] in ("superseded", "not_imported", "archived")}
    runtime = {a["path"] for a in rt["assets"]}
    regen = set()
    for p in (root / "art/requests").glob("*.json"):
        regen |= set(re.findall(r'"((?:art)/[^"]+\.(?:png|webp|jpg|jpeg))"', p.read_text(encoding="utf-8", errors="replace")))
    regen = {r for r in regen if not r.startswith("art/atlases/")}
    from build_graph import Hasher
    h = Hasher(root)
    by_sha = defaultdict(list)
    for f in files:
        if Path(f).suffix.lower() in IMG or sizes[f] > 200_000:
            by_sha[h.sha(f)].append(f)
    h.save()
    cats = defaultdict(lambda: [0, 0])
    for f in files:
        c = classify(f, approvals, runtime, regen, superseded)
        cats[c][0] += 1; cats[c][1] += sizes[f]
    dups = sorted(([sorted(v), sizes[v[0]]] for v in by_sha.values() if len(v) > 1), key=lambda x: -x[1] * (len(x[0]) - 1))
    unref = sorted(f for f in files if f.startswith("art/source/") and Path(f).suffix.lower() in IMG and f not in regen and f not in runtime
                   and approvals.get(f) in (None, "not_recorded", "superseded", "not_imported", "unverified"))
    git_dir = sum(p.stat().st_size for p in (root / ".git").rglob("*") if p.is_file()) if (root / ".git").is_dir() else 0
    rep = {"format": "shadows2d.storage_audit/1", "tracked_files": len(files), "tracked_bytes": sum(sizes.values()), "git_dir_bytes": git_dir,
           "categories": {k: {"files": v[0], "bytes": v[1]} for k, v in sorted(cats.items(), key=lambda kv: -kv[1][1])},
           "largest": [[f, sizes[f]] for f in sorted(files, key=lambda f: -sizes[f])[:25]],
           "duplicates": [{"files": d[0], "bytes_each": d[1], "reclaimable": d[1] * (len(d[0]) - 1)} for d in dups],
           "engine_referenced": len(runtime), "required_for_regeneration": sorted(regen & set(files)),
           "archive_candidates": unref, "untracked_removable": candidates(root),
           "seconds": round(time.time() - t0, 2),
           "policy": "Nothing was changed. Approved originals, art and tracked files are never deleted by tools; archive candidates "
                     "need an author decision; git history is not rewritten and nothing moves to Git LFS."}
    (root / "build/reports").mkdir(parents=True, exist_ok=True)
    (root / "build/reports/storage_audit.json").write_text(json.dumps(rep, indent=1) + "\n", encoding="utf-8")
    (root / "build/reports/storage_audit.md").write_text(text(rep, md=True), encoding="utf-8")
    return rep


def mb(n):
    return f"{n / 1e6:,.1f} MB"


def text(r, md=False):
    L = [("# " if md else "") + "Storage audit (read-only)", "",
         f"{r['tracked_files']} tracked files, {mb(r['tracked_bytes'])} in the working tree; .git {mb(r['git_dir_bytes'])}.", ""]
    L += ["| category | files | size |", "|---|---|---|"] + [f"| {k} | {v['files']} | {mb(v['bytes'])} |" for k, v in r["categories"].items()]
    L += ["", f"Engine-loaded files: {r['engine_referenced']} · sources needed to regenerate runtime art: {len(r['required_for_regeneration'])}", "",
          "Largest files:"] + [f"- {mb(s)}  {f}" for f, s in r["largest"][:12]]
    d = r["duplicates"]
    L += ["", f"Duplicate content: {len(d)} group(s), {mb(sum(x['reclaimable'] for x in d))} reclaimable if deduplicated (decision for the author):"]
    L += [f"- {mb(x['bytes_each'])} × {len(x['files'])}: " + " = ".join(x["files"][:3]) for x in d[:10]]
    L += ["", f"Archive candidates (unreferenced source art without an approval record, or superseded): {len(r['archive_candidates'])} — listed in "
          "storage_audit.json; archive, don't delete."]
    u = r["untracked_removable"]
    L += ["", f"Untracked reproducible artifacts: {len(u)} path(s), {mb(sum(x['bytes'] for x in u))} (`shadows clean` lists them)."]
    L += ["", r["policy"]]
    return "\n".join(L) + "\n"


def dir_size(p):
    return sum(q.stat().st_size for q in p.rglob("*") if q.is_file()) if p.is_dir() else (p.stat().st_size if p.exists() else 0)


def candidates(root=None):
    """Untracked, reproducible artifacts only. Never tracked files, never art/, never staged packages awaiting review."""
    root = Path(root or ROOT)
    trackedset = set(tracked(root))
    out = []

    def add(p, why):
        rel = p.relative_to(root).as_posix()
        if rel in trackedset or any(t.startswith(rel + "/") for t in trackedset if rel.startswith("build")) or rel.startswith("art/"):
            return
        out.append({"path": rel, "bytes": dir_size(p), "why": why})
    b = root / "build"
    for name, why in (("dist", "self-contained prototype folder (shadows build / build_prototype.py --dist)"),
                      ("room_renders", "room PNG renders (render_room.py)"), ("editor_cache", "studio thumbnails and draft renders (rebuilt on demand)"),
                      ("qc", "QC report and contact sheets (shadows art review)"), ("prototype_extract", "extraction scratch (extract_prototype.py)")):
        if (b / name).exists():
            add(b / name, why)
    st = b / "art_staging"
    if st.is_dir():
        for p in sorted(st.iterdir()):
            r = p / "report.json"
            try:
                approved = json.loads(r.read_text()).get("approved") if r.is_file() else None
            except ValueError:
                approved = None
            if approved:
                add(p, f"staged package already approved on {approved} (originals are in art/source/)")
    for p in root.rglob("__pycache__"):
        if ".git" not in p.parts:
            add(p, "Python bytecode cache")
    for p in root.rglob("*"):
        if p.is_file() and ".git" not in p.parts and TEMP_RE.search(p.relative_to(root).as_posix()):
            add(p, "interrupted temporary write")
    return sorted(out, key=lambda x: x["path"])


def clean(apply=False, root=None):
    root = Path(root or ROOT)
    cand = candidates(root)
    removed = []
    if apply:
        import shutil
        for c in cand:
            p = root / c["path"]
            if not p.resolve().is_relative_to(root.resolve()):
                continue
            if p.is_dir():
                shutil.rmtree(p)
            elif p.exists():
                p.unlink()
            removed.append(c["path"])
    return {"format": "shadows2d.clean/1", "dry_run": not apply, "candidates": cand, "removed": removed,
            "bytes": sum(c["bytes"] for c in cand)}


def clean_text(r):
    head = "DRY RUN (nothing removed; add --apply to remove exactly this list)" if r["dry_run"] else f"removed {len(r['removed'])} path(s)"
    return "\n".join([head] + [f"  {mb(c['bytes']):>10}  {c['path']}  — {c['why']}" for c in r["candidates"]] + [f"total {mb(r['bytes'])}"])
