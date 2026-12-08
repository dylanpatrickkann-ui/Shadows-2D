#!/usr/bin/env python3
"""Standard AI handoff and completion manifests (ChatGPT, Claude, Codex).

    python tools/shadows.py handoff new <task_id> --type art_integration   (args: task_id type [input paths…])
    python tools/shadows.py handoff validate <file.handoff.json | file.completion.json | file.zip> [--offline]
    python tools/shadows.py handoff complete <task_id>        # completion skeleton: commit, output hashes, test results
    python tools/shadows.py handoff list

Formats (documented in design/infrastructure/handoffs.md, examples in design/handoffs/examples/):
  shadows2d.handoff/1     what to do: task id/type, scope ids, source revision, approved inputs + sha256, artistic and
                          narrative approval, expected animations/content, requirements, constraints, dependencies,
                          acceptance tests, deliverables, open decisions, and the ai_context files to read first
  shadows2d.completion/1  what was done: changes, outputs + sha256, registries updated, test results per acceptance
                          test, limitations, deferred work, commit, remaining author decisions
Handoffs live in design/handoffs/<task_id>.handoff.json and completions next to them (<task_id>.completion.json); the
AI context lists them (ai_context/registry/handoffs.json) and the infrastructure tracker links them. Validation never
writes anything; an invalid manifest is rejected with every problem listed.
"""
import hashlib
import json
import re
import subprocess
import sys
import time
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "design/handoffs"
H_FORMAT, C_FORMAT = "shadows2d.handoff/1", "shadows2d.completion/1"
TYPES = {"art_integration", "art_request", "level_layout", "room_patch", "dialogue", "cinematic", "content_data",
         "engine_feature", "tooling", "review"}
ASSIGNEES = {"chatgpt", "claude", "codex", "author", "any"}
ART_APPROVAL = {"approved", "design_approved", "frame_approved", "candidate", "reference_only", "not_recorded", "n/a"}
NARRATIVE = {"C", "A", "P", "n/a"}       # canon / approved adaptation / proposal (design/adaptation/README.md)
SNAKE = re.compile(r"^[a-z][a-z0-9_]*$")
SHA = re.compile(r"^[0-9a-f]{64}$")


def sha_file(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def git(*a):
    try:
        return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except OSError:
        return ""


def _req(d, keys, where, errs):
    for k in keys:
        if k not in d:
            errs.append(f"{where}: missing '{k}'")


def validate_handoff(h, offline=False, root=None):
    """(errors, warnings). Never writes."""
    root = Path(root or ROOT)
    errs, warns = [], []
    if not isinstance(h, dict):
        return ["not a JSON object"], []
    if h.get("format") != H_FORMAT:
        errs.append(f"format must be {H_FORMAT}")
    _req(h, ("task_id", "type", "title", "source_revision", "inputs", "approval", "requirements", "acceptance_tests", "deliverables"), "handoff", errs)
    if h.get("task_id") is not None and not SNAKE.match(str(h["task_id"])):
        errs.append("task_id must be snake_case")
    if h.get("type") is not None and h["type"] not in TYPES:
        errs.append(f"type must be one of {sorted(TYPES)}")
    if h.get("assignee", "any") not in ASSIGNEES:
        errs.append(f"assignee must be one of {sorted(ASSIGNEES)}")
    rev = h.get("source_revision") or {}
    if not isinstance(rev, dict) or not re.match(r"^[0-9a-f]{7,40}$", str(rev.get("git", ""))):
        errs.append("source_revision.git must be a commit hash")
    ap = h.get("approval") or {}
    if not isinstance(ap, dict) or ap.get("art") not in ART_APPROVAL or ap.get("narrative") not in NARRATIVE:
        errs.append(f"approval needs art ∈ {sorted(ART_APPROVAL)} and narrative ∈ {sorted(NARRATIVE)} (explicit; never inferred)")
    paths = set()
    for i, f in enumerate(h.get("inputs") or []):
        w = f"inputs[{i}]"
        if not isinstance(f, dict):
            errs.append(f"{w}: object expected"); continue
        _req(f, ("path", "sha256", "approval"), w, errs)
        p = str(f.get("path", ""))
        if p.startswith("/") or ".." in Path(p).parts:
            errs.append(f"{w}: path must be repo-relative ({p})")
        if f.get("sha256") and not SHA.match(str(f["sha256"])):
            errs.append(f"{w}: sha256 must be 64 hex characters")
        if f.get("approval") not in ART_APPROVAL:
            errs.append(f"{w}: approval must be one of {sorted(ART_APPROVAL)}")
        if p in paths:
            errs.append(f"{w}: duplicate input {p}")
        paths.add(p)
        if not offline and p and not p.startswith(("http:", "https:")):
            q = root / p
            if not q.is_file():
                errs.append(f"{w}: {p} does not exist at this revision")
            elif f.get("sha256") and sha_file(q) != f["sha256"]:
                errs.append(f"{w}: {p} changed since the handoff (sha256 mismatch): refresh the handoff")
            elif f.get("approval") in ("approved", "design_approved", "frame_approved"):
                ev = approval_evidence(root, f["sha256"])
                if not ev:
                    warns.append(f"{w}: {p} is marked {f['approval']} but no approval record names its sha256 "
                                 "(PROVENANCE.json / character_art_registry / handoff manifest): record it or ask the author")
    tests = h.get("acceptance_tests") or []
    if not tests:
        errs.append("acceptance_tests must not be empty")
    ids = [t.get("id") for t in tests if isinstance(t, dict)]
    if len(ids) != len(set(ids)) or not all(ids):
        errs.append("acceptance_tests need unique ids")
    if not h.get("deliverables"):
        errs.append("deliverables must not be empty")
    for k in ("requirements", "constraints", "dependencies", "open_decisions"):
        if k in h and not isinstance(h[k], list):
            errs.append(f"{k} must be a list")
    for d in h.get("open_decisions") or []:
        if not isinstance(d, dict) or not d.get("id") or not d.get("question"):
            errs.append("open_decisions entries need id and question")
    for p in (h.get("context") or {}).get("read_first", []):
        if not offline and not (root / p).is_file():
            warns.append(f"context.read_first: {p} not found")
    if h.get("type") == "cinematic":   # Phase 5: a cinematic task names its cinematic and pins its master revision
        cid = h.get("cinematic")
        if not cid or not SNAKE.match(str(cid)):
            errs.append("a cinematic handoff names its cinematic id ('cinematic')")
        elif not offline:
            try:
                import cinefx
                C = cinefx.Ctx()
                if cid in C.cine_files:
                    rel = str(C.cine_files[cid][0].relative_to(cinefx.ROOT))
                    if rel not in paths:
                        warns.append(f"cinematic handoff: list {rel} in inputs with its sha256 so patches can detect conflicts")
                elif not h.get("new_cinematic"):
                    errs.append(f"unknown cinematic {cid} (set new_cinematic: true for a new one)")
            except Exception as e:   # pragma: no cover
                warns.append(f"cinematic check skipped: {e}")
    if "combat" in json.dumps(h.get("expected") or {}).lower() and h.get("type") != "engine_feature":
        warns.append("expected content mentions combat: ChatGPT never sets combat numbers (design/rules/stats.md)")
    return errs, warns


def validate_completion(c, offline=False, root=None):
    root = Path(root or ROOT)
    errs, warns = [], []
    if not isinstance(c, dict):
        return ["not a JSON object"], []
    if c.get("format") != C_FORMAT:
        errs.append(f"format must be {C_FORMAT}")
    _req(c, ("task_id", "handoff_sha256", "completed", "commit", "changes", "outputs", "tests", "limitations", "deferred", "author_decisions"), "completion", errs)
    hp = Path(root) / (c.get("handoff") or f"design/handoffs/{c.get('task_id')}.handoff.json")
    if not offline:
        if not hp.is_file():
            errs.append(f"no handoff {hp.relative_to(root) if hp.is_relative_to(root) else hp} for this completion")
        else:
            h = json.loads(hp.read_text(encoding="utf-8"))
            if c.get("handoff_sha256") and c["handoff_sha256"] != sha_file(hp):
                warns.append("the handoff changed after this completion was written (handoff_sha256 differs)")
            want = {t["id"] for t in h.get("acceptance_tests", []) if isinstance(t, dict)}
            got = {t.get("id") for t in c.get("tests", []) if isinstance(t, dict)}
            if want - got:
                errs.append(f"acceptance tests not reported: {', '.join(sorted(want - got))}")
            for t in c.get("tests", []):
                if t.get("result") not in ("pass", "fail", "skip"):
                    errs.append(f"test {t.get('id')}: result must be pass, fail or skip")
    if c.get("commit") and not re.match(r"^[0-9a-f]{7,40}$", str(c["commit"])):
        errs.append("commit must be a commit hash")
    for i, o in enumerate(c.get("outputs") or []):
        if not isinstance(o, dict) or "path" not in o:
            errs.append(f"outputs[{i}]: path required"); continue
        if not offline and o.get("sha256"):
            q = Path(root) / o["path"]
            if not q.exists():
                errs.append(f"outputs[{i}]: {o['path']} missing")
            elif q.is_file() and sha_file(q) != o["sha256"]:
                warns.append(f"outputs[{i}]: {o['path']} changed since completion")
    for i, o in enumerate(c.get("outputs") or []):   # cinematic patches: checked against the current master (never applied here)
        q = Path(root) / str((o or {}).get("path", ""))
        if not offline and isinstance(o, dict) and str(o.get("path", "")).endswith(".json") and q.is_file():
            try:
                d = json.loads(q.read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
            if isinstance(d, dict) and d.get("format") == "shadows2d.cinematic_patch/1":
                try:
                    import cinefx
                    rep = cinefx.check_patch(d)
                    if not rep["ok"]:
                        errs.append(f"outputs[{i}]: the cinematic patch leaves errors: " + "; ".join(f["msg"] for f in rep["findings"] if f["severity"] == "error")[:400])
                except Exception as e:
                    errs.append(f"outputs[{i}]: cinematic patch rejected: {e}")
    if any(t.get("result") == "fail" for t in c.get("tests", []) if isinstance(t, dict)):
        warns.append("completion reports failing acceptance tests")
    return errs, warns


def approval_evidence(root, sha):
    """True if an approval record names this sha256 (PROVENANCE files, character art registry, handoff manifest)."""
    for p in list((Path(root) / "art").rglob("PROVENANCE.json")) + [Path(root) / "art/character_art_registry.json", Path(root) / "manifest.json"]:
        try:
            if p.is_file() and sha in p.read_text(encoding="utf-8"):
                return True
        except OSError:
            pass
    return False


def load_any(path):
    p = Path(path)
    if zipfile.is_zipfile(p):
        with zipfile.ZipFile(p) as z:
            names = [n for n in z.namelist() if n.endswith((".handoff.json", ".completion.json", "handoff.json"))]
            if not names:
                raise ValueError("zip has no *.handoff.json / *.completion.json")
            for n in names:
                if n.startswith("/") or ".." in Path(n).parts:
                    raise ValueError(f"unsafe path in zip: {n}")
            return [(n, json.loads(z.read(n).decode("utf-8"))) for n in names]
    return [(str(p), json.loads(p.read_text(encoding="utf-8")))]


def new(task_id, ttype, inputs=(), root=None):
    root = Path(root or ROOT)
    if not SNAKE.match(task_id):
        raise SystemExit("task_id must be snake_case")
    if ttype not in TYPES:
        raise SystemExit(f"type must be one of {sorted(TYPES)}")
    p = root / "design/handoffs" / f"{task_id}.handoff.json"
    if p.exists():
        raise SystemExit(f"{p.relative_to(root)} exists")
    h = {"format": H_FORMAT, "task_id": task_id, "type": ttype, "title": "TODO", "summary": "TODO",
         "created": time.strftime("%Y-%m-%d"), "requested_by": "author", "assignee": "any",
         "scope": {"characters": [], "levels": [], "rooms": [], "scenes": [], "assets": []},
         "source_revision": {"git": git("rev-parse", "HEAD") or "0000000", "branch": git("rev-parse", "--abbrev-ref", "HEAD")},
         "inputs": [{"path": i, "sha256": sha_file(root / i), "role": "TODO", "approval": "not_recorded"} for i in inputs],
         "approval": {"art": "not_recorded", "narrative": "n/a", "notes": "State approvals explicitly; they are never inferred."},
         "expected": {}, "requirements": [], "constraints": ["Do not set combat numbers (design/rules/stats.md).",
                                                             "Never edit generated files (build/, ai_context/, engine/prototype/index.html)."],
         "dependencies": [], "acceptance_tests": [{"id": "validate", "command": "python tools/shadows.py validate", "expect": "OK"}],
         "deliverables": [], "open_decisions": [],
         "context": {"read_first": ["ai_context/INDEX.md", "ai_context/ASSISTANT_PROTOCOL.md"]}}
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(h, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def complete(task_id, root=None):
    root = Path(root or ROOT)
    hp = root / "design/handoffs" / f"{task_id}.handoff.json"
    if not hp.is_file():
        raise SystemExit(f"no handoff {hp.relative_to(root)}")
    h = json.loads(hp.read_text(encoding="utf-8"))
    tests = []
    tr = root / "build/reports/test_report.json"
    report = json.loads(tr.read_text(encoding="utf-8")) if tr.is_file() else {}
    for t in h.get("acceptance_tests", []):
        tests.append({"id": t["id"], "command": t.get("command"), "result": "skip", "detail": "fill in (shadows test writes build/reports/test_report.json)"})
    outs = []
    for d in h.get("deliverables", []):
        p = d.get("path") if isinstance(d, dict) else None
        if p and (root / p).is_file():
            outs.append({"path": p, "sha256": sha_file(root / p)})
    c = {"format": C_FORMAT, "task_id": task_id, "handoff_sha256": sha_file(hp), "completed": time.strftime("%Y-%m-%d"), "by": "TODO",
         "commit": git("rev-parse", "HEAD") or "0000000", "changes": [], "outputs": outs, "registries_updated": [],
         "tests": tests, "test_report": {"when": report.get("when"), "suites": [(s["suite"], s["ok"]) for s in report.get("suites", [])]},
         "limitations": [], "deferred": [], "author_decisions": [d.get("id") for d in h.get("open_decisions", []) if isinstance(d, dict)]}
    p = root / "design/handoffs" / f"{task_id}.completion.json"
    if p.exists():
        raise SystemExit(f"{p.relative_to(root)} exists (edit it)")
    p.write_text(json.dumps(c, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return p


def listing(root=None):
    root = Path(root or ROOT)
    rows = []
    for p in sorted((root / "design/handoffs").glob("*.handoff.json")) if (root / "design/handoffs").is_dir() else []:
        h = json.loads(p.read_text(encoding="utf-8"))
        cp = p.with_name(p.name.replace(".handoff.json", ".completion.json"))
        e, w = validate_handoff(h, offline=False, root=root)
        rows.append({"task_id": h.get("task_id"), "type": h.get("type"), "title": h.get("title"), "assignee": h.get("assignee"),
                     "status": "completed" if cp.is_file() else "open", "file": p.relative_to(root).as_posix(),
                     "valid": not e, "problems": e[:3], "open_decisions": len(h.get("open_decisions") or [])})
    return rows


def cli(action, args, json_out=False):
    def emit(obj, text):
        print(json.dumps(obj, indent=1) if json_out else text)
    if action == "new":
        if len(args) < 2:
            raise SystemExit("handoff new <task_id> <type> [input paths…]")
        p = new(args[0], args[1], args[2:])
        emit({"created": str(p)}, f"created {p.relative_to(ROOT)} — fill in the TODO fields, then `shadows handoff validate {p.relative_to(ROOT)}`")
        return 0
    if action == "validate":
        offline = "--offline" in args
        files = [a for a in args if a != "--offline"]
        if not files:
            raise SystemExit("handoff validate <file> [--offline]")
        res, bad = [], False
        for f in files:
            try:
                docs = load_any(f)
            except (ValueError, OSError) as e:
                res.append({"file": f, "errors": [f"unreadable: {e}"], "warnings": []}); bad = True; continue
            for name, d in docs:
                fn = validate_completion if d.get("format") == C_FORMAT else validate_handoff
                e, w = fn(d, offline=offline)
                res.append({"file": name, "format": d.get("format"), "errors": e, "warnings": w})
                bad |= bool(e)
        emit(res, "\n".join(f"{'INVALID' if r['errors'] else 'valid  '} {r['file']}" + "".join(f"\n   error: {x}" for x in r["errors"])
                            + "".join(f"\n   warn:  {x}" for x in r["warnings"]) for r in res))
        return 1 if bad else 0
    if action == "complete":
        if not args:
            raise SystemExit("handoff complete <task_id>")
        p = complete(args[0])
        emit({"created": str(p)}, f"created {p.relative_to(ROOT)} — record changes, test results, limitations and decisions")
        return 0
    if action == "list":
        rows = listing()
        emit(rows, "\n".join(f"{r['status']:9} {r['task_id']:40} {r['type']:16} {'ok ' if r['valid'] else 'BAD'} {r['title']}" for r in rows) or "no handoffs")
        return 0
    raise SystemExit("handoff new|validate|complete|list")


if __name__ == "__main__":
    sys.exit(cli(sys.argv[1], sys.argv[2:]) if len(sys.argv) > 1 else print(__doc__))
