from PIL import Image,ImageDraw,ImageFont
import numpy as np
from scipy.ndimage import label,distance_transform_edt
from pathlib import Path
import argparse
parser=argparse.ArgumentParser();parser.add_argument('--directory',type=Path,default=Path(__file__).resolve().parent);args=parser.parse_args();p=args.directory; im=Image.open(p/'a_clean_highly_detailed_illustrated_sprite_sheet.png').convert('RGB')
parts={}
for i,n in enumerate(['control','body','head1','head2','hair','tunic1','tunic2','pants','boots']):
 x=i%3*418;y=i//3*418;a=np.array(im.crop((x,y,x+418,y+418))).astype(float);r,g,b=a.transpose(2,0,1); bg=(r>150)&(b>130)&(g<100)&(r-g>100)&(b-g>90); fg=~bg; lab,num=label(fg); counts=np.bincount(lab.ravel());counts[0]=0; mask=np.isin(lab,np.flatnonzero(counts>100));  # Replace likely magenta spill on retained edge pixels using nearest clean foreground.
 spill=mask & (r-g>35) & (b-g>15) & (b>r*0.65); clean=mask & ~spill; idx=distance_transform_edt(~clean,return_distances=False,return_indices=True); a[spill]=a[idx[0][spill],idx[1][spill]]; alpha=mask.astype('uint8')*255; rgba=Image.fromarray(np.dstack((a.astype('uint8'),alpha))); bbox=rgba.getbbox();parts[n]=rgba.crop(bbox); print(n,bbox,parts[n].size)
# use control to derive relative scales (from visual source)
canvas=(384,384)
def put(dst,n,size,xy):
 dst.alpha_composite(parts[n].resize(size,Image.Resampling.LANCZOS),xy)
def build(head,tunic,hair=False):
 dst=Image.new('RGBA',canvas)
 put(dst,'body',(107,270),(137,88))
 # Remove hidden legs from the base body; pants and boots supply their own silhouette.
 dst.paste((0,0,0,0),(0,246,384,384))
 put(dst,'head'+str(head),(48 if head==1 else 51,67),(171,43))
 if hair:put(dst,'hair',(49,45),(165,42))
 put(dst,'pants',(86,162),(151,179))
 put(dst,'boots',(99,44),(150,316))
 put(dst,'tunic'+str(tunic),(117,143),(131,87))
 return dst
out=Image.new('RGB',(384*4,425),'#c9c5ba');d=ImageDraw.Draw(out)
ctrl=Image.new('RGBA',canvas); w,h=parts['control'].size;put(ctrl,'control',(round(w*312/h),312),(135,48))
for i,(n,sp) in enumerate([('Original control',ctrl),('A / linen',build(1,1)),('B / green',build(2,2)),('A / hair / green',build(1,2,True))]):
 out.paste(sp,(i*384,0),sp);d.text((i*384+125,390),n,fill='black');sp.save(p/f'npc_test_{i}.png')
out.save(p/'imperial_npc_composite_test.png')
