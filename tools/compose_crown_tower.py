#!/usr/bin/env python3
"""Fit approved tower to boulevard entrance; preserve original art and gameplay coordinates."""
from pathlib import Path
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parent.parent
W,H=2112,3105
TOP=-2561

def main():
    tower=Image.open(ROOT/'art/source/2026-12-02_arkham_crown_tower_v1.png').convert('RGB').resize((1000,3000),Image.Resampling.LANCZOS)
    street=Image.open(ROOT/'art/rooms/arkham_park/outskirts.webp').convert('RGB').resize((W,612),Image.Resampling.LANCZOS)
    # Continue the overcast sky across the boulevard; source strip has no lit window.
    out=Image.new('RGB',(W,H),'#89949b')
    sky=tower.crop((0,0,170,3000))
    for i,x in enumerate(range(0,W,170)):
        out.paste(ImageOps.mirror(sky) if i%2 else sky,(x,0))
    out.paste(street,(0,-TOP))
    # Keep the authored entrance at boulevard x=1238 (1816 engine px).
    x=1112;out.paste(tower,(x,0))
    out.save(ROOT/'art/rooms/arkham_park/crown_tower.webp',quality=95,method=6)
if __name__=='__main__':main()
