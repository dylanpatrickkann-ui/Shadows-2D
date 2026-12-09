#!/usr/bin/env python3
"""Check the Book One production register and report where development stands.

Usage:  python tools/production_report.py [--write] [--act N] [--next N]

The register is design/gdd/production/units.csv: one row per scene unit of Book One in play order
(levels, hubs, quests, cinematics, vignettes, bosses), seeded from the approved outlines in design/gdd/.
See design/gdd/production/README.md for the columns and the workflow.

Checks (errors make the exit code 1)
  * every row has a unique unit_id and a seq that increases in file order
  * act, kind, role, design and status use the allowed values
  * design_doc, brief and level_id point at files and folders that exist
  * a unit with status registered/partial/built has a level_id (cinematics inside a level may share one)
  * a unit with status briefed or later has a brief, unless it already has a level_id
Warnings
  * level ids in content/campaigns/book_one.campaign.json that the register does not list
  * register level ids whose TRACKER.csv row disagrees about being integrated/tested

Report: counts per act and status, the boss roster, and the next N mandatory units that still need a brief.
--write also saves the report to build/production_status.md (generated; never edit by hand).
"""
import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REG = ROOT / "design/gdd/production/units.csv"

COLUMNS = ["seq", "unit_id", "act", "group", "lead", "kind", "role", "boss", "title", "source_ch", "design",
           "design_doc", "brief", "level_id", "status", "blockers", "notes"]
KINDS = {"level", "hub", "quest", "boss", "cinematic", "vignette", "dialogue", "interlude", "group scene", "cut"}
ROLES = {"mandatory", "optional", "tbd"}
DESIGN = {"A", "P", "C"}  # approved adaptation, proposal, canon
STATUS = ["cut", "planned", "designed", "briefed", "registered", "partial", "built", "tested"]
NEEDS_LEVEL = {"registered", "partial", "built", "tested"}
NEEDS_BRIEF = {"briefed"} | NEEDS_LEVEL


def load():
    with REG.open(newline="", encoding="utf-8") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != COLUMNS:
            sys.exit(f"{REG.relative_to(ROOT)}: columns must be exactly {COLUMNS}")
        return list(rd)


def check(rows):
    errs, warns = [], []
    seen, last = set(), 0
    for i, r in enumerate(rows, start=2):
        u = r["unit_id"]
        where = f"line {i} ({u})"
        if not u or u in seen:
            errs.append(f"{where}: missing or duplicate unit_id")
        seen.add(u)
        try:
            s = int(r["seq"])
            if s <= last:
                errs.append(f"{where}: seq {s} does not increase")
            last = s
        except ValueError:
            errs.append(f"{where}: seq is not a number")
        if r["act"] not in {"1", "2", "3", "4", "5"}:
            errs.append(f"{where}: act must be 1-5")
        for kind in r["kind"].split("/"):
            if kind not in KINDS:
                errs.append(f"{where}: unknown kind '{kind}'")
        if r["role"] not in ROLES:
            errs.append(f"{where}: role must be one of {sorted(ROLES)}")
        if r["design"] not in DESIGN:
            errs.append(f"{where}: design must be A, P or C")
        if r["status"] not in STATUS:
            errs.append(f"{where}: status must be one of {STATUS}")
        for col in ("design_doc", "brief"):
            if r[col] and not (ROOT / r[col]).exists():
                errs.append(f"{where}: {col} {r[col]} does not exist")
        if r["level_id"] and not (ROOT / "content/levels" / r["level_id"]).is_dir():
            errs.append(f"{where}: level_id {r['level_id']} has no content/levels folder")
        if r["status"] in NEEDS_LEVEL and not r["level_id"]:
            errs.append(f"{where}: status {r['status']} needs a level_id")
        if r["status"] in NEEDS_BRIEF and not (r["brief"] or r["level_id"]):
            errs.append(f"{where}: status {r['status']} needs a brief")

    ids = {r["level_id"] for r in rows if r["level_id"]}
    camp = ROOT / "content/campaigns/book_one.campaign.json"
    if camp.exists():
        for lid in json.loads(camp.read_text(encoding="utf-8")).get("levels", []):
            if lid not in ids:
                warns.append(f"campaign lists {lid}, which the register does not")
    tracker = ROOT / "TRACKER.csv"
    if tracker.exists():
        with tracker.open(newline="", encoding="utf-8") as f:
            trk = {t["id"]: t for t in csv.DictReader(f)}
        for r in rows:
            t = trk.get(r["level_id"])
            if not t or r["status"] == "cut":
                continue
            integrated = t.get("integrated") == "yes"
            if r["status"] in {"built", "tested"} and not integrated:
                warns.append(f"{r['unit_id']}: register says {r['status']}, TRACKER says integrated={t.get('integrated')}")
            if r["status"] in {"planned", "designed", "briefed"} and integrated:
                warns.append(f"{r['unit_id']}: TRACKER says integrated, register says {r['status']}")
    return errs, warns


def report(rows, act=None, nxt=12):
    if act:
        rows = [r for r in rows if r["act"] == str(act)]
    out = ["# Book One production status", "",
           f"Generated by `python tools/production_report.py` from `{REG.relative_to(ROOT)}`. Do not edit.", ""]
    by = defaultdict(Counter)
    groups = []
    for r in rows:
        if r["group"] not in groups:
            groups.append(r["group"])
        by[r["group"]][r["status"]] += 1
    shown = [s for s in STATUS if any(by[g][s] for g in groups)]
    out += ["| Group | Units | " + " | ".join(shown) + " |", "|---|---|" + "---|" * len(shown)]
    for g in groups:
        out.append(f"| {g} | {sum(by[g].values())} | " + " | ".join(str(by[g][s] or "") for s in shown) + " |")
    total = Counter(r["status"] for r in rows)
    out.append(f"| **All** | **{len(rows)}** | " + " | ".join(f"**{total[s] or ''}**" for s in shown) + " |")

    out += ["", "## Bosses in play order", "", "| Unit | Lead | Title | Boss | Status |", "|---|---|---|---|---|"]
    for r in rows:
        if r["boss"]:
            out.append(f"| {r['unit_id']} | {r['lead']} | {r['title']} | {r['boss']} | {r['status']} |")

    todo = [r for r in rows if r["role"] == "mandatory" and r["status"] in {"planned", "designed"} and not r["brief"]
            and r["kind"] != "cut"]
    out += ["", f"## Next to brief (first {nxt} mandatory units without a brief, in play order)", "",
            "| Unit | Lead | Kind | Title | Blockers |", "|---|---|---|---|---|"]
    for r in todo[:nxt]:
        out.append(f"| {r['unit_id']} | {r['lead']} | {r['kind']} | {r['title']} | {r['blockers']} |")

    blocked = [r for r in rows if r["blockers"] and r["status"] not in {"built", "tested", "cut"}]
    if blocked:
        out += ["", "## Blocked units", "", "| Unit | Title | Status | Blockers |", "|---|---|---|---|"]
        for r in blocked:
            out.append(f"| {r['unit_id']} | {r['title']} | {r['status']} | {r['blockers']} |")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="also save build/production_status.md")
    ap.add_argument("--act", type=int, help="report on one act only")
    ap.add_argument("--next", type=int, default=12, help="how many next-to-brief units to list")
    a = ap.parse_args()
    rows = load()
    errs, warns = check(rows)
    for w in warns:
        print("WARN ", w)
    for e in errs:
        print("ERROR", e)
    text = report(rows, a.act, a.next)
    print(text)
    if a.write:
        dst = ROOT / "build/production_status.md"
        dst.parent.mkdir(exist_ok=True)
        dst.write_text(text, encoding="utf-8")
        print(f"wrote {dst.relative_to(ROOT)}")
    print("OK" if not errs else f"{len(errs)} error(s)")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
