"""Compare real PNG pixels with an independent projection of the logical map.
The input may also be an archived PNG file object. No image is modified here.
"""
import math,statistics,json
from collections import Counter
from pathlib import Path
from PIL import Image

def verify(path,atlas,boxes):
 with Image.open(path) as image:
  width,height=image.size
  assert (width,height) in ((7200,5040),(1800,1260))
  pixels=image.load()
  px=width/372
  elevation=math.radians(68)
  tilt=math.sin(elevation)
  sites={r[0]:r for r in boxes}
  seen=Counter()
  problems=[]
  offsets=[(math.cos(j*math.tau/20),math.sin(j*math.tau/20)*tilt) for j in range(20)]
  for i,n in enumerate(atlas['nodes']):
   x,y,z=n['xyz']
   # North-up orthographic frame with the optical axis through (0,3,0).
   u=width/2+px*x
   v=height/2+px*(z*tilt-(y-3)*math.cos(elevation))
   if n.get('cite') or i==0:
    s=sites[i]
    assert n['name']==s[1] and math.hypot(s[2]*width/7200-u,s[3]*width/7200-v)<.002,n['id']
   def swatch(radius):
    sample=[pixels[int(u+px*radius*dx),int(v+px*radius*dy)][:3] for dx,dy in offsets]
    return tuple(statistics.median(channel) for channel in zip(*sample))
   kind='hub' if n.get('hub') else n['kind']
   radius={'start':.42,'gain':.19,'event':.429,'property':.459,'hub':.742}[kind]
   red,green,blue=swatch(radius)
   if kind=='gain':ok=green-red>32 and blue-red>20
   elif kind=='property':ok=red-green>22 and green-blue>48 and red-green<81
   elif kind in ('event','hub'):ok=red-green>79 and red-blue>80
   else:
    rim=swatch(1.7)
    ok=green>red+12 and rim[0]>rim[1]+35 and rim[1]>rim[2]+24
   if ok:seen[kind]+=1
   else:problems.append((n['id'],kind,[red,green,blue]))
  expected=Counter('hub' if n.get('hub') else n['kind'] for n in atlas['nodes'])
  assert not problems,(len(problems),'incorrect stop colours / positions',problems[:8])
  assert seen==expected,(seen,expected)
  expected_sites=sum(1 for i,n in enumerate(atlas['nodes']) if n.get('cite') or i==0)
  assert len(sites)==expected_sites,(len(sites),expected_sites)
  return dict(width=width,height=height,projected_labels=len(sites),verified_pixels_by_tile_type=dict(seen),
              tile_locations_verified=sum(seen.values()),mismatches=len(problems))

if __name__=='__main__':
 root=Path(__file__).resolve().parents[1]
 data=json.loads((root/'data/map.json').read_text(encoding='utf8'))
 boxes=json.loads((root/'.work/plate-validation.json').read_text(encoding='utf8'))['rows']
 for image in ['Atlas.png','Overview.png']:print(image,verify(root/'preview'/image,data,boxes))
