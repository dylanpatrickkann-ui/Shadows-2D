from pathlib import Path
from PIL import Image
import numpy as np
from scipy.ndimage import label,distance_transform_edt,find_objects
import json
ROOT=Path(__file__).resolve().parent
# Each row contains explicit component IDs. Sheet 08 is irregular.
SHEETS={
1:[['a_control','a_body','a_head1'],['a_head2','a_hair','a_linen'],['a_green','a_pants','a_boots']],
2:[['a_vest','a_merchant','a_patch'],['a_apron','a_woolpants','a_linenpants'],['a_shoes','a_cloak','a_cap']],
3:[[f'a_head{i}' for i in range(3,6)],[f'a_head{i}' for i in range(6,9)],[f'a_head{i}' for i in range(9,12)]],
4:[[f'hair_{i:02}' for i in range(j,j+4)] for j in (1,5,9)],
5:[[f'beard_{i:02}' for i in range(1,4)],[f'beard_{i:02}' for i in range(4,7)]],
6:[['b_control','b_body','b_head1'],['b_head2','b_hair','b_blouse'],['b_bodice','b_skirt','b_shoes']],
7:[['b_patch','b_vest','b_dress'],['b_blueskirt','b_redskirt','b_pants'],['b_apron','b_shawl','b_boots']],
8:[['b_head3','b_head4','b_head5','b_head6'],[None,'b_head7','b_head8',None],['b_hair1','b_hair2','b_hair3','b_hair4'],['b_hair5','b_hair6',None,None]],
9:[['c_control','c_body','c_head1'],['c_head2','c_hair','c_shirt'],['c_vest','c_pants','c_boots']],
10:[['d_control','d_body','d_head1'],['d_head2','d_hair','d_linen'],['d_green','d_pants','d_shoes']],
11:[['acc_pouch','acc_drawstring','acc_knife','acc_rag'],['acc_satchel','acc_bag','acc_bedroll','acc_pack'],['acc_basket','acc_bundle','acc_cane','acc_hammer']],
12:[['hat_cap','hat_straw','hat_felt','hat_coif'],['hat_kerchief','hat_bandana','hat_olivehood','hat_grayhood'],['outer_cape','outer_mantle','outer_shawl','outer_leather']]}

def key(img, single=False):
 a=np.array(img.convert('RGB')).astype(float);r,g,b=a.transpose(2,0,1)
 bg=(r>145)&(b>125)&(r-g>95)&(b-g>85)&(b>r*.70)
 lab,_=label(~bg); counts=np.bincount(lab.ravel());counts[0]=0
 mask=(lab==counts.argmax()) if single else np.isin(lab,np.flatnonzero(counts>35));spill=mask&(r-g>35)&(b-g>15)&(b>r*.65);clean=mask&~spill
 if not clean.any():return None
 idx=distance_transform_edt(~clean,return_distances=False,return_indices=True);a[spill]=a[idx[0][spill],idx[1][spill]]
 im=Image.fromarray(np.dstack((a.astype('uint8'),mask.astype('uint8')*255)))
 return im.crop(im.getbbox())

def main():
 manifest={};(ROOT/'components').mkdir(exist_ok=True)
 for s,rows in SHEETS.items():
  im=Image.open(ROOT.parents[1]/'art/source/imperial_civilian_kit_v02'/f'sheet_{s:02}.png');w,h=im.size  # sheets are filed under art/source
  ybounds=([0,360,700,970,1254] if s==8 else [round(i*h/len(rows)) for i in range(len(rows)+1)])
  # Sheet 6, 9, 10 body/reference extends beyond first row's nominal grid.
  if s in (6,9,10):ybounds=[0,470,829,1254]
  for iy,row in enumerate(rows):
   for ix,name in enumerate(row):
    if not name:continue
    x0=round(ix*w/len(row));x1=round((ix+1)*w/len(row));y0,y1=ybounds[iy:iy+2]
    # Individual oversized hats need custom nonrectangular slicing later. Keep provisional crops.
    if s in (8,11,12):
     # These sheets have irregular centering and adjacent bounding boxes that overlap.
     # Identify each actual component by its connected foreground centroid.
     a=np.array(im.convert('RGB')).astype(float);r,g,b=a.transpose(2,0,1)
     lab,_=label(~((r>145)&(b>125)&(r-g>95)&(b-g>85)&(b>r*.70)))
     counts=np.bincount(lab.ravel());counts[0]=0
     objs=find_objects(lab)
     cand=[(i+1,z) for i,z in enumerate(objs) if counts[i+1]>500 and z is not None]
     cx=(x0+x1)/2;cy=(y0+y1)/2
     i,z=min(cand,key=lambda t:((t[1][1].start+t[1][1].stop)/2-cx)**2+((t[1][0].start+t[1][0].stop)/2-cy)**2)
     y0,y1=z[0].start,z[0].stop;x0,x1=z[1].start,z[1].stop
     sub=np.array(im.convert('RGB'))[y0:y1,x0:x1].copy();sub[lab[y0:y1,x0:x1]!=i]=[255,0,255]
     part=key(Image.fromarray(sub),True)
    else:part=key(im.crop((x0,y0,x1,y1)))
    if part is None:continue
    part.save(ROOT/'components'/f'{name}.png');manifest[name]={'source_sheet':s,'crop':[x0,y0,x1,y1],'size':list(part.size),'status':'extracted_unfitted'}
 (ROOT/'components.json').write_text(json.dumps(manifest,indent=2))
 print(f'{len(manifest)} extracted components')
if __name__=='__main__':main()
