#!/usr/bin/env python3
"""Phase 7A runtime data checks: wallets (D2), encounter persistence, follower markers, utility grants.

Mirrors the rules of engine/shared/walletfx.js, encounterfx.js and followfx.js for authoring (python tools/validate.py
runs check_all). Also a small CLI:

    python tools/runtimefx.py check          # findings (errors fail validate.py)
    python tools/runtimefx.py encounters     # every encounter with its persistence mode and rewards
    python tools/runtimefx.py wallets        # local currency per level and legacy marks usage

Design: design/rules/currency.md, design/rules/encounter-persistence.md, design/rules/followers.md.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402

MODES = ["once", "repeatable", "resettable", "permanent"]   # absent = legacy (engine/shared/encounterfx.js)
LEGACY_MONEY = ("add_marks", "transfer_marks", "marks_gte", "marks_lt")


def _f(sev, code, where, msg):
    return {"severity": sev, "code": code, "where": where, "msg": msg}


def registry(root=ROOT):
    rules = json.loads((root / "content/rules/mechanics.rules.json").read_text())
    c = rules.get("currencies") or {}
    return c.get("default", "dollars"), set((c.get("list") or {}).keys())


def local_currency(level, root=ROOT):
    default, known = registry(root)
    c = ((level or {}).get("player") or {}).get("currency")
    return c if c in known else default


def _walk(x):
    if isinstance(x, dict):
        yield x
        for v in x.values():
            yield from _walk(v)
    elif isinstance(x, list):
        for v in x:
            yield from _walk(v)


def _money_keys(d):
    for k in ("add_money", "take_money", "money_gte", "money_lt"):
        if k in d and isinstance(d[k], dict):
            yield k, d[k]


def check_all(ctx=None):
    ctx = ctx or N.Ctx()
    F = []
    default, known = registry(ctx.root)
    # levels: currency, markers, encounters, money references
    for lid, lv in sorted(ctx.levels.items()):
        rel = ctx.rel(ctx.level_paths[lid])
        cur = (lv.get("player") or {}).get("currency")
        if cur is not None and cur not in known:
            F.append(_f("error", "unknown_currency", rel, f"player.currency {cur!r} is not registered ({', '.join(sorted(known))})"))
        loc = local_currency(lv, ctx.root)
        for r in lv.get("rooms") or []:
            w = f"{rel}: {r.get('id')}"
            for m, v in (r.get("markers") or {}).items():
                if not (isinstance(v, dict) and isinstance(v.get("x"), (int, float)) and isinstance(v.get("y"), (int, float))):
                    F.append(_f("error", "bad_marker", f"{w}/markers.{m}", "a marker is {x, y} in room JSON coordinates"))
            for e in r.get("encounters") or []:
                ew = f"{w}/encounters.{e.get('id')}"
                p = e.get("persistence")
                if p is not None and p not in MODES:
                    F.append(_f("error", "bad_persistence", ew, f"persistence {p!r}: one of {', '.join(MODES)} (absent = legacy)"))
                if e.get("reset_on") and p != "resettable":
                    F.append(_f("error", "reset_on_not_resettable", ew, "reset_on only applies to persistence: resettable"))
                for x in e.get("reset_on") or []:
                    if x != "level_start":
                        F.append(_f("error", "bad_reset_on", ew, f"reset_on {x!r}: only level_start"))
                if e.get("rewards") is not None and not isinstance(e["rewards"], list):
                    F.append(_f("error", "bad_rewards", ew, "rewards is a list of effects (paid once per save)"))
                if e.get("rewards") and p in (None,):
                    F.append(_f("warning", "rewards_on_legacy", ew, "rewards on a legacy encounter: set persistence so revisits behave predictably"))
                bosses = [s for wv in e.get("waves") or [] for s in wv.get("spawns") or [] if s.get("boss")]
                if bosses and p is None and not lid.startswith("test_"):
                    F.append(_f("warning", "boss_without_persistence", ew, "boss encounter without persistence (once / permanent): it may start again on a revisit"))
        if loc != default:
            for d in _walk(lv):
                for k in LEGACY_MONEY:
                    if k in d:
                        F.append(_f("warning", "legacy_marks", rel, f"{k} in a {loc} level means {loc}; prefer add_money / money_gte with the currency named"))
                        break
        for d in _walk(lv):
            for k, m in _money_keys(d):
                for c in m:
                    if c not in known:
                        F.append(_f("error", "unknown_currency", rel, f"{k} names unknown currency {c!r}"))
    # merchants: an NPC with merchant.currency trades in that currency only (its dialogue's prices)
    dlg_owner = {}
    for lid, lv in ctx.levels.items():
        for r in lv.get("rooms") or []:
            for n in r.get("npcs") or []:
                mc = (n.get("merchant") or {}).get("currency") if isinstance(n.get("merchant"), dict) else None
                if n.get("merchant") is not None:
                    if mc not in known:
                        F.append(_f("error", "unknown_currency", f"{ctx.rel(ctx.level_paths[lid])}: {r.get('id')}/{n.get('id')}", f"merchant.currency {mc!r} is not registered"))
                    elif n.get("dialogue"):
                        dlg_owner[n["dialogue"]] = (mc, n.get("id"))
    for did, (mc, nid) in dlg_owner.items():
        d = ctx.dialogues.get(did)
        if not d:
            continue
        for x in _walk(d):
            for k, m in _money_keys(x):
                if k in ("take_money", "money_gte") and set(m) - {mc}:
                    F.append(_f("error", "merchant_currency", ctx.rel(ctx.dialogue_paths[did]), f"{nid} trades in {mc}; {k} asks for {', '.join(sorted(set(m) - {mc}))}"))
    # items: prices
    idir = ctx.root / "content/items"
    for p in sorted(idir.glob("*.item.json")):
        if p.name.startswith("_"):
            continue
        it = json.loads(p.read_text())
        for c in (it.get("prices") or {}):
            if c not in known:
                F.append(_f("error", "unknown_currency", ctx.rel(p), f"prices names unknown currency {c!r}"))
    # quests: currency-specific rewards
    for qid, q in ctx.quests.items():
        for d in _walk(q.get("rewards") or []):
            for k, m in _money_keys(d):
                for c in m:
                    if c not in known:
                        F.append(_f("error", "unknown_currency", ctx.rel(ctx.quest_paths[qid]), f"reward {k} names unknown currency {c!r}"))
    return F


def encounters(ctx=None):
    ctx = ctx or N.Ctx()
    rows = []
    for lid, lv in sorted(ctx.levels.items()):
        for r in lv.get("rooms") or []:
            for e in r.get("encounters") or []:
                rows.append({"level": lid, "room": r.get("id"), "id": e.get("id"), "persistence": e.get("persistence") or "legacy",
                             "rewards": len(e.get("rewards") or []), "boss": any(s.get("boss") for w in e.get("waves") or [] for s in w.get("spawns") or [])})
    return rows


def main(argv):
    cmd = argv[0] if argv else "check"
    ctx = N.Ctx()
    if cmd == "check":
        F = check_all(ctx)
        for f in F:
            print(f"  {f['severity']}: {f['where']}: [{f['code']}] {f['msg']}")
        n = sum(f["severity"] == "error" for f in F)
        print(f"{n} error(s), {len(F) - n} warning(s)")
        return 1 if n else 0
    if cmd == "encounters":
        for r in encounters(ctx):
            print(f"{r['level']}/{r['room']}/{r['id']}: {r['persistence']}{' boss' if r['boss'] else ''}{' rewards ' + str(r['rewards']) if r['rewards'] else ''}")
        return 0
    if cmd == "wallets":
        for lid, lv in sorted(ctx.levels.items()):
            n = sum(1 for d in _walk(lv) for k in LEGACY_MONEY if k in d)
            print(f"{lid}: {local_currency(lv, ctx.root)}{'  legacy marks refs: ' + str(n) if n else ''}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
