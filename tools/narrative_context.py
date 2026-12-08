#!/usr/bin/env python3
"""Compact narrative registry for the AI context (ai_context/registry/narrative.json) and the task router.

Phase 6A: flags (declared meaning, files that set / clear / check them) and dialogues (level, nodes, entry flags).
Phase 6B / 6C add quests, encounters, interactions and campaign units through the hooks below when those tools exist.
Everything is derived from the masters on each build; nothing here is authoritative.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402


def _short(files):
    return sorted({f.replace("content/levels/", "").replace("content/", "") for f in files})


def flags_block(ctx):
    import flagindex as FI
    idx = FI.Index(ctx)
    out = {}
    for f in sorted(set(idx.refs) | set(ctx.flag_decl)):
        if f.startswith(FI.NAMESPACED):
            continue
        x = idx.flag(f)
        rec = {"m": ((x["declaration"] or {}).get("meaning") or "")[:120]}
        if not x["declared"]:
            rec["undeclared"] = True
        if x["group"]:
            rec["g"] = x["group"]
        for k, key in (("s", "set_by"), ("x", "cleared_by"), ("c", "checked_by"), ("l", "listened_by")):
            if x[key]:
                rec[k] = _short(x[key])
        if x["engine"]:
            rec["engine"] = True
        out[f] = rec
    find = [f for f in idx.findings() if f["severity"] in ("error", "warning")]
    return out, find


def dialogues_block(ctx):
    out = {}
    for did, d in sorted(ctx.dialogues.items()):
        flags = sorted({v for e in d.get("entry", []) for k, v in N.cond_refs(e.get("if")) if k in ("flag", "not_flag")})
        sets = sorted({ef["set_flag"] for n in d.get("nodes", {}).values() for ef in (n.get("effects") or []) + [e for c in n.get("choices") or [] for e in c.get("effects") or []] if isinstance(ef, dict) and "set_flag" in ef})
        out[did] = {"level": ctx.dialogue_level.get(did), "nodes": len(d.get("nodes", {})), "entry_flags": flags, "sets": sets}
    return out


def registry(ctx=None):
    ctx = ctx or N.Ctx()
    flags, findings = flags_block(ctx)
    reg = {"format": "shadows2d.narrative_registry/1",
           "_notes": "Derived from content/ (flags.json stays the declaration). Keys: m meaning, g exclusive group, s set by, x cleared by, c checked by, "
                     "l event triggers; paths are relative to content/ (levels/ prefix dropped). Rules: design/rules/narrative.md.",
           "flags": flags, "flag_findings": findings, "dialogues": dialogues_block(ctx)}
    for hook in ("questfx", "campaignfx"):
        try:
            mod = __import__(hook)
        except ImportError:
            continue
        if hasattr(mod, "registry_block"):
            reg.update(mod.registry_block(ctx))
    return reg


if __name__ == "__main__":
    import json
    r = registry()
    print(json.dumps({k: (len(v) if isinstance(v, (dict, list)) else v) for k, v in r.items()}, indent=1))
