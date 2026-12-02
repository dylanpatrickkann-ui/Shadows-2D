#!/usr/bin/env python3
"""Extract approved v1 props; preserve the existing Haven kit pixels and append frames.
Run before building the prototype. Raw source art is never changed.
"""
from pathlib import Path
import json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT=Path(__file__).resolve().parent.parent
SOURCE='art/source/2026-12-02_new_innsmouth_props_v1.png'
# Explicit source bounds and output widths, in engine pixels (Evan is ~68px tall).
PIECES=[('ni_bench',(20,160,355,334),104),('ni_closed_kiosk',(405,10,746,334),112),
 ('ni_dark_terminal',(856,10,1075,334),45),('ni_recycling',(1208,148,1477,334),82),
 ('ni_delivery',(40,466,340,662),76),('ni_planter',(410,485,740,662),92),
 ('ni_maintenance_construct',(802,408,1100,662),74),('ni_utility_cabinet',(1220,370,1464,662),66)]
def main():
    source=Image.open(ROOT/SOURCE).convert('RGB')
    meta_path=ROOT/'art/atlases/prototype/haven_kit.json'
    atlas_path=ROOT/'art/atlases/prototype/haven_kit_atlas.png'
    meta=json.loads(meta_path.read_text());atlas=Image.open(atlas_path).convert('RGBA')
    # Reruns replace the appended strip without changing existing frames.
    old=[v['y'] for k,v in meta['frames'].items() if k.startswith('ni_')]
    base_y=min(old)-4 if old else atlas.height
    meta['frames']={k:v for k,v in meta['frames'].items() if not k.startswith('ni_')}
    out=ROOT/'art/sheets/new_innsmouth';out.mkdir(parents=True,exist_ok=True)
    sprites=[]
    for name,rect,width in PIECES:
        rgb=np.asarray(source.crop(rect));near=(rgb.min(2)>178)&((rgb.max(2).astype(int)-rgb.min(2))<48)
        # Remove near-white board matte, including the bench's open slat gaps.
        mask=~near;labels,n=ndi.label(mask);sizes=np.bincount(labels.ravel());sizes[0]=0
        mask=labels==sizes.argmax();rgba=np.dstack((rgb,mask.astype('uint8')*255))
        im=Image.fromarray(rgba);im=im.crop(im.getbbox());im=im.resize((width,round(im.height*width/im.width)),Image.Resampling.LANCZOS)
        im.save(out/(name+'.png'));sprites.append((name,im))
    strip_h=max(im.height for _,im in sprites)+8
    canvas=Image.new('RGBA',(atlas.width,base_y+strip_h));canvas.paste(atlas.crop((0,0,atlas.width,base_y)),(0,0))
    x=4
    for name,im in sprites:
        y=base_y+4;canvas.paste(im,(x,y));meta['frames'][name]={'x':x,'y':y,'w':im.width,'h':im.height,'role':'prop','im':1,'src':[SOURCE]};x+=im.width+8
    canvas.save(atlas_path);meta_path.write_text(json.dumps(meta,indent=2)+'\n')
if __name__=='__main__':main()
