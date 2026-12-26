"""Serve the prototype and the repo's artwork over local HTTP for headless tools (harness, screenshots, previews).

The built page (engine/prototype/index.html) loads its artwork from ../../ at run time (design/rules/asset-loading.md),
so tools serve the repo root. A tool may replace the page with a patched copy (test hooks) without touching the file.
Chrome resolves the host "study.test" to this server, so pages keep a stable origin (localStorage) and every other
host can still be blocked.

    from proto_serve import serve, PAGE_URL, ready_js
    with serve(page_html=patched) as srv:          # srv.port; srv.misses lists paths that were not found
        browser = chromium.launch(args=["--no-sandbox", *host_args(srv.port)])
        page.route("http*://**", lambda r: r.abort()); page.route("http://study.test/**", lambda r: r.continue_())
        page.goto(PAGE_URL); page.evaluate(ready_js)   # all artwork loaded and pinned (tools never release assets)
"""
import contextlib
import http.server
import threading
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAGE_PATH = "/engine/prototype/index.html"
PAGE_URL = "http://study.test" + PAGE_PATH
# Await every asset (AM.pinAll) through the page's test hook; returns the asset manager summary.
READY_HOOK = "window.__ev('AM.pinAll()')"
# For pages without the __ev hook that track every Image (room editor previews): pin all artwork, then decode every image
# that has a source, repeating while loading creates more (lazy sheets, rooms built after load).
SETTLE_JS = """async()=>{const A=window.S2D_ASSETS;let n=-1;
  while(n!==window.__images.length){n=window.__images.length;await A.pinAll();
    await Promise.all(window.__images.filter(im=>im.getAttribute('src')).map(im=>im.decode().catch(()=>{})))}}"""
MIME = {".html": "text/html; charset=utf-8", ".png": "image/png", ".webp": "image/webp", ".jpg": "image/jpeg",
        ".json": "application/json", ".js": "text/javascript", ".css": "text/css", ".gif": "image/gif"}


def host_args(port):
    return [f"--host-resolver-rules=MAP study.test 127.0.0.1:{port}"]


@contextlib.contextmanager
def serve(page_html=None, root=ROOT):
    """Serve `root` on 127.0.0.1 (ephemeral port); PAGE_PATH returns page_html when given. Yields the server
    (.port, .misses: request paths that were not found, favicon excluded)."""
    body = page_html.encode("utf-8") if isinstance(page_html, str) else page_html
    root = Path(root).resolve()

    class Handler(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == PAGE_PATH and body is not None:
                data, ctype = body, MIME[".html"]
            else:
                f = (root / path.lstrip("/")).resolve()
                if root not in f.parents or not f.is_file():
                    if path != "/favicon.ico":
                        srv.misses.append(path)
                    self.send_error(404)
                    return
                data, ctype = f.read_bytes(), MIME.get(f.suffix.lower(), "application/octet-stream")
            self.send_response(200)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "max-age=3600")
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):   # the page was closed or reloaded while loading
                pass

        def log_message(self, *a):
            pass

    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    srv.port, srv.misses = srv.server_address[1], []
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    try:
        yield srv
    finally:
        srv.shutdown()
        srv.server_close()
