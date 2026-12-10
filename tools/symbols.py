#!/usr/bin/env python3
"""Phase 7C engine symbol index: find implementation code without reading the whole engine.

    ./shadows symbols build                    # (re)index; incremental by file hash -> build/symbols/index.json
    ./shadows symbols find <name|regex>        # definitions (file:line, kind, subsystem), compact
    ./shadows symbols callers <name>           # who calls / references it (confirmed vs heuristic vs dynamic)
    ./shadows symbols dependencies <name>      # what it calls / reads
    ./shadows symbols subsystem <name>         # every symbol of a subsystem (tools/subsystems.json)
    ./shadows symbols show <name> [--lines N]  # the definition's source excerpt
    ./shadows symbols map <index.html line>    # built page line -> source file:line (include blocks)
    options: --json

Sources: the engine's <script> in engine/prototype/index.code.html, engine/shared/*.js, tools/*.py, tools/room_editor
JS. JavaScript is read with a token-level scanner (strings, template literals, regex literals and comments are skipped
correctly; no regular expressions over raw text), Python with the ast module. Definitions: function declarations,
top-level const/let/var (with arrow-function detection), object-literal members of top-level objects (AM.evict),
the public members returned by the shared IIFE modules (QuestFX.journal), Python functions and classes.
References are identifier tokens:
  confirmed  - a bare identifier matching a definition, or Obj.member where Obj is an indexed object;
  heuristic  - x.member where x is not an indexed object but member names one definition;
  dynamic    - names that only reach code through dispatch tables (objects whose values are functions, e.g.
               UTIL_HANDLERS) or string-keyed calls: flagged, never presented as confirmed edges.
Tests are associated by token references in tests/** (regression probes, integration scenarios, node and Python tests).
"""
import ast
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build/symbols/index.json"
SUBSYS = ROOT / "tools/subsystems.json"
ENGINE = "engine/prototype/index.code.html"
JS_SOURCES = [ENGINE] + sorted(str(p.relative_to(ROOT)) for p in (ROOT / "engine/shared").glob("*.js")) + \
    sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tools/room_editor").glob("*.js"))
PY_SOURCES = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "tools").glob("*.py"))
TEST_GLOBS = ["tests/**/*.js", "tests/**/*.cjs", "tests/**/*.py", "tools/room_editor/test_*.py"]
KEYWORDS = set("""break case catch class const continue debugger default delete do else export extends finally for function if import in
instanceof let new return super switch this throw try typeof var void while with yield async await of true false null undefined
NaN Infinity""".split())
IDENT = re.compile(r"[A-Za-z_$][\w$]*")


# ------------------------------------------------------------------ JavaScript tokenizer (strings / regex / comments aware)
def js_tokens(src, line0=1):
    """Yield (kind, text, line) with kind in ident, punct, num. Strings, templates, regexes and comments are skipped
    (template ${...} expressions are tokenized)."""
    i, n, line = 0, len(src), line0
    prev = None   # last significant token, to tell a regex literal from a division
    stack = []    # template nesting: brace depth at each ${
    depth = 0
    while i < n:
        c = src[i]
        if c == "\n":
            line += 1; i += 1; continue
        if c in " \t\r":
            i += 1; continue
        if src.startswith("//", i):
            j = src.find("\n", i); i = n if j < 0 else j; continue
        if src.startswith("/*", i):
            j = src.find("*/", i + 2); j = n if j < 0 else j + 2; line += src.count("\n", i, j); i = j; continue
        if c in "'\"":
            j = i + 1
            while j < n and src[j] != c:
                if src[j] == "\\": j += 1
                elif src[j] == "\n": break
                j += 1
            i = j + 1; prev = ("str", c); continue
        if c == "`" or (c == "}" and stack and stack[-1] == depth):
            if c == "}":
                stack.pop()
            j = i + 1
            while j < n:
                if src[j] == "\\": j += 2; continue
                if src[j] == "`": j += 1; break
                if src.startswith("${", j):
                    stack.append(depth); j += 2; break
                if src[j] == "\n": line += 1
                j += 1
            i = j; prev = ("str", "`"); continue
        if c == "/":
            regex_ok = prev is None or (prev[0] == "punct" and prev[1] not in (")", "]", "}")) or (prev[0] == "ident" and prev[1] in ("return", "typeof", "case", "do", "else", "in", "of", "void", "yield", "await", "delete", "instanceof", "new"))
            if regex_ok:
                j, cls = i + 1, False
                while j < n:
                    if src[j] == "\\": j += 2; continue
                    if src[j] == "[": cls = True
                    elif src[j] == "]": cls = False
                    elif src[j] == "/" and not cls: break
                    elif src[j] == "\n": break
                    j += 1
                j += 1
                while j < n and src[j].isalpha(): j += 1
                i = j; prev = ("str", "/"); continue
        m = IDENT.match(src, i)
        if m:
            t = m.group(0); i = m.end(); prev = ("ident", t); yield ("ident", t, line); continue
        if c.isdigit():
            j = i + 1
            while j < n and (src[j].isalnum() or src[j] in "._"): j += 1
            i = j; prev = ("num", ""); continue
        if c == "{": depth += 1
        elif c == "}": depth -= 1
        if src.startswith("=>", i):
            prev = ("punct", "=>"); yield ("punct", "=>", line); i += 2; continue
        prev = ("punct", c); yield ("punct", c, line); i += 1


def _engine_script(text):
    a = text.index("<script>") + len("<script>")
    b = text.rindex("</script>")
    return text[a:b], text.count("\n", 0, a) + 1


# Objects built inside a shared module's factory that the engine uses under another global name: index their members
# under that name so engine references resolve (engine/shared/assetfx.js builds the engine's AM; Phase 7C extraction).
OBJECT_ALIASES = {"engine/shared/assetfx.js": {"AM": "AM"}}


def js_index(rel, text):
    """Definitions and raw reference lists for one JS source."""
    if rel == ENGINE:
        src, line0 = _engine_script(text)
    else:
        src, line0 = text, 1
    toks = list(js_tokens(src, line0))
    defs, refs = [], []
    depth = 0
    pdepth = 0               # ( and [ nesting: object members are only read at the object's own paren depth
    objstack = []            # (name, depth, pdepth) of top-level object literals being read (AM={...})
    module = None            # const X=(()=>{ ... return {...} })() : X
    mod_depth = None
    fn_stack = []            # (symbol name, depth when its body opened)
    pending_fn = None
    locals_ = {}             # function -> names declared or bound as parameters inside it (shadowing globals)
    n = len(toks)

    def params(j, owner):
        # identifiers between toks[j] == "(" and its matching ")" are parameters of `owner`
        d2 = 0
        while j < n:
            tk = toks[j]
            if tk[1] == "(": d2 += 1
            elif tk[1] == ")":
                d2 -= 1
                if d2 == 0: break
            elif tk[0] == "ident" and tk[1] not in KEYWORDS:
                locals_.setdefault(owner, set()).add(tk[1])
            j += 1
    for i, (k, t, ln) in enumerate(toks):
        nxt = toks[i + 1] if i + 1 < n else (None, None, None)
        nx2 = toks[i + 2] if i + 2 < n else (None, None, None)
        prv = toks[i - 1] if i else (None, None, None)
        if k == "punct" and t == "=>" and fn_stack:
            own = fn_stack[-1][0]
            if prv[0] == "ident":
                locals_.setdefault(own, set()).add(prv[1])
            elif prv[1] == ")":
                j, d2 = i - 1, 0
                while j >= 0:
                    if toks[j][1] == ")": d2 += 1
                    elif toks[j][1] == "(":
                        d2 -= 1
                        if d2 == 0: break
                    elif toks[j][0] == "ident" and toks[j][1] not in KEYWORDS:
                        locals_.setdefault(own, set()).add(toks[j][1])
                    j -= 1
            continue
        if k == "punct" and t in "([":
            pdepth += 1
            continue
        if k == "punct" and t in ")]":
            pdepth -= 1
            continue
        if k == "punct" and t == "{":
            depth += 1
            if pending_fn is not None:
                fn_stack.append((pending_fn, depth)); pending_fn = None
            continue
        if k == "punct" and t == "}":
            if fn_stack and fn_stack[-1][1] == depth:
                fn_stack.pop()
            if objstack and objstack[-1][1] == depth and objstack[-1][2] == pdepth:
                objstack.pop()
            depth -= 1
            continue
        owner = fn_stack[-1][0] if fn_stack else None
        if k != "ident":
            continue
        top = depth <= (1 if rel == ENGINE else 0) or (module and depth <= mod_depth + 1)
        # Object.assign(NAME,{ key(){..}, .. }) at top level adds members to NAME (the engine extends AM this way, Phase 7C)
        if t == "Object" and top and not fn_stack and i + 6 < n and [x[1] for x in toks[i + 1:i + 7]][:3] == [".", "assign", "("] \
                and toks[i + 4][0] == "ident" and toks[i + 5][1] == "," and toks[i + 6][1] == "{":
            objstack.append((toks[i + 4][1], depth + 1, pdepth + 1))
            continue
        # function NAME(
        if t == "function" and nxt[0] == "ident" and nx2[1] == "(":
            name = (module + "." + nxt[1]) if module and depth > (mod_depth or 0) else nxt[1]
            if not fn_stack or top:
                defs.append({"name": name, "kind": "function", "file": rel, "line": ln, "scope": "module" if module else "global"})
                pending_fn = name
                params(i + 2, name)
            elif fn_stack:
                locals_.setdefault(fn_stack[-1][0], set()).add(nxt[1])
            continue
        alias = OBJECT_ALIASES.get(rel, {}).get(nxt[1]) if t in ("const", "let", "var") else None
        if alias and nx2[1] == "=" and i + 3 < n and toks[i + 3][1] == "{":
            defs.append({"name": alias, "kind": "object", "file": rel, "line": ln, "scope": "global", "alias_of": f"{module or ''}.{nxt[1]}".lstrip(".")})
            objstack.append((alias, depth + 1, pdepth))
            continue
        if t in ("const", "let", "var") and nxt[0] == "ident" and fn_stack and not top:
            locals_.setdefault(fn_stack[-1][0], set()).add(nxt[1])
        # const|let|var NAME =
        if t in ("const", "let", "var") and nxt[0] == "ident" and nx2[1] == "=" and (top or not fn_stack):
            name = nxt[1]
            j = i + 3
            arrow = False
            if j < n and toks[j][1] == "(":
                # arrow function or IIFE
                d2, jj = 0, j
                while jj < n:
                    if toks[jj][1] == "(": d2 += 1
                    elif toks[jj][1] == ")":
                        d2 -= 1
                        if d2 == 0: break
                    jj += 1
                arrow = jj + 1 < n and toks[jj + 1][1] == "=>"
                iife = j + 1 < n and toks[j + 1][1] == "(" and rel != ENGINE or (toks[j + 1][1] == "(" and toks[j + 2][1] == ")" and toks[j + 3][1] == "=>")
                if iife and not module and rel.startswith("engine/shared/"):
                    module, mod_depth = name, depth
                    defs.append({"name": name, "kind": "module", "file": rel, "line": ln, "scope": "global"})
                    continue
            elif j < n and toks[j][0] == "ident" and j + 1 < n and toks[j + 1][1] == "=>":
                arrow = True
            kind = "function" if arrow else ("object" if j < n and toks[j][1] == "{" else "const" if t == "const" else "variable")
            if module and depth > mod_depth:
                name = module + "." + name
            defs.append({"name": name, "kind": kind, "file": rel, "line": ln, "scope": "module" if module and "." in name else "global"})
            if kind == "object":
                objstack.append((name, depth + 1, pdepth))
            if arrow:
                pending_fn = name
                if toks[i + 3][1] == "(":
                    params(i + 3, name)
                else:
                    locals_.setdefault(name, set()).add(toks[i + 3][1])
            continue
        # object-literal members of an indexed top-level object: key(args){ | key:(..)=> | key:function
        if objstack and depth == objstack[-1][1] and pdepth == objstack[-1][2] and prv[1] in ("{", ","):
            obj = objstack[-1][0]
            if nxt[1] == "(":   # method shorthand
                defs.append({"name": f"{obj}.{t}", "kind": "method", "file": rel, "line": ln, "scope": "member"})
                pending_fn = f"{obj}.{t}"
                params(i + 1, f"{obj}.{t}")
                continue
            if nxt[1] == ":":
                v = toks[i + 2] if i + 2 < n else (None, None, None)
                is_fn = v[1] == "function" or v[1] == "(" or (v[0] == "ident" and i + 3 < n and toks[i + 3][1] == "=>")
                defs.append({"name": f"{obj}.{t}", "kind": "method" if is_fn else ("table" if v[0] == "ident" and v[1] not in KEYWORDS and v[1][0].islower() else "field"),
                             "file": rel, "line": ln, "scope": "member", **({"value": v[1]} if v[0] == "ident" else {})})
                if is_fn:
                    pending_fn = f"{obj}.{t}"
                continue
        if t in KEYWORDS:
            continue
        # references
        member = prv[1] == "."
        base = toks[i - 2][1] if member and i >= 2 and toks[i - 2][0] == "ident" else None
        call = nxt[1] == "("
        refs.append((t, base if member else None, call, ln, owner))
    # a local or parameter shadows any global of the same name (post-pass: arrow parameters are seen before "=>")
    refs = [r for r in refs if r[1] is not None or not r[4] or r[0] not in locals_.get(r[4], ())]
    return defs, refs


def py_index(rel, text):
    defs, refs = [], []
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return defs, refs
    mod = Path(rel).stem
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs.append({"name": f"{mod}.{node.name}", "kind": "function", "file": rel, "line": node.lineno, "end": node.end_lineno, "scope": "python"})
        elif isinstance(node, ast.ClassDef):
            defs.append({"name": f"{mod}.{node.name}", "kind": "class", "file": rel, "line": node.lineno, "end": node.end_lineno, "scope": "python"})
            for b in node.body:
                if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    defs.append({"name": f"{mod}.{node.name}.{b.name}", "kind": "method", "file": rel, "line": b.lineno, "end": b.end_lineno, "scope": "python"})
    def calls(body, owner):
        for node in ast.walk(body):
            if isinstance(node, ast.Call):
                f = node.func
                if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
                    refs.append((f.attr, f.value.id, True, node.lineno, owner))
                elif isinstance(f, ast.Name):
                    refs.append((f.id, None, True, node.lineno, owner))
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            calls(node, f"{mod}.{node.name}")
        elif isinstance(node, ast.ClassDef):
            for b in node.body:
                calls(b, f"{mod}.{node.name}.{b.name}" if isinstance(b, (ast.FunctionDef, ast.AsyncFunctionDef)) else f"{mod}.{node.name}")
        else:
            calls(node, None)
    return defs, refs


def _ends(defs, total_lines):
    """Definition extents (JS): to the next definition in the same file (an upper bound, good for excerpts)."""
    by = {}
    for d in defs:
        by.setdefault(d["file"], []).append(d)
    for f, L in by.items():
        L.sort(key=lambda d: d["line"])
        for a, b in zip(L, L[1:] + [None]):
            if "end" not in a:
                a["end"] = (b["line"] - 1 if b and b["line"] > a["line"] else a["line"]) if b else total_lines.get(f, a["line"])


def subsystems():
    return json.loads(SUBSYS.read_text()) if SUBSYS.is_file() else {"subsystems": {}}


def subsystem_of(d, S=None):
    S = S or subsystems()
    for sid, s in S["subsystems"].items():
        if d["file"] in s.get("files", []) and not s.get("symbols"):
            return sid
        if any(re.fullmatch(p, d["name"]) for p in s.get("symbols", [])) and (not s.get("files") or d["file"] in s["files"] or d["file"] == ENGINE):
            return sid
    for sid, s in S["subsystems"].items():
        if d["file"] in s.get("files", []):
            return sid
    return None


def build(force=False):
    old = json.loads(OUT.read_text()) if OUT.is_file() and not force else {}
    hashes, per = {}, {}
    total = {}
    for rel in JS_SOURCES + PY_SOURCES:
        p = ROOT / rel
        if not p.is_file():
            continue
        text = p.read_text(encoding="utf-8", errors="replace")
        h = hashlib.sha256(text.encode("utf-8")).hexdigest()[:16]
        hashes[rel] = h
        total[rel] = text.count("\n") + 1
        if old.get("files", {}).get(rel, {}).get("sha") == h:
            per[rel] = old["files"][rel]
            continue
        defs, refs = (js_index if rel.endswith(".js") or rel.endswith(".html") else py_index)(rel, text)
        per[rel] = {"sha": h, "defs": defs, "refs": refs, "lines": total[rel]}
    defs = [d for f in per.values() for d in f["defs"]]
    _ends(defs, total)
    S = subsystems()
    by_name = {}
    for d in defs:
        d["subsystem"] = subsystem_of(d, S)
        by_name.setdefault(d["name"], []).append(d)
    members = {}
    for d in defs:
        if "." in d["name"] and d["scope"] in ("member", "module"):
            members.setdefault(d["name"].rsplit(".", 1)[1], []).append(d["name"])
    objects = {d["name"] for d in defs if d["kind"] in ("object", "module")}
    tables = {d["name"].split(".")[0] for d in defs if d["kind"] == "table"}
    dyn_targets = {d.get("value") for d in defs if d["kind"] == "table"}
    # edges
    edges = {}   # target -> [{from, file, line, kind}]
    for rel, f in per.items():
        for (t, base, call, ln, owner) in f["refs"]:
            tgt, conf = None, None
            if base == "this" and owner and "." in owner and f"{owner.rsplit('.', 1)[0]}.{t}" in by_name:
                tgt, conf = f"{owner.rsplit('.', 1)[0]}.{t}", "confirmed"
            elif base and f"{base}.{t}" in by_name:
                tgt, conf = f"{base}.{t}", "confirmed"
            elif base is None and t in by_name:
                tgt, conf = t, "confirmed"
            elif base is None and rel.endswith(".py") and f"{Path(rel).stem}.{t}" in by_name:
                tgt, conf = f"{Path(rel).stem}.{t}", "confirmed"
            elif base and rel.endswith(".py") and f"{base}.{t}" in by_name:
                tgt, conf = f"{base}.{t}", "confirmed"
            elif base and base not in objects and len(members.get(t, [])) == 1 and by_name[members[t][0]][0]["file"].endswith(".py") == rel.endswith(".py"):
                tgt, conf = members[t][0], "heuristic"
            if tgt:
                edges.setdefault(tgt, []).append({"from": owner, "file": rel, "line": ln, "kind": conf, "call": call})
    for t in dyn_targets:
        if t in by_name:
            edges.setdefault(t, []).append({"from": None, "file": None, "line": None, "kind": "dynamic", "call": True, "via": sorted(tables)})
    # tests: token references in test files
    tests = {}
    names = {d["name"].split(".")[-1] for d in defs if len(d["name"].split(".")[-1]) > 3}
    for g in TEST_GLOBS:
        for p in ROOT.glob(g):
            if "node_modules" in p.parts:
                continue
            rel = str(p.relative_to(ROOT))
            toks = set(IDENT.findall(p.read_text(encoding="utf-8", errors="replace")))
            for nm in toks & names:
                tests.setdefault(nm, set()).add(rel)
    out = {"format": "shadows2d.symbol_index/1", "files": per, "sources": hashes,
           "definitions": defs, "edges": edges, "tests": {k: sorted(v) for k, v in tests.items()},
           "stats": {"definitions": len(defs), "files": len(per), "edges": sum(len(v) for v in edges.values()),
                     "confirmed": sum(1 for v in edges.values() for e in v if e["kind"] == "confirmed"),
                     "heuristic": sum(1 for v in edges.values() for e in v if e["kind"] == "heuristic"),
                     "dynamic": sum(1 for v in edges.values() for e in v if e["kind"] == "dynamic")}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")))
    return out


def load():
    if not OUT.is_file():
        return build()
    d = json.loads(OUT.read_text())
    for rel, h in d.get("sources", {}).items():   # incremental refresh when a source changed
        p = ROOT / rel
        if p.is_file() and hashlib.sha256(p.read_text(encoding="utf-8", errors="replace").encode("utf-8")).hexdigest()[:16] != h:
            return build()
    return d


def find(idx, q):
    rx = re.compile(q if any(c in q for c in "^$*+?[]|\\") else re.escape(q) + r"$|\." + re.escape(q) + r"$")
    return [d for d in idx["definitions"] if rx.search(d["name"]) or d["name"] == q]


def tests_for(idx, name):
    return idx["tests"].get(name.split(".")[-1], [])


def callers(idx, name):
    return idx["edges"].get(name, [])


def dependencies(idx, name):
    out = {}
    for tgt, es in idx["edges"].items():
        for e in es:
            if e.get("from") == name:
                out.setdefault(tgt, e["kind"])
    return out


def excerpt(d, lines=40):
    p = ROOT / d["file"]
    L = p.read_text(encoding="utf-8", errors="replace").splitlines()
    a, b = d["line"] - 1, min(d.get("end", d["line"]), d["line"] - 1 + lines)
    return "\n".join(x if len(x) <= 400 else x[:400] + " …" for x in L[a:b])


def source_map(html=ROOT / "engine/prototype/index.html"):
    """Built page line -> (source file, line). Include blocks (/*@include-begin f*/ ... /*@include-end f*/) map to
    engine/shared/*; every other line is aligned to engine/prototype/index.code.html (difflib matching blocks: the build
    injects data constants that the code copy may hold over several lines). Cached in build/symbols/sourcemap.json."""
    import difflib
    built = Path(html).read_text(encoding="utf-8")
    code = (ROOT / ENGINE).read_text(encoding="utf-8")
    key = hashlib.sha256((built + "\0" + code).encode("utf-8")).hexdigest()[:16]
    cp = OUT.parent / "sourcemap.json"
    if cp.is_file():
        c = json.loads(cp.read_text())
        if c.get("key") == key:
            return c
    B, C = built.split("\n"), code.split("\n")
    inc = []
    for m in re.finditer(r"/\*@include-begin ([\w./-]+)\*/\n(.*?)\n/\*@include-end \1\*/", built, re.S):
        b_line = built.count("\n", 0, m.start(2)) + 1
        inc.append([b_line, b_line + m.group(2).count("\n"), m.group(1)])
    sm = difflib.SequenceMatcher(None, C, B, autojunk=False)
    blocks = [[b + 1, a + 1, n] for a, b, n in sm.get_matching_blocks() if n]   # built start, code start, length
    out = {"key": key, "includes": inc, "blocks": blocks}
    cp.parent.mkdir(parents=True, exist_ok=True)
    cp.write_text(json.dumps(out))
    return out


def map_line(n, sm=None):
    sm = sm or source_map()
    for a, b, f in sm["includes"]:
        if a <= n <= b:
            return f, n - a + 1
    best = None
    for bs, cs, ln in sm["blocks"]:
        if bs <= n < bs + ln:
            return ENGINE, cs + (n - bs)
        if bs <= n:
            best = (bs, cs, ln)
    if best:   # inside an injected constant: the nearest preceding code line (the constant's declaration)
        return ENGINE, best[1] + best[2] - 1
    return ENGINE, n


def main(argv):
    js = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    cmd = argv[0] if argv else "build"
    if cmd == "build":
        d = build(force="--force" in argv)
        print(json.dumps(d["stats"]) if js else f"indexed {d['stats']['definitions']} definitions in {d['stats']['files']} files; edges: {d['stats']['confirmed']} confirmed, {d['stats']['heuristic']} heuristic, {d['stats']['dynamic']} dynamic → {OUT.relative_to(ROOT)}")
        return 0
    idx = load()
    q = argv[1] if len(argv) > 1 else ""
    if cmd == "find":
        rows = find(idx, q)
        if js:
            print(json.dumps(rows, indent=1))
        else:
            for d in rows[:40]:
                print(f"{d['name']:36} {d['kind']:8} {d['file']}:{d['line']}" + (f"  [{d['subsystem']}]" if d.get("subsystem") else "") + (f"  tests: {', '.join(Path(t).name for t in tests_for(idx, d['name'])[:4])}" if tests_for(idx, d['name']) else ""))
            print(f"({len(rows)} definition(s))")
        return 0 if rows else 1
    if cmd == "callers":
        rows = callers(idx, q) or [e for d in find(idx, q) for e in callers(idx, d["name"])]
        if js:
            print(json.dumps(rows, indent=1))
        else:
            agg = {}
            for e in rows:
                k = (e["kind"], e.get("from") or "(top level)", e.get("file"))
                agg.setdefault(k, []).append(e.get("line"))
            for (kind, frm, f), ls in sorted(agg.items(), key=lambda x: (x[0][0], x[0][2] or "", x[0][1])):
                print(f"{kind:9} {frm:34} {f}:{','.join(str(x) for x in ls[:6])}{' …' if len(ls) > 6 else ''}" if f else f"{kind:9} via dispatch table(s) {', '.join(rows[0].get('via', []))}")
            print(f"({len(rows)} reference(s))")
        return 0
    if cmd == "dependencies":
        names = [d["name"] for d in find(idx, q)] or [q]
        out = {n: dependencies(idx, n) for n in names}
        print(json.dumps(out, indent=1) if js else "\n".join(f"{n}: " + ", ".join(f"{t}{'' if k == 'confirmed' else ' (' + k + ')'}" for t, k in sorted(v.items())) for n, v in out.items()))
        return 0
    if cmd == "subsystem":
        rows = [d for d in idx["definitions"] if d.get("subsystem") == q]
        if js:
            print(json.dumps(rows, indent=1))
        else:
            for d in rows:
                print(f"{d['name']:36} {d['kind']:8} {d['file']}:{d['line']}")
            print(f"({len(rows)} definition(s) in {q})")
        return 0
    if cmd == "show":
        n = int(argv[argv.index("--lines") + 1]) if "--lines" in argv else 40
        for d in find(idx, q)[:3]:
            print(f"// {d['name']} — {d['file']}:{d['line']}-{d.get('end')}\n{excerpt(d, n)}\n")
        return 0
    if cmd == "map":
        f, ln = map_line(int(q))
        print(f"{f}:{ln}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
