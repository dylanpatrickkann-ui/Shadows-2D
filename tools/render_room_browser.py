#!/usr/bin/env python3
"""Browser renderer (opt-in): render a JSON room in Chromium with the real engine, one camera frame.

The default room renderer is tools/render_room.py (Pillow, no browser). Keep this for gameplay framing checks and
for tools/render_room_parity.py.
"""
import argparse
import base64
import contextlib
import io
import json
import os
from pathlib import Path
import sys
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))

INIT = """(() => {
  window.S2D_RENDER_SCALE=window.S2D_RENDER_SCALE||1;  // PNG at game scale unless --scale 2
  let seed=12345;
  Math.random=()=>((seed=(seed*1103515245+12345)%2147483648)/2147483648);
  window.requestAnimationFrame=()=>0;
  window.__images=[];
  const Original=window.Image;
  window.Image=class extends Original {
    constructor(...args){super(...args);window.__images.push(this);}
  };
})();"""

HOOK = """
window.__captureRoom=(options)=>{
  if(options.spawn){
    const sp=room.spawns[options.spawn];
    if(!sp)throw Error('Unknown spawn: '+options.spawn);
    p.x=sp.x;p.z=sp.z;p.y=0;snapCam();
  }
  t=options.time;
  roomEditor.guides=options.guides;
  draw();roomEditor.overlay();
  return cv.toDataURL('image/png');
};
"""


def preview_source():
    from room_editor.server import preview
    with contextlib.redirect_stdout(io.StringIO()):
        code = preview()
    anchor = 'reset();draw();requestAnimationFrame(loop);'
    if code.count(anchor) != 1:
        raise ValueError('Room render hook no longer matches the engine.')
    return code.replace(anchor, HOOK + '\n' + anchor)


def render(level_path, room_id, output, *, guides=False, spawn=None, time=0,
           browser=None, scale=1):
    from playwright.sync_api import sync_playwright
    doc = json.loads(level_path.read_text(encoding='utf-8'))
    if not any(r['id'] == room_id for r in doc['rooms']):
        raise ValueError(f'Unknown room {room_id!r}; available: ' +
                         ', '.join(r['id'] for r in doc['rooms']))
    src = preview_source()
    errors = []
    with sync_playwright() as pw:
        launch = {'args': ['--no-sandbox']}
        if browser or os.environ.get('CHROME_EXECUTABLE'):
            launch['executable_path'] = browser or os.environ['CHROME_EXECUTABLE']
        br = pw.chromium.launch(**launch)
        try:
            page = br.new_page(viewport={'width': 1100, 'height': 900})
            page.add_init_script(f'window.S2D_RENDER_SCALE={int(scale)};')
            page.add_init_script(INIT)
            page.on('pageerror', lambda e: errors.append(str(e)))

            def route(request):
                url = urlparse(request.request.url)
                if url.netloc != 'room.test':
                    request.abort()
                elif url.path == '/':
                    request.fulfill(status=200, content_type='text/html', body=src)
                elif url.path.startswith('/repo/'):
                    path = (ROOT / unquote(url.path[len('/repo/'):])).resolve()
                    if path.is_relative_to(ROOT) and path.is_file():
                        request.fulfill(path=str(path))
                    else:
                        errors.append('Missing asset: ' + url.path)
                        request.abort()
                else:
                    request.abort()

            page.route('**/*', route)
            page.goto('http://room.test/', wait_until='load')
            page.wait_for_function("typeof window.__captureRoom==='function'")
            page.evaluate('args=>window.roomEditor.load(...args)', [doc, room_id])
            # Includes Images created outside the DOM and lazy painted layers.
            page.evaluate("""async()=>{
              let count=-1;
              while(count!==window.__images.length){
                count=window.__images.length;
                await Promise.all(window.__images.map(im=>im.decode()));
              }
            }""")
            url = page.evaluate('o=>window.__captureRoom(o)',
                                {'guides': guides, 'spawn': spawn, 'time': time})
            if errors:
                raise RuntimeError('; '.join(errors))
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_bytes(base64.b64decode(url.split(',', 1)[1]))
        finally:
            br.close()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('level', help='Level id or path to a level JSON file')
    p.add_argument('room', help='Room id, e.g. 0,0')
    p.add_argument('-o', '--output', type=Path)
    p.add_argument('--guides', action='store_true', help='Show placement/collision guides')
    p.add_argument('--spawn', help='Named spawn for camera/player placement')
    p.add_argument('--time', type=float, default=0, help='Fixed animation time in seconds')
    p.add_argument('--scale', type=int, choices=(1, 2), default=1,
                   help='Render scale: 1 = 960x544 frame (default), 2 = 1920x1088 (same framing, twice the resolution)')
    p.add_argument('--browser', help='Chrome/Chromium executable; defaults to Playwright Chromium')
    args = p.parse_args()
    level = Path(args.level)
    if not level.is_file():
        level = ROOT / 'content' / 'levels' / args.level / (args.level + '.level.json')
    out = args.output or ROOT / 'build' / 'room_renders' / (level.stem + '_' + args.room.replace(',', '_') + '.png')
    try:
        render(level, args.room, out, guides=args.guides, spawn=args.spawn,
               time=args.time, browser=args.browser, scale=args.scale)
    except Exception as e:
        p.exit(1, f'Render failed: {e}\n')
    print(out.resolve())


if __name__ == '__main__':
    main()
