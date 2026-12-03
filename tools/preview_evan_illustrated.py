#!/usr/bin/env python3
"""Capture an isolated Evan art experiment in the actual Haven room renderer.

Does not replace the live character, level data, or engine source. The hook and
experimental atlas are loaded only in this temporary rendering session.
"""
import argparse
import base64
import io
import json
import shutil
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
from render_room_browser import INIT, preview_source


HOOK = r"""
const experimentMeta = __EXPERIMENT_META__;
const experimentSprites = loadAtlas(experimentMeta,
 '/repo/art/atlases/prototype/evan_illustrated_preview_atlas.png');
const baselineSprites = SPR.evan;
window.__evanIllustrated = {
 frame(o) {
  SPR.evan = o.baseline ? baselineSprites : experimentSprites;
  roomEditor.guides = false;
  t = o.time;
  p.x = jx(o.x); p.z = jz(o.y); p.y = 0;
  p.face = o.face || 1;
  p.on = true; p.vx = o.walk ? 70 : 0; p.vz = p.vy = 0;
  p.anim = o.walk ? o.phase * 8 : 0;
  p.atk = p.cast = p.dash = p.pose = null;
  p.land = p.hurtT = p.inv = 0; p.hidden = false;
  keys = {}; pressed = {}; dlg = []; bcur = null;
  fade = 0; banner = 0;
  drawUI = () => {}; nearNpc = () => false;
  draw();
  return cv.toDataURL(o.png ? 'image/png' : 'image/jpeg', 0.96);
 },
 inspect() {
  return { renderScale: RS, width:cv.width, height:cv.height,
   room:rk, roomScale:room.heroScale, cameraZoom:V.zoom,
   experimentFrames:Object.keys(experimentSprites).length,
   logicalSpriteHeight:68 };
 }
};
"""


def pose_at(s):
    # One normal-size idle, three seconds walking each way, then a brief idle.
    # Speed roughly matches the generated stride rather than sliding a static pose.
    if s < 1.5:
        return dict(time=s, x=95, y=331, walk=False, face=1, phase=s)
    if s < 4.5:
        u = s - 1.5
        return dict(time=s, x=95 + u * 47, y=331, walk=True, face=1, phase=u)
    if s < 5.8:
        return dict(time=s, x=236, y=331, walk=False, face=1, phase=s)
    if s < 8.8:
        u = s - 5.8
        return dict(time=s, x=236 - u * 47, y=331, walk=True, face=-1, phase=u)
    return dict(time=s, x=95, y=331, walk=False, face=1, phase=s)


def capture(out, seconds=10, fps=24):
    from playwright.sync_api import sync_playwright
    out.mkdir(parents=True, exist_ok=True)
    meta = json.loads((ROOT / 'art/sheets/evan_illustrated_preview/atlas.json').read_text())
    hook = HOOK.replace('__EXPERIMENT_META__', json.dumps(meta))
    source = preview_source()
    anchor = 'reset();draw();requestAnimationFrame(loop);'
    assert source.count(anchor) == 1
    source = source.replace(anchor, hook + '\n' + anchor)
    errors, missing = [], []
    doc = json.loads((ROOT / 'content/levels/level1_errand/level1_errand.level.json').read_text())
    doc['rooms'] = [rm for rm in doc['rooms'] if rm['id'] == 'diner_district']
    video = out / 'evan-haven-motion.mp4'
    command = ['ffmpeg', '-y', '-hide_banner', '-loglevel', 'error',
               '-f', 'image2pipe', '-framerate', str(fps), '-vcodec', 'mjpeg', '-i', '-',
               '-an', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18',
               '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(video)]
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=shutil.which('chromium'), args=['--no-sandbox'])
        encoder = None
        try:
            page = browser.new_page(viewport={'width':1000, 'height':650})
            page.add_init_script('window.S2D_RENDER_SCALE=2;window.S2D_EVAN_2X=1;')
            page.add_init_script(INIT)
            page.on('pageerror', lambda e: errors.append(str(e)))

            def route(request):
                url = urlparse(request.request.url)
                if url.netloc != 'room.test':
                    request.abort()
                elif url.path == '/':
                    request.fulfill(status=200, content_type='text/html', body=source)
                elif url.path.startswith('/repo/'):
                    path = (ROOT / unquote(url.path[len('/repo/'):])).resolve()
                    if path.is_relative_to(ROOT) and path.is_file():
                        request.fulfill(path=str(path))
                    else:
                        missing.append(str(path.relative_to(ROOT)))
                        request.abort()
                else:
                    request.abort()

            page.route('**/*', route)
            page.goto('http://room.test/', wait_until='load')
            page.wait_for_function("typeof window.__evanIllustrated==='object'")
            page.evaluate('args=>window.roomEditor.load(...args)', [doc, 'diner_district'])
            page.evaluate('''async()=>{
             let n=-1;while(n!==window.__images.length){n=window.__images.length;
              await Promise.all(window.__images.map(im=>im.decode()));}
            }''')
            for name, options in [('evan-haven-still.png', pose_at(0.5)),
                                  ('evan-haven-walking.png', pose_at(2.5)),
                                  ('evan-haven-current-2x.png',dict(pose_at(0.5),baseline=True))]:
                options['png'] = True
                result = page.evaluate('o=>window.__evanIllustrated.frame(o)', options)
                (out/name).write_bytes(base64.b64decode(result.split(',',1)[1]))
            inspect = page.evaluate('window.__evanIllustrated.inspect()')
            print(json.dumps(inspect), flush=True)
            if errors or missing:
                raise RuntimeError(json.dumps({'errors':errors,'missing':missing}))
            encoder = subprocess.Popen(command, stdin=subprocess.PIPE)
            for i in range(round(seconds*fps)):
                result = page.evaluate('o=>window.__evanIllustrated.frame(o)', pose_at(i/fps))
                encoder.stdin.write(base64.b64decode(result.split(',',1)[1]))
                if i % (2*fps) == 0:
                    print(f'Rendered {i/fps:.0f}/{seconds:g} seconds', flush=True)
            encoder.stdin.close()
            if encoder.wait() != 0:
                raise RuntimeError('Video encoder failed')
            if errors or missing:
                raise RuntimeError(json.dumps({'errors':errors,'missing':missing}))
            inspect.update(seconds=seconds,fps=fps,errors=errors,missing=missing,
                           source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                           note='Preview-only sprite swap. Normal room scale, camera and engine drawing; scripted review motion without gameplay input.')
            (out/'verification.json').write_text(json.dumps(inspect,indent=2)+'\n')
        finally:
            if encoder and encoder.poll() is None:
                encoder.kill()
                encoder.wait()
            browser.close()
    print(video.resolve(), flush=True)


def capture_offline(out, seconds=10, fps=24):
    """Use the project's Pillow room renderer when Chromium is unavailable.

    Freeze ambient scenery for this art review. Cache the room behind and in
    front of the hero so furniture still occludes the moving actor correctly.
    """
    from PIL import Image
    from roomrender.engine import Engine
    from roomrender.scene import Renderer, jround
    from roomrender.canvas import Canvas, Picture

    out.mkdir(parents=True, exist_ok=True)
    level = ROOT/'content/levels/level1_errand/level1_errand.level.json'
    doc = json.loads(level.read_text())
    doc['rooms'] = [rm for rm in doc['rooms'] if rm['id'] == 'diner_district']
    meta = json.loads((ROOT/'art/sheets/evan_illustrated_preview/atlas.json').read_text())
    atlas = Picture.open(ROOT/'art/atlases/prototype/evan_illustrated_preview_atlas.png')
    old_meta = json.loads((ROOT/'art/atlases/prototype/atlas_meta.json').read_text())['evan_2x']
    old_atlas = Picture.open(ROOT/'art/atlases/prototype/evan_2x_atlas.png')

    class PreviewRenderer(Renderer):
        def drawHeroUnscaled(self):
            o = self.preview_pose
            name = ('walk'+str(int(o['phase']*8)%8)) if o['walk'] else ('idle'+str(int(o['time']*5)%7))
            m, a = (old_meta,old_atlas) if o.get('baseline') else (meta,atlas)
            idx=m['names'].index(name)
            row,col=divmod(idx,m['cols'])
            pic=a.crop(col*m['cell'],row*m['cell'],m['cell'],m['cell'],o['face']<0)
            ctx=self.ctx
            ctx.save()
            ctx.translate(jround(self.p.x),jround(self.sy(self.p.z,0)))
            self.paintedActorLight(self.p.x,self.sy(self.p.z,0)-30)
            ctx.drawImage(pic,-56,-108,112,112)
            ctx.restore()

    engine=Engine(ROOT)
    r=PreviewRenderer(engine,doc,level,hero=False,time=0)
    r.setup('diner_district')
    r.p.x=r.jx(95);r.p.z=r.jz(331)
    r.set_view('camera')
    all_props=r.room.props
    back=[p for p in all_props if p.layer=='wall' or p.zf+(p.sortOff or 0)<=r.p.z]
    front=[p for p in all_props if p not in back]
    r.room.props=back
    r.ctx=Canvas(1920,1088);r.ctx.scale(2,2)
    background=r.draw().to_image().convert('RGBA')
    r.room.props=all_props
    reports=list(r.reports)
    if engine.missing or reports:
        raise RuntimeError(json.dumps({'missing':engine.missing,'reports':reports}))

    def world_canvas():
        c=Canvas(1920,1088)
        c.scale(2,2)
        c.translate(r.V.ox,r.V.oy)
        c.scale(r.V.zoom,r.V.zoom)
        c.imageSmoothingEnabled=False
        return c

    r.ctx=world_canvas()
    for prop in sorted(front,key=lambda p:p.zf+(p.sortOff or 0)):
        r.drawProp(prop)
    foreground=r.ctx.to_image().convert('RGBA')
    r.p.hidden=False

    def frame(o):
        r.preview_pose=o
        r.t=o['time']
        r.p.x=r.jx(o['x']);r.p.z=r.jz(o['y']);r.p.face=o['face']
        r.ctx=world_canvas()
        r.ctx.fillStyle='rgba(0,0,0,.35)'
        r.ctx.beginPath();r.ctx.ellipse(r.p.x,r.sy(r.p.z,0),14,4,0,0,7);r.ctx.fill()
        r.drawHero()
        result=background.copy()
        result.alpha_composite(r.ctx.to_image())
        result.alpha_composite(foreground)
        return result.convert('RGB')

    for name,o in [('evan-haven-still.png',pose_at(.5)),('evan-haven-walking.png',pose_at(2.5)),
                   ('evan-haven-current-2x.png',dict(pose_at(.5),baseline=True))]:
        frame(o).save(out/name)
    inspect=dict(renderScale=2,width=1920,height=1088,room=r.rk,
                 roomScale=r.room.heroScale,cameraZoom=r.V.zoom,logicalSpriteHeight=68,
                 experimentFrames=len(meta['names']),seconds=seconds,fps=fps,
                 errors=[],missing=engine.missing,reports=reports,
                 source_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
                 renderer='Project offline room renderer, with a temporary experimental actor override',
                 note='Art review only. Original room camera, character size, scene artwork and depth order; ambient scenery held still. Scripted walking, no gameplay input.')
    print(json.dumps(inspect),flush=True)
    cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','image2pipe','-framerate',str(fps),
         '-vcodec','mjpeg','-i','-','-an','-c:v','libx264','-preset','fast','-crf','18',
         '-pix_fmt','yuv420p','-movflags','+faststart',str(out/'evan-haven-motion.mp4')]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for i in range(round(seconds*fps)):
            im=frame(pose_at(i/fps))
            buf=io.BytesIO();im.save(buf,format='JPEG',quality=96,subsampling=0)
            proc.stdin.write(buf.getvalue())
            if i%(2*fps)==0:
                print(f'Rendered {i/fps:.0f}/{seconds:g} seconds',flush=True)
        proc.stdin.close()
        if proc.wait()!=0:
            raise RuntimeError('Video encoding failed')
    finally:
        if proc.poll() is None:
            proc.kill();proc.wait()
    (out/'verification.json').write_text(json.dumps(inspect,indent=2)+'\n')
    print((out/'evan-haven-motion.mp4').resolve(),flush=True)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'build/evan_illustrated_preview')
    p.add_argument('--seconds',type=float,default=10)
    p.add_argument('--fps',type=int,default=24)
    p.add_argument('--offline',action='store_true',help='Use the project Pillow room renderer')
    a=p.parse_args()
    (capture_offline if a.offline else capture)(a.output.resolve(),a.seconds,a.fps)
