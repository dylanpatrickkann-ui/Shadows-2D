#!/usr/bin/env python3
"""Shadows 2D dialogue tools (Infrastructure Phase 6A): graph model, text mode, validation, layout, safe saves,
templates, search and a headless preview. Rules: design/rules/narrative.md; format: design/rules/content-format.md
"Dialogue" (`shadows2d.dialogue/1`, unchanged: no migration of working content).

    python tools/dialoguefx.py check [ID ...]                 validate (all dialogues by default); exit 1 on errors
    python tools/dialoguefx.py report [--out DIR]             findings + graph statistics (build/reports/dialogue_report.{json,md})
    python tools/dialoguefx.py text ID                        print the structured text form (lossless)
    python tools/dialoguefx.py import ID FILE [--apply --revision SHA]   text form -> dialogue JSON (preview, or atomic save)
    python tools/dialoguefx.py scene FILE.scene.txt [--apply] convert an authored scene (scenes/*.scene.txt) to dialogue JSON
    python tools/dialoguefx.py new LEVEL ID --template T      create a dialogue from a validated template
    python tools/dialoguefx.py preview ID [--state CFG.json] [--choose 0,1,...]   headless walk with condition explanations
    python tools/dialoguefx.py find TEXT                      search lines, choices, node ids, flags

The Studio "Dialogue" tab (tools/room_editor/modules/dialogue.js) uses these functions through server.py, and previews
with the ENGINE's own dialogue, condition and effect runtime (bridge.js dlg*), never with an editor-only reading.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import narrcore as N  # noqa: E402

ROOT = N.ROOT
FORMAT = "shadows2d.dialogue/1"
END = "@end"
TEMPLATES = ROOT / "tools" / "dialogue_templates.json"
LAYOUT_KEY = "_layout"      # editor node positions (a "_" key: ignored by the validator, stripped from the build)
DOC_KEYS = ("format", "id", "title", "level", "speakers", "speaker_aliases", "entry", "nodes")


class Conflict(Exception):
    pass


# ---------------------------------------------------------------- load / save (revision-checked, atomic, lossless)
def file_style(raw: bytes):
    txt = raw.decode("utf-8")
    m = re.match(r"\{\n( +)\"", txt)
    return {"indent": len(m.group(1)) if m else 2, "newline": txt.endswith("\n"), "ascii": "\\u" in txt and not re.search(r"[^\x00-\x7f]", txt)}


def serialize(doc, style=None):
    style = style or {"indent": 2, "newline": True, "ascii": False}
    s = json.dumps(doc, indent=style["indent"], ensure_ascii=style["ascii"])
    return (s + ("\n" if style["newline"] else "")).encode("utf-8")


def atomic_write(p: Path, data: bytes):
    mode = (p.stat().st_mode & 0o777) if p.exists() else 0o644
    fd, tmp = tempfile.mkstemp(prefix=".dialogue-", dir=p.parent)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.chmod(tmp, mode)
        os.replace(tmp, p)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def load(did, ctx=None):
    ctx = ctx or N.Ctx()
    p = ctx.dialogue_paths.get(did)
    if p is None:
        raise KeyError(f"unknown dialogue {did}")
    raw = p.read_bytes()
    return {"id": did, "path": ctx.rel(p), "level": ctx.dialogue_level.get(did), "revision": N.sha(raw), "document": json.loads(raw)}


def semantic(doc):
    """The document without editor-only keys (layout): what the game reads."""
    return {k: v for k, v in doc.items() if k != LAYOUT_KEY}


def save(did, document, revision, ctx=None, allow_errors=False):
    """Validated, revision-checked, atomic save. Opening and saving without edits leaves the file untouched."""
    ctx = ctx or N.Ctx()
    p = ctx.dialogue_paths.get(did)
    if p is None:
        raise KeyError(f"unknown dialogue {did}")
    if document.get("id") != did:
        raise ValueError("the dialogue id cannot change here (use the flag/reference rename for ids)")
    raw = p.read_bytes()
    if N.sha(raw) != revision:
        raise Conflict("Dialogue changed on disk since it was opened. Reload, then re-apply your edits.")
    if json.loads(raw) == document:
        return {"revision": revision, "unchanged": True, "findings": validate(document, ctx)}
    findings = validate(document, ctx, path=ctx.rel(p))
    errs = [f for f in findings if f["severity"] == "error"]
    if errs and not allow_errors:
        raise ValueError("Not saved: " + "; ".join(f"[{f['code']}] {f['msg']}" for f in errs[:6]))
    if N.sha(p.read_bytes()) != revision:
        raise Conflict("Dialogue changed during validation. Source unchanged.")
    data = serialize(document, file_style(raw))
    atomic_write(p, data)
    return {"revision": N.sha(data), "findings": findings}


def create(level, did, template="linear", params=None, ctx=None):
    ctx = ctx or N.Ctx()
    if not re.fullmatch(r"[a-z][a-z0-9_]*", did or ""):
        raise ValueError("ids are snake_case")
    if did in ctx.dialogues:
        raise ValueError(f"dialogue {did} exists")
    if level not in ctx.level_dirs:
        raise ValueError(f"unknown level {level}")
    doc = instantiate_template(template, did, level, params or {}, ctx)
    d = ctx.level_dirs[level] / "dialogue"
    d.mkdir(exist_ok=True)
    p = d / f"{did}.dialogue.json"
    if p.exists():
        raise ValueError(f"{p} exists")
    atomic_write(p, serialize(doc))
    return load(did, N.Ctx(ctx.root))


# ---------------------------------------------------------------- templates (structure only: no invented dialogue)
def templates():
    return N.jload(TEMPLATES)["templates"]


def instantiate_template(tid, did, level, params, ctx=None):
    T = templates().get(tid)
    if not T:
        raise KeyError(f"unknown dialogue template {tid}")
    speaker = params.get("speaker") or "TODO_speaker"
    hero = params.get("hero") or "TODO_hero"
    text = json.dumps(T["body"])
    for k, v in {"__ID__": did, "__SPEAKER__": speaker, "__HERO__": hero}.items():
        text = text.replace(k, v)
    body = json.loads(text)
    spk = {}
    for s in sorted({n.get("speaker") for n in body["nodes"].values()} | {l.get("speaker") for n in body["nodes"].values() for l in n.get("lines", []) if isinstance(l, dict)}):
        if s and s != "narrator":
            spk[s] = {"name": (ctx.characters.get(s) or ctx.npcs.get(s) or {}).get("name", s) if ctx else s, "character": s}
    doc = {"format": FORMAT, "id": did, "title": params.get("title") or did, "level": level, "speakers": spk, **body,
           "notes": f"Created from dialogue template '{tid}'. Placeholder lines are TODO: write the real lines (no invented canon)."}
    return doc


# ---------------------------------------------------------------- structured text mode (lossless)
# == node_id == speaker {extra node JSON}
# speaker: text                     a plain line by the node's speaker
# @speaker {extra JSON}: text       a line object (another speaker, an expression, or an explicit object)
# > text -> next [if COND] [! EFFECT] ...   a choice; COND / EFFECT are JSON or shorthand key:value
#   ! EFFECT                        (indented under a choice) another effect of that choice
# ! EFFECT                          a node effect
# -> next                           continue without a choice
# @entry -> node [if COND]          entry rule (first match wins), in order
# @speaker id {JSON}                speaker definition
# @meta {JSON}                      other document keys (title, notes, level ...)
_SHORT = re.compile(r"^([a-z_]+)(?::|\s+)(\S+)$")   # key:value, or "key value" (scene.txt template form)


def _short(s):
    """`flag:x` / `set_flag:x` / `add_marks:6` / JSON -> object."""
    s = s.strip()
    if s.startswith("{"):
        return json.loads(s)
    m = _SHORT.match(s)
    if not m:
        raise ValueError(f"cannot read {s!r} (use JSON or key:value)")
    k, v = m.groups()
    try:
        v = json.loads(v)
    except ValueError:
        pass
    return {k: v}


def _fmt_obj(o):
    if isinstance(o, dict) and len(o) == 1:
        k, v = next(iter(o.items()))
        if isinstance(v, str) and re.fullmatch(r"[\w.:\-@]+", v) and not v.replace(".", "").isdigit():
            return f"{k}:{v}"
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return f"{k}:{json.dumps(v)}"
    return json.dumps(o, ensure_ascii=False)


def to_text(doc) -> str:
    out = [f"# dialogue {doc.get('id')} ({doc.get('format', FORMAT)})"]
    meta = {k: v for k, v in doc.items() if k not in ("format", "id", "speakers", "entry", "nodes")}
    if meta:
        out.append("@meta " + json.dumps(meta, ensure_ascii=False))
    for sid, s in (doc.get("speakers") or {}).items():
        out.append(f"@speaker {sid} " + json.dumps(s, ensure_ascii=False))
    for e in doc.get("entry") or []:
        extra = {k: v for k, v in e.items() if k not in ("node", "if")}
        out.append(f"@entry -> {e['node']}" + (f" [if {_fmt_obj(e['if'])}]" if "if" in e else "") + (" " + json.dumps(extra) if extra else ""))
    for nid, n in (doc.get("nodes") or {}).items():
        extra = {k: v for k, v in n.items() if k not in ("speaker", "lines", "choices", "next", "effects")}
        out.append("")
        out.append(f"== {nid} == {n.get('speaker', '')}".rstrip() + (" " + json.dumps(extra, ensure_ascii=False) if extra else ""))
        for ln in n.get("lines") or []:
            if isinstance(ln, str):
                out.append(f"{n.get('speaker')}: {ln}")
            else:
                ex = {k: v for k, v in ln.items() if k not in ("speaker", "text")}
                out.append(f"@{ln.get('speaker')}" + (" " + json.dumps(ex, ensure_ascii=False) if ex else "") + f": {ln.get('text', '')}")
        for ef in n.get("effects") or []:
            out.append("! " + _fmt_obj(ef))
        if "choices" in n:
            if not n["choices"]:
                out.append(">>none")
            for ch in n["choices"]:
                ex = {k: v for k, v in ch.items() if k not in ("text", "next", "if", "effects")}
                out.append(f"> {ch.get('text', '')} -> {ch.get('next')}" + (f" [if {_fmt_obj(ch['if'])}]" if "if" in ch else "")
                           + (" " + json.dumps(ex, ensure_ascii=False) if ex else ""))
                if "effects" in ch:
                    if not ch["effects"]:
                        out.append("  !none")
                    for ef in ch["effects"]:
                        out.append("  ! " + _fmt_obj(ef))
        if "next" in n:
            out.append(f"-> {n['next']}")
    return "\n".join(out) + "\n"


def _split_attrs(rest):
    """'node [if X] {json}' -> (node, cond|None, extra|None)."""
    rest = rest.strip()
    cond_obj, extra = None, None
    m = re.search(r"\s\{.*\}\s*$", rest)
    if m and "[if" not in rest[m.start():]:
        extra = json.loads(m.group(0))
        rest = rest[:m.start()].rstrip()
    m = re.search(r"\s\[if (.+)\]\s*$", rest)
    if m:
        cond_obj = _short(m.group(1))
        rest = rest[:m.start()].rstrip()
    return rest, cond_obj, extra


def from_text(text: str, base=None) -> dict:
    """Parse the structured text form. Raises ValueError with a line number on malformed input."""
    doc = {"format": FORMAT}
    if base:
        doc["id"] = base.get("id")
    speakers, entry, nodes, meta = {}, [], {}, {}
    cur, last_choice = None, None
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.rstrip()
        try:
            if not line.strip() or line.lstrip().startswith("#"):
                m = re.match(r"# dialogue (\w+)", line)
                if m and "id" not in doc:
                    doc["id"] = m.group(1)
                continue
            if line.startswith("@meta "):
                meta.update(json.loads(line[6:]))
            elif line.startswith("@speaker "):
                sid, js = line[9:].split(" ", 1)
                speakers[sid] = json.loads(js)
            elif line.startswith("@entry "):
                rest = line[7:].strip()
                if not rest.startswith("->"):
                    raise ValueError("@entry needs '-> node'")
                node, c, extra = _split_attrs(rest[2:])
                e = {"node": node}
                if c is not None:
                    e["if"] = c
                e.update(extra or {})
                entry.append(e)
            elif line.startswith("== "):
                m = re.match(r"== (\S+) ==\s*([a-z0-9_]*)\s*(\{.*\})?\s*$", line)
                if not m:
                    raise ValueError("node header is '== node_id == speaker'")
                nid, spk, extra = m.groups()
                if nid in nodes:
                    raise ValueError(f"duplicate node id {nid}")
                cur = {}
                if spk:
                    cur["speaker"] = spk
                cur["lines"] = []
                if extra:
                    cur.update(json.loads(extra))
                nodes[nid] = cur
                last_choice = None
            elif cur is None:
                raise ValueError("text outside a node (start one with '== node_id == speaker')")
            elif line.startswith("  !"):
                if last_choice is None:
                    raise ValueError("an indented effect belongs under a choice")
                body = line.strip()[1:].strip()
                last_choice.setdefault("effects", [])
                if body != "none":
                    last_choice["effects"].append(_short(body))
            elif line.startswith("!"):
                last_choice = None
                cur.setdefault("effects", []).append(_short(line[1:]))
            elif line.startswith(">>none"):
                cur["choices"] = []
            elif line.startswith(">"):
                body = line[1:].strip()
                if " -> " not in body and not body.endswith("->"):
                    raise ValueError("a choice is '> text -> next'")
                txt, rest = body.rsplit(" -> ", 1) if " -> " in body else (body[:-2].rstrip(), "")
                nxt, c, extra = _split_attrs(rest)
                ch = {"text": txt.strip(), "next": nxt}
                if c is not None:
                    ch["if"] = c
                ch.update(extra or {})
                cur.setdefault("choices", []).append(ch)
                last_choice = ch
            elif line.startswith("->"):
                last_choice = None
                cur["next"] = line[2:].strip()
            elif line.startswith("@"):
                m = re.match(r"@([a-z0-9_]+)\s*(\{.*?\})?\s*: ?(.*)$", line)
                if not m:
                    raise ValueError("a line object is '@speaker {json}: text'")
                spk, extra, txt = m.groups()
                o = {"speaker": spk, "text": txt}
                if extra:
                    o.update(json.loads(extra))
                cur["lines"].append(o)
                last_choice = None
            else:
                m = re.match(r"([A-Za-z0-9_]+):\s?(.*)$", line)
                if not m:
                    raise ValueError("a line is 'speaker: text'")
                spk, txt = m.groups()
                spk_id = spk.lower() if spk.isupper() else spk
                if "speaker" not in cur:
                    cur["speaker"] = spk_id
                if spk_id == cur["speaker"]:
                    cur["lines"].append(txt)
                else:
                    cur["lines"].append({"speaker": spk_id, "text": txt})
                last_choice = None
        except (ValueError, json.JSONDecodeError) as e:
            raise ValueError(f"line {i}: {e}") from None
    # key order as the files write it
    order = {}
    for k in ("format", "id", "title"):
        if k == "format":
            order[k] = doc["format"]
        elif k == "id" and doc.get("id"):
            order[k] = doc["id"]
        elif k in meta:
            order[k] = meta.pop(k)
    out = dict(order)
    for k in list(meta):
        if k in ("level",):
            out[k] = meta.pop(k)
    out["speakers"] = speakers
    out["entry"] = entry
    out["nodes"] = {nid: _node_order(n) for nid, n in nodes.items()}
    out.update(meta)
    if base:   # keep the file's own key order so a text-mode round trip leaves an unchanged file byte for byte
        out = like(out, base)
    return out


def like(new, base):
    """`new` with dict keys ordered as in `base` wherever the structures line up (lists by index)."""
    if isinstance(new, dict) and isinstance(base, dict):
        keys = [k for k in base if k in new] + [k for k in new if k not in base]
        return {k: like(new[k], base.get(k)) for k in keys}
    if isinstance(new, list) and isinstance(base, list):
        return [like(x, base[i] if i < len(base) else None) for i, x in enumerate(new)]
    return new


def _node_order(n):
    o = {k: n[k] for k in ("speaker", "lines") if k in n}
    for k, v in n.items():
        if k not in ("speaker", "lines", "choices", "next", "effects"):
            o[k] = v
    for k in ("choices", "next", "effects"):
        if k in n:
            o[k] = n[k]
    return o


def scene_to_dialogue(text: str, did: str, level: str | None = None, ctx=None) -> dict:
    """Authored scenes (scenes/<id>.scene.txt; content/levels/_template_level/scenes/_template.scene.txt): CAPS speaker
    ids, TIME/PLACE/CAST header kept in notes; the first node is the entry."""
    header, body = [], []
    for ln in text.splitlines():
        if re.match(r"^(TIME|PLACE|CAST):", ln):
            header.append(ln.strip())
        else:
            body.append(ln)
    doc = from_text("\n".join(body))
    doc["id"] = did
    if level:
        doc["level"] = level
    if not doc["entry"] and doc["nodes"]:
        doc["entry"] = [{"node": next(iter(doc["nodes"]))}]
    spk = {}
    for n in doc["nodes"].values():
        for s in [n.get("speaker")] + [l.get("speaker") for l in n.get("lines", []) if isinstance(l, dict)]:
            if s and s != "narrator" and s not in spk:
                rec = (ctx.characters.get(s) or ctx.npcs.get(s) or {}) if ctx else {}
                spk[s] = {"name": rec.get("name", s.replace("_", " ").title()), "character": s}
    doc["speakers"] = {**spk, **doc["speakers"]}
    # choice syntax '> [if flag:x] text -> node' (template form): move the condition onto the choice
    for n in doc["nodes"].values():
        for ch in n.get("choices") or []:
            m = re.match(r"^\[if ([^\]]+)\]\s*(.*)$", ch["text"])
            if m:
                ch["if"] = _short(m.group(1))
                ch["text"] = m.group(2)
    doc = {"format": FORMAT, "id": did, "title": did, **{k: v for k, v in doc.items() if k not in ("format", "id")}}
    if header:
        doc["notes"] = "Converted from scene text. " + " · ".join(header)
    return doc


# ---------------------------------------------------------------- graph
def edges(doc):
    """[(from, to, kind, index)] where kind is entry|next|choice."""
    out = []
    for i, e in enumerate(doc.get("entry") or []):
        out.append(("@entry", e.get("node"), "entry", i))
    for nid, n in (doc.get("nodes") or {}).items():
        if "next" in n and not n.get("choices"):   # the engine shows choices when a node has both (enterNode)
            out.append((nid, n["next"], "next", 0))
        for i, ch in enumerate(n.get("choices") or []):
            out.append((nid, ch.get("next"), "choice", i))
    return out


def reachable(doc):
    adj = {}
    for a, b, *_ in edges(doc):
        adj.setdefault(a, []).append(b)
    seen, stack = set(), ["@entry"]
    while stack:
        x = stack.pop()
        for y in adj.get(x, []):
            if y not in seen:
                seen.add(y)
                stack.append(y)
    return seen


def can_end(doc):
    """Nodes from which the conversation can close (reaches @end, or a node with neither next nor choices)."""
    nodes = doc.get("nodes") or {}
    rev = {}
    good = {END}
    for nid, n in nodes.items():
        if "next" not in n and not n.get("choices"):
            good.add(nid)
    for a, b, k, _ in edges(doc):
        if k != "entry":
            rev.setdefault(b, []).append(a)
    stack = list(good)
    while stack:
        x = stack.pop()
        for y in rev.get(x, []):
            if y not in good:
                good.add(y)
                stack.append(y)
    return good


def layout(doc):
    """Deterministic layered layout {node: {x, y}} (columns by BFS depth from the entries, rows in file order)."""
    nodes = list((doc.get("nodes") or {}).keys())
    depth = {}
    frontier = [e.get("node") for e in doc.get("entry") or [] if e.get("node") in doc.get("nodes", {})]
    for n in frontier:
        depth.setdefault(n, 0)
    adj = {}
    for a, b, k, _ in edges(doc):
        if k != "entry" and b in doc.get("nodes", {}):
            adj.setdefault(a, []).append(b)
    q = list(dict.fromkeys(frontier))
    while q:
        x = q.pop(0)
        for y in adj.get(x, []):
            if y not in depth:
                depth[y] = depth[x] + 1
                q.append(y)
    mx = max(depth.values(), default=-1)
    for n in nodes:
        if n not in depth:
            mx += 1
            depth[n] = mx
    cols = {}
    pos = {}
    for n in nodes:
        c = depth[n]
        r = cols.get(c, 0)
        cols[c] = r + 1
        pos[n] = {"x": 40 + c * 260, "y": 40 + r * 150}
    return pos


# ---------------------------------------------------------------- validation
def _f(sev, code, where, msg):
    return {"severity": sev, "code": code, "where": where, "msg": msg}


def _portraits():
    p = ROOT / "art" / "atlases" / "prototype" / "portraits.json"
    try:
        d = N.jload(p)
    except (OSError, ValueError):
        return None
    return {ch: set(ex) for ch, ex in (d.get("chars") or {}).items()}


def validate(doc, ctx=None, path=None, portraits=None) -> list:
    """Findings for one dialogue document. Errors stop a save; warnings are for the author."""
    ctx = ctx or N.Ctx()
    V = N.vocab()
    eff_keys = set(V["effects"]) | {"quest"}
    cond_keys = set(V["conditions"]) | {"quest", "objective"}
    did = doc.get("id", "?")
    where = path or did
    F = []
    if doc.get("format") != FORMAT:
        F.append(_f("error", "format", where, f"format must be {FORMAT}"))
    nodes = doc.get("nodes")
    if not isinstance(nodes, dict) or not nodes:
        return F + [_f("error", "no_nodes", where, "a dialogue needs nodes")]
    if not doc.get("entry"):
        F.append(_f("error", "no_entry", where, "a dialogue needs at least one entry rule"))
    speakers = doc.get("speakers") or {}
    known_speakers = ctx.speakers() | set(speakers)
    seen_uncond = False
    for i, e in enumerate(doc.get("entry") or []):
        w = f"{where}: entry[{i}]"
        if e.get("node") not in nodes:
            F.append(_f("error", "entry_target", w, f"entry -> unknown node {e.get('node')!r}"))
        if seen_uncond:
            F.append(_f("warning", "entry_unreachable", w, "an earlier unconditional entry always wins: this rule never applies"))
        if not e.get("if"):
            seen_uncond = True
    portraits = portraits if portraits is not None else _portraits()
    for nid, n in nodes.items():
        w = f"{where}: node {nid}"
        if not isinstance(n, dict):
            F.append(_f("error", "node_shape", w, "a node is an object"))
            continue
        spk = n.get("speaker")
        if spk is None:
            F.append(_f("error", "no_speaker", w, "node has no speaker"))
        elif spk not in known_speakers:
            F.append(_f("warning", "unknown_speaker", w, f"speaker {spk!r} is not a character, NPC or alias"))
        lines = n.get("lines")
        if not isinstance(lines, list):
            F.append(_f("error", "lines", w, "lines must be a list"))
            lines = []
        if len(lines) > 3:
            F.append(_f("info", "long_node", w, f"{len(lines)} lines (style: 1-3 per node)"))
        for li, ln in enumerate(lines):
            if isinstance(ln, dict):
                s = ln.get("speaker")
                if s not in speakers and s != "narrator":
                    F.append(_f("error", "line_speaker", f"{w} line {li + 1}", f"line speaker {s!r} is missing from speakers"))
                if not isinstance(ln.get("text"), str):
                    F.append(_f("error", "line_text", f"{w} line {li + 1}", "line object needs text"))
                expr = ln.get("expression")
            elif isinstance(ln, str):
                s, expr = spk, n.get("expression")
                if not ln.strip():
                    F.append(_f("warning", "empty_line", f"{w} line {li + 1}", "empty line"))
            else:
                F.append(_f("error", "line_shape", f"{w} line {li + 1}", "a line is a string or {speaker, text}"))
                continue
            if expr and portraits is not None:
                ch = (speakers.get(s) or {}).get("character") or s
                if ch in portraits and expr not in portraits[ch]:
                    F.append(_f("warning", "expression_missing", f"{w} line {li + 1}", f"{ch} has no portrait expression {expr!r} (has: {', '.join(sorted(portraits[ch])[:8])})"))
        has_next, chs = "next" in n, n.get("choices")
        if has_next and chs:
            F.append(_f("warning", "next_and_choices", w, "node has both next and choices: the engine shows the choices"))
        if has_next and n["next"] != END and n["next"] not in nodes:
            F.append(_f("error", "next_target", w, f"next -> unknown node {n['next']!r}"))
        texts = set()
        for ci, ch in enumerate(chs or []):
            cw = f"{w} choice {ci + 1}"
            if ch.get("next") not in nodes and ch.get("next") != END:
                F.append(_f("error", "choice_target", cw, f"choice -> unknown node {ch.get('next')!r}"))
            t = (ch.get("text") or "").strip()
            if not t:
                F.append(_f("error", "choice_text", cw, "choice has no text"))
            if t in texts:
                F.append(_f("warning", "duplicate_choice", cw, f"two choices read {t!r}"))
            texts.add(t)
            F += _check_cond(ch.get("if"), cw, ctx, cond_keys)
            F += _check_effects(ch.get("effects"), cw, ctx, eff_keys)
        if chs is not None and all(ch.get("if") for ch in chs) and chs:
            F.append(_f("warning", "all_choices_conditional", w, "every choice is conditional: if none pass the conversation ends here"))
        F += _check_effects(n.get("effects"), w, ctx, eff_keys)
    for i, e in enumerate(doc.get("entry") or []):
        F += _check_cond(e.get("if"), f"{where}: entry[{i}]", ctx, cond_keys)
    reach = reachable(doc)
    for nid in nodes:
        if nid not in reach:
            F.append(_f("warning", "unreachable_node", f"{where}: node {nid}", "no entry, next or choice leads here"))
    ends = can_end(doc)
    for nid in nodes:
        if nid in reach and nid not in ends:
            F.append(_f("error", "no_way_out", f"{where}: node {nid}", "from here the conversation can never close (a loop with no exit)"))
    return F


def _check_cond(c, w, ctx, keys):
    F = []
    for k, v in N.cond_refs(c):
        if k not in keys:
            F.append(_f("error", "unknown_condition", w, f"unknown condition {k!r}"))
        elif k in ("flag", "not_flag") and v not in ctx.flag_decl and not str(v).startswith(("quest:", "utility:")):
            F.append(_f("warning", "undeclared_flag", w, f"flag {v!r} is not declared in content/flags.json"))
        elif k in ("has_item", "not_item") and v not in ctx.items:
            F.append(_f("warning", "unknown_item", w, f"item {v!r} is not registered"))
        elif k == "in_party" and v not in ctx.characters:
            F.append(_f("warning", "unknown_character", w, f"character {v!r} is not registered"))
        elif k in ("quest", "objective"):
            q = v.get("id") if k == "quest" and isinstance(v, dict) else (v.get("quest") if isinstance(v, dict) else None)
            if q not in ctx.quests:
                F.append(_f("error", "unknown_quest", w, f"quest {q!r} is not registered"))
    return F


def _check_effects(effs, w, ctx, keys):
    F = []
    for ef in effs or []:
        if not isinstance(ef, dict) or len(ef) != 1:
            F.append(_f("error", "effect_shape", w, f"an effect is a single-key object: {ef!r}"))
            continue
        k, v = next(iter(ef.items()))
        if k not in keys:
            F.append(_f("error", "unknown_effect", w, f"unknown effect {k!r}"))
        elif k in ("set_flag", "clear_flag") and v not in ctx.flag_decl:
            F.append(_f("warning", "undeclared_flag", w, f"flag {v!r} is not declared in content/flags.json"))
        elif k in ("give_item", "take_item"):
            iid = v.get("id") if isinstance(v, dict) else v
            if iid not in ctx.items:
                F.append(_f("warning", "unknown_item", w, f"item {iid!r} is not registered"))
        elif k == "start_dialogue" and v not in ctx.dialogues:
            F.append(_f("error", "unknown_dialogue", w, f"dialogue {v!r} does not exist"))
        elif k == "cinematic" and (v.get("id") if isinstance(v, dict) else v) not in ctx.cinematics:
            F.append(_f("error", "unknown_cinematic", w, f"cinematic {v!r} does not exist"))
        elif k == "event" and (v.get("id") if isinstance(v, dict) else v) not in ctx.events:
            F.append(_f("error", "unknown_event", w, f"event {v!r} does not exist"))
        elif k == "quest":
            import questfx
            F += [_f(x["severity"], x["code"], w, x["msg"]) for x in questfx.check_effect(v, ctx)]
    return F


def check_all(ctx=None, ids=None):
    ctx = ctx or N.Ctx()
    portraits = _portraits()
    out = []
    for did in sorted(ids or ctx.dialogues):
        out += validate(ctx.dialogues[did], ctx, ctx.rel(ctx.dialogue_paths[did]), portraits)
    return out


# ---------------------------------------------------------------- search
def find(text, ctx=None, limit=200):
    ctx = ctx or N.Ctx()
    t = text.lower()
    hits = []
    for did, d in sorted(ctx.dialogues.items()):
        if t in did.lower():
            hits.append({"dialogue": did, "node": None, "kind": "id", "text": did})
        for nid, n in d.get("nodes", {}).items():
            if t in nid.lower():
                hits.append({"dialogue": did, "node": nid, "kind": "node", "text": nid})
            for ln in n.get("lines", []):
                s = ln if isinstance(ln, str) else ln.get("text", "")
                if t in s.lower():
                    hits.append({"dialogue": did, "node": nid, "kind": "line", "text": s})
            for ch in n.get("choices") or []:
                if t in (ch.get("text") or "").lower():
                    hits.append({"dialogue": did, "node": nid, "kind": "choice", "text": ch["text"]})
            for ef in (n.get("effects") or []) + [e for ch in n.get("choices") or [] for e in ch.get("effects") or []]:
                if t in json.dumps(ef).lower():
                    hits.append({"dialogue": did, "node": nid, "kind": "effect", "text": json.dumps(ef)})
        if len(hits) >= limit:
            break
    return hits[:limit]


# ---------------------------------------------------------------- headless preview (CLI; the Studio uses the engine)
def preview(doc, state_cfg=None, choices=(), ctx=None, max_steps=200):
    """Walk a conversation on a private copy of the state. Returns the transcript with, at each decision, the entry and
    choice conditions and why they passed or failed. Never writes anything."""
    ctx = ctx or N.Ctx()
    st = N.State.from_config(state_cfg or {}, ctx)
    before = st.snapshot()
    node, rows = N.entry_node(doc, st, ctx)
    out = {"entry": rows, "steps": [], "end": None}
    picks = list(choices)
    steps = 0
    while node and node != END and steps < max_steps:
        steps += 1
        n = doc["nodes"].get(node)
        if n is None:
            out["end"] = f"unknown node {node}"
            break
        N.apply_effects(n.get("effects"), st, ctx, mode="sandbox")
        step = {"node": node, "lines": [(l if isinstance(l, str) else f"{l.get('speaker')}: {l.get('text')}") for l in n.get("lines", [])], "speaker": n.get("speaker")}
        if n.get("choices"):
            avail = N.node_choices(n, st, ctx)
            step["choices"] = avail
            shown = [c for c in avail if c["ok"]]
            if not shown:
                out["steps"].append(step)
                out["end"] = "no choice available"
                break
            pick = picks.pop(0) if picks else 0
            ch = shown[min(pick, len(shown) - 1)]
            step["chose"] = ch["index"]
            N.apply_effects(ch["effects"], st, ctx, mode="sandbox")
            node = ch["next"]
        else:
            node = n.get("next")
        out["steps"].append(step)
    out["end"] = out["end"] or ("closed" if node in (None, END) else "step limit")
    out["state_before"] = before
    out["state_after"] = st.snapshot()
    out["log"] = st.log
    return out


# ---------------------------------------------------------------- report
def report(ctx=None):
    ctx = ctx or N.Ctx()
    F = check_all(ctx)
    rows = []
    for did, d in sorted(ctx.dialogues.items()):
        nodes = d.get("nodes", {})
        rows.append({"id": did, "level": ctx.dialogue_level.get(did), "nodes": len(nodes), "choices": sum(len(n.get("choices") or []) for n in nodes.values()),
                     "conditional_entries": sum(1 for e in d.get("entry", []) if e.get("if")), "effects": sum(len(n.get("effects") or []) for n in nodes.values()),
                     "speakers": sorted(d.get("speakers", {}))})
    by = {}
    for f in F:
        by[f["severity"]] = by.get(f["severity"], 0) + 1
    return {"format": "shadows2d.dialogue_report/1", "dialogues": rows, "findings": F, "counts": by}


def report_md(rep):
    c = rep["counts"]
    out = ["# Dialogue report", "", f"{len(rep['dialogues'])} dialogues · errors {c.get('error', 0)} · warnings {c.get('warning', 0)} · info {c.get('info', 0)}", "",
           "Generated by `python tools/dialoguefx.py report`. Rules: design/rules/narrative.md.", ""]
    if rep["findings"]:
        out += ["| severity | code | where | message |", "|---|---|---|---|"]
        for f in rep["findings"]:
            if f["severity"] != "info":
                out.append(f"| {f['severity']} | {f['code']} | {f['where']} | {f['msg']} |")
    return "\n".join(out) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("cmd", choices=["check", "report", "text", "import", "scene", "new", "preview", "find"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--revision")
    ap.add_argument("--template", default="linear")
    ap.add_argument("--state")
    ap.add_argument("--choose", default="")
    ap.add_argument("--out", default="build/reports")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    ctx = N.Ctx()
    if a.cmd == "check":
        F = check_all(ctx, a.args or None)
        errs = [f for f in F if f["severity"] == "error"]
        warns = [f for f in F if f["severity"] == "warning"]
        if a.json:
            print(json.dumps(F, indent=1))
        else:
            for f in errs + warns:
                print(f"  {f['severity']:7} [{f['code']}] {f['where']}: {f['msg']}")
            print(f"{len(a.args) or len(ctx.dialogues)} dialogue(s): {len(errs)} error(s), {len(warns)} warning(s)")
            print("OK" if not errs else "FAILED")
        return 1 if errs else 0
    if a.cmd == "report":
        rep = report(ctx)
        out = ROOT / a.out
        out.mkdir(parents=True, exist_ok=True)
        (out / "dialogue_report.json").write_text(json.dumps(rep, indent=1, ensure_ascii=False), encoding="utf-8")
        (out / "dialogue_report.md").write_text(report_md(rep), encoding="utf-8")
        print(f"wrote {a.out}/dialogue_report.{{json,md}}: {rep['counts']}")
        return 0
    if a.cmd == "text":
        sys.stdout.write(to_text(load(a.args[0], ctx)["document"]))
        return 0
    if a.cmd == "import":
        did, f = a.args[0], a.args[1]
        cur = load(did, ctx)
        new = from_text(Path(f).read_text(encoding="utf-8"), cur["document"])
        if LAYOUT_KEY in cur["document"]:
            new[LAYOUT_KEY] = cur["document"][LAYOUT_KEY]
        F = validate(new, ctx)
        for x in F:
            print(f"  {x['severity']:7} [{x['code']}] {x['where']}: {x['msg']}")
        if not a.apply:
            print("preview only (add --apply --revision SHA to save)")
            print(json.dumps(new, indent=1, ensure_ascii=False)[:4000])
            return 0
        r = save(did, new, a.revision or cur["revision"], ctx)
        print(json.dumps({k: v for k, v in r.items() if k != "findings"}))
        return 0
    if a.cmd == "scene":
        p = Path(a.args[0])
        did = p.name.split(".")[0]
        level = p.parent.parent.name if p.parent.name == "scenes" else None
        doc = scene_to_dialogue(p.read_text(encoding="utf-8"), did, level, ctx)
        F = validate(doc, ctx)
        for x in F:
            print(f"  {x['severity']:7} [{x['code']}] {x['where']}: {x['msg']}")
        if a.apply:
            target = p.parent.parent / "dialogue" / f"{did}.dialogue.json"
            if target.exists():
                raise SystemExit(f"{target} exists: edit it in the Studio or with 'import' (revision-checked)")
            target.parent.mkdir(exist_ok=True)
            atomic_write(target, serialize(doc))
            print(f"wrote {target.relative_to(ROOT)}")
        else:
            print(json.dumps(doc, indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "new":
        r = create(a.args[0], a.args[1], a.template, {}, ctx)
        print(f"created {r['path']}")
        return 0
    if a.cmd == "preview":
        cfg = json.loads(Path(a.state).read_text()) if a.state else {}
        picks = [int(x) for x in a.choose.split(",") if x.strip()]
        r = preview(load(a.args[0], ctx)["document"], cfg, picks, ctx)
        print(json.dumps(r, indent=1, ensure_ascii=False))
        return 0
    if a.cmd == "find":
        for h in find(" ".join(a.args), ctx):
            print(f"{h['dialogue']}:{h['node'] or ''} [{h['kind']}] {h['text']}")
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())
