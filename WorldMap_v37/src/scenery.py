"""Landscape rhythms in reserved pockets between the playable roads."""
from craft import *
from scipy.spatial import cKDTree
from shapely import contains_xy,prepare

def peaks(k,col,h,snow):
 # Irregular long folds with a broken snow line
 base=[];mid=[];cap=(.23,.067,h)
 for j,(x,y) in enumerate(circle(9,.2)):
  u=x*(.87+.13*cos(j*4));v=y*.78
  base.append((u,v,-.36))
  z=.37+.17*sin(j*4.15)
  mid.append((u*(1-z)+cap[0]*z,v*(1-z)+cap[1]*z,z*h-.36*(1-z)))
 for j in range(9):
  c=tint(col,[.8,.94,1.07,.86,1.04][j%5])
  k.quad(base[j-1],base[j],mid[j],mid[j-1],c)
  k.tri(mid[j-1],mid[j],cap,tint('fff1db',.92+.08*(j%2)) if snow else tint(c,1.1))
def sprout(k,c,style):
 if style=='reed':
  for i in range(3):
   dx=i*.33-.33;dy=.28*cos(4*i);h=2.05+.51*sin(2*i+.4)
   k.cyl(dx,dy,-.26,.073,h+.26,'48804c',4,.061)
   for j in range(3):
    z=h-.6+j*.22;s=(-1)**(i+j)
    k.tri((dx,dy,z),(dx+.47*s,dy+.1,z+.26),(dx+s*.21,dy-.2,z+.22),c)
 elif style=='cedar':
  k.cone(0,0,-.12,.57,1.45,c,5)
  k.cone(0,0,.57,.46,1.22,tint(c,1.14),5,.09,-.09)
 elif style=='tree':
  k.cyl(0,0,-.32,.085,1,WOOD,4,.06,False)
  k.cyl(0,0,.39,.33,.55,c,6,.73,False)
  k.cone(0,0,.94,.73,.63,tint(c,1.08),6,.15,.09)
 elif style=='field':
  k.box(0,0,-.19,1.54,1.1,.22,'aa803a',top=c)
  for j in range(4):k.quad((-.74,-.45+.25*j,.042),(.74,-.45+.25*j,.042),(.74,-.38+.25*j,.042),(-.74,-.38+.25*j,.042),'ffdc74')
 elif style=='flower':
  for dx,dy,h in ((.38,.22,.76),(-.3,.14,.84),(.04,-.35,.58)):
   k.tri((dx-.06,dy,-.16),(dx+.05,dy,-.16),(dx,dy,h),'517447')
   k.cone(dx,dy,h,.29,.11,c,7)
   k.cone(dx,dy,h+.069,.134,.11,'954033',5)
 elif style=='stone':
  k.cyl(0,0,-.43,.56,1.37,c,5,.38,False)
  k.cone(0,0,.94,.38,.59,tint(c,1.22),5,.21,-.05)
 elif style=='cloud':
  for i in [-1,0,1]:
   k.cyl(.43*i,.12*i,-.22,.44-.073*abs(i),.37+.15*(1-abs(i)),c,6,.36)
 elif style=='gem':
  k.gem(0,0,.35,.33,c,1.36)
 elif style=='star':
  for s in [-1,1]:k.tri((0,0,.99+s*.61),(.17,0,.99),(-.17,0,.99),c)
  k.gem(0,0,.99,.18,'fff7d3')
def landscape(g,U,Z,P,R,roads,occupied,water):
 from groves import grove,paddies
 occupied=paddies(g,U,P,roads,occupied,water)
 grove(g,U,P,roads,occupied,water)
 thickets(g,U,P,roads,occupied,water)
 rng=np.random.default_rng(7997)
 tree=cKDTree([p['xy'] for p in P.values()])
 regions=[p['zone'] for p in P.values()]
 # Folded ridges rise in clear spaces. Keep the front of each estate readable.
 safe=occupied.buffer(.39);prepare(safe)
 wide=occupied.buffer(2.1);prepare(wide)
 broad=occupied.buffer(4.6);prepare(broad)
 hubs=cKDTree([[p['model'][0],-p['model'][2]] for p in P.values() if p.get('model')])
 placed=[]
 for world,land in U.D.items():
  poly=land['poly'];bound=poly.buffer(-.42);prepare(bound)
  x,y,u,v=poly.bounds
  q=rng.uniform([x,y],[u,v],(int((u-x)*(v-y)*.40),2))
  q=q[contains_xy(bound,*q.T)&~contains_xy(safe,*q.T)]
  z=U.at(world,q);gap=roads.query(q)[0]-.82
  ds,ni=tree.query(q);gap=np.minimum(gap,ds-1.26)
  wet,wz=water(world,q)
  big=~contains_xy(broad,*q.T)
  med=~contains_xy(wide,*q.T)
  near=hubs.query(q)[0]
  g.group('Landscape / '+world)
  small=0;ridge=0;field=0
  cells=set()
  for i in np.argsort(-gap):
   if not np.isfinite(z[i]) or gap[i]<.41:continue
   x,y=q[i];reg=regions[ni[i]];r=gap[i];h=z[i]
   wave=sin(.28*x+.39*y)+sin(.41*x-.22*y)+cos(.9*x+.2*y)
   if reg=='back' and hypot(x-4,y+82)<13 and wave>.21:continue
   if reg=='bamboo' or ((x-43)/27)**2+((y+41)/20.1)**2<1:continue
   if wet[i]<-.51:
    if rng.random()<.42:
     x0=rng.uniform(.22,.92);c='fff2b1' if reg in ('fire','old') else 'c3faf0'
     g.tri((x-x0,y,wz[i]+.032),(x+x0,y,wz[i]+.032),(x+.08,y+.13,wz[i]+.032),c)
    continue
   if min(wet[i],r)<.46:continue
   r=min(wet[i]+.1,r)
   seed=rng.random()
   t=(int(np.floor(x/1.6)),int(np.floor(y/1.6)))
   if t in cells:continue
   urban=reg in ('outside','moon','animal','old','village')
   high=reg in ('mtn','san','spring','valley','hill','border','hell','fire','makai','legacyM','shrine')
   if r>2.85 and reg not in ('nether','shrine','ship') and big[i] and near[i]>10 and (high or (reg in ('nether','sky','ship','back','dream','air','temple','lake') and wave>1.36)):
    rad=min(r-.12,6.75 if high else 4.6)
    if any((x-u)**2+(y-v)**2<(w+.68*rad)**2 for u,v,w in placed):continue
    if not poly.contains(__import__('shapely').Point(x,y).buffer(rad)):continue
    placed.append((x,y,rad));cells.add(t)
    col={'mtn':'965948','san':'954639','fire':'482939','hell':'773d44','spring':'ae6a50','valley':'827559','border':'ca756d','hill':'9eb26e','lake':'77888c','shrine':'b5895c','ship':'afa594','temple':'9c7f68','legacyM':'77528c','makai':'623c78','back':'704776','dream':'7d74ba'}.get(reg,'a2afc5')
    peaks(Kit(g,x,y,h,rad,rng.uniform(-1,1)),col,rng.uniform(.68,1.21) if high else .64,reg in ('mtn','san','sky','nether','air') and seed>.27)
    ridge+=1;continue
   style='cedar';palette='24574c 42795c 4c9567';scale=1.24;rate=.38
   if urban:
    style='tree';palette='4c8869 709762 a7ae55';rate=.39 if reg=='village' else .25;scale=.98
    if reg=='animal':style='stone';palette='46516b 363950 56627c';scale=1.65
    if reg=='moon':palette='ec9b92 7ebac3 fff2ba'
    if reg=='old':palette='e25833 c4833a 633453'
   elif reg=='plain' or (reg=='temple' and x>-36):
    style='tree';palette='dca446 e68a37 8e9f4d';scale=1.2;rate=.33
   elif reg=='sun':style='flower';palette='ffcc31 fffe92 ff9c21';scale=1.58;rate=.93
   elif reg=='bamboo':style='reed';palette='7fb839 b8c44a 25744d';rate=.87;scale=1.48
   elif reg in ('nether','border','hill','higan'):
    style='tree';palette='ef8193 ffb7a3 ffcacc' if reg!='higan' else 'bc303b e44d27 883c48';rate=.84;scale=2.23
   elif reg in ('forest','valley','lake'):
    style='tree' if wave>1.19 else 'cedar';palette='165d54 22605d 338367 569555' if reg!='lake' else '2f6670 427375 465d6d';rate=.83 if reg=='forest' else .53;scale=1.88
   elif reg in ('mtn','san','spring','temple','shrine'):
    style='tree' if wave>0 else 'cedar';palette='b53926 cf4c29 dc702a e5a032' if wave>-.8 else '3b6252 337060';rate=.57;scale=1.47
   elif reg in ('fire','hell','makai','legacyM','back'):
    style='stone' if reg in ('fire','hell') else 'gem'
    palette='562539 87343b cc4428' if style=='stone' else 'bd619f 5c407d 9d75bf';scale=1.64;rate=.34
   elif reg in ('air','sky','dream','ship'):
    style='star' if reg=='dream' or seed<.21 else 'cloud';palette='fff3c8 fffcec dce9ff';scale=1.88;rate=.31
   if seed>rate+wave*.17:continue
   size=min(r*.92,rng.uniform(.51,1.18)*scale,2.4 if med[i] else .76)
   if style=='field':size=min(size,2.0)
   if reg in ('makai','ship','legacyM'):size=min(size,r*.62)
   if size<.42:continue
   if style=='field' and any((x-a)**2+(y-b)**2<(s+size*.85)**2 for a,b,s in placed):continue
   if style=='field':placed.append((x,y,size))
   cells.add(t)
   base=Tangent(g,[x,y],U.grade([x,y])) if style in ('field','flower','gem','cloud') else g
   sprout(Kit(base,x,y,h,size,.12*sin(y/12) if style=='field' else rng.uniform(-1,1)),str(rng.choice(palette.split())),style)
   small+=1
  print(world,'ridges',ridge,'details',small)
 g.group('Crossings / engineered paths','road')
 for r in R:
  if r['kind'] not in ('rail','boat'):continue
  kind=r['kind'];points=r['path'];normals=r['normal']
  for i in range(1,len(points)-1):
   x,y,z=points[i];dx,dy=normals[i]
   if tree.query([x,y])[0]<1.18:continue
   a=Kit(Tangent(g,[x,y],r['grade'][i]),x,y,z,1,math.atan2(dy,dx))
   if kind=='rail':
    a.box(0,0,.031,.355,.065,.014,'916d5d')
   elif kind=='boat' and i%3==0:a.box(0,0,.025,.248,.035,.025,IV)

def thickets(g,U,P,roads,occupied,water):
 # Dense backdrops with open sightlines on the approach to the buildings.
 g.group('Landscape / Woods and precincts')
 rnd=np.random.default_rng(2190)
 from shapely.geometry import Point
 stop=cKDTree([n['xy'] for n in P.values()])
 around=occupied.buffer(.43)
 prepare(around)
 used=set()
 for key in 'mari alice signal kourin haunt oldfairy magic ice temple grave stage moriya scarlet shinsen hakurei hakugyoku villa casino tengu'.split():
  p=P[key]
  x,_,y,r=p.get('anchor',p.get('model',(*[p['xy'][0],0,-p['xy'][1]],1)))
  world='sky_terrace' if key=='villa' else 'nether_terrace' if key=='hakugyoku' else 'continent'
  patch=key in ('mari','alice','signal','haunt','magic','oldfairy','kourin')
  q=np.array([x,-y])+rnd.uniform([-13,-8],[13,13],(500 if patch else 180,2))
  z=U.at(world,q)
  gap=np.minimum(roads.query(q)[0]-.46,stop.query(q)[0]-1.1)
  mask=(gap>.66)&np.isfinite(z)&~contains_xy(around,*q.T)&(water(world,q)[0]>.41)
  for i in np.where(mask)[0]:
   a,b=q[i];cell=(int(a/1.32),int(b/1.32))
   if cell in used or b< -y and abs(a-x)<r+.89:continue
   if (a-x)**2+(b+y)**2>(13 if patch else 10)**2:continue
   used.add(cell)
   h=min(gap[i]*.98,rnd.uniform(1.21,2.25) if patch else rnd.uniform(.85,1.6))
   c=str(rnd.choice(('255743','33593e','386447','39563b','517139') if patch else ('31614f','935139','b86228')))
   if key=='hakugyoku':c='f7b8b6'
   if key=='ice':c='98bdc0'
   sprout(Kit(g,a,b,z[i],h,rnd.uniform(-1,1)),c,'cedar' if rnd.random()<.62 else 'tree')
 print('Precinct trees',len(used))
