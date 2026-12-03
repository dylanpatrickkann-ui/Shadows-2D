#!/usr/bin/env python3
"""Normalize the approved Emera boards without changing the active hero atlas.

Emits all 43 existing hero keys, 19 additional action keys and four independent
high-density equipment states. Sources and every alias/scale/anchor are recorded.
"""
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'tools'))
from cut_character_sheet import cut_frame
from cut_library_pieces import scale_img,anchor_x
from build_haven_illustrated import hip_x

CELL,AX,AY,RES,COLS=448,224,432,4,8


def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()


def build():
    request=ROOT/'art/requests/emera_illustrated_candidate.json'
    M=json.loads(request.read_text())
    if M['status']!='approved':raise ValueError('Emera source approval has not been recorded')
    out=ROOT/'art/sheets/haven_illustrated/emera';out.mkdir(parents=True,exist_ok=True)
    raw={};source={};kinds={}
    for board,spec in M['boards'].items():
        path=ROOT/spec['path']
        if sha(path)!=spec['sha256']:raise ValueError('Source changed: '+spec['path'])
        image=np.asarray(Image.open(path).convert('RGB')).astype(np.int16)
        for f in spec['frames']:
            key=f['name']
            if key in raw:raise ValueError('Duplicate source frame '+key)
            raw[key]=cut_frame(image,{'matte':'magenta'},dict(f,keep='main'))
            source[key]=dict(board=board,source_path=spec['path'],source_frame=key,source_rect=f['rect'])
            kinds[key]=f['kind']
    active_meta=ROOT/'art/atlases/prototype/atlas_meta.json'
    active_meta_sha=sha(active_meta)
    old=json.loads(active_meta.read_text())['emera']
    aliases={f'idle{i}':f'idle_source{k}' for i,k in enumerate([0,0,1,2,2,3,3])}
    aliases.update({f'talk{i}':f'talk_source{k}' for i,k in enumerate([0,0,1,2,2,3])})
    aliases.update({f'crouch_work{i}':f'repair{i}' for i in range(5)})
    required=list(old['names'])
    extras=[key for key in raw if kinds[key]=='actor' and key not in required and not key.startswith(('idle_source','talk_source'))]
    names=required+extras
    if len(names)!=62 or len(set(names))!=62:raise ValueError('Expected62 unique actor slots')
    for name in names:
        if aliases.get(name,name) not in raw:raise ValueError('Missing source for '+name)
    target=M['target_logical_height']*RES
    refs=M['normalization']['standing_references']
    scales={board:target/raw[ref].height for board,ref in refs.items()}
    # The work board enlarged its first two rows to fill their cells. A documented
    # per-family correction keeps kneeling anatomy close to the standing actors.
    adjustments=M['normalization']['source_scale_multipliers']
    atlas=Image.new('RGBA',(COLS*CELL,((len(names)+COLS-1)//COLS)*CELL))
    frames={};report=[]
    for idx,name in enumerate(names):
        key=aliases.get(name,name);im=raw[key];board=source[key]['board']
        factor=adjustments.get(key,1.0);scale=scales[board]*factor
        sprite=scale_img(im,scale,soft=True)
        grounded_work=(key.startswith('repair') or key in ['crouch_hold','interact','deploy1','deploy2','deploy3','deploy4'])
        anchor=anchor_x(im,'base') if grounded_work else hip_x(im)
        x=round(AX-anchor*scale);y=AY-sprite.height
        if not(0<x and x+sprite.width<CELL and 0<y and y+sprite.height<=AY):
            raise ValueError('Frame overflow '+name)
        cell=Image.new('RGBA',(CELL,CELL));cell.alpha_composite(sprite,(x,y));frames[name]=cell
        atlas.alpha_composite(cell,((idx%COLS)*CELL,(idx//COLS)*CELL))
        report.append(dict(name=name,**source[key],source_crop_size=list(im.size),source_scale=scales[board],
           anatomy_multiplier=factor,effective_scale=scale,anchor_mode='contact_centroid' if grounded_work else 'hips',
           atlas_box=[x,y,sprite.width,sprite.height],alias_of=key if key!=name else None))
    atlas.save(out/'atlas.png',optimize=True)
    anims=dict(old['anims'])
    anims.update(repair=[f'repair{i}' for i in range(6)],deploy=[f'deploy{i}' for i in range(6)],
       rifle_aim=['rifle_aim0','rifle_aim1'],rifle_fire=['rifle_fire0','rifle_fire1'],
       rifle_recoil=['rifle_recoil0'],rifle_recover=['rifle_recover0'],crouch_hold=['crouch_hold'])
    fps=dict(old['fps']);fps.update(repair=5,deploy=5,rifle_aim=4,rifle_fire=8,rifle_recoil=8,rifle_recover=5,crouch_hold=2)
    meta=dict(src='art/sheets/haven_illustrated/emera/atlas.png',cell=CELL,ax=AX,ay=AY,res=RES,cols=COLS,names=names,anims=anims,fps=fps)
    (out/'atlas.json').write_text(json.dumps(meta,indent=2)+'\n')
    props={}
    prop_scale={'toolbox':44*RES/raw['toolbox_closed'].width,'turret_folded':30*RES/raw['turret_folded'].width,'turret_deployed':42*RES/raw['turret_deployed'].height}
    prop_dir=out/'props';prop_dir.mkdir(exist_ok=True)
    for key in [k for k in raw if kinds[k]=='prop']:
        scale=prop_scale['toolbox' if key.startswith('toolbox') else key]
        im=scale_img(raw[key],scale,soft=True);path=prop_dir/(key+'.png');im.save(path,optimize=True)
        props[key]=dict(path=path.relative_to(ROOT).as_posix(),res=RES,native_size=list(im.size),
          logical_size=[im.width/RES,im.height/RES],anchor_native=[im.width/2,im.height],
          sizing_status='Proposed display size; scene placement and collision footprint are not changed',
          **source[key],effective_scale=scale)
    (out/'props.json').write_text(json.dumps({'format':'shadows2d.independent_props/1','props':props},indent=2)+'\n')
    (out/'frames.json').write_text(json.dumps({'format':'shadows2d.frame_report/1','source_manifest':request.relative_to(ROOT).as_posix(),
      'standing_references':refs,'board_scales':scales,'frames':report},indent=2)+'\n')
    package=dict(format='shadows2d.illustrated_character/1',id='emera_illustrated_haven_v1',status='frame_approved',
      character_id='emera',approved=M['approval'],logical_height=64,atlas_density=4,
      atlas='art/sheets/haven_illustrated/emera/atlas.png',meta='art/sheets/haven_illustrated/emera/atlas.json',
      props='art/sheets/haven_illustrated/emera/props.json',source_actor_poses=52,actor_atlas_slots=len(names),
      existing_hero_keys=len(required),additional_action_keys=len(extras),independent_prop_states=len(props),
      identity_reference=M['identity_reference'],detail_reference=M['detail_reference'],
      source_manifest=request.relative_to(ROOT).as_posix(),runtime_activation='not activated; reviewed asset package ready for integration')
    (out/'package.json').write_text(json.dumps(package,indent=2)+'\n')
    # Exact source pixels at native density for a practical scale comparison.
    evan_meta=json.loads((ROOT/'art/sheets/haven_illustrated/evan/atlas.json').read_text())
    evan_atlas=Image.open(ROOT/evan_meta['src']);evan=evan_atlas.crop((0,0,448,448))
    try:font=ImageFont.truetype('DejaVuSans.ttf',16)
    except OSError:font=ImageFont.load_default()
    def panel(name,label):
        p=Image.new('RGB',(768,460),'#373744');d=ImageDraw.Draw(p)
        d.text((28,20),'Evan: detail reference',font=font,fill='#f0e8dc')
        d.text((412,20),'Emera: '+label,font=font,fill='#f0e8dc')
        p.paste(evan,(192-AX,430-AY),evan);im=frames[name];p.paste(im,(576-AX,430-AY),im)
        return p
    panel('idle0','standing, 64 logical px').save(out/'detail_comparison.png')
    panel('repair0','kneeling scale check').save(out/'repair_comparison.png')
    loops=[];times=[]
    for mode in ['idle','walk','run','jump','land','talk','crouch_work','hurt','interact','repair','deploy','rifle_aim','rifle_fire','rifle_recoil','rifle_recover']:
        for name in anims[mode]:loops.append(panel(name,mode));times.append(max(80,round(1000/fps[mode])))
    loops[0].save(out/'motion.gif',save_all=True,append_images=loops[1:],duration=times,loop=0,disposal=2)
    # Structural checks verify coverage and alpha independently of recorded counts.
    required_set=set(old['names']);assert required_set<=set(meta['names'])
    for mode,seq in anims.items():assert seq and all(n in frames for n in seq)
    for im in frames.values():assert im.mode=='RGBA' and im.getextrema()[3][0]==0
    assert all(sha(ROOT/s['path'])==s['sha256'] for s in M['boards'].values())
    assert sha(active_meta)==active_meta_sha
    checks=dict(required_keys=len(required_set),covered_keys=len(required_set&set(meta['names'])),actor_slots=len(names),
      prop_states=len(props),standing_height_native=frames['idle0'].getbbox()[3]-frames['idle0'].getbbox()[1],
      logical_cell=CELL/RES,source_hashes='passed',frame_bounds='passed',alpha='passed',source_bytes='unchanged',
      production_atlas_metadata='unchanged')
    (out/'checks.json').write_text(json.dumps(checks,indent=2)+'\n')
    print(json.dumps(checks),flush=True)
    return package


if __name__=='__main__':build()
