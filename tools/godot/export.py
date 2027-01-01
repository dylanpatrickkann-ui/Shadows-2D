#!/usr/bin/env python3
"""Desktop builds of the Godot runtime, laid out for Steam depots (design/godot/STEAM.md).

    python tools/godot/export.py                      # windows, linux and macos into build/godot/export/<platform>/
    python tools/godot/export.py linux --smoke        # + start the build and check that every campaign level draws with nothing missing

Needs $GODOT and the export templates of the same version (Editor > Manage Export Templates). A build holds the program, its small
.pck and content.pck: the masters of the campaign's levels only (no Act II drafts, no test levels), fonts and the artwork.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools/godot")]
import build_content as bc  # noqa: E402
from preview import find_godot  # noqa: E402

GD, OUT = ROOT / "engine/godot", ROOT / "build/godot/export"
GODOT = find_godot()
NAME = {"windows": "Shadows2D.exe", "linux": "Shadows2D.x86_64", "macos": "Shadows2D.zip"}


def campaign_only(data):
    """Drops the levels outside the campaign, with the dialogue and cinematics only they use. What a campaign level names stays, whichever
    folder it lives in: Level 1 plays the breakfast scene of the retired level2_breakfast."""
    keep = set(data["CAMPAIGN"]["levels"])
    away = {}
    for d in (ROOT / "content/levels").iterdir():
        if d.name in keep or not d.is_dir():
            continue
        for f in d.rglob("*.json"):
            kind = {"dialogue": "dialogue", "cinematic": "CINE"}.get(f.name.split(".")[-2])
            i = json.loads(f.read_text(encoding="utf-8")).get("id")
            if kind and i in data[kind]:
                away[kind, i] = data[kind].pop(i)
    data["levels"] = {k: v for k, v in data["levels"].items() if k in keep}
    data["tables"]["levels"] = {k: v for k, v in data["tables"]["levels"].items() if k in keep}
    data["QUESTS"] = {k: q for k, q in data["QUESTS"].items() if (q.get("scope") or {}).get("level") in keep}
    data["AUDIO"]["levels"] = {k: v for k, v in data["AUDIO"]["levels"].items() if k in keep}
    last = data["CAMPAIGN"]["levels"][-1]      # what it hands over to is not in the build: say so instead of ending on an empty card
    data["tables"]["levels"][last].setdefault("end", {"title": "To be continued", "text": "This is as far as the game goes for now."})
    text = json.dumps(data) + "".join(f.read_text(encoding="utf-8") for f in (GD / "runtime").glob("*.gd"))
    while back := [q for q in away if f'"{q[1]}"' in text]:
        for kind, i in back:
            data[kind][i] = away.pop((kind, i))
            text += json.dumps(data[kind][i])
            print(f"kept for the campaign: {kind} {i}")
    return data


def artwork(data):
    """Images the build can show. A kit is left out only when no level, table or script names one of its frames."""
    text = json.dumps({k: v for k, v in data.items() if k not in ("frames", "tables")}) + json.dumps(data["tables"]["anims"])
    text += "".join(f.read_text(encoding="utf-8") for f in GD.rglob("*.gd"))
    words = set(re.findall(r"[A-Za-z0-9_]+", text))
    kits = {}
    for n, f in data["frames"].items():
        kits.setdefault(str(data["tables"]["kit_images"][int(f.get("im", 0))]).split("#")[0], []).append(n)
    unused = {k for k, names in kits.items() if not any(n in words or re.sub(r"\d+$", "", n) in words for n in names)}
    unused -= {a["src"] for a in data["tables"]["atlases"]}      # character sheets are chosen at run time
    named = set(re.findall(r'(?:art|content)/[\w./-]+\.(?:png|webp|jpg)', text))
    named |= {"art/atlases/prototype/" + n for n in (data["PORT"]["src"], data["GFX"]["atlas"])}      # these two name a file, not a path
    return {p for p in bc.assets_of(data) if p not in unused} | named & {p for p in named if (ROOT / p).is_file()}


def plays(content):
    """Check the real Guardian on the exported masters, then replay the whole archived Act I route with the old solo fight."""
    subprocess.run([GODOT, "--headless", "--path", str(GD), "-s", "tests/guardian_support.gd", "--", str(ROOT), "--content", str(content)], check=True)
    out = OUT / "replay.json"
    subprocess.run([GODOT, "--headless", "--path", str(GD), "-s", "tests/replay.gd", "--", str(ROOT), str(out), "act1", "--legacy-guardian", "--content", str(content)],
                   check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    r = json.loads(out.read_text(encoding="utf-8"))["act1"]
    if r.get("first"):
        raise SystemExit(f"the build's content does not play like the page: {json.dumps(r['first'], ensure_ascii=False)[:400]}")
    print(f"the archived Act I route plays on the build's content ({r['steps']} steps, legacy Guardian projection); current Guardian verified separately")


def main():
    if not GODOT:
        raise SystemExit("Godot not found: set GODOT to the program (4.7 or later)")
    want = [a for a in sys.argv[1:] if not a.startswith("-")] or list(NAME)
    subprocess.run([sys.executable, str(ROOT / "tools/godot/build_content.py")], check=True)
    shutil.rmtree(OUT, ignore_errors=True)
    OUT.mkdir(parents=True)
    data = campaign_only(json.loads((GD / "data/content.json").read_text(encoding="utf-8")))
    packs = json.loads((GD / "data/packs.json").read_text(encoding="utf-8"))
    (OUT / "content.json").write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    plays(OUT / "content.json")
    if "--content-only" in sys.argv:        # the check alone (CI)
        return 0
    files = {"data/content.json": OUT / "content.json", "data/packs.json": GD / "data/packs.json"}
    for p in sorted(artwork(data)):
        files["data/" + packs[p][0] if p in packs else p] = GD / "data" / packs[p][0] if p in packs else ROOT / p
    files |= {p: ROOT / p for s in data["AUDIO"]["sounds"].values() for p in s["files"]}
    soon = sorted(i for i, s in data["AUDIO"]["sounds"].items() if s["status"] == "placeholder")
    print(f"sound: {len(data['AUDIO']['sounds'])} sounds, {len(soon)} still placeholders")
    files |= {f.relative_to(GD).as_posix(): f for f in (GD / "fonts").iterdir() if f.suffix != ".gdignore" and f.name != ".gdignore"}
    (OUT / "files.json").write_text(json.dumps({k: str(v) for k, v in files.items()}))
    subprocess.run([GODOT, "--headless", "--path", str(GD), "-s", "packaging/pack.gd", "--", str(OUT / "files.json"), str(OUT / "content.pck")], check=True, stdout=subprocess.DEVNULL)
    print(f"content.pck: {len(files)} files, {(OUT / 'content.pck').stat().st_size / 1e6:.0f} MB")
    for p in want:
        d = OUT / p
        d.mkdir()
        r = subprocess.run([GODOT, "--headless", "--path", str(GD), "--export-release", p, str(d / NAME[p])], capture_output=True, text=True)
        if not (d / NAME[p]).exists():
            raise SystemExit(f"{p}: export failed\n{r.stdout[-1500:]}{r.stderr[-1500:]}")
        if p == "macos":         # the app is a folder: the content goes inside it
            with zipfile.ZipFile(d / NAME[p], "a", zipfile.ZIP_STORED) as z:
                app = z.namelist()[0].split("/")[0]
                z.write(OUT / "content.pck", f"{app}/Contents/Resources/content.pck")
        else:
            shutil.copy2(OUT / "content.pck", d / "content.pck")
        print(f"{p}: {sum(f.stat().st_size for f in d.iterdir()) / 1e6:.0f} MB  {', '.join(sorted(f.name for f in d.iterdir()))}")
    if "--smoke" in sys.argv:
        bad = []
        for lv in data["CAMPAIGN"]["levels"]:
            cmd = [str(OUT / "linux" / NAME["linux"]), "--audio-driver", "Dummy", "--", "--level", lv, "--smoke", str(OUT / f"smoke_{lv}.png")]
            if not os.environ.get("DISPLAY"):
                cmd = ["xvfb-run", "-a", "-s", "-screen 0 1920x1088x24", *cmd]
            r = subprocess.run(cmd, cwd="/", capture_output=True, text=True, timeout=120)
            errs = [q for q in (r.stdout + r.stderr).splitlines() if q.startswith(("ERROR", "SCRIPT ERROR")) and "still in use" not in q]
            print(("ok    " if not r.returncode and not errs else "FAIL  ") + lv, *errs[:2])
            bad += [lv] if r.returncode or errs else []
        return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
