#!/usr/bin/env python3
"""Extract the illustrated Haven candidate family without changing live atlases.

All source boards are immutable. Frame crops, source scale, hip registration,
native atlas density and provenance are recorded beside the generated sheets.
"""
import hashlib
import json
import statistics
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/'tools'))
from cut_character_sheet import cut_frame
from cut_library_pieces import scale_img

CELL, AX, AY, RES, COLS = 448, 224, 432, 4, 4


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def grid_rect(image, columns, rows, index):
    row, col = divmod(index, columns)
    xs = [round(i*image.width/columns) for i in range(columns+1)]
    ys = [round(i*image.height/rows) for i in range(rows+1)]
    return [xs[col], ys[row], xs[col+1]-xs[col], ys[row+1]-ys[row]]


def mappings(spec):
    if spec['kind']=='hero':
        result = [(f'idle{i}', k) for i,k in enumerate([0,0,1,2,2,3,3])]
        result += [(f'walk{i}', i+4) for i in range(8)]
        if spec.get('talk'):
            result += [(f'talk{i}', 12+k) for i,k in enumerate([0,0,1,2,2,3])]
        return result
    col=spec['column']
    return [('idle0',col),('idle1',col+4),('talk0',col+8),('talk1',col+12)]


def hip_x(image):
    mask=np.asarray(image)[...,3]>0
    centers=[]
    for row in mask[round(image.height*.50):round(image.height*.58)]:
        xs=np.flatnonzero(row)
        if len(xs):
            centers.append((float(xs.min())+float(xs.max()))/2)
    return statistics.median(centers) if centers else image.width/2


def build(manifest_path):
    manifest=json.loads(manifest_path.read_text())
    output=ROOT/manifest['output']
    output.mkdir(parents=True,exist_ok=True)
    package=dict(format='shadows2d.illustrated_cast/1',status='candidate',
                 render_scale=2,atlas_density=RES,logical_cell=112,
                 author_approval=manifest['author_approval'],characters={})
    for actor,spec in manifest['characters'].items():
        source=ROOT/spec['source']
        original=Image.open(source).convert('RGB')
        board=np.asarray(original).astype(np.int16)
        names=mappings(spec)
        source_config={'matte':'magenta'}
        crops={}
        rects={}
        for name,index in names:
            rect=grid_rect(original,spec['columns'],spec['rows'],index)
            rects[name]=rect
            crops[name]=cut_frame(board,source_config,dict(rect=rect,keep='main'))
        idle=[im.height for name,im in crops.items() if name.startswith('idle')]
        scale=spec['logical_height']*RES/statistics.median(idle)
        atlas=Image.new('RGBA',(CELL*COLS,((len(names)+COLS-1)//COLS)*CELL))
        report=[]
        actor_dir=output/actor
        actor_dir.mkdir(exist_ok=True)
        for idx,(name,index) in enumerate(names):
            raw=crops[name]
            sprite=scale_img(raw,scale,soft=True)
            # Register the hips rather than the feet centroid: the latter moves
            # sideways as a walking character changes support legs.
            x=round(AX-hip_x(raw)*scale)
            y=AY-sprite.height
            assert 0<=x and x+sprite.width<=CELL and 0<=y and y+sprite.height<=CELL,(actor,name,'overflow')
            cell=Image.new('RGBA',(CELL,CELL))
            cell.alpha_composite(sprite,(x,y))
            atlas.alpha_composite(cell,((idx%COLS)*CELL,(idx//COLS)*CELL))
            cell.save(actor_dir/(name+'.png'))
            report.append(dict(name=name,source_frame=index,source_rect=rects[name],
                               source_size=[raw.width,raw.height],scale=scale,
                               atlas_box=[x,y,sprite.width,sprite.height]))
        atlas_path=actor_dir/'atlas.png'
        atlas.save(atlas_path,optimize=True)
        anims={mode:[name for name,_ in names if name.startswith(mode)] for mode in ('idle','walk','talk')}
        anims={mode:seq for mode,seq in anims.items() if seq}
        meta=dict(src=atlas_path.relative_to(ROOT).as_posix(),cell=CELL,ax=AX,ay=AY,res=RES,
                  cols=COLS,names=[name for name,_ in names],anims=anims,fps={'idle':5,'walk':8,'talk':6})
        (actor_dir/'atlas.json').write_text(json.dumps(meta,indent=2)+'\n')
        (actor_dir/'frames.json').write_text(json.dumps(dict(source=spec['source'],sha256=digest(source),frames=report),indent=2)+'\n')
        package['characters'][actor]=dict(spec,atlas=atlas_path.relative_to(ROOT).as_posix(),
          meta=(actor_dir/'atlas.json').relative_to(ROOT).as_posix(),source_sha256=digest(source),
          source_dimensions=list(original.size),frames=len(names),logical_cell=112,
          notes='Source scale shared across all poses. Feet on y108; hips on x56 in logical units. Live atlases unchanged.')
        # A native-density transparent animation preview, for inspection.
        seq=[];dur=[]
        for mode in anims:
            for name in anims[mode]:
                panel=Image.new('RGB',(CELL,CELL+28),'#373744')
                tile=Image.open(actor_dir/(name+'.png'))
                panel.paste(tile,(0,28),tile)
                ImageDraw.Draw(panel).text((12,8),actor+' / '+mode,fill='#eee6d6')
                seq.append(panel);dur.append(round(1000/meta['fps'][mode]))
        seq[0].save(actor_dir/'motion.gif',save_all=True,append_images=seq[1:],duration=dur,loop=0,disposal=2)
        print(actor,len(names),'frames; height',spec['logical_height'],'logical px; source scale',round(scale,4),flush=True)
    (output/'cast.json').write_text(json.dumps(package,indent=2)+'\n')
    return package


if __name__=='__main__':
    path=Path(sys.argv[1]) if len(sys.argv)>1 else ROOT/'art/requests/haven_illustrated_cast.json'
    build(path.resolve())
