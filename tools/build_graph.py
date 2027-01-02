#!/usr/bin/env python3
"""Incremental build for Shadows 2D: explicit targets, content-hash dependencies, timings, stale-output detection.

    python tools/shadows.py build                # incremental: rebuild only targets whose inputs changed
    python tools/shadows.py build --full         # clean full rebuild of every automatic target
    python tools/shadows.py build --explain      # dependency inspection: why each target is (not) stale
    python tools/shadows.py build --dry-run      # what would run, nothing written
    python tools/shadows.py build <target...>    # only these targets (and what depends on them, with --downstream)

Targets wrap the existing tools (nothing is reimplemented): board atlases (tools/build_board_atlas.py), the portrait
atlas, the registry and schemas, content validation, the playable prototype page, and the AI context. A target is
stale when the fingerprint of its inputs changes: sha256 of every input file, the sha256 of the tool scripts that build
it (tool version) and its configuration (arguments). Outputs are hashed after each build; an output that no longer
matches its recorded hash was edited or regenerated outside the build and is reported as "drifted" (never silently
overwritten by an incremental build; --full or naming the target rebuilds it).

Legacy art builders (cut_library_pieces, cut_character_sheet, cut_cast_sheet, build_illustrated_npc, …) are tracked as
manual targets: their inputs are fingerprinted and a change is reported as stale with the command to run, but they are
never run automatically (several were tuned by hand and are not byte-reproducible).

State (gitignored): build/.build/state.json (fingerprints, output hashes, timings) and build/.build/file_hashes.json
(sha256 cache keyed by size and mtime). Reports: build/reports/build_report.json.
"""
import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATE_DIR = ROOT / "build" / ".build"
GRAPH_VERSION = 1


# ---------------------------------------------------------------- hashing (cached by size + mtime)
class Hasher:
    def __init__(self, root=None):
        self.root = Path(root or ROOT)
        self.path = self.root / "build/.build/file_hashes.json"
        try:
            self.cache = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.cache = {}
        self.dirty = False

    def sha(self, rel):
        p = self.root / rel
        try:
            st = p.stat()
        except OSError:
            return None
        key = f"{st.st_size}:{st.st_mtime_ns}"
        c = self.cache.get(rel)
        if c and c[0] == key:
            return c[1]
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
        self.cache[rel] = [key, h.hexdigest()]
        self.dirty = True
        return h.hexdigest()

    def save(self):
        if self.dirty:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            tmp = self.path.with_suffix(".tmp")
            tmp.write_text(json.dumps(self.cache, separators=(",", ":")), encoding="utf-8")
            os.replace(tmp, self.path)
            self.dirty = False


def tracked_files(root):
    try:
        out = subprocess.run(["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=root,
                             capture_output=True, check=True).stdout.decode()
        return sorted(f for f in out.split("\0") if f and (Path(root) / f).is_file())
    except (OSError, subprocess.CalledProcessError):
        return sorted(p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file() and ".git" not in p.parts)


def match(files, patterns):
    out = []
    for pat in patterns:
        if any(c in pat for c in "*?["):
            out += fnmatch.filter(files, pat)
        elif pat.endswith("/"):
            out += [f for f in files if f.startswith(pat)]
        elif pat in files:
            out.append(pat)
    return sorted(set(out))


# ---------------------------------------------------------------- targets
class Target:
    """name, inputs (patterns), tools (scripts whose bytes version the target), outputs (patterns), cmd, after."""

    def __init__(self, name, kind, inputs, tools, outputs, cmd=None, after=(), auto=True, config=None, shared=(), note=""):
        self.name, self.kind, self.inputs, self.tools, self.outputs = name, kind, inputs, tools, outputs
        self.cmd, self.after, self.auto, self.config, self.shared, self.note = cmd, list(after), auto, config or {}, list(shared), note


LEGACY = {  # manifest format -> builder (manual targets)
    "shadows2d.art_extraction/1": "tools/cut_library_pieces.py",
    "shadows2d.character_sheet/1": "tools/cut_character_sheet.py",
    "shadows2d.cast_sheet/1": "tools/cut_cast_sheet.py",
    "shadows2d.illustrated_npc/1": "tools/build_illustrated_npc.py",
    "shadows2d.alex_illustrated/1": "tools/build_alex_illustrated.py",
    "shadows2d.portrait_crops/1": "tools/crop_portraits.py",
    "shadows2d.escape_scene_extraction/1": "tools/cut_escape_scenes.py",
}
SRC_RE = re.compile(r'"((?:art|content)/[^"]+\.(?:png|webp|jpg|jpeg))"')


def manifest_sources(root, rel):
    """Art files a request manifest names (sources, boards), relative to the repo."""
    try:
        text = (Path(root) / rel).read_text(encoding="utf-8")
    except OSError:
        return []
    return sorted({m for m in SRC_RE.findall(text) if not m.startswith("art/atlases/")})


def board_outputs(root, rel):
    d = json.loads((Path(root) / rel).read_text(encoding="utf-8"))
    outs = []
    for c in d.get("casts", []):
        outs.append(c["atlas"])
    for k in d.get("kits", []):
        outs.append(k["atlas"])
        if k.get("json"):
            outs.append(k["json"])
    if d.get("library"):
        outs.append(d["library"].rstrip("/") + "/")
    return outs


def targets(root=None):
    root = Path(root or ROOT)
    T = []
    boards = sorted(p.relative_to(root).as_posix() for p in (root / "art/requests").glob("*.board_atlas.json"))
    # derived boards (not committed; regenerated from approved originals before their manifest is packed)
    DERIVED = {"art/requests/wilderness_derived.board_atlas.json": "derive:wilderness",
               "art/requests/subterranean_derived.board_atlas.json": "derive:subterranean"}
    HOME = {"derive:wilderness": "art/source/wilderness_edk_v1", "derive:subterranean": "art/source/subterranean_edk_2027_01_01"}
    if (root / HOME["derive:subterranean"]).is_dir():
        T.append(Target("derive:subterranean", "art", ["art/source/subterranean_edk_2027_01_01/*", "art/requests/subterranean_edk_2027_01_01.board_atlas.json"],
                        ["tools/derive_subterranean.py", "tools/build_board_atlas.py"],
                        ["art/sheets/subterranean_derived/", "art/requests/subterranean_derived.board_atlas.json"],
                        cmd=[sys.executable, "tools/derive_subterranean.py"],
                        note="Subterranean EDK: floor tiles, cave wall, stream, bank, rails and parallax that repeat (tools/derive_subterranean.py)"))
    if (root / "art/source/wilderness_edk_v1").is_dir():
        T.append(Target("derive:wilderness", "art", ["art/source/wilderness_edk_v1/*"], ["tools/derive_wilderness.py", "tools/build_board_atlas.py"],
                        ["art/sheets/wilderness_derived/", "art/requests/wilderness_derived.board_atlas.json"],
                        cmd=[sys.executable, "tools/derive_wilderness.py"],
                        note="Wilderness EDK: seamless ground, transition decals, seam-repaired parallax, sky, particles (tools/derive_wilderness.py)"))
    for b in boards:
        name = "atlas:" + Path(b).name.split(".")[0]
        T.append(Target(name, "art", [b] + ([] if b in DERIVED else manifest_sources(root, b)), ["tools/build_board_atlas.py"], board_outputs(root, b),
                        cmd=[sys.executable, "tools/build_board_atlas.py", "build", b], shared=["art/atlases/prototype/atlas_meta.json"],
                        after=[DERIVED[b]] if b in DERIVED and (root / HOME[DERIVED[b]]).is_dir() else (),
                        note="approved boards -> runtime atlas + meta (tools/build_board_atlas.py)"))
    T.append(Target("portraits", "art", ["art/sheets/*/portraits/*"], ["tools/build_portrait_atlas.py"],
                    ["art/atlases/prototype/portraits_atlas.png", "art/atlases/prototype/portraits.json"],
                    cmd=[sys.executable, "tools/build_portrait_atlas.py"], note="portrait libraries -> dialogue portrait atlas"))
    for p in sorted((root / "art/requests").glob("*.json")):
        rel = p.relative_to(root).as_posix()
        if rel in boards:
            continue
        try:
            fmt = json.loads(p.read_text(encoding="utf-8")).get("format")
        except (ValueError, AttributeError):
            continue
        tool = LEGACY.get(fmt) or ("tools/build_evan_master.py" if p.name == "evan_master.json" else None)
        if tool:
            T.append(Target("manual:" + p.name.split(".")[0], "art", [rel] + manifest_sources(root, rel), [tool], [],
                            cmd=[sys.executable, tool] + ([] if tool.endswith(("build_alex_illustrated.py", "build_evan_master.py", "cut_escape_scenes.py")) else [rel]),
                            auto=False, note=f"legacy builder {tool}: run by hand after reviewing (not byte-reproducible)"))
    art_targets = [t.name for t in T if t.auto]
    T.append(Target("registry", "data", ["content/**", "content/*"], ["tools/build_registry.py", "tools/schemas.py"],
                    ["build/registry.json", "build/schemas/"], cmd=[sys.executable, "tools/build_registry.py"],
                    note="ids ChatGPT may use + JSON schemas (gpt-pack)"))
    T.append(Target("validate", "check", ["content/**", "content/*", "art/atlases/prototype/*.json", "art/*.json", "design/rules/content-format.md"],
                    ["tools/validate.py", "tools/ai_checks.py", "tools/schemas.py", "tools/charfx.py", "tools/cinefx.py", "engine/shared/cine_vocabulary.json",
                     "tools/narrcore.py", "tools/dialoguefx.py", "tools/flagindex.py", "tools/questfx.py", "tools/worldfx.py", "tools/world_templates.json"], [],
                    cmd=[sys.executable, "tools/validate.py"], after=art_targets, note="content validation (must print OK)"))
    T.append(Target("prototype", "game", ["engine/prototype/index.code.html", "engine/shared/*.js", "engine/shared/*.json", "content/**", "content/*", "art/registry.json", "tools/registry.py", "art/atlases/prototype/*.json",
                                          "@engine_assets"],
                    ["tools/build_prototype.py", "tools/proto_map.py", "tools/extract_prototype.py", "tools/cinefx.py"],
                    ["engine/prototype/index.html", "build/prototype_assets.json"], cmd=[sys.executable, "tools/build_prototype.py", "--report"],
                    after=art_targets + ["validate"], note="playable page (code + injected masters; artwork stays external)"))
    T.append(Target("ai_context", "context", ["content/**", "content/*", "art/**", "engine/prototype/index.code.html", "TRACKER.csv",
                                              "manifest.json", "START_HERE.md", "design/rules/content-format.md", "design/rules/cinematics.md",
                                              "design/infrastructure/*", "design/handoffs/*", "tools/ai_context_config.json",
                                              "tools/roomrender/**", "tools/render_room.py"],
                    ["tools/build_ai_context.py", "tools/build_registry.py", "tools/build_prototype.py", "tools/validate.py", "tools/schemas.py",
                     "tools/narrative_context.py", "tools/narrcore.py", "tools/flagindex.py", "tools/questfx.py", "tools/campaignfx.py"],
                    ["ai_context/"], cmd=[sys.executable, "tools/build_ai_context.py"], after=art_targets + ["prototype", "registry"],
                    note="AI context index, packs and previews (its previews are incremental too)"))
    T.append(Target("visual_review", "context", ["content/**", "content/*", "engine/prototype/index.code.html", "engine/shared/*", "@engine_assets",
                                                 "tools/ai_context_config.json"],
                    ["tools/visual_review.py", "tools/review/capture.js", "tools/build_prototype.py", "tools/proto_serve.py"],
                    ["ai_context/gallery/"], cmd=[sys.executable, "tools/visual_review.py", "render"], after=["ai_context"], auto=False,
                    note="phone-friendly screenshot gallery; needs Playwright + Chrome, so CI runs it (design/infrastructure/visual_review.md)"))
    T.append(Target("character_coverage", "report", ["content/costumes/*", "content/actions/*", "content/paired_actions/*", "content/attachments/*",
                                                     "content/levels/**", "art/atlases/prototype/atlas_meta.json", "art/atlases/prototype/portraits.json"],
                    ["tools/charfx.py"], ["build/reports/character_coverage.json", "build/reports/character_coverage.md"],
                    cmd=[sys.executable, "tools/charfx.py", "report"], after=["validate"],
                    note="costume / animation / portrait / action coverage and art needed (design/rules/character-appearance.md)"))
    # cinematics, timelines, templates, staging and events (Phase 5): compiled into the page by build_prototype (above)
    T.append(Target("cinematic_coverage", "report", ["content/levels/**", "content/cinematic_templates/*", "content/staging/*", "content/costumes/*",
                                                     "content/actions/*", "content/paired_actions/*", "content/attachments/*", "content/flags.json",
                                                     "art/atlases/prototype/atlas_meta.json", "art/atlases/prototype/portraits.json"],
                    ["tools/cinefx.py", "tools/charfx.py", "engine/shared/cine_vocabulary.json"],
                    ["build/reports/cinematic_coverage.json", "build/reports/cinematic_coverage.md"],
                    cmd=[sys.executable, "tools/cinefx.py", "report"], after=["validate"],
                    note="cinematic / event findings: missing actors, art, portraits, targets, waits, ownership, preloads (design/rules/cinematics.md)"))
    # narrative (Phase 6): dialogue findings and the flag / reference index (design/rules/narrative.md)
    T.append(Target("narrative_reports", "report", ["content/**", "content/*", "engine/prototype/index.code.html", "art/atlases/prototype/portraits.json"],
                    ["tools/narrcore.py", "tools/dialoguefx.py", "tools/flagindex.py", "tools/dialogue_templates.json", "engine/shared/cine_vocabulary.json",
                     "tools/questfx.py", "tools/worldfx.py", "tools/world_templates.json", "engine/shared/questfx.js"],
                    ["build/reports/dialogue_report.json", "build/reports/dialogue_report.md", "build/reports/flag_index.json", "build/reports/flag_index.md",
                     "build/reports/quest_report.json", "build/reports/quest_report.md"],
                    cmd=[sys.executable, "-c", "import subprocess,sys;sys.exit(subprocess.call([sys.executable,'tools/dialoguefx.py','report']) or subprocess.call([sys.executable,'tools/flagindex.py','report']) or subprocess.call([sys.executable,'tools/questfx.py','report']))"],
                    after=["validate"], note="dialogue findings + flag and reference index (tools/dialoguefx.py, tools/flagindex.py)"))
    # campaign (Phase 6C): model, production status, continuity and the bounded progression search (minutes: manual)
    T.append(Target("campaign_report", "report", ["content/**", "content/*", "design/gdd/production/*", "design/adaptation/continuity_rules.json", "TRACKER.csv",
                                                  "tests/regression/*.js"],
                    ["tools/campaignfx.py", "tools/questfx.py", "tools/narrcore.py", "tools/worldfx.py"],
                    ["build/reports/campaign_report.md", "build/reports/campaign_model.json", "build/reports/campaign_continuity.json", "build/reports/campaign_progression.json"],
                    cmd=[sys.executable, "tools/campaignfx.py", "report"], after=["validate"], auto=False,
                    note="campaign model, continuity and progression search (tools/campaignfx.py; ~2 min: run ./shadows campaign report)"))
    return T


# ---------------------------------------------------------------- engine asset inputs (files the page records sizes of)
def engine_assets(root):
    code = (Path(root) / "engine/prototype/index.code.html").read_text(encoding="utf-8")
    found = set(re.findall(r"@asset:([\w./-]+)", code))
    for p in list((Path(root) / "content/levels").rglob("*.json")) + list((Path(root) / "art/atlases/prototype").glob("*.json")) + [Path(root) / "art/registry.json"]:
        try:
            found |= set(re.findall(r"@asset:([\w./-]+)", p.read_text(encoding="utf-8")))
            found |= set(re.findall(r'"(art/[\w./-]+\.(?:png|webp|jpg))"', p.read_text(encoding="utf-8")))
        except OSError:
            pass
    return sorted(f for f in found if (Path(root) / f).is_file())


class Graph:
    def __init__(self, root=None, log=print):
        self.root = Path(root or ROOT)
        self.log = log
        self.files = tracked_files(self.root)
        self.files_set = set(self.files)
        self.h = Hasher(self.root)
        self.T = {t.name: t for t in targets(self.root)}
        self.state_path = self.root / "build/.build/state.json"
        try:
            self.state = json.loads(self.state_path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            self.state = {}
        if self.state.get("graph_version") != GRAPH_VERSION:
            self.state = {"graph_version": GRAPH_VERSION, "targets": {}}

    def input_files(self, t):
        pats = [p for p in t.inputs if p != "@engine_assets"]
        out = set(match(self.files, pats))
        for p in pats:   # explicit files that exist but are untracked (sources) still count
            if not any(c in p for c in "*?[") and not p.endswith("/") and (self.root / p).is_file():
                out.add(p)
        if "@engine_assets" in t.inputs:
            out |= set(engine_assets(self.root))
        own = set()
        for o in t.outputs:
            own |= {f for f in out if f == o or (o.endswith("/") and f.startswith(o))}
        return sorted(out - own - set(t.shared))

    def fingerprint(self, t):
        h = hashlib.sha256(f"graph{GRAPH_VERSION}|{t.name}|{json.dumps((t.cmd or [])[1:])}|{json.dumps(t.config, sort_keys=True)}".encode())
        files = self.input_files(t)
        for f in files:
            h.update(f"{f}={self.h.sha(f)}\n".encode())
        for tool in t.tools:
            h.update(f"tool:{tool}={self.h.sha(tool)}\n".encode())
        return h.hexdigest(), len(files)

    def output_files(self, t):
        out = []
        for o in t.outputs:
            p = self.root / o
            if o.endswith("/"):
                out += sorted(q.relative_to(self.root).as_posix() for q in p.rglob("*") if q.is_file()) if p.is_dir() else []
            elif p.is_file():
                out.append(o)
        return out

    def output_hashes(self, t):
        return {f: self.h.sha(f) for f in self.output_files(t)}

    def status(self, t):
        """(state, reason): fresh | stale | missing | drifted | never | manual-stale | manual"""
        fp, n = self.fingerprint(t)
        st = self.state["targets"].get(t.name)
        if not t.auto:
            if not st:
                return "manual", f"{n} inputs recorded as the baseline on first run"
            return ("manual", "inputs unchanged") if st.get("fingerprint") == fp else ("manual-stale", f"inputs changed: run {' '.join(t.cmd[1:])}")
        if not st:
            return "never", "no build recorded yet"
        if st.get("fingerprint") != fp:
            changed = self.changed_inputs(t, st)
            return "stale", "inputs changed: " + (", ".join(changed[:5]) + (" …" if len(changed) > 5 else "") if changed else "tool or config")
        missing = [o for o in t.outputs if not o.endswith("/") and not (self.root / o).exists()]
        if missing:
            return "missing", "missing output " + ", ".join(missing)
        if t.outputs and st.get("outputs"):
            now = self.output_hashes(t)
            drift = sorted(k for k in set(now) | set(st["outputs"]) if now.get(k) != st["outputs"].get(k))
            if drift:
                return "drifted", "outputs changed outside the build: " + ", ".join(drift[:4]) + (" …" if len(drift) > 4 else "")
        return "fresh", "inputs, tools and outputs unchanged"

    def changed_inputs(self, t, st):
        old = st.get("inputs") or {}
        new = {f: self.h.sha(f) for f in self.input_files(t)}
        tools = {f"tool:{x}": self.h.sha(x) for x in t.tools}
        new.update(tools)
        return sorted(k for k in set(old) | set(new) if old.get(k) != new.get(k))

    def order(self, names):
        seen, out = set(), []

        def visit(n):
            if n in seen or n not in self.T:
                return
            seen.add(n)
            for d in self.T[n].after:
                if d in names:
                    visit(d)
            out.append(n)
        for n in names:
            visit(n)
        return out

    def downstream(self, names):
        res = set(names)
        changed = True
        while changed:
            changed = False
            for t in self.T.values():
                if t.name not in res and any(a in res for a in t.after):
                    res.add(t.name); changed = True
        return res

    def record(self, t, seconds=None):
        fp, _ = self.fingerprint(t)
        inputs = {f: self.h.sha(f) for f in self.input_files(t)}
        inputs.update({f"tool:{x}": self.h.sha(x) for x in t.tools})
        self.state["targets"][t.name] = {"fingerprint": fp, "inputs": inputs, "outputs": self.output_hashes(t),
                                         "seconds": seconds, "built": time.strftime("%Y-%m-%dT%H:%M:%S")}

    def save(self):
        self.h.save()
        self.state_path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.state_path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.state, indent=1, sort_keys=True), encoding="utf-8")
        os.replace(tmp, self.state_path)

    # ------------------------------------------------------------ run
    def build(self, only=None, full=False, dry_run=False, explain=False, downstream=False, include_art=True, json_out=False):
        names = [n for n, t in self.T.items() if t.auto and (include_art or t.kind != "art")]
        if only:
            unknown = [n for n in only if n not in self.T and not any(fnmatch.fnmatch(x, n) for x in self.T)]
            if unknown:
                raise SystemExit(f"unknown target(s): {', '.join(unknown)} (see `shadows build --list`)")
            sel = {x for n in only for x in self.T if x == n or fnmatch.fnmatch(x, n)}
            names = sorted(self.downstream(sel) if downstream else sel)
        rows, ran, failed, t_all = [], [], [], time.time()
        forced = set(names) if full else set()
        for n in self.order(names):
            t = self.T[n]
            state, why = self.status(t)
            if t.auto and any(d in ran for d in t.after) and state == "fresh":
                state, why = "fresh", why   # upstream rebuilt but this target's own inputs decide (fingerprint covers them)
            need = n in forced or (only and n in only and full) or state in ("stale", "never", "missing")
            if state == "drifted" and only and n in (only or []):
                need = True
            row = {"target": n, "state": state, "reason": why, "action": "build" if need else "skip"}
            if explain:
                fp, k = self.fingerprint(t)
                row.update(inputs=k, tools=t.tools, outputs=t.outputs, after=t.after, command=" ".join(t.cmd[1:]) if t.cmd else None, note=t.note)
            if need and not dry_run:
                t0 = time.time()
                self.log(f"  build {n} …")
                r = subprocess.run(t.cmd, cwd=self.root, capture_output=True, text=True)
                dt = round(time.time() - t0, 2)
                row.update(seconds=dt, exit=r.returncode)
                if r.returncode:
                    row["error"] = (r.stdout + r.stderr)[-3000:]
                    failed.append(n)
                    self.log(f"  FAILED {n} ({dt}s)\n" + row["error"][-1500:])
                    break
                self.record(t, dt)
                self.save()                  # an interrupted build keeps every target it finished
                ran.append(n)
                self.log(f"  done  {n} ({dt}s)")
            rows.append(row)
        if not dry_run:
            for n, t in self.T.items():   # baseline manual targets on first sight
                if not t.auto and n not in self.state["targets"]:
                    self.record(t, None)
            self.save()
        report = {"format": "shadows2d.build_report/1", "full": full, "dry_run": dry_run, "seconds": round(time.time() - t_all, 2),
                  "built": ran, "failed": failed, "targets": rows,
                  "manual_stale": [n for n, t in self.T.items() if not t.auto and self.status(t)[0] == "manual-stale"]}
        if not dry_run:
            (self.root / "build/reports").mkdir(parents=True, exist_ok=True)
            (self.root / "build/reports/build_report.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
        return report

    def list(self):
        return [{"target": t.name, "kind": t.kind, "auto": t.auto, "state": self.status(t)[0], "after": t.after, "note": t.note}
                for t in self.T.values()]

    def deps(self, name):
        t = self.T[name]
        return {"target": name, "inputs": self.input_files(t), "tools": t.tools, "outputs": self.output_files(t), "after": t.after,
                "required_by": [x.name for x in self.T.values() if name in x.after]}
