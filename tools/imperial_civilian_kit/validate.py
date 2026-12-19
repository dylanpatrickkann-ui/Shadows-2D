from compose import *
import hashlib
for profile in PROFILES:
 for family in FAMILIES:
  for seed in range(12):
   c=config(seed,profile,family);assert c==config(seed,profile,family)
   s=compose(c);assert s.size==CANVAS and s.mode=='RGBA' and s.getbbox() and s.getbbox()[3]==360
   assert s.tobytes()==compose(json.loads(json.dumps(c))).tobytes()
# deliberate invalid combination
c=config(1,'village','d');c['head']='a_head1'
try:compose(c)
except ValueError:pass
else:raise AssertionError('Incompatible head accepted')
print('PASS: 192 seeded cases, repeatability, JSON replay, RGBA dimensions, foot baseline, incompatible head rejected. Visual fit not exhaustively verified.')
