#!/usr/bin/env python3
"""Phase 7C diagnostic packages: inspect and reproduce (design/rules/diagnostics.md).

    ./shadows diag show <file.diag.json>            # compact summary; stack frames mapped to source files and symbols
    ./shadows diag list                             # build/diagnostics/*.diag.json
    ./shadows diag repro <file> [--inject code.js]  # headless: load the anchor save, replay the recorded inputs with the
                                                    # recorded frame times, compare errors and end state with the package
    options: --json

Packages come from the game (Ctrl+Shift+D), the Studio playtest panel ("Export diagnostic", saved in build/diagnostics/)
or window.S2D_DIAG.export(). --inject evaluates a script in the engine scope before the replay (to re-apply a suspected
bug, or to check a fix).
"""
import json
import os
import re
import sys
from pathlib import Path
from shutil import which

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
DIR = ROOT / "build/diagnostics"


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def map_stack(stack):
    """index.html:LINE:COL frames -> source file:line and the enclosing definition (symbol index)."""
    import symbols as Y
    out = []
    try:
        sm, idx = Y.source_map(), Y.load()
    except Exception:
        return out
    for m in re.finditer(r"index\.html:(\d+):(\d+)", stack or ""):
        f, ln = Y.map_line(int(m.group(1)), sm)
        d = next((d for d in sorted(idx["definitions"], key=lambda d: -d["line"]) if d["file"] == f and d["line"] <= ln <= d.get("end", d["line"])), None)
        out.append(f"{f}:{ln}" + (f" in {d['name']}" if d else ""))
    return out


def summary(pkg):
    L = [f"{pkg.get('format')} · {pkg.get('created')} · build {(pkg.get('build') or {}).get('code_sha')}" + (f" · note: {pkg['note']}" if pkg.get("note") else ""),
         f"level {pkg.get('level')} room {pkg.get('room')} · hero {pkg.get('hero')} party {pkg.get('party')} at {pkg.get('position')}",
         f"wallet {pkg.get('wallet')} · inventory {len(pkg.get('inventory') or [])} · flags {len(pkg.get('flags') or [])}",
         f"quests: " + (", ".join(f"{q['id']}:{q['state']}" for q in pkg.get("quests") or []) or "none"),
         f"encounters: " + (", ".join(f"{e['room']}/{e['id']}:{e['state']}" for e in pkg.get("encounters") or []) or "none recorded"),
         f"followers: " + (", ".join(f"{f['id']}:{f['state']}@{f['room']}" for f in pkg.get("followers") or []) or "none"),
         f"running: event {(pkg.get('events') or {}).get('running')} · cinematic {pkg.get('cinematic')} · dialogue {bool(pkg.get('dialogue'))}",
         f"assets: {(pkg.get('assets') or {}).get('est_decoded_mb')} MB est. decoded · missing {len((pkg.get('assets') or {}).get('missing') or [])} · late {len((pkg.get('assets') or {}).get('late') or [])}"]
    h = pkg.get("history") or {}
    for e in (h.get("errors") or [])[-5:]:
        L.append(f"ERROR (frame {e['f']}, {e['kind']}): {e['message']}")
        for fr in map_stack(e.get("stack"))[:4]:
            L.append(f"    at {fr}")
    notes = h.get("notes") or []
    L.append("recent: " + " → ".join(f"{n['kind']}" + (f"({n.get('room') or n.get('quest') or n.get('npc') or n.get('code') or ''})" if any(n.get(k) for k in ('room', 'quest', 'npc', 'code')) else "") for n in notes[-12:]))
    r = pkg.get("repro") or {}
    L.append(f"repro: anchor {((r.get('anchor') or {}).get('where'))} + {r.get('frames')} frames, {len(r.get('inputs') or [])} input entries")
    return "\n".join(L)


REPLAY_JS = r"""
(async () => {
  const P = __PKG__, inj = __INJECT__;
  const out = { errors: [], page: null };
  if (inj) eval(inj);
  const R = P.repro || {};
  if (!R.anchor || !R.anchor.save) return { ok: false, reason: 'no anchor in the package' };
  if (!loadGame(R.anchor.save)) return { ok: false, reason: 'loadGame refused the anchor save' };
  DIAG.reset();
  const dts = DiagFX.dtsOf(R), byF = new Map((R.inputs || []).map(e => [e[0], e]));
  const n = Math.min(R.frames || 0, dts.length || R.frames || 0);
  let thrown = null;
  for (let i = 1; i <= n; i++) {
    const e = byF.get(i);
    keys = {}; pressed = {};
    if (e) { for (const k of (e[1] || '').split(',').filter(Boolean)) keys[k] = true; if (e[2]) Object.assign(pressed, e[2]); }
    try { step(dts[i - 1] || 1 / 60); draw(); } catch (err) { thrown = { message: String(err && err.message || err), frame: i, stack: String(err && err.stack || '') }; DIAG.error(thrown.message, thrown.stack); break; }
  }
  const H = questHost();
  return { ok: true, frames: n, thrown, errors: DIAG._state.errors.all ? DIAG._state.errors.all() : [],
    end: { level: levelIdOf(LEVEL), room: rk, hero: HERO, flags: Object.keys(S.flags).sort(), wallet: { ...S.wallet },
      quests: QuestFX.summary(H).filter(x => x.state !== 'available' && x.state !== 'unavailable').map(x => ({ id: x.id, state: x.state })) } };
})()
"""


def repro(pkg, inject=None):
    from playwright.sync_api import sync_playwright
    import harness
    from proto_serve import PAGE_URL, READY_HOOK, host_args, serve
    src = (ROOT / "engine/prototype/index.html").read_text(encoding="utf-8").replace(harness.ANCHOR, harness.ANCHOR + harness.HOOK)
    code = REPLAY_JS.replace("__PKG__", json.dumps(pkg)).replace("__INJECT__", json.dumps(inject or ""))
    errs = []
    with serve(src) as srv, sync_playwright() as pw:
        br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox", *host_args(srv.port)])
        page = br.new_page()
        page.route("http*://**", lambda r: r.abort())
        page.route("http://study.test/**", lambda r: r.continue_())
        page.add_init_script(harness.SEED)
        page.add_init_script("window.S2D_RENDER_SCALE=1;window.requestAnimationFrame=()=>0;")
        page.on("pageerror", lambda e: errs.append(str(e)))
        page.goto(PAGE_URL, timeout=90_000)
        page.wait_for_function("typeof window.__ev==='function'")
        page.evaluate(READY_HOOK)
        res = page.evaluate("c=>window.__ev(c)", code)
        br.close()
    res["page_errors"] = errs
    want = [e["message"] for e in (pkg.get("history") or {}).get("errors") or [] if e.get("kind") != "console"]
    got = [e["message"] for e in res.get("errors") or []] + ([res["thrown"]["message"]] if res.get("thrown") else [])
    res["reproduced_errors"] = sorted({w for w in want if any(w in g or g in w for g in got)})
    res["missing_errors"] = sorted(set(want) - set(res["reproduced_errors"]))
    if res.get("end"):
        e = res["end"]
        res["state_match"] = {"room": e["room"] == pkg.get("room"), "level": e["level"] == pkg.get("level"),
                              "flags": e["flags"] == sorted(pkg.get("flags") or []), "wallet": e["wallet"] == (pkg.get("wallet") or {}),
                              "quests": sorted((q["id"], q["state"]) for q in e["quests"]) == sorted((q["id"], q["state"]) for q in pkg.get("quests") or [])}
    return res


def main(argv):
    js = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    cmd = argv[0] if argv else "list"
    if cmd == "list":
        rows = sorted(DIR.glob("*.diag.json")) if DIR.is_dir() else []
        for p in rows:
            d = load(p)
            print(f"{p.relative_to(ROOT)}  {d.get('created')}  {d.get('level')}/{d.get('room')}  errors {len((d.get('history') or {}).get('errors') or [])}  {d.get('note', '')}")
        print(f"({len(rows)} package(s))")
        return 0
    pkg = load(argv[1])
    if cmd == "show":
        print(json.dumps({k: v for k, v in pkg.items() if k not in ("save", "screenshot")}, indent=1) if js else summary(pkg))
        return 0
    if cmd == "repro":
        inj = Path(argv[argv.index("--inject") + 1]).read_text() if "--inject" in argv else None
        r = repro(pkg, inj)
        if js:
            print(json.dumps(r, indent=1))
        else:
            print(f"replayed {r.get('frames')} frame(s) from the anchor; thrown: {r.get('thrown', {}) and r['thrown'].get('message') if r.get('thrown') else 'nothing'}")
            print(f"recorded errors reproduced: {r.get('reproduced_errors')}; not reproduced: {r.get('missing_errors')}")
            print(f"end state matches the package: {r.get('state_match')}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
