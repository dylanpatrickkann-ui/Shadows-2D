#!/usr/bin/env python3
"""Phase 7B performance budgets and deterministic structural checks (warnings, not failures).

    ./shadows profile check [profile.json]     # budgets vs a profile (default build/reports/perf/campaign.json) + structural
    ./shadows profile structure                # structural checks only (no browser): fast, deterministic

Budgets live in design/infrastructure/perf_budgets.json. They were set from measured baselines (Phase 7B report) with
headroom, and report WARNINGS: nothing here invents a hard failure threshold. Structural checks need no browser:
  - textures larger than 4096 px on a side (some GPUs cap there);
  - "shared" atlases (decoded at boot, never released) above a size that only some levels use;
  - the same image bytes registered under two paths (duplicate resident textures);
  - the frame-trim bounds out of date (tools/atlas_trim.py --check);
  - per-level download groups above the fetch budget (python tools/build_prototype.py --report data).
Results: build/reports/perf/budget_check.json; the development report, the AI context and the Studio read it.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
BUDGETS = ROOT / "design/infrastructure/perf_budgets.json"
OUT = ROOT / "build/reports/perf"


def _w(code, where, msg, value=None, budget=None):
    return {"severity": "warning", "code": code, "where": where, "msg": msg, **({"value": value} if value is not None else {}), **({"budget": budget} if budget is not None else {})}


def structural():
    F = []
    B = json.loads(BUDGETS.read_text())
    code = (ROOT / "engine/prototype/index.code.html").read_text()
    paths = sorted(set(re.findall(r"@asset:([\w./-]+)", code)))
    seen = {}
    import struct
    for rel in paths:
        p = ROOT / rel
        if not p.is_file():
            continue
        b = p.read_bytes()
        h = hashlib.sha256(b).hexdigest()
        if h in seen:
            F.append(_w("duplicate_texture", rel, f"same bytes as {seen[h]}: decoded twice if both are loaded"))
        seen[h] = rel
        wh = None
        if b[:8] == b"\x89PNG\r\n\x1a\n":
            wh = struct.unpack(">II", b[16:24])
        elif b[:4] == b"RIFF" and b[12:16] == b"VP8L":
            v = int.from_bytes(b[21:25], "little")
            wh = ((v & 0x3FFF) + 1, ((v >> 14) & 0x3FFF) + 1)
        elif b[:4] == b"RIFF" and b[12:16] == b"VP8X":
            wh = (int.from_bytes(b[24:27], "little") + 1, int.from_bytes(b[27:30], "little") + 1)
        if wh and max(wh) > B["texture_max_side_px"]:
            F.append(_w("large_texture", rel, f"{wh[0]}x{wh[1]} exceeds {B['texture_max_side_px']} px on one side", max(wh), B["texture_max_side_px"]))
    # shared atlases loaded at boot: loadAtlas(..., scope omitted = shared) of a big image
    for m in re.finditer(r"loadAtlas\(META\.(\w+),'@asset:([\w./-]+)'\)", code):
        p = ROOT / m.group(2)
        if p.is_file():
            try:
                from PIL import Image
                w, h = Image.open(p).size
            except Exception:
                continue
            mb = w * h * 4 / 1e6
            if mb > B["shared_atlas_max_mb"] and m.group(1) not in B.get("shared_atlas_exempt", []):
                F.append(_w("big_shared_atlas", m.group(2), f"'{m.group(1)}' is shared (boot, never released) and decodes to ~{mb:.0f} MB; consider a level sheet if only some levels use it", round(mb, 1), B["shared_atlas_max_mb"]))
    import atlas_trim
    tp = ROOT / "art/atlases/prototype/atlas_trim.json"
    if tp.is_file():
        st = atlas_trim.stale(json.loads(tp.read_text()))
        if st:
            F.append(_w("trim_stale", "art/atlases/prototype/atlas_trim.json", f"{len(st)} atlas(es) changed since the trim bounds were computed (python tools/atlas_trim.py)", len(st)))
    else:
        F.append(_w("trim_missing", "art/atlases/prototype/atlas_trim.json", "frame-trim bounds missing (python tools/atlas_trim.py)"))
    return F


def against_profile(prof):
    B = json.loads(BUDGETS.read_text())
    F = []
    for label, s in (prof.get("summary") or {}).items():
        def chk(code, value, budget, msg):
            if value is not None and budget is not None and value > budget:
                F.append(_w(code, f"{prof.get('name', 'profile')}/{label}", msg, value, budget))
        chk("peak_decoded", s.get("peak_est_decoded_mb"), B["peak_est_decoded_mb"], f"peak estimated decoded texture memory {s.get('peak_est_decoded_mb')} MB")
        chk("fetch_volume", (s.get("fetch") or {}).get("mb"), B["campaign_fetch_mb"] if label == "cold" else None, f"downloaded {(s.get('fetch') or {}).get('mb')} MB over the run")
        chk("boot_latency", s.get("boot_settle_ms"), B["boot_settle_ms"], f"boot settle {s.get('boot_settle_ms')} ms")
        chk("room_transition", (s.get("room_transition_ms") or {}).get("p95"), B["room_transition_p95_ms"], f"room transition p95 {(s.get('room_transition_ms') or {}).get('p95')} ms")
        chk("long_frames", s.get("long_frames_33ms"), B["long_frames_33ms_per_10k"] * max(1, s.get("frames") or 0) / 10000, f"{s.get('long_frames_33ms')} frames over 33 ms")
        chk("stall_frames", s.get("stall_frames"), B["stall_frames"], f"{s.get('stall_frames')} loading-gate frames during play")
        dups = (s.get("fetch") or {}).get("duplicate_fetch_files")
        chk("duplicate_fetches", dups, B["duplicate_fetch_files"], f"{dups} files fetched more than once (re-entry after a release)")
        for L in s.get("levels") or []:
            chk("level_decoded", L.get("est_decoded_after_start_mb"), (B.get("level_est_decoded_mb") or {}).get(L["level"], B["peak_est_decoded_mb"]), f"{L['level']} starts at {L.get('est_decoded_after_start_mb')} MB estimated decoded")
    return F


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    F = structural()
    src = None
    if argv and argv[0] == "check":
        p = Path(argv[1]) if len(argv) > 1 else OUT / "campaign.json"
        if p.is_file():
            prof = json.loads(p.read_text())
            prof["name"] = p.stem
            F += against_profile(prof)
            src = str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p)
        else:
            F.append(_w("no_profile", str(p), "no profile to check: run ./shadows profile campaign"))
    rep = {"format": "shadows2d.budget_check/1", "budgets": json.loads(BUDGETS.read_text()), "profile": src, "warnings": F}
    (OUT / "budget_check.json").write_text(json.dumps(rep, indent=1))
    for f in F:
        print(f"  warn: {f['where']}: [{f['code']}] {f['msg']}" + (f" (budget {f['budget']})" if "budget" in f else ""))
    print(f"{len(F)} warning(s) (budgets are warnings; see design/infrastructure/perf_budgets.json)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
