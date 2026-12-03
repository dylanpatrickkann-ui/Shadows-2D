#!/usr/bin/env python3
"""Render the matched Haven cast and export a self-contained animation review.

Uses the project's offline room renderer, existing camera and room scale, and
the independent illustrated candidate atlases. Does not edit live engine data.
"""
import argparse
import base64
import io
import json
import math
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
from roomrender.engine import Engine
from roomrender.scene import Renderer
from roomrender.canvas import Canvas,Picture


def data_url(path):
    ext=path.suffix.lower()
    mime='image/png' if ext=='.png' else 'image/gif'
    return 'data:'+mime+';base64,'+base64.b64encode(path.read_bytes()).decode()


class Review:
    def __init__(self,out):
        self.out=out
        out.mkdir(parents=True,exist_ok=True)
        pack=json.loads((ROOT/'art/sheets/haven_illustrated/cast.json').read_text())
        self.cast={}
        for key,actor in pack['characters'].items():
            meta=json.loads((ROOT/actor['meta']).read_text())
            self.cast[key]=dict(meta=meta,actor=actor,picture=Picture.open(ROOT/actor['atlas']))
        path=ROOT/'content/levels/level1_errand/level1_errand.level.json'
        doc=json.loads(path.read_text())
        doc['rooms']=[r for r in doc['rooms'] if r['id']=='diner_district']
        self.E=Engine(ROOT)
        self.r=r=Renderer(self.E,doc,path,hero=False,time=0)
        r.setup('diner_district')
        r.p.x=r.jx(90);r.p.z=r.jz(331);r.set_view('camera')
        props=r.room.props
        npcs=r.room.npcs
        r.room.props=[p for p in props if p.layer=='wall' or p.zf+(p.sortOff or 0)<=r.p.z]
        front=[p for p in props if p not in r.room.props]
        r.room.npcs=[]
        r.ctx=Canvas(1920,1088);r.ctx.scale(2,2)
        self.background=r.draw().to_image().convert('RGBA')
        r.room.props=props;r.room.npcs=npcs
        if r.reports or self.E.missing:
            raise RuntimeError(json.dumps(dict(reports=r.reports,missing=self.E.missing)))
        r.ctx=self.world_canvas()
        for p in sorted(front,key=lambda q:q.zf+(q.sortOff or 0)):
            r.drawProp(p)
        self.foreground=r.ctx.to_image().convert('RGBA')
        self.background.save(out/'haven-background.png')
        self.foreground.save(out/'haven-foreground.png')
        self.frame_cache={}

    def world_canvas(self):
        r=self.r
        c=Canvas(1920,1088);c.scale(2,2);c.translate(r.V.ox,r.V.oy);c.scale(r.V.zoom,r.V.zoom)
        # Fine illustrated line art benefits from proper minification. Source
        # atlas density remains4, logical cell112, render scale2.
        c.imageSmoothingEnabled=True
        return c

    def sprite(self,key,anim,clock,face):
        item=self.cast[key];m=item['meta']
        seq=m['anims'].get(anim) or m['anims']['idle']
        fps=(1.3 if anim=='idle' else 2.4) if item['actor']['kind']=='npc' else m['fps'].get(anim,5)
        name=seq[int(clock*fps)%len(seq)]
        cache=(key,name,face)
        if cache not in self.frame_cache:
            idx=m['names'].index(name);row,col=divmod(idx,m['cols'])
            self.frame_cache[cache]=item['picture'].crop(col*m['cell'],row*m['cell'],m['cell'],m['cell'],face<0)
        return self.frame_cache[cache]

    def draw_actor(self,c,key,x,z,scale,face,anim,clock):
        r=self.r
        c.save();c.translate(x,r.sy(z,0));c.scale(scale,scale)
        c.fillStyle='rgba(0,0,0,.28)';c.beginPath();c.ellipse(0,0,13,3.6,0,0,7);c.fill()
        c.drawImage(self.sprite(key,anim,clock,face),-56,-108,112,112)
        c.restore()

    @staticmethod
    def pose(t):
        # First six seconds feature Evan, then Alex. Each has a planted idle,
        # a grounded walk and a short conversational stop alongside his friend.
        active='evan' if t<6 else 'alex'
        u=t%6
        if u<1:
            return active,90,'idle',1,u
        if u<4.2:
            return active,90+(u-1)*49,'walk',1,u-1
        return active,246.8,'talk' if active=='alex' else 'idle',1,u

    def frame(self,t):
        r=self.r;c=self.world_canvas()
        actors=[]
        for idx,n in enumerate(r.room.npcs):
            if n.id not in self.cast:
                raise ValueError('Unmapped street NPC '+str(n.id))
            # A short conversation alternates across the two existing pairs.
            talking=(int(t/2)+idx)%4==0
            actors.append((n.z,lambda n=n,talking=talking:self.draw_actor(c,n.id,n.x,n.z,n.visualScale,n.face,'talk' if talking else 'idle',t+n.x*.013)))
        active,x,anim,face,clock=self.pose(t)
        companion='alex' if active=='evan' else 'evan'
        z=r.jz(331)
        actors.append((z,lambda:self.draw_actor(c,active,r.jx(x),z,r.room.heroScale,face,anim,clock)))
        actors.append((z+.01,lambda:self.draw_actor(c,companion,r.jx(302),z,r.room.heroScale,-1,'idle',t)))
        for _,draw in sorted(actors,key=lambda a:a[0]):draw()
        result=self.background.copy();result.alpha_composite(c.to_image());result.alpha_composite(self.foreground)
        return result.convert('RGB')

    def export_html(self):
        r=self.r
        actors=[dict(id=n.id,x=n.x,z=n.z,scale=n.visualScale,face=n.face) for n in r.room.npcs]
        characters={key:dict(meta=item['meta'],kind=item['actor']['kind'],image=data_url(ROOT/item['actor']['atlas'])) for key,item in self.cast.items()}
        data=dict(background=data_url(self.out/'haven-background.png'),foreground=data_url(self.out/'haven-foreground.png'),
                  characters=characters,npcs=actors,K=r.K,FY0=r.FY0,FT=r.FT,ox=r.V.ox,oy=r.V.oy,zoom=r.V.zoom,heroScale=r.room.heroScale)
        template=(ROOT/'tools/haven_illustrated_review.html').read_text()
        (self.out/'haven-illustrated-review.html').write_text(template.replace('__REVIEW_DATA__',json.dumps(data,separators=(',',':'))))

    def export(self,seconds=12,fps=24):
        self.frame(.5).save(self.out/'haven-illustrated-cast.png')
        self.frame(2.8).save(self.out/'haven-illustrated-walking.png')
        self.export_html()
        cmd=['ffmpeg','-y','-hide_banner','-loglevel','error','-f','image2pipe','-framerate',str(fps),'-vcodec','mjpeg','-i','-',
             '-an','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(self.out/'haven-illustrated-motion.mp4')]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            for i in range(round(seconds*fps)):
                im=self.frame(i/fps);buf=io.BytesIO();im.save(buf,format='JPEG',quality=96,subsampling=0)
                proc.stdin.write(buf.getvalue())
                if i%(2*fps)==0:print('Rendered',i//fps,'/',seconds,'seconds',flush=True)
            proc.stdin.close()
            if proc.wait()!=0:raise RuntimeError('Video export failed')
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
        subprocess.run(['ffmpeg','-y','-hide_banner','-loglevel','error','-i',str(self.out/'haven-illustrated-motion.mp4'),
          '-filter_complex','fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=256:stats_mode=diff[p];[b][p]paletteuse=dither=bayer:bayer_scale=3:diff_mode=rectangle',
          '-loop','0',str(self.out/'haven-illustrated-motion.gif')],check=True)
        report=dict(characters=list(self.cast),frames=sum(len(c['meta']['names']) for c in self.cast.values()),
                    canvas=[1920,1088],logical_viewport=[960,544],atlas_density=4,room='diner_district',
                    room_scale=self.r.room.heroScale,camera_zoom=self.r.V.zoom,seconds=seconds,fps=fps,
                    missing=self.E.missing,reports=self.r.reports,
                    renderer='Project offline room renderer with illustrated actor layer; ambient scenery held still',
                    runtime_activation='review only; production engine and live atlases unchanged')
        (self.out/'verification.json').write_text(json.dumps(report,indent=2)+'\n')
        print(json.dumps(report),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--output',type=Path,default=ROOT/'build/haven_illustrated_review')
    p.add_argument('--seconds',type=float,default=12)
    p.add_argument('--fps',type=int,default=24)
    a=p.parse_args();Review(a.output.resolve()).export(a.seconds,a.fps)
