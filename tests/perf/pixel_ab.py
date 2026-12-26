#!/usr/bin/env python3
"""Fidelity check: renders the same rooms and cinematic moments on two builds and compares every pixel.

    python tests/perf/pixel_ab.py before.html after.html [--scale 2] [--levels fangs,errand] [--out build/pixel_ab]

Both pages run with every asset loaded, the same random seed and the same simulated time. Prints the shots that differ: how
many pixels, by how much. "beyond a neighbour" counts pixels whose new colour is not between the colours of the old pixel and
its eight neighbours: 0 means the only change is which of two equally near source pixels a sprite edge took. Pairs that differ by more than 2/255 anywhere are written as before | after | difference x8.
"""
import argparse, base64, io, json, os, sys
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tests" / "regression")]
from proto_serve import PAGE_URL, READY_HOOK, host_args, serve  # noqa: E402
from harness import ANCHOR, HOOK, SEED  # noqa: E402

JS = """(()=>{const dt=1/60,quiet=()=>{dlg=[];if(S.run)scriptCleanup();S.cineQ=null;if(S.cine)endCine('abort');bq=[];bcur=null;toast.t=0;banner=0;fade=0};
 finish=()=>{};const seed=()=>{let s=12345;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}};
 const shot=()=>{for(let i=0;i<30;i++)draw();return cv.toDataURL('image/png')};
 window.AB={rooms:lv=>{begin(lv);return Object.keys(ROOMS)},cines:lv=>{begin(lv);const id=levelIdOf(lv);return Object.keys(CINE).filter(c=>(!CINE[c].level||CINE[c].level===id)&&!CINE[c].attach&&ROOMS[CINE[c].room])},
  room:async(lv,h,k)=>{seed();HERO=h;begin(lv);enter(k);quiet();for(let i=0;i<3;i++){draw();await AM.pinAll()}for(let i=0;i<20;i++){step(dt);if(dlg.length)dlg=[]}quiet();t=10;return shot()},
  cine:async(lv,h,id,at)=>{seed();HERO=h;begin(lv);enter(CINE[id].room);quiet();S.seen={};if(!startCine(id))return null;const Q=S.cine;for(let i=0;i<3;i++){draw();await AM.pinAll()}if(S.cine!==Q)return null;seed();let n=0;while(S.cine&&n++<at*60){if(dlg.length&&!S.cine.block&&n%40===0)pressed=dlg[0].ch?{pick:0}:{use:1};step(dt)}if(!S.cine)return null;const u=shot();endCine('abort');quiet();return u}}})();1"""


def main():
    import numpy as np
    from PIL import Image
    from playwright.sync_api import sync_playwright
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("before"); ap.add_argument("after"); ap.add_argument("--scale", type=int, default=2)
    ap.add_argument("--levels", default="opening,morning,party,errand,arkham,sneak,study,infil,awakening,maintenance,bay,elift,skybar,fangs,littest,imptest,settest,wildtest")
    ap.add_argument("--out", default=str(ROOT / "build" / "pixel_ab")); a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    arr = lambda u: np.asarray(Image.open(io.BytesIO(base64.b64decode(u.split(",", 1)[1]))).convert("RGB")).astype(np.int16)
    ev = lambda p, c: p.evaluate("c=>window.__ev(c)", c)
    J, sides = json.dumps, []
    with sync_playwright() as pw:
        for f in (a.before, a.after):   # one build after the other: each holds every asset, two at once do not fit in 8 GB
            with serve(Path(f).read_text(encoding="utf-8").replace(ANCHOR, ANCHOR + HOOK)) as srv:
                br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox", *host_args(srv.port)])
                p = br.new_page(); p.set_default_timeout(600_000)
                p.add_init_script(SEED + f"window.S2D_RENDER_SCALE={a.scale};window.requestAnimationFrame=()=>0;")
                p.goto(PAGE_URL); p.wait_for_function("typeof window.__ev==='function'"); ev(p, "typeof AM==='object'&&(AM.pinBitmaps=true)"); p.evaluate(READY_HOOK); ev(p, JS)   # the decode path players get
                got = {}
                for lv in a.levels.split(","):
                    hero = ev(p, f"LEVELS[{J(lv)}].hero||(LEVELS[{J(lv)}].party||['evan'])[0]")
                    jobs = [(k, f"AB.room({J(lv)},{J(hero)},{J(k)})") for k in ev(p, f"AB.rooms({J(lv)})")]
                    jobs += [(f"{c}@{s}", f"AB.cine({J(lv)},{J(hero)},{J(c)},{s})") for c in ev(p, f"AB.cines({J(lv)})") for s in (1, 4)]
                    for name, code in jobs:
                        got[lv, name] = ev(p, code)
                br.close(); sides.append(got)
    rows, shots = [], 0
    for (lv, name), u in sides[0].items():
        v = sides[1].get((lv, name))
        if not u or not v:
            if bool(u) != bool(v):
                rows.append((lv, name, -1, -1, -1))
            continue
        shots += 1; x, y = arr(u), arr(v); d = np.abs(x - y).max(2)
        if d.any():
            pad = np.pad(x, ((1, 1), (1, 1), (0, 0)), "edge")
            win = np.stack([pad[i:i + x.shape[0], j:j + x.shape[1]] for i in range(3) for j in range(3)])
            out_ = ((y < win.min(0) - 2) | (y > win.max(0) + 2)).any(2)
            rows.append((lv, name, int(d.max()), int((d > 2).sum()), int(out_.sum())))
            if (d > 2).any():
                Image.fromarray(np.hstack([x, y, np.clip(np.abs(x - y) * 8, 0, 255)]).astype(np.uint8)).save(out / f"{lv}_{name.replace(',', '_').replace('@', '_')}.png")
    print(f"{shots} shots, {shots - len(rows)} identical")
    for r in sorted(rows, key=lambda r: -r[3]):
        print("  %-12s %-34s max %3d  pixels over 2/255: %7d  beyond a neighbour: %6d" % r)


if __name__ == "__main__":
    main()
