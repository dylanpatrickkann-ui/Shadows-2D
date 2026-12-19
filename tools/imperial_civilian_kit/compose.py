"""Offline static civilian compositor. Only calibrated candidates are enabled."""
import argparse,json,random
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
ROOT=Path(__file__).resolve().parent
CANVAS=(384,384); VERSION='0.2-preview'
# Values: component sizes and top-left placements for a shared ground line.
FAMILIES={
 'a':{'body':(107,270,137,88),'head':(48,67,171,43),'top':(117,143,131,87),'bottom':(86,162,151,179),'feet':(99,44,150,316),'cut':246,'height':312},
 'b':{'body':(103,261,140,96),'head':(48,65,171,53),'top':(110,102,135,98),'bottom':(114,171,135,180),'feet':(83,34,157,326),'cut':240,'height':302},
 'c':{'body':(139,261,118,96),'head':(57,68,164,47),'top':(147,130,113,95),'bottom':(111,157,135,187),'feet':(111,47,138,313),'cut':242,'height':308},
 'd':{'body':(76,186,153,170),'head':(45,53,168,134),'top':(85,101,149,169),'bottom':(65,112,159,239),'feet':(76,32,157,328),'cut':280,'height':226},
}
# Conservative list: other approved source art remains disabled pending fitting.
CHOICES={
'a':{'head':['a_head1','a_head2','a_head3','a_head4','a_head5','a_head6','a_head7','a_head8','a_head9','a_head10','a_head11'],'top':['a_linen','a_green','a_patch','a_vest','a_merchant'],'bottom':['a_pants','a_woolpants','a_linenpants'],'feet':['a_boots']},
'b':{'head':[f'b_head{i}' for i in range(1,9)],'top':['b_blouse','b_bodice','b_patch','b_vest'],'bottom':['b_skirt','b_blueskirt','b_redskirt'],'feet':['b_shoes']},
'c':{'head':['c_head1','c_head2'],'top':['c_shirt','c_vest'],'bottom':['c_pants'],'feet':['c_boots']},
'd':{'head':['d_head1','d_head2'],'top':['d_linen','d_green'],'bottom':['d_pants'],'feet':['d_shoes']}}
# Explicit compatibility groups, including child-only selections.
PROFILES={
 'village':{'families':[5,5,2,2],'tops':{'a':['a_linen','a_green','a_patch'],'b':['b_blouse','b_patch'],'c':['c_shirt'],'d':['d_linen','d_green']}},
 'market':{'families':[5,5,3,1],'tops':{'a':['a_merchant','a_vest'],'b':['b_bodice','b_vest'],'c':['c_vest'],'d':['d_linen']}},
 'refugees':{'families':[4,4,2,3],'tops':{'a':['a_patch','a_linen'],'b':['b_patch','b_blouse'],'c':['c_shirt'],'d':['d_green']}},
 'artisan':{'families':[4,3,5,1],'tops':{'a':['a_vest','a_linen'],'b':['b_blouse','b_bodice'],'c':['c_vest','c_shirt'],'d':['d_linen']}}}

def part(name):return Image.open(ROOT/'components'/f'{name}.png').convert('RGBA')
HAIR_FIT={'a_hair':(49,45,165,42),'hair_01':(53,46,165,37),'hair_02':(53,46,165,37),'hair_03':(54,48,164,35),'hair_05':(53,46,165,37),'hair_07':(53,46,165,37)}
PALETTES={'original':(0,0,0),'slate':(-24,-12,13),'olive':(-10,5,-13),'rust':(15,-9,-15)}
RECOLOR_TOPS={'a_linen','a_green','a_patch','b_blouse','b_patch','c_shirt','d_linen','d_green'}
def put(dst,name,rect,shift=None,cloth=False):
 w,h,x,y=rect;im=part(name).resize((w,h),Image.Resampling.LANCZOS)
 if shift is not None:
  a=np.array(im).astype(float);rgb=a[:,:,:3];mask=a[:,:,3]>0
  if cloth:
   # Restrict changes to approximate fabric zone; do not recolor the belt or dark stitching.
   yy=np.arange(h)[:,None]/h;mask &= rgb.mean(axis=2)>48
   if name in {'a_linen','a_green','a_patch','d_green'}:mask &= ~((yy>.54)&(yy<.74)&(rgb.mean(axis=2)<105))
  rgb[mask]=np.clip(rgb[mask]+np.array(shift),0,255);im=Image.fromarray(a.astype('uint8'))
 dst.alpha_composite(im,(x,y))
def skin_sample(name):
 a=np.array(part(name));h,w=a.shape[:2];r,g,b=a[:,:,:3].transpose(2,0,1).astype(float);yy,xx=np.indices((h,w));mask=(a[:,:,3]>240)&(yy>h*.76)&(xx>w*.35)&(xx<w*.70)&(r>g+12)&(g>b+8)&(r>75)
 return np.median(a[:,:,:3][mask],axis=0) if mask.any() else np.array([170,118,78])

def config(seed,profile='village',family=None):
 rng=random.Random(seed);p=PROFILES[profile];family=family or rng.choices(list(FAMILIES),weights=p['families'])[0];v={k:rng.choice(a) for k,a in CHOICES[family].items()};v['top']=rng.choice(p['tops'][family]);v['palette']=rng.choice(list(PALETTES)) if v['top'] in RECOLOR_TOPS else 'original';v['hair']=rng.choice([None,*HAIR_FIT]) if family=='a' and v['head']!='a_head2' else None;v['accessory']=rng.choice([None,'acc_pouch','acc_drawstring']) if family=='a' and v['top']!='a_merchant' else None;return dict(version=VERSION,seed=seed,profile=profile,family=family,pose='idle',**v)

def validate(c):
 if c['version']!=VERSION or c['pose']!='idle':raise ValueError('Unsupported version/pose')
 for slot,opts in CHOICES[c['family']].items():
  if c[slot] not in opts:raise ValueError(f'Incompatible {slot}: {c[slot]}')
 if c.get('hair') and (c['family']!='a' or c['hair'] not in HAIR_FIT or c['head']=='a_head2'):raise ValueError('Incompatible hair')
 if c.get('accessory') and (c['family']!='a' or c['accessory'] not in ['acc_pouch','acc_drawstring'] or c['top']=='a_merchant'):raise ValueError('Incompatible accessory')
 if c.get('palette','original') not in PALETTES or (c.get('palette','original')!='original' and c['top'] not in RECOLOR_TOPS):raise ValueError('Incompatible palette')

def compose(c):
 validate(c);f=c['family'];p=FAMILIES[f];out=Image.new('RGBA',CANVAS)
 shift=np.clip(skin_sample(c['head'])-skin_sample(f+'_head1'),-65,65);put(out,f+'_body',p['body'],shift);out.paste((0,0,0,0),(0,p['cut'],384,384))
 # Head beneath neckline, footwear and trousers/skirt beneath top.
 put(out,c['head'],p['head']);put(out,c['bottom'],p['bottom']);put(out,c['feet'],p['feet']);put(out,c['top'],p['top'],PALETTES[c.get('palette','original')],True)
 if c.get('hair'):put(out,c['hair'],HAIR_FIT[c['hair']])
 if c.get('accessory'):put(out,c['accessory'],(22,29,158,161))
 return out

def control(f):
 p=FAMILIES[f];im=part(f+'_control');h=p['height'];w=round(im.width*h/im.height);out=Image.new('RGBA',CANVAS);put(out,f+'_control',(w,h,192-w//2,360-h));return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('--seed',type=int,default=1);ap.add_argument('--count',type=int,default=1);ap.add_argument('--profile',choices=PROFILES,default='village');ap.add_argument('--family',choices=FAMILIES);ap.add_argument('--output',type=Path,default=ROOT/'generated');ap.add_argument('--config',type=Path);args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
 for i in range(args.count):
  c=json.loads(args.config.read_text()) if args.config else config(args.seed+i,args.profile,args.family);n=f"npc_{c['seed']:06}";compose(c).save(args.output/(n+'.png'));(args.output/(n+'.json')).write_text(json.dumps(c,indent=2))
if __name__=='__main__':main()
