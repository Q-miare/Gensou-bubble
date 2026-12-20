"""Street-facing plots, city skylines and the central plaza."""
from architecture import *
from places import special
from scipy.spatial import cKDTree
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
from pathlib import Path

def plaza(g,p):
 g.group('Village / Dragon fountain','mansion')
 x,y=p['xy'];k=Kit(g,x,y,p['z']+.23,.78)
 k.cyl(0,0,0,1.38,.15,'ae5a32',16,1.27,WA)
 k.cyl(0,0,.15,1.13,.06,GOLD,16,top='408886')
 k.cyl(0,0,.2,.61,.5,'39575a',8,.5)
 k.cyl(0,0,.7,.6,.15,GOLD)
 # A folded jade dragon coils around a pearl
 k.gem(0,0,1.58,.42,'ffca4a')
 def spine(t):return .67*cos(t),.67*sin(t),.9+.26*t
 for j in range(19):
  t=j*.48
  k.rod(spine(t),spine(t+.48),.105+.02*j/2,'338979' if j%2 else '2c7669',6,.112+.02*j/2)
  x,y,z=spine(t)
  k.cone(x,y,z,.115,.37,WA,4,.18*cos(t),.18*sin(t))
 h=k.at(*spine(9.12),1,-.36)
 h.box(0,0,-.18,.65,.62,.52,'368376')
 h.box(0,-.44,-.17,.56,.61,.29,'64b6a1')
 for s in [-1,1]:
  h.gem(s*.24,-.325,.18,.091,'fff677')
  h.rod((s*.21,.1,.22),(s*.47,.43,.74),.095,GOLD,5,.008)
  h.rod((s*.15,-.59,-.07),(s*.88,-.86,.16),.04,IV,4,.008)
 p['anchor']=[0,p['z']+1.75,0,1.38]

def sites(g,U,Z,P,roads,major,water,R):
 from approaches import link,gateways
 from palaces import landmark
 taken=[(0,0,3.16)];plaza(g,P['start'])
 gateways(g,P,R,taken)
 tree=cKDTree([p['xy'] for p in P.values()])
 def place(key,prefer,r,limit,minimum):
  p=P[key];world=Z[p['zone']]['world']
  steps=np.arange(minimum+1,limit+.01,.37)
  offsets=(np.array(circle(80,.03))[:,None,:]*steps[None,:,None]).reshape(-1,2)
  q=np.asarray(p['xy'])+offsets
  z=U.at(world,q)
  gap=np.minimum(roads.query(q)[0]-.76,(tree.query(q)[0]-.13)/1.61 if key=='castle' else tree.query(q)[0]-(1.74 if key=='doors' else 1.18))
  for x,y,rad in taken:
   if hypot(x-p['xy'][0],y-p['xy'][1])<rad+r+limit+.4:
    gap=np.minimum(gap,np.hypot(*(q-[x,y]).T)-rad-.25)
  wet,wz=water(world,q)
  z=np.where(wet<0,np.maximum(z,wz),z)
  gap=np.minimum(gap,r)
  score=gap-(.118 if p['hub'] or key=='palace' else .21)*np.linalg.norm(offsets,axis=1)-.041*np.linalg.norm(offsets-prefer,axis=1)+np.minimum(offsets[:,1],3)*.06
  if key=='hakurei':score-=np.linalg.norm(q-[85.77,10.85],axis=1)*.89
  if key not in ('garden','firepit','ship','ice','scarlet','moriya'):score-=np.clip(-wet,0,2)*.55
  score[(gap<minimum)|~np.isfinite(z)]=-np.inf
  for i in np.argsort(-score):
   if not np.isfinite(score[i]):break
   x,y=q[i];rad=gap[i]
   rim=q[i]+np.array(circle(12,0))*rad
   heights=U.at(world,rim)
   if not np.isfinite(heights).all() or np.ptp(heights)>rad*.91:continue
   base=max(z[i],np.percentile(heights,70))+.045
   if key in ('hakugyoku','eientei','scarlet','moriya','palace','moon','hakurei','temple'):
    # Survey the interior too. Otherwise the rising hillside can engulf the steps.
    survey=np.vstack([q[i]+np.array(circle(40,0))*rad*t for t in (.25,.5,.72,.86,.94)])
    base=max(base,float(np.nanmax(U.at(world,survey)))+.068)
   taken.append((x,y,rad))
   p['model' if p['hub'] else 'anchor']=[round(float(t),4) for t in (x,base+rad*(.47 if p['hub'] else .32),-y,rad)]
   theta=math.atan2(p['xy'][0]-x,y-p['xy'][1])
   if key not in major_keys:theta=float(np.clip(theta,-.55,.55))
   p['yaw']=theta
   return Kit(g,x,y,base,rad,theta)
 major_keys={item[0] for item in major}
 for key,dx,dy,bw,bd,*_ in major:
  if key=='start':continue
  p=P[key];hub=p['hub']
  radius=dict(hakugyoku=13.9,ship=11.6,yume=10.4,asama=10.2,castle=8.4,doors=8.3,firepit=8.1,palace=7.4,temple=5.6,reactor=5.3,hakurei=5.2).get(key,8.5 if hub else 4.35)
  k=place(key,[dx,dy],radius,19.4 if hub else 11.8,1.8 if hub else 1.15)
  assert k,key
  print(key,'radius %.1f, offset %.1f %.1f'%(k.r,k.x-p['xy'][0],k.y-p['xy'][1]))
  link(g,U,Z[p['zone']]['world'],key,p,k,taken,roads)
  if key=='hakurei':
   g.group('District / 博麗神社','mansion')
   shrine(k.at(0,0,0,.209));continue
  if hub:
   g.group('Hub %02d / %s'%(hub,p['name']),'mansion')
   landmark(k,key,hub)

  else:
   g.group('District / '+p['name'],'mansion')
   if special(k,key):continue
   slab(k,1.57,1.24,'d4af85',.05)
   a=k.at(0,0,.05,.83)
   if key=='temple':
    a.at(-.33,0,0,.68).hut(BLUE,temple=True);a.at(.56,.24,0,.67).pagoda(4)
   elif key=='palace':a.mansion('663756');a.at(0,-.51,.75,.38).dial('fb7095')
   elif key=='reactor':
    a.cyl(0,0,0,.81,.36,INK,12,.58,'fe6f27');a.gem(0,0,.72,.48,'ffe460')
    for u,v in circle(6,0):a.cyl(.77*u,.77*v,0,.13,.85,'505672',6,.075,GOLD)
   else:
    for j in [-1,0,1]:a.at(.61*j,.36,0,.44).skyscraper('667584',4 if j else 6,RED)
    for j in [-1,1]:
     a.box(0,.23*j-.31,0,1.91,.32,.28,'344e66')
     a.roof(0,.23*j-.31,.28,2.03,.43,.16,'64899a')
 g.group('Local / Shops and temples','mansion')
 roles={'pub':'shop','suzu':'shop','hieda':'kura','school':'school','fire':'watch','kiri':'shop','soba':'shop','dango':'stall','sweet':'stall','salt':'kura','wash':'kura','fisher':'hut','kourin':'shop','mari':'hut','alice':'mansion','haunt':'mansion','casino':'inn','baths':'inn','onsen':'inn','kyuto':'inn','oldM':'spire','hallM':'mansion','bar':'shop','out':'gate','torii':'gate','boundary':'gate','barrier':'gate','inari':'gate','shinsen':'pagoda','zenko':'pagoda','grave':'stupa','cem':'stupa','ice':'ice','villa':'temple','watatsuki':'lunar','rope':'watch','palace':'temple','temple':'temple','signal':'spire','torifune':'gate','moonGate':'gate','makaiE':'portal','wheel':'wheel','stage':'stage','oldShrine':'temple','oldfairy':'tree','fairy':'tree','ruin':'mansion','kappa':'stall','tanuki':'tree','tengu':'hut','capital':'pagoda','pharma':'stall','school2':'school','old':'inn','hokkai':'stupa','seven':'stupa','doorE':'portal','doorW':'portal','orchard':'tree','lost':'hut','scarletGate':'gatehouse','ellen':'shop'}
 from terrain import pond,geyser
 for key,size in [('pond',4.43),('eastSpring',3.37),('geyser',3.47),('wind',1.45)]:
  if key=='wind':continue
  b=place(key,[0,3],size,8.1,1.1)
  if not b:raise ValueError(key)
  (pond if key=='pond' else geyser)(b)
 for j,(key,role) in enumerate(roles.items()):
  if key not in P or P[key].get('anchor'):continue
  if key in ('scarletGate','rope'):continue
  if key in ('doorW','doorE'):
   from palaces import doorway
   b=place(key,[0,2],2.7,5.2,1.25)
   if b:
    for i in [-1,0,1]:doorway(b.at(.52*i,.4*abs(i),.5*abs(i),.41 if i else .58,-i*.4),('f09eaa' if key=='doorW' else 'a5bf62') if i<=0 else ('9dceee' if key=='doorW' else 'e47a32'))
   continue
  small=P[key]['zone']=='village'
  k=place(key,[0,2],3.91 if key=='hieda' else 2.28 if small else 4.13 if key in ("alice","villa") else 4.8 if key in ('school2','zenko','watatsuki','shinsen','tengu','onsen','kourin','mari','alice','villa','stage','casino','grave') else 2.9,7.15 if key in ('suzu','hieda') else 5.4 if small else 8.5 if key in ('school2','zenko','watatsuki','shinsen','tengu','onsen','kourin','mari','alice','villa','stage','casino','grave') else 6.7,.86 if small else 1.1)
  if not k:continue
  if key in ('pub','suzu','hieda'):
   shop(k,key);continue
  if special(k,key):continue
  slab(k,1.48,1.26,'debf88',.04)
  a=k.at(0,0,.04,.9)
  if role=='shop':a.machiya2(['303d4b','345979','73514b'][j%3],IV,[RED,SEA,'e59839'][j%3])
  elif role=='school':a.hut('4a5059',temple=True);a.at(.51,-.55,0,.64).trunk(1.45,'ce6239')
  elif role=='gatehouse':
   for s in (-1,1):
    a.box(.64*s,0,0,.63,.22,.64,'913b36')
    a.box(.41*s,0,0,.19,.32,1.0,'b14840')
    a.cone(.41*s,0,1,.18,.33,INK,4)
   for i in range(9):a.box((i-4)*.09,0,0,.023,.05,.6,INK)
  elif role=='portal':a.portal()
  elif role=='stall':a.stall(RED if j%2 else SEA)
  elif role=='inn':a.onsen_inn()
  elif role=='lunar':a.lunar_hall()
  elif role=='temple':a.shinto()
  elif role=='wheel':a.dial('fbd056',True)
  elif role=='stage':a.box(0,0,0,1.55,.98,.25,WOOD);a.roof(0,.12,.91,1.7,.84,.28,RED);[a.box(i*.65,.22,.25,.08,.09,.72,S) for i in [-1,1]]
  elif role=='ice':a.cyl(0,0,0,.76,.42,'d7f8fe',8,.61);a.cone(0,0,.42,.61,.47,'99d5e3')
  elif role=='tree':a.trunk(1.52,'e59279' if key=='orchard' else SEA)
  else:getattr(a,role)()
 return taken
