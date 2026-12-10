#!/usr/bin/env python3
"""Phase 7B atlas utilization analysis (read-only: never writes artwork).

    ./shadows profile atlases [--top N] [--json]      # build/reports/perf/atlas_audit.{json,md}

For every runtime atlas registered in art/atlases/prototype/atlas_meta.json (grid atlases: cell/cw/cols/names, and the
"illustrated" sub-atlases), reads the image once and reports:
  - dimensions, encoded bytes, full decoded bytes (w x h x 4) and the bytes the engine actually keeps (cut cells);
  - grid utilization: cells named vs cells in the image, empty (fully transparent) named cells, rows of unused cells;
  - transparent padding inside named cells (fraction of the cut canvases that is alpha 0) and the bytes a per-frame
    trim would save (an estimate: the engine cuts whole cells today);
  - duplicate frames (identical pixels under different names);
  - animation coverage (frames no "anims" entry uses), loading scope mixing (from the latest campaign profile);
  - recommendations, ranked by estimated decoded bytes saved. Recommendations are proposals: restructuring canonical
    atlases needs the art pipeline (tools/build_board_atlas.py, tools/cut_cast_sheet.py) and preserves frame size,
    logical scale, anchors, timing and provenance. Nothing here downsamples.
"""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADIR = ROOT / "art/atlases/prototype"
OUT = ROOT / "build/reports/perf"


def _cells(m):
    rs = m.get("res") or 1
    ac = m["cell"]
    aw = m.get("cw") or ac
    return aw, ac, m["cols"], rs


def audit_one(name, m, src=None):
    import numpy as np
    from PIL import Image
    src = src or m.get("src")
    p = ADIR / src if src else None
    if not p or not p.is_file():
        return None
    im = Image.open(p)
    w, h = im.size
    a = np.asarray(im.convert("RGBA"))
    aw, ac, cols, rs = _cells(m)
    names = m.get("names") or []
    grid_cols, grid_rows = w // aw, h // ac
    named = len(names)
    hashes, dup, empty, trans_px, kept_px, trim_px = {}, [], [], 0, 0, 0
    for i, n in enumerate(names):
        r, k = divmod(i, cols)
        cell = a[r * ac:(r + 1) * ac, k * aw:(k + 1) * aw]
        if cell.size == 0:
            continue
        alpha = cell[..., 3]
        kept_px += alpha.size
        nz = alpha > 0
        trans_px += int((~nz).sum())
        if not nz.any():
            empty.append(n)
            trim_px += alpha.size
            continue
        ys, xs = np.where(nz)
        trim_px += int(alpha.size - (ys.max() - ys.min() + 1) * (xs.max() - xs.min() + 1))
        hsh = hashlib.sha1(cell.tobytes()).hexdigest()
        if hsh in hashes:
            dup.append([n, hashes[hsh]])
        else:
            hashes[hsh] = n
    used_rows = -(-named // cols) if cols else 0
    anims = m.get("anims") or {}
    anim_frames = set()
    for v in anims.values() if isinstance(anims, dict) else []:
        anim_frames.update(v if isinstance(v, list) else [])
    for c in (m.get("chars") or {}).values() if isinstance(m.get("chars"), dict) else []:
        for v in (c.get("anims") or {}).values():
            anim_frames.update(v if isinstance(v, list) else [])
    unused_anim = [n for n in names if anim_frames and n not in anim_frames] if anim_frames else []
    full = w * h * 4
    kept = kept_px * 4
    return {"atlas": name, "src": str(p.relative_to(ROOT)), "w": w, "h": h, "encoded_bytes": p.stat().st_size, "full_decoded_bytes": full,
            "kept_decoded_bytes": kept, "res": rs, "cell": [aw, ac], "cols": cols, "named_cells": named, "grid_cells": grid_cols * grid_rows,
            "unused_grid_rows": max(0, grid_rows - used_rows), "empty_named_cells": empty, "transparent_fraction": round(trans_px / kept_px, 3) if kept_px else None,
            "trim_saving_bytes": trim_px * 4, "duplicate_frames": dup, "frames_without_animation": unused_anim[:40], "frames_without_animation_count": len(unused_anim),
            "large_texture": max(w, h) > 4096}


def audit(only=None):
    meta = json.loads((ADIR / "atlas_meta.json").read_text())
    out = []
    for name, m in sorted(meta.items()):
        if only and name not in only:
            continue
        if not isinstance(m, dict) or "cell" not in m or "names" not in m:
            continue
        r = audit_one(name, m)
        if r:
            out.append(r)
        il = m.get("illustrated")
        if isinstance(il, dict) and "cell" in il and "names" in il:
            r2 = audit_one(name + ".illustrated", il, il.get("src"))
            if r2:
                out.append(r2)
    return out


def scopes_from_profile():
    p = OUT / "campaign.json"
    if not p.is_file():
        cands = sorted(OUT.glob("*.json"), key=lambda q: q.stat().st_mtime)
        cands = [c for c in cands if c.name not in ("atlas_audit.json", "budget_check.json")]
        p = cands[-1] if cands else None
    if not p:
        return {}
    d = json.loads(p.read_text())
    run = next(iter(d.get("runs", {}).values()), {})
    return {r["id"]: r for r in run.get("am", {}).get("rows", [])}


def recommendations(rows, prof):
    rec = []
    for r in rows:
        pr = prof.get(r["src"], {})
        if r["trim_saving_bytes"] > 8e6 and (r["transparent_fraction"] or 0) > .5:
            rec.append({"atlas": r["atlas"], "saving_bytes": r["trim_saving_bytes"], "kind": "trim_padding",
                        "what": f"{round((r['transparent_fraction'] or 0) * 100)}% of the cut cells is transparent; trimming each frame to its alpha bounds (with a per-frame offset so anchors stay exact) would keep ~{round((r['kept_decoded_bytes'] - r['trim_saving_bytes']) / 1e6, 1)} of {round(r['kept_decoded_bytes'] / 1e6, 1)} MB decoded"})
        if r["unused_grid_rows"] and r["unused_grid_rows"] * r["cell"][1] * r["w"] * 4 > 4e6:
            rec.append({"atlas": r["atlas"], "saving_bytes": r["unused_grid_rows"] * r["cell"][1] * r["w"] * 4, "kind": "unused_rows",
                        "what": f"{r['unused_grid_rows']} trailing grid rows hold no named frame (download and transient decode only: the engine cuts named cells)"})
        if r["duplicate_frames"]:
            rec.append({"atlas": r["atlas"], "saving_bytes": len(r["duplicate_frames"]) * r["cell"][0] * r["cell"][1] * 4, "kind": "duplicate_frames",
                        "what": f"{len(r['duplicate_frames'])} frames repeat another frame's pixels (e.g. {r['duplicate_frames'][0][0]} = {r['duplicate_frames'][0][1]}); alias them in the meta instead of storing twice"})
        if r["empty_named_cells"]:
            rec.append({"atlas": r["atlas"], "saving_bytes": len(r["empty_named_cells"]) * r["cell"][0] * r["cell"][1] * 4, "kind": "empty_frames",
                        "what": f"{len(r['empty_named_cells'])} named frames are fully transparent ({', '.join(r['empty_named_cells'][:4])}…)"})
        if r["large_texture"]:
            rec.append({"atlas": r["atlas"], "saving_bytes": 0, "kind": "large_texture",
                        "what": f"{r['w']}x{r['h']} exceeds 4096 px on one side: some GPUs cap textures at 4096; split by usage (the engine cuts cells, so the runtime is unaffected today)"})
        if pr and pr.get("scope") == "shared" and pr.get("owner_count", 0) <= 1 and r["kept_decoded_bytes"] > 10e6:
            rec.append({"atlas": r["atlas"], "saving_bytes": r["kept_decoded_bytes"], "kind": "scope",
                        "what": "shared (resident from boot, never released) but requested from one place only: candidate for a level sheet (Phase 7B LEVEL_SHEETS)"})
    return sorted(rec, key=lambda x: -x["saving_bytes"])


def main(argv):
    rows = audit()
    prof = scopes_from_profile()
    rec = recommendations(rows, prof)
    top = int(argv[argv.index("--top") + 1]) if "--top" in argv else 25
    OUT.mkdir(parents=True, exist_ok=True)
    data = {"format": "shadows2d.atlas_audit/1", "atlases": rows, "recommendations": rec,
            "totals": {"atlases": len(rows), "full_decoded_mb": round(sum(r["full_decoded_bytes"] for r in rows) / 1e6, 1),
                       "kept_decoded_mb": round(sum(r["kept_decoded_bytes"] for r in rows) / 1e6, 1),
                       "trim_saving_mb": round(sum(r["trim_saving_bytes"] for r in rows) / 1e6, 1),
                       "duplicate_frames": sum(len(r["duplicate_frames"]) for r in rows), "empty_frames": sum(len(r["empty_named_cells"]) for r in rows),
                       "large_textures": sum(1 for r in rows if r["large_texture"])}}
    (OUT / "atlas_audit.json").write_text(json.dumps(data, indent=1, default=int))
    L = ["# Atlas utilization audit", "", "Read-only analysis of art/atlases/prototype (tools/atlas_audit.py). Bytes are estimates (RGBA, 4 bytes per pixel).", "",
         "| Totals | |", "|---|---|"] + [f"| {k} | {v} |" for k, v in data["totals"].items()] + ["",
         "| Atlas | w x h | encoded KB | kept decoded MB | transparent | trim saves MB | dup | empty | unused rows |", "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(rows, key=lambda r: -r["kept_decoded_bytes"])[:top]:
        L.append(f"| {r['atlas']} | {r['w']}x{r['h']} | {round(r['encoded_bytes'] / 1e3)} | {round(r['kept_decoded_bytes'] / 1e6, 1)} | {r['transparent_fraction']} | {round(r['trim_saving_bytes'] / 1e6, 1)} | {len(r['duplicate_frames'])} | {len(r['empty_named_cells'])} | {r['unused_grid_rows']} |")
    L += ["", "## Recommendations (proposals; ranked by estimated decoded bytes)", ""]
    L += [f"- **{x['atlas']}** ({x['kind']}, ~{round(x['saving_bytes'] / 1e6, 1)} MB): {x['what']}" for x in rec[:top]]
    (OUT / "atlas_audit.md").write_text("\n".join(L) + "\n")
    if "--json" in argv:
        print(json.dumps(data["totals"], indent=1))
    else:
        print("\n".join(L[:12 + min(top, len(rows))]))
        print(f"... wrote build/reports/perf/atlas_audit.json and .md ({len(rec)} recommendations)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
