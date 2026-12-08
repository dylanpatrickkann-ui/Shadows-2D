#!/usr/bin/env python3
"""Ownership guard for the Python content generators (tools/layout_*.py, tools/steamworks_staging.py).

Generators re-create level rooms, dialogue, NPC records, cinematics and flags from code. Content can also be edited by
hand or in the room editor. This guard stops a generator from silently overwriting such edits.

Every generated unit is recorded in content/generated_ledger.json with the sha256 it had when the generator last wrote it:
  - a room of a level file          content/levels/x/x.level.json#room:<room id>
  - the level header (not rooms)    content/levels/x/x.level.json#header
  - a flag in content/flags.json    content/flags.json#flag:<flag id>
  - any other generated file        <path>#file
Policies: "generated" (the generator may rewrite it while it still matches the recorded hash) and "manual" (hand-owned:
the generator never writes it again; its output for that unit is ignored).

When a generator runs:
  - a unit it produces that equals the current file is left alone;
  - a unit that differs is written only if the current file still matches the ledger (nobody edited it since);
  - a unit edited since (or never recorded) is a CONFLICT: the current content is kept and the run exits 1;
  - a manual unit is kept as it is on disk;
  - a unit the generator no longer produces is removed only if it is its own and unchanged; otherwise it is kept;
  - a unit the generator does not own (another generator's room, another prefix's flag) is never changed.
Resolve a conflict by porting the edit into the generator (then `--force`), or by keeping the hand edit:
  python tools/generated_guard.py adopt content/levels/level5_the_study/level5_the_study.level.json#room:interview_room
  python tools/generated_guard.py status [path]          # what is generated / manual / edited since generation
  SHADOWS_FORCE_GENERATE=1 python tools/layout_x.py      # overwrite conflicts (after porting the edits)
  SHADOWS_GUARD_SEED=1 python tools/layout_x.py          # write nothing; record in-sync units, mark diverged ones manual
"""
import argparse
import hashlib
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LEDGER = ROOT / "content" / "generated_ledger.json"
KEYED = {".level.json": ("rooms", "room"), "flags.json": ("flags", "flag")}


def canon(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()).hexdigest()


def rel(path):
    p = Path(path)
    p = Path(os.path.normpath(p if p.is_absolute() else Path.cwd() / p))
    if not p.is_relative_to(ROOT) and not Path(path).is_absolute():
        p = Path(os.path.normpath(ROOT / path))   # repo-relative path given from another working directory
    try:
        return p.relative_to(ROOT).as_posix()
    except ValueError:
        return p.as_posix()


def keyed_for(path):
    name = Path(path).name
    for suffix, k in KEYED.items():
        if name.endswith(suffix):
            return k
    return None


def units(doc, keyed):
    """{unit key: value} of a document (rooms/flags individually, the rest as the header)."""
    if doc is None:
        return {}
    if not keyed or not isinstance(doc, dict) or not isinstance(doc.get(keyed[0]), list):
        return {"file": doc}
    lst, kind = keyed
    out = {"header": {k: v for k, v in doc.items() if k != lst}}
    for item in doc[lst]:
        out[f"{kind}:{item.get('id')}"] = item
    return out


def assemble(new_doc, chosen, keyed, cur_doc, order_cur):
    if "file" in chosen:
        return chosen["file"]
    lst, kind = keyed
    out = dict(chosen["header"])
    items, seen = [], {"header"}
    for item in new_doc[lst]:
        k = f"{kind}:{item.get('id')}"
        if k in chosen and k not in seen:
            items.append(chosen[k]); seen.add(k)
    # units kept from disk that the generator did not produce: back at their old position
    for i, k in enumerate(order_cur):
        if k in chosen and k not in seen:
            prev = next((order_cur[j] for j in range(i - 1, -1, -1) if order_cur[j] in seen), None)
            at = next((n + 1 for n, it in enumerate(items) if f"{kind}:{it.get('id')}" == prev), 0) if prev else 0
            items.insert(at, chosen[k]); seen.add(k)
    # keep the original key order of the document
    res = {}
    for k in (cur_doc or new_doc):
        if k == lst:
            res[lst] = items
        elif k in out:
            res[k] = out[k]
    for k, v in out.items():
        res.setdefault(k, v)
    res.setdefault(lst, items)
    return res


def load_ledger():
    if LEDGER.is_file():
        return json.loads(LEDGER.read_text(encoding="utf-8"))
    return {"format": "shadows2d.generated_ledger/1", "units": {}}


def save_ledger(led):
    led["_notes"] = ("Written by tools/generated_guard.py. Which content units the Python generators own and the sha256 each "
                     "had when last generated. policy manual = hand-owned, never regenerated. Do not edit hashes by hand; "
                     "use `python tools/generated_guard.py adopt <unit>`.")
    led["units"] = dict(sorted(led["units"].items()))
    data = {"format": led.get("format", "shadows2d.generated_ledger/1"), "_notes": led["_notes"], "units": led["units"]}
    atomic_write(LEDGER, json.dumps(data, indent=1, ensure_ascii=False) + "\n")


def atomic_write(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    mode = (path.stat().st_mode & 0o777) if path.exists() else 0o644
    fd, tmp = tempfile.mkstemp(prefix=".gen-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.chmod(tmp, mode)
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


class Guard:
    """g = Guard(__file__); g.write(path, obj, indent=1); g.prune(old_paths); g.finish()"""

    def __init__(self, generator, force=None, seed=None):
        self.gen = rel(generator)
        self.force = os.environ.get("SHADOWS_FORCE_GENERATE") == "1" if force is None else force
        self.seed = os.environ.get("SHADOWS_GUARD_SEED") == "1" if seed is None else seed
        self.led = load_ledger()
        self.conflicts, self.kept, self.notes, self.written, self.prunable = [], [], [], set(), []

    def write(self, path, obj, indent=1, ensure_ascii=False, owns=None, keyed="auto"):
        """Write a generated JSON document unit by unit. owns(unit key) -> bool limits what this generator may change."""
        path = Path(path)
        r = rel(path)
        self.written.add(r)
        kd = keyed_for(path) if keyed == "auto" else keyed
        cur_doc = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else None
        new_u, cur_u = units(obj, kd), units(cur_doc, kd)
        if "file" in new_u and "file" not in cur_u and cur_u:
            cur_u = {"file": cur_doc}
        own = owns or (lambda k: True)
        chosen, U = {}, self.led["units"]
        for k, n in new_u.items():
            key = f"{r}#{k}"
            c = cur_u.get(k)
            e = U.get(key)
            if not own(k):
                if c is not None and canon(c) != canon(n):
                    self.notes.append(f"{key}: not owned by {self.gen}; kept as on disk")
                chosen[k] = c if c is not None else n
                continue
            if self.seed:
                chosen[k] = c if c is not None else n
                if c is None:
                    continue
                if canon(c) == canon(n):
                    U[key] = {"generator": self.gen, "policy": "generated", "sha256": canon(c)}
                else:
                    U[key] = {"generator": self.gen, "policy": "manual", "sha256": canon(c),
                              "note": "differed from the generator output when the ledger was seeded"}
                    self.kept.append(key)
                continue
            if e and e.get("policy") == "manual" and c is not None:
                chosen[k] = c
                if canon(c) != canon(n):
                    self.kept.append(key)
                continue
            if c is None or canon(c) == canon(n) or self.force or (e and e.get("generator") == self.gen and canon(c) == e.get("sha256")):
                chosen[k] = n
                U[key] = {"generator": self.gen, "policy": "generated", "sha256": canon(n)}
                continue
            chosen[k] = c
            why = "edited since it was generated" if e else "not generated before (no ledger entry)"
            self.conflicts.append(f"{key}: {why}")
        order_cur = list(cur_u)
        for k, c in cur_u.items():
            if k in new_u:
                continue
            key = f"{r}#{k}"
            e = U.get(key)
            if own(k) and not self.seed and e and e.get("generator") == self.gen and e.get("policy") == "generated" and canon(c) == e.get("sha256"):
                U.pop(key, None)       # the generator dropped its own, unedited unit
                continue
            chosen[k] = c
            if own(k) and not self.seed and e and e.get("generator") == self.gen:
                self.notes.append(f"{key}: no longer generated but edited or manual; kept")
        result = assemble(obj, chosen, kd, cur_doc, order_cur) if kd and "file" not in new_u else chosen.get("file", obj)
        same_units = cur_doc is not None and {k: canon(v) for k, v in units(result, kd).items()} == {k: canon(v) for k, v in cur_u.items()}
        if self.seed or same_units:   # only the order differs, or nothing at all: keep the file byte for byte
            return
        text = json.dumps(result, indent=indent, ensure_ascii=ensure_ascii) + "\n"
        if not path.is_file() or path.read_text(encoding="utf-8") != text:
            atomic_write(path, text)

    def prune(self, paths):
        """Files a generator used to delete before rewriting: removed at finish() only if owned, unchanged and not rewritten."""
        self.prunable += [Path(p) for p in paths]

    def finish(self):
        U = self.led["units"]
        for p in self.prunable:
            r = rel(p)
            if r in self.written or not p.is_file():
                continue
            e = U.get(f"{r}#file")
            doc = json.loads(p.read_text(encoding="utf-8"))
            if self.seed:
                continue
            if e and e.get("generator") == self.gen and e.get("policy") == "generated" and canon(doc) == e.get("sha256"):
                p.unlink()
                U.pop(f"{r}#file", None)
            else:
                self.notes.append(f"{r}: stale file not produced by {self.gen} but edited, manual or unrecorded; kept")
        save_ledger(self.led)
        for n in self.notes:
            print("  guard note:", n, file=sys.stderr)
        for k in self.kept:
            print("  guard: kept manual", k, file=sys.stderr)
        if self.conflicts:
            print(f"\n{self.gen}: {len(self.conflicts)} unit(s) were changed by hand since they were generated and were NOT "
                  "overwritten:", file=sys.stderr)
            for c in self.conflicts:
                print("  CONFLICT", c, file=sys.stderr)
            print("Port the edits into the generator and re-run with SHADOWS_FORCE_GENERATE=1, or keep them with\n"
                  "  python tools/generated_guard.py adopt <unit>", file=sys.stderr)
            sys.exit(1)
        if self.seed:
            print(f"{self.gen}: ledger seeded (nothing written)", file=sys.stderr)


# ---------------------------------------------------------------- queries (editor, CLI)
def ownership(path):
    """{unit key: {generator, policy, state}} for one file; state: in_sync | edited | manual."""
    r = rel(path)
    led = load_ledger()["units"]
    cur = units(json.loads((ROOT / r).read_text(encoding="utf-8")), keyed_for(r)) if (ROOT / r).is_file() else {}
    out = {}
    for key, e in led.items():
        if not key.startswith(r + "#"):
            continue
        k = key[len(r) + 1:]
        state = "manual" if e.get("policy") == "manual" else ("in_sync" if k in cur and canon(cur[k]) == e.get("sha256")
                                                               else "edited" if k in cur else "missing")
        out[k] = {"generator": e.get("generator"), "policy": e.get("policy"), "state": state}
    return out


def adopt(unit, note=None):
    led = load_ledger()
    e = led["units"].get(unit)
    if not e:
        raise SystemExit(f"{unit} is not a generated unit (see `python tools/generated_guard.py status`).")
    path, k = unit.split("#", 1)
    cur = units(json.loads((ROOT / path).read_text(encoding="utf-8")), keyed_for(path)).get(k)
    e.update({"policy": "manual", "sha256": canon(cur) if cur is not None else e.get("sha256"),
              "note": note or "adopted as hand-owned; the generator no longer writes it"})
    save_ledger(led)
    return e


def main():
    ap = argparse.ArgumentParser(description="Generated-content ownership ledger.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("status")
    s.add_argument("path", nargs="?")
    a = sub.add_parser("adopt")
    a.add_argument("unit", nargs="+")
    a.add_argument("--note")
    args = ap.parse_args()
    if args.cmd == "adopt":
        for u in args.unit:
            adopt(u, args.note)
            print("manual:", u)
        return
    led = load_ledger()["units"]
    files = sorted({k.split("#")[0] for k in led if not args.path or k.startswith(rel(args.path))})
    bad = 0
    for f in files:
        for k, v in sorted(ownership(f).items()):
            bad += v["state"] == "edited"
            print(f"{v['state']:8} {v['policy']:9} {f}#{k}  ({v['generator']})")
    if bad:
        print(f"\n{bad} generated unit(s) edited since generation: the generator will refuse to overwrite them.")


if __name__ == "__main__":
    main()
