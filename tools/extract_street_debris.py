#!/usr/bin/env python3
"""Cut reusable street debris from approved RGBA source; append to Haven atlas.
Run after extract_new_innsmouth_props.py when rebuilding both appended strips.
Uses premultiplied-alpha resampling so hidden source RGB cannot cause halos.
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parent.parent
SOURCE='art/source/2026-12-02_street_debris_v1.png'
IDS=['paper','newspapers','carton','cup','bags','torn_packaging','cans_bottle','cardboard','plaster','paving','bricks','planter_shards','fasteners','conduit','panel','gears']
WIDTHS=[20,32,28,16,34,28,24,34,30,40,32,30,22,28,32,36]
ROWS=[(0,290),(290,550),(550,775),(775,1024)]
def main():
    src=Image.open(ROOT/SOURCE).convert('RGBA');out=ROOT/'art/sheets/street_debris';out.mkdir(parents=True,exist_ok=True)
    mp=ROOT/'art/atlases/prototype/haven_kit.json';ap=mp.with_name('haven_kit_atlas.png')
    meta=json.loads(mp.read_text());atlas=Image.open(ap).convert('RGBA')
    existing=[v['y'] for k,v in meta['frames'].items() if k.startswith('debris_')]
    base=min(existing)-4 if existing else atlas.height
    meta['frames']={k:v for k,v in meta['frames'].items() if not k.startswith('debris_')}
    sprites=[];manifest=[]
    for i,(name,width) in enumerate(zip(IDS,WIDTHS)):
        row,col=divmod(i,4);y0,y1=ROWS[row];rect=(col*384,y0,(col+1)*384,y1)
        im=src.crop(rect);a=np.array(im);a[a[:,:,3]<12]=0;im=Image.fromarray(a)
        box=im.getbbox();assert box,name
        im=im.crop(box);size=(width,max(1,round(im.height*width/im.width)))
        im=im.convert('RGBa').resize(size,Image.Resampling.LANCZOS).convert('RGBA')
        im.save(out/('debris_'+name+'.png'));sprites.append(('debris_'+name,im))
        manifest.append({'id':'debris_'+name,'rect':list(rect),'trim':list(box),'size':list(size)})
    canvas=Image.new('RGBA',(atlas.width,base+max(s.height for _,s in sprites)+8));canvas.paste(atlas.crop((0,0,atlas.width,base)),(0,0));x=4
    preview=Image.new('RGB',(640,320),'#686b70');dr=ImageDraw.Draw(preview)
    for i,(name,im) in enumerate(sprites):
        y=base+4;canvas.paste(im,(x,y));meta['frames'][name]={'x':x,'y':y,'w':im.width,'h':im.height,'role':'prop','im':1,'src':[SOURCE]};x+=im.width+8
        c,r=i%4,i//4;big=im.resize((im.width*2,im.height*2),Image.Resampling.NEAREST)
        preview.paste(big,(c*160+8,r*80+4),big);dr.text((c*160+8,r*80+65),name.replace('debris_',''),fill='white')
    assert x<canvas.width
    canvas.save(ap);mp.write_text(json.dumps(meta,indent=2)+'\n')
    (out/'manifest.json').write_text(json.dumps({'source':SOURCE,'pieces':manifest},indent=2)+'\n');preview.save(out/'preview.png')
if __name__=='__main__':main()
