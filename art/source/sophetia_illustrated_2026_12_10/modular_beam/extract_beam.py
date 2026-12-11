"""Reproduce the extracted modular beam pieces from the included source board."""
from PIL import Image, ImageOps
from pathlib import Path
import json
root = Path(__file__).resolve().parent
im = Image.open(root/'beam_source.png').convert('RGBA')
out = root/'sprites'; out.mkdir(exist_ok=True)
# Coordinates measured on a 1000×750 inspection composite of the original.
sx, sy = im.width/1000, im.height/750
spec = {
 'emitter_idle': ((8,24,175,261),(94,144)),
 'emitter_charge': ((225,24,404,261),(311,144)),
 'body': ((20,333,232,430),(20,384)),
 'tip': ((25,560,235,640),(230,598)),
 'impact': ((260,535,463,656),(421,598)),
 'impact_sustain': ((515,510,712,692),(646,598)),
 'dissipate': ((758,533,970,665),(920,598)),
}
meta={}
for name,(rect,anchor) in spec.items():
    x0,y0,x1,y1 = [round(v*(sx if i%2==0 else sy)) for i,v in enumerate(rect)]
    piece=im.crop((x0,y0,x1,y1)); ax=round(anchor[0]*sx)-x0; ay=round(anchor[1]*sy)-y0
    # Negligible-alpha red/yellow matte noise can be visible in some importers.
    # Clear RGB wherever alpha is effectively zero; retain the soft glow elsewhere.
    data=[(0,0,0,0) if a<=3 else (r,g,b,a) for r,g,b,a in piece.getdata()]
    piece.putdata(data)
    if name=='body':
        # Mirror one period, so both pixel boundaries are identical. No horizontal stretch.
        w,h=piece.size; period=Image.new('RGBA',(2*w,h)); period.paste(piece,(0,0)); period.paste(ImageOps.mirror(piece),(w,0)); piece=period
    if name in ('tip','impact','impact_sustain','dissipate'):
        # Fade in cap over a few pixels to blend with the repeated body.
        alpha=piece.getchannel('A'); w,h=piece.size; ramp=min(24,w)
        pix=alpha.load()
        for x in range(ramp):
            for y in range(h): pix[x,y]=round(pix[x,y]*x/(ramp-1))
        piece.putalpha(alpha)
    piece.save(out/(name+'.png'))
    meta[name]={'file':'sprites/'+name+'.png','width':piece.width,'height':piece.height,'anchorX':ax,'anchorY':ay}
(root/'beam_sprites.json').write_text(json.dumps(meta,indent=2)+'\n')
