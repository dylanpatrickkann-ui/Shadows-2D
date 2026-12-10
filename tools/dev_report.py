#!/usr/bin/env python3
"""Consolidated development report (shadows review / shadows status).

Collects, without changing anything: build state (tools/build_graph.py), validation, missing assets and art awaiting
integration (ai_context registries, staged packages, open art handoffs), QC findings (build/qc/report.json), stale
generated outputs (build graph + ai_context --check), recent content changes (git), repository size, the last test
results (build/reports/test_report.json) and open engineering tasks (design/infrastructure/studio_tracker.json).
Writes build/reports/dev_report.{json,md}: the data a Studio dashboard panel reads.
"""
import json
import subprocess
import sys
import time
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS))


def sh(*cmd, timeout=120):
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=timeout)
    return r.returncode, (r.stdout or "") + (r.stderr or "")


def jload(p):
    try:
        return json.loads((ROOT / p).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def build_report(run_tests=False, quick=False):
    t0 = time.time()
    R = {"format": "shadows2d.dev_report/1", "when": time.strftime("%Y-%m-%dT%H:%M:%S")}
    _, head = sh("git", "log", "-1", "--format=%h %ad %s", "--date=short")
    _, br = sh("git", "rev-parse", "--abbrev-ref", "HEAD")
    _, dirty = sh("git", "status", "--porcelain")
    R["git"] = {"head": head.strip(), "branch": br.strip(), "changed_files": len([l for l in dirty.splitlines() if l.strip()])}
    from build_graph import Graph
    g = Graph(log=lambda *x: None)
    states = {n: g.status(t) for n, t in g.T.items()}
    R["build"] = {"targets": len(states), "fresh": sum(s[0] == "fresh" for s in states.values()),
                  "stale": sorted(n for n, s in states.items() if s[0] in ("stale", "never", "missing")),
                  "drifted": sorted(n for n, s in states.items() if s[0] == "drifted"),
                  "manual_stale": sorted(n for n, s in states.items() if s[0] == "manual-stale"),
                  "last": (jload("build/reports/build_report.json") or {}).get("seconds")}
    code, outp = sh("python3" if sys.executable is None else sys.executable, "tools/validate.py")
    R["validation"] = {"ok": code == 0, "summary": [l.strip() for l in outp.splitlines() if l.strip().startswith(("ERROR", "OK", "todo", "warn"))][-6:],
                       "warnings": sum(1 for l in outp.splitlines() if l.strip().startswith("warn"))}
    if not quick:
        code, outp = sh(sys.executable, "tools/build_ai_context.py", "--check")
        R["ai_context_current"] = code == 0
    import art_ingest
    a = art_ingest.audit()
    R["missing_assets"] = {"runtime_files_missing": a["missing_runtime_files"], "characters_without_art": a["characters_without_art"],
                           "drift": (ROOT / "ai_context/DRIFT.md").read_text(encoding="utf-8").count("\n| ") - 1 if (ROOT / "ai_context/DRIFT.md").is_file() else None}
    import handoff
    hs = handoff.listing()
    R["art_awaiting_integration"] = {"handoff_masters_pending": a["pending_upgrades"], "approved_sources_not_cut": len(a["approved_sources_not_cut"]),
                                     "staged_packages": a["staged_packages"], "open_art_handoffs": [h["task_id"] for h in hs if h["status"] == "open" and h["type"] in ("art_integration", "art_request")]}
    qc = jload("build/qc/report.json")
    R["qc"] = {"errors": len(qc["errors"]), "warnings": len(qc["warnings"]), "by_check": qc.get("by_check")} if qc else {"note": "not run: shadows art review"}
    _, log = sh("git", "log", "-12", "--date=short", "--format=%h %ad %s", "--", "content", "art/requests", "art/atlases", "design/levels")
    R["recent_content_changes"] = [l for l in log.splitlines() if l.strip()]
    _, files = sh("git", "ls-files", "-z")
    tot = sum((ROOT / f).stat().st_size for f in files.split("\0") if f and (ROOT / f).is_file())
    R["repository"] = {"tracked_mb": round(tot / 1e6, 1), "storage_audit": "build/reports/storage_audit.md" if (ROOT / "build/reports/storage_audit.md").is_file() else "run shadows audit storage"}
    if run_tests:
        sh(sys.executable, "tools/shadows.py", "test", timeout=1800)
    tr = jload("build/reports/test_report.json")
    R["tests"] = {"when": tr.get("when"), "git": tr.get("git"), "full": tr.get("full"),
                  "failed": [s["suite"] for s in tr.get("suites", []) if not s["ok"]],
                  "passed": [s["suite"] for s in tr.get("suites", []) if s["ok"]]} if tr else {"note": "no test run recorded: shadows test"}
    tk = jload("design/infrastructure/studio_tracker.json") or {}
    R["open_tasks"] = [{"id": i["id"], "status": i["status"], "phase": i.get("phase")} for i in tk.get("items", []) if i.get("status") not in ("done", "implemented", "integrated", "tested", "verified")]
    R["handoffs"] = hs
    # Phase 7B: performance budgets (warnings) and the latest campaign profile summary
    bc = jload("build/reports/perf/budget_check.json")
    cp = jload("build/reports/perf/campaign.json")
    cs = ((cp or {}).get("summary") or {}).get("cold") or {}
    R["performance"] = {"budget_warnings": len((bc or {}).get("warnings") or []), "codes": sorted({w["code"] for w in (bc or {}).get("warnings") or []}),
                        "peak_est_decoded_mb": cs.get("peak_est_decoded_mb"), "frame_p95_ms": (cs.get("frame_ms") or {}).get("p95"),
                        "profile_when": (cp or {}).get("when")} if (bc or cp) else {"note": "not profiled: shadows profile campaign && shadows profile check"}
    R["continuations"] = [c for c in __import__("handoff").continuations() if c["status"] != "complete"] if (ROOT / "tools/handoff.py").is_file() else []
    R["seconds"] = round(time.time() - t0, 2)
    (ROOT / "build/reports").mkdir(parents=True, exist_ok=True)
    (ROOT / "build/reports/dev_report.json").write_text(json.dumps(R, indent=1) + "\n", encoding="utf-8")
    (ROOT / "build/reports/dev_report.md").write_text(text(R), encoding="utf-8")
    return R


def text(R):
    b, v = R["build"], R["validation"]
    L = [f"# Shadows 2D development report ({R['when']})", "",
         f"Git: {R['git']['branch']} @ {R['git']['head']} · {R['git']['changed_files']} changed file(s)", "",
         f"Build: {b['fresh']}/{b['targets']} targets fresh" + (f" · stale: {', '.join(b['stale'])}" if b["stale"] else "")
         + (f" · drifted: {', '.join(b['drifted'])}" if b["drifted"] else "") + (f" · manual builders with changed inputs: {', '.join(b['manual_stale'])}" if b["manual_stale"] else ""),
         f"Validation: {'OK' if v['ok'] else 'FAILED'} ({v['warnings']} warnings)" + ("" if v["ok"] else "\n  " + "\n  ".join(v["summary"])),
         f"AI context: {'up to date' if R.get('ai_context_current') else 'stale or not checked'}" if "ai_context_current" in R else "AI context: not checked (quick)",
         f"Missing: runtime files {len(R['missing_assets']['runtime_files_missing'])}, characters in levels without art "
         f"{len(R['missing_assets']['characters_without_art'])}, drift findings {R['missing_assets']['drift']}",
         f"Art awaiting integration: handoff masters {', '.join(R['art_awaiting_integration']['handoff_masters_pending']) or 'none'}; "
         f"approved sources not cut {R['art_awaiting_integration']['approved_sources_not_cut']}; staged packages "
         f"{len(R['art_awaiting_integration']['staged_packages'])}; open art handoffs {', '.join(R['art_awaiting_integration']['open_art_handoffs']) or 'none'}",
         "QC: " + (f"{R['qc']['errors']} error(s), {R['qc']['warnings']} warning(s)" if "errors" in R["qc"] else R["qc"]["note"]),
         "Tests: " + (f"{len(R['tests']['passed'])} passed, failed: {', '.join(R['tests']['failed']) or 'none'} ({R['tests']['when']}, {'full' if R['tests']['full'] else 'quick'})" if "passed" in R["tests"] else R["tests"]["note"]),
         f"Repository: {R['repository']['tracked_mb']} MB tracked ({R['repository']['storage_audit']})",
         "Performance: " + (f"peak est. decoded {R['performance']['peak_est_decoded_mb']} MB, frame p95 {R['performance']['frame_p95_ms']} ms, {R['performance']['budget_warnings']} budget warning(s) {', '.join(R['performance']['codes'])}" if "budget_warnings" in R.get("performance", {}) else R.get("performance", {}).get("note", "not profiled")),
         "Unfinished continuations: " + (", ".join(f"{c['task_id']} → {c['next_step']}" for c in R.get("continuations") or []) or "none"), "",
         "Open engineering tasks: " + (", ".join(f"{t['id']} ({t['status']})" for t in R["open_tasks"]) or "none"),
         "Handoffs: " + (", ".join(f"{h['task_id']} ({h['status']})" for h in R["handoffs"]) or "none"), "",
         "Recent content changes:"] + [f"- {l}" for l in R["recent_content_changes"][:12]] + ["", f"({R['seconds']}s)"]
    return "\n".join(L) + "\n"


def status_text(R):
    return text(R).split("\nRecent content changes:")[0]
