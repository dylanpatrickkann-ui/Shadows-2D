#!/usr/bin/env python3
"""Sounds of the game: what exists, where it is used, what is still a placeholder (design/rules/audio.md). Only the Godot game plays them.

    python tools/audiofx.py check                       # every sound, every use, every file (also run by validate.py)
    python tools/audiofx.py list [music|ambience|sfx|voice]
    python tools/audiofx.py needs                       # what has to be made, with where it is heard
    python tools/audiofx.py placeholders [--force]      # make the files of sounds that carry a recipe (needs ffmpeg)
    python tools/audiofx.py deliver <sound id> <file>... [--approved]   # put a produced file in place; --approved only on the author's word

Masters: content/sounds/<id>.sound.json, content/rules/audio.audio.json (which game event makes which sound, mixing), content/level_audio/
<level>_audio.level_audio.json (music and ambience of a level's rooms). Files: audio/<kind>/, placeholders in audio/placeholder/.
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KINDS = ("music", "ambience", "sfx", "voice")
STATUS = ("placeholder", "delivered", "approved")
CHANNELS = ("master", "music", "ambience", "effects", "dialogue")
FIELDS = {"format", "id", "name", "kind", "status", "files", "loop", "loop_from_s", "volume", "pitch", "voices", "cooldown_s", "range_tiles", "positional", "recipe", "brief", "source", "_notes"}
RATE = 32000


def _read(f):
    return json.loads(Path(f).read_text(encoding="utf-8"))


def library(root=ROOT):
    return {d["id"]: d for f in sorted((Path(root) / "content/sounds").glob("[a-z]*.sound.json")) for d in [_read(f)]}


def rules(root=ROOT):
    return _read(Path(root) / "content/rules/audio.audio.json")


def level_audio(root=ROOT):
    return {d["level"]: d for f in sorted((Path(root) / "content/level_audio").glob("*.level_audio.json")) for d in [_read(f)]}


def _walk(o, path=""):
    """Every audio cue in a document: (path, step, value). Steps and effects are one-key objects; lines and enemies name sounds in fields."""
    if isinstance(o, dict):
        for k, v in o.items():
            p = f"{path}/{k}"
            if len(o) == 1 and k in ("music", "ambience", "sfx", "volume"):
                yield p, k, v
            elif k == "sfx" and isinstance(v, str) and "text" in o:
                yield p, "sfx", {"id": v}
            elif k == "voice_line" and isinstance(v, str):
                yield p, "voice", {"id": v}
            elif k == "sounds" and isinstance(v, dict):
                for q, s in v.items():
                    yield f"{p}/{q}", "sfx", {"id": s}
            else:
                yield from _walk(v, p)
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from _walk(v, f"{path}[{i}]")


def uses(root=ROOT):
    """{sound id: [where]} over content; also returns the cue problems"""
    root, L, out, bad = Path(root), library(root), {}, []

    def use(i, want, where):
        if i is None:
            return
        out.setdefault(i, []).append(where)
        if i not in L:
            bad.append(f"{where}: unknown sound '{i}'")
        elif want and L[i]["kind"] != want:
            bad.append(f"{where}: '{i}' is {L[i]['kind']}, not {want}")
    for d in ("levels", "enemies", "abilities", "cinematic_templates", "staging", "quests", "ally_actions"):
        for f in sorted((root / "content" / d).rglob("*.json")):
            if f.name.startswith("_"):
                continue
            t = f.read_text(encoding="utf-8")
            if not re.search(r'"(?:music|ambience|sfx|volume|voice_line|sounds)"', t):
                continue
            rel = f.relative_to(root).as_posix()
            for p, k, v in _walk(json.loads(t)):
                if k == "volume":
                    if isinstance(v, dict) and v.get("channel") not in CHANNELS:
                        bad.append(f"{rel}{p}: channel must be one of {', '.join(CHANNELS)}")
                elif isinstance(v, dict) or v is None or isinstance(v, str):
                    i = v.get("id") if isinstance(v, dict) else v
                    if not (isinstance(i, str) and "{" in i):         # a template's parameter
                        use(i, k, rel + p)
    R = rules(root)
    for ev, v in R["events"].items():
        for i in v if isinstance(v, list) else [v]:
            use(i, "sfx", f"content/rules/audio.audio.json/events/{ev}")
    for sheet, F in R["animation"].items():
        for fr, ev in F.items():
            if ev not in R["events"]:
                bad.append(f"content/rules/audio.audio.json/animation/{sheet}/{fr}: unknown event '{ev}'")
    use(R.get("title_music"), "music", "content/rules/audio.audio.json/title_music")
    use(R["mix"].get("whispers"), "ambience", "content/rules/audio.audio.json/mix/whispers")
    levels = {f.parent.name: f for f in (root / "content/levels").glob("*/*.level.json")}
    for lv, d in level_audio(root).items():
        rel = f"content/level_audio/{lv}_audio.level_audio.json"
        if lv not in levels:
            bad.append(f"{rel}: unknown level")
            continue
        rooms = {r["id"] for r in _read(levels[lv])["rooms"]}
        for r in set(d.get("rooms", {})) - rooms:
            bad.append(f"{rel}: unknown room '{r}'")
        for name, A in [("", d), *(("/rooms/" + r, q) for r, q in d.get("rooms", {}).items())]:
            for k in ("music", "combat_music"):
                use(A.get(k), "music", f"{rel}{name}/{k}")
            for q in A.get("ambience") or []:
                use(q["sound"] if isinstance(q, dict) else q, "ambience", f"{rel}{name}/ambience")
            for q in A.get("sources") or []:
                use(q["sound"], None, f"{rel}{name}/sources")
                if not {"x", "y"} <= set(q.get("pos") or {}):
                    bad.append(f"{rel}{name}/sources: '{q['sound']}' needs pos {{x, y}}")
    return out, bad


def check(root=ROOT):
    """([errors], [warnings])"""
    err, warn, root = [], [], Path(root)
    L = library(root)
    for f in (root / "content/sounds").glob("[a-z]*.sound.json"):
        if f.name != _read(f)["id"] + ".sound.json":
            err.append(f"content/sounds/{f.name}: the file must be named after its id")
    named = set()
    for i, d in L.items():
        w = f"content/sounds/{i}.sound.json"
        if not re.fullmatch(r"[a-z][a-z0-9_]*", i):
            err.append(f"{w}: id must be snake_case")
        for k in set(d) - FIELDS:
            err.append(f"{w}: unknown field '{k}'")
        if d.get("kind") not in KINDS or d.get("status") not in STATUS:
            err.append(f"{w}: kind is one of {KINDS}, status one of {STATUS}")
            continue
        if not d.get("files"):
            err.append(f"{w}: no files")
        for p in d.get("files", []):
            named.add(p)
            f = root / p
            if not (root / "audio").is_dir():       # a copy of the content alone
                continue
            if not f.is_file():
                err.append(f"{w}: missing file {p}")
            elif f.read_bytes()[:4] != b"OggS":
                err.append(f"{w}: {p} is not an Ogg Vorbis file")
            if (d["status"] == "placeholder") != p.startswith("audio/placeholder/"):
                err.append(f"{w}: {p}: placeholders, and only they, live in audio/placeholder/")
        if d.get("loop_from_s") is not None and not d.get("loop"):
            err.append(f"{w}: loop_from_s without loop")
        if not 0 <= d.get("volume", 1) <= 2:
            err.append(f"{w}: volume is 0 to 2")
    for f in (root / "audio").rglob("*.*"):
        if f.suffix in (".ogg", ".wav", ".mp3") and f.relative_to(root).as_posix() not in named:
            warn.append(f"{f.relative_to(root).as_posix()}: no sound uses this file")
    used, bad = uses(root)
    err += bad
    warn += [f"content/sounds/{i}.sound.json: nothing plays it" for i in L if i not in used]
    n = sum(d["status"] == "placeholder" for d in L.values())
    if n:
        warn.append(f"audio: {n} of {len(L)} sounds are placeholders (python tools/audiofx.py needs)")
    return err, warn


# ------------------------------------------------------------------ the Studio's "Sound" tab
def studio(root=ROOT):
    used = uses(root)[0]
    return {"sounds": [{k: d.get(k) for k in ("id", "name", "kind", "status", "files", "brief", "volume")} | {"uses": used.get(i, [])} for i, d in library(root).items()], "levels": level_audio(root)}


def save_level(level, doc, was, root=ROOT):
    """Writes a level's music and ambience; was: the document the editor had loaded (null: none). Refused, and nothing written, when it does not check."""
    f = Path(root) / f"content/level_audio/{level}_audio.level_audio.json"
    now = _read(f) if f.exists() else None
    if now != was:
        raise ValueError(f"{f.name} changed on disk. Reload it before saving.")
    before = f.read_bytes() if f.exists() else None
    f.write_text(json.dumps({"format": "shadows2d.level_audio/1", "id": level + "_audio", "level": level} | {k: v for k, v in doc.items() if k not in ("format", "id", "level")}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    bad = [e for e in check(root)[0] if f.name in e]
    if bad:
        f.write_bytes(before) if before is not None else f.unlink()
        raise ValueError("\n".join(bad))
    return _read(f)


# ------------------------------------------------------------------ placeholders: made from arithmetic, no recordings
def synth(recipe, seed):
    import numpy as np
    r = np.random.default_rng(seed)
    kind = recipe["make"]
    g = recipe.get
    sec = g("sec", {"loop": 12, "music": 24}.get(kind, .4))
    n = int(sec * RATE)
    t = np.arange(n) / RATE

    def band(x, lo, hi):
        F = np.fft.rfft(x)
        f = np.fft.rfftfreq(len(x), 1 / RATE)
        return np.fft.irfft(F * (1 / (1 + (lo / np.maximum(f, 1e-3)) ** 4)) * (1 / (1 + (f / hi) ** 4)), len(x))
    noise = lambda lo, hi: (lambda x: x / (np.abs(x).max() + 1e-9))(band(r.standard_normal(n), lo, hi))      # noqa: E731
    fall = lambda d: np.exp(-t / d)                                                                        # noqa: E731
    lo, hi = g("band", [200, 4000])
    if kind == "hit":          # a body of noise and a low knock
        x = noise(lo, hi) * fall(g("decay", .06)) + g("knock", .8) * np.sin(2 * np.pi * g("hz", 90) * t * (1 + .6 * fall(.03))) * fall(g("decay", .06) * 1.6)
    elif kind == "sweep":      # air moved
        x = noise(lo, hi) * np.sin(np.pi * np.minimum(1, t / sec)) ** 2
        f = np.linspace(g("from", 400), g("to", 1600), n)
        x = x * (.6 + .4 * np.sin(2 * np.pi * np.cumsum(f) / RATE))
    elif kind == "tone":       # partials that ring
        x = sum(np.sin(2 * np.pi * h * (1 + .001 * i) * t) * fall(g("decay", .2) / (1 + .4 * i)) / (1 + i) for i, h in enumerate(g("hz", [660])))
    elif kind == "steps":      # several knocks
        x = np.zeros(n)
        for k in range(g("count", 5)):
            at = int(n * (k + r.random() * .5) / (g("count", 5) + 1))
            m = n - at
            x[at:] += (band(r.standard_normal(n), lo, hi) * 4)[:m] * np.exp(-t[:m] / g("decay", .04)) * (.5 + r.random() * .5)
    elif kind == "buzz":
        x = np.sign(np.sin(2 * np.pi * g("hz", 150) * t)) * .5 * (np.sin(2 * np.pi * g("beat", 2) * t) > 0) + .1 * noise(200, 2000)
        x = band(x, 80, 2500)
    elif kind == "dark":       # low, detuned, breathing
        x = sum(np.sin(2 * np.pi * g("hz", 70) * d * t + r.random() * 6) for d in (1, 1.013, 1.5, 2.02)) / 4 * np.sin(np.pi * t / sec) ** .6 + .5 * noise(lo, hi) * fall(g("decay", .15))
    elif kind == "loop":       # an ambience: shaped noise, a hum, now and then a detail; periodic by construction
        x = noise(lo, hi) * (1 - g("sway", .3) * (.5 + .5 * np.sin(2 * np.pi * t * g("waves", 2) / sec)))
        for h in g("hum", []):
            x = x + .25 * np.sin(2 * np.pi * round(h * sec) / sec * t)
        for _ in range(g("details", 0)):
            at, d = int(r.random() * n * .85), int(.15 * RATE)
            f = r.uniform(*g("detail_hz", [600, 1400]))
            q = min(d, n - at)
            x[at:at + q] += .35 * np.sin(2 * np.pi * f * t[:q]) * np.sin(np.pi * t[:q] * RATE / d) ** 2
    elif kind == "music":      # held chords and a slow figure over them; ends where it began
        roots, x = g("chords", [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]), np.zeros(n)
        bar = n // len(roots)
        hz = lambda m: 440 * 2 ** ((m - 69) / 12)                                                          # noqa: E731
        env = np.sin(np.pi * np.arange(bar) / bar) ** .5
        tb = np.arange(bar) / RATE
        for i, ch in enumerate(roots):
            y = sum(np.sin(2 * np.pi * hz(m) * tb) + .3 * np.sin(4 * np.pi * hz(m) * tb + 1) for m in ch) / len(ch) * env * .6
            beats = g("beats", 4)
            for b in range(beats):
                a = b * bar // beats
                m = bar - a
                y[a:] += .4 * np.sin(2 * np.pi * hz(ch[b % len(ch)] + 12) * tb[:m]) * np.exp(-tb[:m] / g("ring", .5)) * np.minimum(1, (bar - a - np.arange(m)) / 800)
                if g("drum"):
                    y[a:] += .8 * np.sin(2 * np.pi * 55 * tb[:m]) * np.exp(-tb[:m] / .09)
            x[i * bar:(i + 1) * bar] += y
    else:
        raise SystemExit(f"unknown recipe '{kind}'")
    if kind not in ("loop", "music"):
        x = x * np.minimum(1, (n - np.arange(n)) / (RATE * .02))
        x = x * np.minimum(1, np.arange(n) / (RATE * .002))
    return x / (np.abs(x).max() + 1e-9) * g("level", .7)


def placeholders(force=False):
    import numpy as np
    made = 0
    for i, d in library().items():
        if d["status"] != "placeholder":
            continue
        for k, p in enumerate(d["files"]):
            f = ROOT / p
            if f.exists() and not force:
                continue
            f.parent.mkdir(parents=True, exist_ok=True)
            x = synth(d["recipe"], [k, *i.encode()])
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", "-map_metadata", "-1", "-metadata", f"title=PLACEHOLDER {i}", "-fflags", "+bitexact", "-flags:a", "+bitexact",
                            "-c:a", "libvorbis", "-q:a", "2", str(f)], input=(np.clip(x, -1, 1) * 32767).astype("<i2").tobytes(), check=True)
            made += 1
    print(f"{made} placeholder files made")


def deliver(i, files, approved):
    f = ROOT / f"content/sounds/{i}.sound.json"
    if not f.exists():
        raise SystemExit(f"no sound '{i}': python tools/new.py sound {i}")
    d = _read(f)
    out = []
    for k, src in enumerate(files):
        src = Path(src)
        to = ROOT / "audio" / d["kind"] / (i + (f"_{k + 1}" if len(files) > 1 else "") + ".ogg")
        to.parent.mkdir(parents=True, exist_ok=True)
        if src.read_bytes()[:4] == b"OggS":
            shutil.copy2(src, to)
        else:
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-c:a", "libvorbis", "-q:a", "6", str(to)], check=True)
        out.append(to.relative_to(ROOT).as_posix())
    for p in d["files"]:
        if p.startswith("audio/placeholder/"):
            (ROOT / p).unlink(missing_ok=True)
    d |= {"files": out, "status": "approved" if approved else "delivered"}
    d.pop("recipe", None)
    f.write_text(json.dumps(d, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{i}: {', '.join(out)} ({d['status']})")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=["check", "list", "needs", "placeholders", "deliver"])
    ap.add_argument("args", nargs="*")
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--approved", action="store_true")
    a = ap.parse_args()
    if a.command == "placeholders":
        return placeholders(a.force)
    if a.command == "deliver":
        return deliver(a.args[0], a.args[1:], a.approved)
    if a.command == "check":
        err, warn = check()
        print(*[f"warning: {q}" for q in warn], *[f"ERROR: {q}" for q in err], sep="\n")
        print("OK" if not err else f"{len(err)} errors")
        return 1 if err else 0
    used = uses()[0]
    for i, d in library().items():
        if (a.args and d["kind"] not in a.args) or (a.command == "needs" and d["status"] != "placeholder"):
            continue
        print(f"{d['kind']:9} {i:26} {d['status']:12} {d.get('name', '')}" + (f"\n{'':10}{d.get('brief', '')}\n{'':10}heard: {', '.join(used.get(i, ['nowhere']))[:200]}" if a.command == "needs" else f"  ({len(used.get(i, []))} uses)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
