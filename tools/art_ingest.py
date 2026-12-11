#!/usr/bin/env python3
"""Manifest-driven art ingestion: approved art package (zip or folder) -> staged review -> canonical runtime assets.

    python tools/shadows.py art import <package.zip|folder> [--dry-run] [--force]   # validate + stage + report
    python tools/shadows.py art approve <package_id> --yes                          # promote after review
    python tools/shadows.py art audit                                                # missing / outdated / unintegrated

A package holds the original boards and `art_package.json` (format shadows2d.art_package/1, documented in
design/infrastructure/art_pipeline.md). Import never touches canonical files: it works in build/art_staging/<id>/:
  1 validate the package (schema, safe paths, image formats and limits)    → rejected packages write nothing
  2 preserve the original bytes (staged copy; promoted byte-identical to art/source/<id>/ on approval)
  3 sha256 every file                     4 detect duplicates (inside the package and against all of art/)
  5 propose frame boundaries (grid or connected components, tools/build_board_atlas.py)
  6 annotated crop overlays               7-10 extract, normalise anchors/scale, pack atlases, write metadata
     (tools/build_board_atlas.py run against a staging root, so atlas_meta.json / kit JSON in the repo are untouched)
  11 registry records prepared (art/character_art_registry.json: status "library", never more than the package says)
  12 lightweight previews (contact sheets, overlays)     13 missing / conflicting animations and frame ids
  14 integration report (REPORT.md + report.json)
Approval is explicit and separate: `approve` refuses files whose recorded approval is not "approved", refuses when a
canonical file changed since staging (conflict), copies originals byte-identically, writes PROVENANCE.json, the
board-atlas manifest, the runtime atlases and metadata, and the registry records. Re-importing an unchanged package
reuses the staging (fingerprint of package bytes + manifest + tool versions).
"""
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
FORMAT = "shadows2d.art_package/1"
PIPELINE_VERSION = 1
KINDS = {"character_sheet", "animation_board", "costume", "portrait_sheet", "environment_board", "prop_board", "enemy",
         "pair", "effects", "plate"}
APPROVALS = {"approved", "design_approved", "candidate", "reference_only", "superseded"}
MATTES = {"alpha", "magenta", "backdrop", "white_fx"}
IMG_EXT = {".png", ".webp", ".jpg", ".jpeg"}
MAX_FILES, MAX_BYTES, MAX_SIDE = 400, 1_500_000_000, 16384
SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")


class PackageError(ValueError):
    pass


def staging_root(root=None):
    return Path(root or ROOT) / "build/art_staging"


def sha_bytes(b):
    return hashlib.sha256(b).hexdigest()


def tool_versions(root=None):
    r = Path(root or ROOT)
    return {t: sha_bytes((r / t).read_bytes()) for t in ("tools/art_ingest.py", "tools/build_board_atlas.py", "tools/art_qc.py") if (r / t).is_file()}


# ---------------------------------------------------------------- reading packages (zip or folder), safely
def read_package(src):
    """{relative path: bytes} of every file in the package; raises PackageError on unsafe or oversized content."""
    src = Path(src)
    files = {}
    if src.is_file() and zipfile.is_zipfile(src):
        with zipfile.ZipFile(src) as z:
            infos = [i for i in z.infolist() if not i.is_dir()]
            if len(infos) > MAX_FILES:
                raise PackageError(f"too many files ({len(infos)} > {MAX_FILES})")
            if sum(i.file_size for i in infos) > MAX_BYTES:
                raise PackageError("package is too large when unpacked")
            for i in infos:
                name = i.filename.replace("\\", "/")
                if name.startswith("/") or ".." in Path(name).parts or ":" in name.split("/")[0]:
                    raise PackageError(f"unsafe path in zip: {name}")
                if name.startswith("__MACOSX/") or Path(name).name.startswith("."):
                    continue
                files[name] = z.read(i)
    elif src.is_dir():
        for p in sorted(src.rglob("*")):
            if p.is_file() and not p.name.startswith("."):
                if p.is_symlink():
                    raise PackageError(f"symlinks are not allowed in packages: {p}")
                files[p.relative_to(src).as_posix()] = p.read_bytes()
        if len(files) > MAX_FILES:
            raise PackageError(f"too many files ({len(files)})")
    else:
        raise PackageError(f"{src}: not a zip file or folder")
    # a single top-level folder is unwrapped (zips usually contain one)
    tops = {k.split("/")[0] for k in files}
    if len(tops) == 1 and all("/" in k for k in files) and not any(k.split("/", 1)[1] == "" for k in files):
        top = tops.pop()
        files = {k[len(top) + 1:]: v for k, v in files.items()}
    return files


def image_info(b):
    from PIL import Image
    try:
        with Image.open(io.BytesIO(b)) as im:
            im.verify()
        with Image.open(io.BytesIO(b)) as im:
            return {"size": list(im.size), "mode": im.mode, "format": im.format}
    except Exception as e:
        raise PackageError(f"not a readable image ({e})")


def validate(files):
    """The manifest dict after full validation; raises PackageError with every problem found."""
    if "art_package.json" not in files:
        raise PackageError("missing art_package.json at the package root")
    try:
        M = json.loads(files["art_package.json"].decode("utf-8"))
    except (UnicodeDecodeError, ValueError) as e:
        raise PackageError(f"art_package.json is not valid JSON ({e})")
    errs = []
    if M.get("format") != FORMAT:
        errs.append(f"format must be {FORMAT}")
    if not isinstance(M.get("id"), str) or not SNAKE.match(M.get("id") or ""):
        errs.append("id must be snake_case")
    ap = M.get("approval") or {}
    if not isinstance(ap, dict) or ap.get("status") not in APPROVALS:
        errs.append(f"approval.status must be one of {sorted(APPROVALS)} (approval is never inferred)")
    fl = M.get("files")
    if not isinstance(fl, list) or not fl:
        errs.append("files must list the artwork")
        fl = []
    seen = set()
    for i, f in enumerate(fl):
        where = f"files[{i}]"
        p = f.get("path") if isinstance(f, dict) else None
        if not isinstance(p, str):
            errs.append(f"{where}: path required"); continue
        if p in seen:
            errs.append(f"{where}: duplicate path {p}")
        seen.add(p)
        if p not in files:
            errs.append(f"{where}: {p} is not in the package")
        elif Path(p).suffix.lower() not in IMG_EXT:
            errs.append(f"{where}: {p} is not a PNG/WebP/JPEG")
        else:
            try:
                info = image_info(files[p])
                if max(info["size"]) > MAX_SIDE:
                    errs.append(f"{where}: {p} is larger than {MAX_SIDE}px")
                f["_info"] = info
            except PackageError as e:
                errs.append(f"{where}: {p}: {e}")
        if f.get("kind") not in KINDS:
            errs.append(f"{where}: kind must be one of {sorted(KINDS)}")
        if f.get("approval", ap.get("status")) not in APPROVALS:
            errs.append(f"{where}: approval must be one of {sorted(APPROVALS)}")
        if f.get("matte") is not None and f["matte"] not in MATTES:
            errs.append(f"{where}: matte must be one of {sorted(MATTES)}")
        if not isinstance(f.get("key", Path(p).stem), str) or not SNAKE.match(f.get("key", Path(p).stem).lower().replace("-", "_")):
            errs.append(f"{where}: key must be snake_case")
    keys = [f.get("key", Path(f["path"]).stem.lower().replace("-", "_")) for f in fl if isinstance(f, dict) and f.get("path")]
    if len(keys) != len(set(keys)):
        errs.append("file keys must be unique")
    T = M.get("targets") or {}
    for c in T.get("casts", []):
        for k in ("id", "meta_id", "cell", "anchor", "density", "characters"):
            if k not in c:
                errs.append(f"cast {c.get('id')}: missing {k}")
        for cid, ch in (c.get("characters") or {}).items():
            names = [F.get("name") for F in ch.get("frames", [])]
            if len(names) != len(set(names)):
                errs.append(f"cast {c.get('id')}.{cid}: duplicate frame names")
            for F in ch.get("frames", []):
                if F.get("source") not in keys:
                    errs.append(f"cast {c.get('id')}.{cid}.{F.get('name')}: source '{F.get('source')}' is not a package file key")
            for a, fr in (ch.get("anims") or {}).items():
                miss = [x for x in fr if x not in names]
                if miss:
                    errs.append(f"cast {c.get('id')}.{cid}: anim {a} uses unknown frames {miss}")
    for k in T.get("kits", []):
        for key in ("id", "density", "pieces"):
            if key not in k:
                errs.append(f"kit {k.get('id')}: missing {key}")
        for P in k.get("pieces", []):
            if P.get("source") not in keys:
                errs.append(f"kit {k.get('id')}.{P.get('id')}: source '{P.get('source')}' is not a package file key")
    if errs:
        raise PackageError("invalid package:\n  - " + "\n  - ".join(errs))
    return M


# ---------------------------------------------------------------- staging
def art_index(root):
    """sha256 -> [paths] of every image under art/ (cached through the build graph hasher)."""
    from build_graph import Hasher, tracked_files
    h = Hasher(root)
    idx = {}
    for f in tracked_files(root):
        if f.startswith("art/") and Path(f).suffix.lower() in IMG_EXT:
            idx.setdefault(h.sha(f), []).append(f)
    h.save()
    return idx


def file_key(f):
    return f.get("key", Path(f["path"]).stem.lower().replace("-", "_"))


def board_manifest(M, src_dir_rel, hashes):
    """A shadows2d.board_atlas/1 manifest for the package (rects filled in from proposals where missing)."""
    T = M.get("targets") or {}
    sources = {}
    for f in M["files"]:
        if f["kind"] == "plate":
            continue
        S = {"path": f"{src_dir_rel}/{Path(f['path']).name}", "sha256": hashes[f["path"]], "matte": f.get("matte") or ("alpha" if f["_info"]["mode"] in ("RGBA", "LA", "P") else "backdrop")}
        for k in ("ramp", "grid", "dark", "steam", "checker", "dil", "row_h", "flatten"):
            if k in f:
                S[k] = f[k]
        sources[file_key(f)] = S
    return {"format": "shadows2d.board_atlas/1", "id": M["id"], "density": max([c.get("density", 4) for c in T.get("casts", [])] + [k.get("density", 4) for k in T.get("kits", [])] + [4]),
            "library": f"art/sheets/{M['id']}",
            "_notes": f"GENERATED by tools/art_ingest.py from art package {M['id']} ({M.get('received')}); reviewed in build/art_staging/{M['id']}/.",
            "sources": sources, "casts": json.loads(json.dumps(T.get("casts", []))), "kits": json.loads(json.dumps(T.get("kits", [])))}


def run_bba(stage_root, man_rel, mode="build", log=print):
    """Run tools/build_board_atlas.py with its ROOT pointed at the staging root (repo files untouched)."""
    code = ("import sys;sys.path.insert(0,sys.argv[1]);import build_board_atlas as B;from pathlib import Path;"
            "B.ROOT=Path(sys.argv[2]);B.META_P=B.ROOT/'art/atlases/prototype/atlas_meta.json';"
            "B.build(sys.argv[3]) if sys.argv[4]=='build' else B.propose(sys.argv[3])")
    r = subprocess.run([sys.executable, "-c", code, str(TOOLS), str(stage_root), man_rel, mode], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr)


def propose_rects(board_path, S, n_hint=None):
    """Frame proposals for one board: grid cells (reading order) or connected components (rows, left to right)."""
    sys.path.insert(0, str(TOOLS))
    import build_board_atlas as B
    b = B.Board.__new__(B.Board)
    from PIL import Image
    import numpy as np
    b.key, b.S = Path(board_path).stem, S
    with Image.open(board_path) as im:
        if S.get("flatten") and S["matte"] != "alpha" and im.mode in ("RGBA", "LA", "P"):   # same as build_board_atlas.Board
            im = Image.alpha_composite(Image.new("RGBA", im.size, tuple(S["flatten"])[:3] + (255,)), im.convert("RGBA"))
        b.px = np.asarray(im.convert("RGBA" if S["matte"] == "alpha" else "RGB"))
    b.matte, (b.h, b.w) = S["matte"], b.px.shape[:2]
    if S.get("grid"):
        cols, rows = S["grid"]
        g = B.grid_rects(b, cols, rows, S.get("dil", 8))
        keys = sorted(g, key=lambda t: (t[1], t[0]))
        return b, [g[k] for k in keys], [f"{c},{r}" for c, r in keys]
    comps = B.components(b, S.get("dil", 10))
    return b, [c["rect"] for c in reading_order(comps, S.get("row_h"))], [str(i) for i in range(len(comps))]


def reading_order(comps, row_h=None):
    """Rows by vertical overlap (a figure joins a row when its centre lies inside the row's vertical span), then left to
    right. A fixed row_h (pixels) buckets by centre instead, for boards whose rows touch."""
    if row_h:
        return sorted(comps, key=lambda c: (round(c["c"][1] / row_h), c["c"][0]))
    rows = []
    for c in sorted(comps, key=lambda c: c["rect"][1]):
        x, y, w, h = c["rect"]
        for r in rows:
            if r["top"] <= c["c"][1] <= r["bot"] or y <= r["mid"] <= y + h:
                r["items"].append(c); r["top"], r["bot"] = min(r["top"], y), max(r["bot"], y + h); r["mid"] = (r["top"] + r["bot"]) / 2
                break
        else:
            rows.append({"top": y, "bot": y + h, "mid": y + h / 2, "items": [c]})
    return [c for r in sorted(rows, key=lambda r: r["top"]) for c in sorted(r["items"], key=lambda c: c["c"][0])]


def fingerprint(files, M):
    h = hashlib.sha256(f"pipeline{PIPELINE_VERSION}".encode())
    for k in sorted(files):
        h.update(k.encode() + b"=" + sha_bytes(files[k]).encode() + b"\n")
    h.update(json.dumps(tool_versions(), sort_keys=True).encode())
    return h.hexdigest()


def import_package(src, approve=False, dry_run=False, force=False, root=None, log=print):
    root = Path(root or ROOT)
    t0 = time.time()
    rep = {"format": "shadows2d.art_import_report/1", "ok": False, "package": str(src), "steps": [], "warnings": [], "errors": []}

    def step(n, msg, **kw):
        rep["steps"].append({"step": n, "msg": msg, **kw})
        log(f"  [{n}] {msg}")
    try:
        files = read_package(src)
        M = validate(files)
    except PackageError as e:
        rep["errors"].append(str(e))
        rep["seconds"] = round(time.time() - t0, 2)
        log("  rejected: " + str(e))
        return rep
    pid = M["id"]
    rep["id"] = pid
    step(1, f"valid package {pid}: {len(M['files'])} artwork file(s)")
    if dry_run:
        rep["ok"] = True; rep["dry_run"] = True; rep["seconds"] = round(time.time() - t0, 2)
        return rep
    st = staging_root(root) / pid
    fp = fingerprint(files, M)
    prev = st / "report.json"
    if prev.is_file() and not force:
        old = json.loads(prev.read_text(encoding="utf-8"))
        if old.get("fingerprint") == fp and old.get("ok"):
            old["reused"] = True
            log(f"  unchanged package (fingerprint {fp[:12]}…): staging reused, nothing rebuilt")
            if approve:
                return globals()["approve"](pid, root=root, log=log)
            return old
    if st.exists():
        shutil.rmtree(st)
    (st / "originals").mkdir(parents=True)
    hashes = {}
    for f in M["files"]:
        b = files[f["path"]]
        hashes[f["path"]] = sha_bytes(b)
        (st / "originals" / Path(f["path"]).name).write_bytes(b)
    names = [Path(f["path"]).name for f in M["files"]]
    if len(names) != len(set(names)):
        rep["errors"].append("two artwork files share a file name (they are stored side by side in art/source/<id>/)")
        return rep
    step(2, f"original bytes staged in build/art_staging/{pid}/originals/ (unchanged; promoted byte-identical on approval)")
    step(3, "sha256: " + ", ".join(f"{Path(k).name} {v[:12]}…" for k, v in hashes.items()))
    idx = art_index(root)
    dups, inner = {}, {}
    for k, v in hashes.items():
        inner.setdefault(v, []).append(k)
        if v in idx:
            dups[k] = idx[v]
    in_pkg = [v for v in inner.values() if len(v) > 1]
    for k, where in dups.items():
        rep["warnings"].append(f"duplicate: {k} is byte-identical to {', '.join(where[:3])}")
    for grp in in_pkg:
        rep["warnings"].append(f"duplicate inside the package: {', '.join(grp)}")
    step(4, f"duplicates: {len(dups)} against art/, {len(in_pkg)} inside the package")
    # stage root: canonical meta copied in, package sources at their future paths
    sroot = st / "root"
    src_rel = f"art/source/{pid}"
    (sroot / src_rel).mkdir(parents=True)
    for f in M["files"]:
        shutil.copyfile(st / "originals" / Path(f["path"]).name, sroot / src_rel / Path(f["path"]).name)
    (sroot / "art/atlases/prototype").mkdir(parents=True)
    canon_meta = root / "art/atlases/prototype/atlas_meta.json"
    shutil.copyfile(canon_meta, sroot / "art/atlases/prototype/atlas_meta.json")
    BM = board_manifest(M, src_rel, hashes)
    # 5-6 proposals and overlays; fill missing rects in reading order
    from PIL import Image
    proposals = {}
    for f in M["files"]:
        if f["kind"] == "plate":
            continue
        key = file_key(f)
        try:
            b, rects, labels = propose_rects(sroot / BM["sources"][key]["path"], BM["sources"][key])
        except Exception as e:
            rep["warnings"].append(f"{key}: no frame proposals ({e})"); continue
        proposals[key] = rects
        assigned = {}
        for C in BM["casts"]:
            for cid, ch in C.get("characters", {}).items():
                todo = [F for F in ch.get("frames", []) if F.get("source") == key and not F.get("rect")]
                for F in todo:
                    i = len(assigned)
                    if i < len(rects):
                        F["rect"] = list(rects[i]); F["_proposed"] = True; assigned[F["name"]] = i
        for K in BM["kits"]:
            for P in K.get("pieces", []):
                if P.get("source") == key and not P.get("rect"):
                    i = len(assigned)
                    if i < len(rects):
                        P["rect"] = list(rects[i]); P["_proposed"] = True; assigned[P["id"]] = i
        lab = [next((n for n, j in assigned.items() if j == i), labels[i]) for i in range(len(rects))]
        import build_board_atlas as B
        B.overlay(b, rects, st / "overlays" / f"{key}.jpg", lab)
        used = len(assigned)
        if used and used != len(rects):
            rep["warnings"].append(f"{key}: {len(rects)} proposed frames but {used} assigned in reading order: check the overlay")
    step(5, "frame proposals: " + ", ".join(f"{k} {len(v)}" for k, v in proposals.items()))
    step(6, f"annotated overlays in build/art_staging/{pid}/overlays/")
    missing_rect = [f"{C['id']}.{cid}.{F['name']}" for C in BM["casts"] for cid, ch in C.get("characters", {}).items()
                    for F in ch.get("frames", []) if not F.get("rect")] + [f"{K['id']}.{P['id']}" for K in BM["kits"] for P in K.get("pieces", []) if not P.get("rect")]
    if missing_rect:
        rep["errors"].append("frames without a rect and no proposal left for them: " + ", ".join(missing_rect[:10]))
    clean = json.loads(json.dumps(BM, default=str))
    for C in clean["casts"]:
        for ch in C.get("characters", {}).values():
            for F in ch.get("frames", []):
                F.pop("_proposed", None)
    for K in clean["kits"]:
        for P in K.get("pieces", []):
            P.pop("_proposed", None)
    man_rel = f"art/requests/{pid}.board_atlas.json"
    (sroot / "art/requests").mkdir(parents=True)
    (sroot / man_rel).write_text(json.dumps(clean, indent=1) + "\n", encoding="utf-8")
    (st / "board_atlas.json").write_text(json.dumps(clean, indent=1) + "\n", encoding="utf-8")
    # 7-10 extract, normalise, pack, metadata
    produced = {}
    if (clean["casts"] or clean["kits"]) and not rep["errors"]:
        code, logtxt = run_bba(sroot, man_rel)
        (st / "build.log").write_text(logtxt, encoding="utf-8")
        if code:
            rep["errors"].append("atlas build failed: " + logtxt.strip()[-800:])
        else:
            step(7, "frames extracted with the board mattes (tools/build_board_atlas.py)")
            step(8, "anchors, pivots and logical scale normalised per cast/kit settings")
            for C in clean["casts"]:
                produced[C["atlas"]] = "cast"
            for K in clean["kits"]:
                produced[K["atlas"]] = "kit"; produced[K["json"]] = "kit json"
            step(9, f"packed {len(produced)} runtime file(s): " + ", ".join(produced))
            step(10, "metadata: atlas_meta.json entries / kit JSON / frames.json written in staging")
    elif not rep["errors"]:
        rep["warnings"].append("no targets: originals and overlays staged only (add targets.casts / targets.kits to build atlases)")
    # 11 registry records (prepared, written on approval)
    recs = []
    for C in clean["casts"]:
        for cid, ch in C.get("characters", {}).items():
            ap = {file_key(f): f.get("approval", M["approval"]["status"]) for f in M["files"]}
            srcs = sorted({F["source"] for F in ch.get("frames", [])})
            recs.append({"id": f"{pid}__{C['id']}__{cid}", "character_id": cid, "outfit": ch.get("outfit"), "package": f"art package {pid}: {C['id']}",
                         "status": "library", "candidate_sources": [{"path": clean["sources"][s]["path"], "sha256": clean["sources"][s]["sha256"],
                                                                     "handoff_status": ap.get(s)} for s in srcs],
                         "normalized_outputs": {"atlas": C["atlas"], "meta": f"art/atlases/prototype/atlas_meta.json#{C['meta_id']}",
                                                "manifest": man_rel, "frame_keys": sorted(F["name"] if C.get("flat") else f"{cid}__{F['name']}" for F in ch.get("frames", []))},
                         "approval": f"package approval: {M['approval']['status']}" + (f" ({M['approval'].get('by')}, {M['approval'].get('date')})" if M["approval"].get("by") else ""),
                         "review_notes": "Imported by tools/art_ingest.py. Status 'library' = runtime art available, not placed in a level; "
                                         "integration into levels is a separate step.", "visual_debt": []})
    (st / "registry_records.json").write_text(json.dumps(recs, indent=1) + "\n", encoding="utf-8")
    step(11, f"{len(recs)} character art registry record(s) prepared (status 'library'; written on approval)")
    # 12 previews: contact sheets from the library + overlays
    lib = sroot / clean["library"]
    prev = sorted(p.relative_to(st).as_posix() for p in lib.glob("contact_*")) if lib.is_dir() else []
    step(12, "previews: " + (", ".join(prev) or "overlays only"))
    # 13 animations: expected vs produced, conflicts with canonical meta / kits
    anim_issues, conflicts = [], []
    canon = json.loads(canon_meta.read_text(encoding="utf-8"))
    staged_meta = json.loads((sroot / "art/atlases/prototype/atlas_meta.json").read_text(encoding="utf-8"))
    for cid, want in ((M.get("expected") or {}).get("animations") or {}).items():
        have = set()
        for C in clean["casts"]:
            have |= set((C.get("characters", {}).get(cid) or {}).get("anims", {}))
        miss = [a for a in want if a not in have]
        if miss:
            anim_issues.append(f"{cid}: expected animations missing: {', '.join(miss)}")
    for C in clean["casts"]:
        if C["meta_id"] in canon:
            old = canon[C["meta_id"]]
            if not str(old.get("_notes", "")).startswith(f"GENERATED by tools/build_board_atlas.py from {man_rel}"):
                conflicts.append(f"meta id {C['meta_id']} already exists in atlas_meta.json (from another source): approval would replace it")
        for cid, ch in C.get("characters", {}).items():
            for k, m in canon.items():
                if k != C["meta_id"] and cid in (m.get("chars") or {}):
                    conflicts.append(f"character {cid} also has frames in {k} (choose which sheet the engine uses)")
        for cid, ch in C.get("characters", {}).items():
            got = (staged_meta.get(C["meta_id"], {}).get("chars", {}).get(cid) or {}).get("anims", {})
            for a, fr in got.items():
                if not fr:
                    anim_issues.append(f"{cid}.{a}: no frames")
    kit_ids, kit_ims = set(), {}
    for p in (root / "art/atlases/prototype").glob("*.json"):
        try:
            d = json.loads(p.read_text(encoding="utf-8"))
        except ValueError:
            continue
        if isinstance(d, dict) and isinstance(d.get("frames"), dict) and p.name not in {Path(K["json"]).name for K in clean["kits"]}:
            kit_ids |= set(d["frames"])
            if "im" in d:
                kit_ims[d["im"]] = p.name
    for K in clean["kits"]:
        if K.get("im") in kit_ims:
            conflicts.append(f"kit {K['id']}: image slot im={K['im']} is already used by {kit_ims[K['im']]} (pick an unused slot)")
        for P in K.get("pieces", []):
            if P["id"] in kit_ids:
                conflicts.append(f"kit frame id {P['id']} already exists in another kit (the engine merges kits by frame id)")
    rep["animation_issues"], rep["conflicts"] = anim_issues, conflicts
    step(13, f"animations: {len(anim_issues)} issue(s); conflicts: {len(conflicts)}")
    # QC on staged atlases
    qc = None
    try:
        import art_qc
        targets = [C["meta_id"] for C in clean["casts"]] + [Path(K["json"]).stem for K in clean["kits"]]
        if targets and produced:
            qc = art_qc.review(targets, root=sroot, out_dir=st / "qc", log=lambda *x: None)
            rep["qc"] = {"errors": len(qc["errors"]), "warnings": len(qc["warnings"]), "report": "qc/REPORT.md"}
    except Exception as e:   # QC is advisory here
        rep["warnings"].append(f"QC not run: {e}")
    # canonical files approval would write, with their current hashes (conflict check at approval)
    plan = {}
    for rel in list(produced) + ["art/atlases/prototype/atlas_meta.json", man_rel] + [f"{src_rel}/{Path(f['path']).name}" for f in M["files"]]:
        p = root / rel
        plan[rel] = sha_bytes(p.read_bytes()) if p.is_file() else None
    rep.update(ok=not rep["errors"], fingerprint=fp, pipeline_version=PIPELINE_VERSION, tool_versions=tool_versions(root),
               manifest={k: v for k, v in M.items() if k != "files"}, files=[{**{k: v for k, v in f.items() if not k.startswith("_")},
                                                                         "sha256": hashes[f["path"]], **f.get("_info", {})} for f in M["files"]],
               duplicates=dups, produced=produced, canonical_plan=plan, staged=str(st.relative_to(root)),
               approvable=all(f.get("approval", M["approval"]["status"]) == "approved" for f in M["files"]),
               seconds=round(time.time() - t0, 2))
    step(14, f"report: build/art_staging/{pid}/REPORT.md")
    (st / "report.json").write_text(json.dumps(rep, indent=1, default=str) + "\n", encoding="utf-8")
    (st / "REPORT.md").write_text(report_md(rep, qc), encoding="utf-8")
    if approve and rep["ok"]:
        return globals()["approve"](pid, root=root, log=log)
    return rep


def report_md(rep, qc):
    L = [f"# Art package {rep.get('id')} — integration report", "",
         f"Status: {'READY FOR REVIEW' if rep['ok'] else 'FAILED'} · approvable: {rep.get('approvable')} · {rep.get('seconds')}s",
         "", "Nothing canonical has changed. Review the overlays, contact sheets and QC, then run "
         f"`python tools/shadows.py art approve {rep.get('id')} --yes`.", "", "## Steps", ""]
    L += [f"{s['step']}. {s['msg']}" for s in rep["steps"]]
    for title, items in (("Errors", rep["errors"]), ("Warnings", rep["warnings"]), ("Animations", rep.get("animation_issues") or []),
                         ("Conflicts", rep.get("conflicts") or [])):
        if items:
            L += ["", f"## {title}", ""] + [f"- {x}" for x in items]
    L += ["", "## Files", "", "| file | kind | approval | px | sha256 |", "|---|---|---|---|---|"]
    for f in rep.get("files", []):
        L.append(f"| {f['path']} | {f['kind']} | {f.get('approval', rep['manifest']['approval']['status'])} | {f.get('size')} | `{f['sha256'][:16]}…` |")
    if rep.get("canonical_plan"):
        L += ["", "## Approval would write", ""] + [f"- `{k}` ({'replace' if v else 'new'})" for k, v in rep["canonical_plan"].items()]
    if qc:
        L += ["", f"## Quality control: {len(qc['errors'])} error(s), {len(qc['warnings'])} warning(s) (qc/REPORT.md)", ""]
        L += [f"- ERROR {e['atlas']}: {e['check']}: {e['detail']}" for e in qc["errors"][:20]]
        L += [f"- warn {w['atlas']}: {w['check']}: {w['detail']}" for w in qc["warnings"][:20]]
    L += ["", "Engine wiring after approval: new cast atlases must be listed in LAZY_CASTS and new kits in the kit loader "
          "(engine/prototype/index.code.html) before a level can use them; this pipeline does not edit the engine."]
    return "\n".join(L) + "\n"


# ---------------------------------------------------------------- approval (explicit)
def approve(pid, root=None, log=print):
    root = Path(root or ROOT)
    st = staging_root(root) / pid
    rp = st / "report.json"
    if not rp.is_file():
        return {"ok": False, "id": pid, "errors": [f"no staged package {pid}: run `shadows art import` first"], "steps": [], "warnings": []}
    rep = json.loads(rp.read_text(encoding="utf-8"))
    res = {"format": "shadows2d.art_approval/1", "id": pid, "ok": False, "steps": [], "warnings": [], "errors": []}
    if not rep.get("ok"):
        res["errors"].append("the staged import has errors; fix the package and import again"); return res
    if not rep.get("approvable"):
        res["errors"].append("not every file is recorded as 'approved' in art_package.json; candidate art can be staged and "
                             "reviewed but never promoted (approval is not inferred)"); return res
    if rep.get("conflicts"):
        res["errors"].append("the staged import conflicts with canonical art (" + "; ".join(rep["conflicts"][:5]) + "): resolve the ids/slots "
                             "in art_package.json and import again; approval never replaces another source's runtime art")
        return res
    changed = [k for k, v in rep["canonical_plan"].items() if (root / k).is_file() and sha_bytes((root / k).read_bytes()) != v
               or (v and not (root / k).is_file())]
    if changed:
        res["errors"].append("canonical files changed since staging (re-import to rebase): " + ", ".join(changed)); return res
    sroot = st / "root"
    src_rel = f"art/source/{pid}"
    # Plan every write first (all reads and checks happen before the first byte is written), then write atomically.
    plan = {}
    for f in rep["files"]:
        dst = root / src_rel / Path(f["path"]).name
        b = (st / "originals" / Path(f["path"]).name).read_bytes()
        if sha_bytes(b) != f["sha256"]:
            res["errors"].append(f"staged original {f['path']} no longer matches its hash"); return res
        if dst.is_file():
            if sha_bytes(dst.read_bytes()) != f["sha256"]:
                res["errors"].append(f"{dst.relative_to(root)} exists with different bytes (originals are never overwritten)"); return res
            continue
        plan[dst] = b
    prov = {"format": "shadows2d.source_provenance/1", "package": pid, "received": rep["manifest"].get("received"),
            "source": rep["manifest"].get("source"), "policy": "Byte-identical copies of the package originals (SHA-256 verified). "
            "Runtime atlases rebuild from these plus art/requests/" + pid + ".board_atlas.json.",
            "approval": rep["manifest"].get("approval"),
            "files": [{"path": f"{src_rel}/{Path(f['path']).name}", "sha256": f["sha256"], "kind": f["kind"],
                       "status": f.get("approval", rep["manifest"]["approval"]["status"]), "size_px": f.get("size"), "mode": f.get("mode")}
                      for f in rep["files"]]}
    plan[root / src_rel / "PROVENANCE.json"] = (json.dumps(prov, indent=1) + "\n").encode()
    for rel in list(rep["produced"]) + ["art/atlases/prototype/atlas_meta.json", f"art/requests/{pid}.board_atlas.json"]:
        s = sroot / rel
        if s.is_file():
            plan[root / rel] = s.read_bytes()
    lib = json.loads((st / "board_atlas.json").read_text(encoding="utf-8"))["library"]
    if (sroot / lib).is_dir():
        for p in (sroot / lib).rglob("*"):
            if p.is_file():
                plan[root / lib / p.relative_to(sroot / lib)] = p.read_bytes()
    recs = json.loads((st / "registry_records.json").read_text(encoding="utf-8"))
    if recs:
        regp = root / "art/character_art_registry.json"
        try:
            reg = json.loads(regp.read_text(encoding="utf-8")) if regp.is_file() else {"records": []}
        except ValueError as e:
            res["errors"].append(f"art/character_art_registry.json is not valid JSON ({e}); nothing was written"); return res
        ids = {r["id"] for r in recs}
        reg["records"] = [r for r in reg.get("records", []) if r["id"] not in ids] + recs
        plan[regp] = (json.dumps(reg, indent=1, ensure_ascii=False) + "\n").encode()
    for dst, data in plan.items():
        dst.parent.mkdir(parents=True, exist_ok=True)
        atomic_copy_bytes(dst, data)
    res["steps"].append(f"originals + PROVENANCE.json in {src_rel}/")
    res["steps"].append(f"runtime atlases, metadata, manifest and library ({lib}) written")
    if recs:
        res["steps"].append(f"{len(recs)} record(s) in art/character_art_registry.json (status library)")
    res["written"] = sorted(str(p.relative_to(root)) for p in plan)
    rep["approved"] = time.strftime("%Y-%m-%dT%H:%M:%S")
    rp.write_text(json.dumps(rep, indent=1, default=str) + "\n", encoding="utf-8")
    res["ok"] = True
    res["next"] = ["python tools/shadows.py build   (prototype, validation and AI context pick up the new metadata)",
                   "wire new casts/kits in the engine loader before placing them (LAZY_CASTS / kits)"]
    for s in res["steps"]:
        log("  " + s)
    return res


def atomic_copy_bytes(dst, data):
    dst = Path(dst)
    dst.parent.mkdir(parents=True, exist_ok=True)
    mode = (dst.stat().st_mode & 0o777) if dst.exists() else 0o644
    tmp = dst.with_name(f".{dst.name}.ingest-tmp")
    tmp.write_bytes(data)
    os.chmod(tmp, mode)
    os.replace(tmp, dst)


# ---------------------------------------------------------------- audit
def audit(root=None):
    """Missing, outdated, unintegrated and duplicate art, from the registries and the build graph."""
    root = Path(root or ROOT)
    reg = lambda n: json.loads((root / "ai_context/registry" / n).read_text(encoding="utf-8")) if (root / "ai_context/registry" / n).is_file() else {}
    src = reg("assets_source.json").get("assets", [])
    rt = reg("assets_runtime.json")
    status = reg("art_status.json")
    chars = reg("characters.json").get("characters", [])
    out = {"format": "shadows2d.art_audit/1"}
    out["missing_runtime_files"] = rt.get("missing", [])
    out["characters_without_art"] = sorted(c["id"] for c in chars if c.get("levels") and not c.get("packages"))
    out["approved_sources_not_cut"] = sorted(s["path"] for s in src if s["approval"] in ("approved", "approved_source", "design_approved")
                                             and not s.get("runtime") and s.get("slicing") == "not_recorded")
    out["no_approval_record"] = sum(1 for s in src if s["approval"] == "not_recorded")
    out["pending_upgrades"] = sorted(k for k, v in (status.get("packages") or {}).items() if v["resolution"]["upgrade"] == "handoff_pending")
    out["atlases_not_loaded"] = sorted(k for k, v in (status.get("packages") or {}).items() if v["engine_integration"]["state"] != "loaded")
    out["scene_animation_debt"] = len(status.get("scene_animation_debt") or [])
    idx = art_index(root)
    out["duplicate_binaries"] = sorted([v for v in idx.values() if len(v) > 1], key=lambda v: v[0])
    try:
        from build_graph import Graph
        g = Graph(root, log=lambda *x: None)
        out["stale_art_targets"] = sorted(n for n, t in g.T.items() if t.kind == "art" and g.status(t)[0] in ("stale", "manual-stale", "drifted"))
    except Exception as e:
        out["stale_art_targets"] = [f"(build graph unavailable: {e})"]
    st = staging_root(root)
    out["staged_packages"] = [{"id": p.name, "approved": json.loads((p / "report.json").read_text()).get("approved")}
                              for p in sorted(st.iterdir()) if (p / "report.json").is_file()] if st.is_dir() else []
    return out


def audit_text(a):
    L = ["Art audit (registries: ai_context/registry; nothing changed)"]
    for k in ("missing_runtime_files", "characters_without_art", "pending_upgrades", "atlases_not_loaded", "stale_art_targets", "staged_packages"):
        v = a.get(k) or []
        L.append(f"- {k.replace('_', ' ')}: {len(v)}" + (": " + ", ".join(map(str, v[:12])) + (" …" if len(v) > 12 else "") if v else ""))
    L.append(f"- approved sources not cut into runtime art: {len(a['approved_sources_not_cut'])}" + (": " + ", ".join(a["approved_sources_not_cut"][:8]) + " …" if a["approved_sources_not_cut"] else ""))
    L.append(f"- source images without an approval record: {a['no_approval_record']}")
    L.append(f"- duplicate binaries (same sha256): {len(a['duplicate_binaries'])} group(s)" + ("".join(f"\n    {' = '.join(g[:3])}" for g in a["duplicate_binaries"][:8])))
    L.append(f"- scene animation debt items: {a['scene_animation_debt']}")
    return "\n".join(L)


def summary(rep):
    head = f"art package {rep.get('id', '?')}: {'OK' if rep.get('ok') else 'FAILED'}"
    if rep.get("reused"):
        head += " (unchanged: staging reused)"
    lines = [head] + [f"  {s['step'] if isinstance(s, dict) else ''} {s['msg'] if isinstance(s, dict) else s}" for s in rep.get("steps", [])]
    lines += [f"  ERROR {e}" for e in rep.get("errors", [])] + [f"  warn  {w}" for w in rep.get("warnings", [])]
    return "\n".join(lines)


if __name__ == "__main__":
    raise SystemExit("use: python tools/shadows.py art import|approve|audit …")
