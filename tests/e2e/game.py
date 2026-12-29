"""Browser session, checks and helpers shared by the end-to-end campaign scenarios (campaign.py)."""
import base64
import json
import os
import sys
from pathlib import Path
from shutil import which

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from proto_serve import PAGE_URL, host_args, serve  # noqa: E402

ANCHOR = "reset();draw();requestAnimationFrame(loop);"
CHAIN = json.loads((ROOT / "content/campaigns/book_one.campaign.json").read_text())["levels"]
CHAIN = CHAIN[:CHAIN.index("fangs_point") + 1]   # Act I. From Act II on the campaign is played in Godot, the engine that ships: engine/godot/tests/story.gd
# The reel resumes after the playable morning, so it appears twice in play order.
PLAY_ORDER = CHAIN[:2] + ["opening"] + CHAIN[2:]


class Game:
    """One browser page with the real build; its clock is pumped by the player script instead of requestAnimationFrame."""

    realtime = False   # --realtime: the page's own clock and frame loop at the player's render scale, instead of the pumped clock

    def __init__(self, pw, port, shots=None):
        self.errors, self.shots, self.n = [], shots, 0
        self.br = pw.chromium.launch(executable_path=os.environ.get("CHROME_EXECUTABLE") or which("google-chrome") or which("chromium"), args=["--no-sandbox", *host_args(port)])
        self.ctx = self.br.new_context(viewport={"width": 1100, "height": 900})
        self.page = self.ctx.new_page()
        self.page.set_default_timeout(3_600_000)
        self.page.route("http*://**", lambda r: r.abort())
        self.page.route("http://study.test/**", lambda r: r.continue_())
        self.page.add_init_script(("window.__realtime=1;window.__raf=window.requestAnimationFrame.bind(window);" if self.realtime else "window.S2D_RENDER_SCALE=1;window.requestAnimationFrame=()=>0;") +
                                  "(()=>{let s=20261225;Math.random=()=>{s=(s*1103515245+12345)%2147483648;return s/2147483648}})();")
        self.page.on("pageerror", lambda e: self.errors.append(str(e)))
        self.page.on("console", lambda m: self.errors.append("console: " + m.text) if m.type == "error" and "Failed to load resource" not in m.text and "net::ERR" not in m.text else None)
        if shots:
            self.page.expose_function("__shot", self._shot)

    def _shot(self, name, url):
        self.n += 1
        safe = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        (self.shots / f"{self.n:03d}_{safe}.jpg").write_bytes(base64.b64decode(url.split(",", 1)[1]))

    def open(self):
        self.page.goto(PAGE_URL)
        self.page.wait_for_function("typeof window.__ev==='function'")
        js = (HERE / "player.js").read_text(encoding="utf-8").replace("/*ROUTES*/", (HERE / "routes.js").read_text(encoding="utf-8"))
        assert self.ev(js) == "ok"
        return self

    def ev(self, code):
        return self.page.evaluate("c=>window.__ev(c)", code)

    def click(self, sel):
        self.page.click(sel)

    def play(self, **o):
        stop = o.pop("stop", None)
        return self.ev("BOT.play({...%s%s})" % (json.dumps(o), (",stopWhen:()=>(%s)" % stop) if stop else ",stopWhen:null"))

    def log(self, k):
        return self.ev("BOT.L." + k)

    def trace(self, s):
        if os.environ.get("E2E_TRACE"):
            print("   .", s, flush=True)

    def close(self):
        self.br.close()


class Checks:
    def __init__(self):
        self.rows = []

    def ok(self, name, v, got=None):
        self.rows.append({"name": name, "ok": bool(v), **({} if v else {"got": got})})
        print(("  PASS  " if v else "  FAIL  ") + name + ("" if v else f"  -> {json.dumps(got, default=str)[:900]}"), flush=True)
        return bool(v)


def new_game(g):
    g.open()
    g.page.evaluate("localStorage.clear()")
    g.click("#playO")


def play_on(g, **o):
    """Play until Act I ends, pressing the completion card's Continue button between its levels. Act I's own card also continues (into the
    Act II greybox): that hand-over is checked in scenarios.main and the levels behind it by tests/regression/act2_campaign.js."""
    while True:
        r = g.play(**o)
        if r["how"] == "end" and r["at"].get("next") and r["at"]["level"] != PLAY_ORDER[-1]:
            g.click("#end-next")
            continue
        return r
