"""Shoreline cut to land, scenic routes, street dressing and local facilities."""
from architecture import *
from shapely.geometry import Point,LineString,Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree
import mapbox_earcut

def ferry(g,U,world,xy,n,h,rad):
 # The headwaters curl behind the ridge beyond the former board boundary.
 contours=[]
 for j,f in enumerate([1.085,1,.936,.76,.46]):
  core=unary_union([Point(q).buffer(r*f,quad_segs=12) for q,r in zip(xy,rad)]).buffer(.26).buffer(-.26).simplify(.036)
  contours.append(core)
  for p in getattr(core,'geoms',[core]):
   if p.is_empty or p.geom_type!='Polygon':continue
   z=1.578+j*.009
   q=np.array(p.exterior.coords)[:-1]
   tri=mapbox_earcut.triangulate_float64(q.copy(),np.array([len(q)],np.uint32)).reshape(-1,3)
   g.batch(np.c_[q,np.full(len(q),z)][tri],np.tile(rgb(['b59c81','e9c998','8dcac0','56abb0','337e9b'][j]),(len(tri),1)))
 rng=Random(44)
 for i in range(96):
  j=rng.randrange(2,len(xy)-1)
  x,y=xy[j]+n[j]*rad[j]*rng.uniform(-.8,.8)
  if not contours[2].contains(Point(x,y)):continue
  w=rng.uniform(.19,1.13)
  g.tri((x-w,y,1.63),(x+w,y+.08,1.63),(x-.25,y+.137,1.63),'c3dfcf')
 for j in range(2,len(xy)-1,3):
  for s in [-1,1]:
   x,y=xy[j]+s*n[j]*rad[j]*.996
   g.cyl(x,y,1.51,.21,.24,'948c88',6,.135)
 # Punt, pole, two thwarts
 b=Kit(g,-116.72,77.54,1.65,1,.4)
 for i in [-1,1]:
  b.box(0,.41*i,.0,3.43,.081,.29,'734634')
  b.box(.84*i,0,.24,.23,.84,.065,'a96b3f')
  b.tri((1.7*i,.45,.0),(1.7*i,-.45,.0),(2.44*i,0,.49),WOOD)
 b.box(0,0,0,3.4,.85,.09,'b68355')
 b.rod((1.2,-.28,-.14),(-.48,-.78,1.13),.049,BARK)

def pond(k):
 a=k.at(0,0,0,.177)
 slab(a,8.82,6.68,'759450')
 koi(a,0,0,4.05,2.99,.04)
 for j in range(9):
  x,y=circle(9,.14)[j]
  if y<-.5:continue
  maple(a,x*3.99,y*2.98,2.01+.48*cos(j*2),['e68b97','fbbaa6','ed9ba5'][j%3])
 for j in range(22):
  x,y=circle(22,.21)[j]
  a.cyl(2.98*x,2.14*y,.12,.22,.039,'5d9c47',7)
 a.box(-1.23,1.28,.14,3.61,1.17,.22,'b6794f')
 for s in [-1,1]:a.box(-1.23+s*1.48,1.64,.26,.09,.1,1.38,WOOD)
 a.box(-1.23,1.64,1.33,3.11,.1,.5,'f2c967')
 for s in [-1,1]:a.box(2+s*.33,-2.42,.0,.069,.08,.98,WOOD)
 a.box(2,-2.42,.62,.92,.09,.55,WA)
 a.tri((1.77,-2.474,.71),(2.23,-2.474,.71),(2,-2.474,1.1),RED)
def geyser(k):
 a=k.at(0,0,0,.22)
 a.cyl(0,0,-1,4.39,1.06,'b6a583',16,3.9,'73c8be')
 for j in range(15):
  x,y=circle(15,0)[j]
  a.at(3.55*x,3.52*y,0,.66+.17*sin(j)).boulder(.61+.31*cos(j),'877a6e')
 for j in range(9):
  x,y=circle(9,0)[j];h=3.2+1.9*cos(j*3.6)
  a.rod((.29*x,.29*y,.06),(x*.55,y*.55,h),.25,'b6eff2' if j%2 else 'e4ffff',5,.055)
  for t in range(3):
   a.gem(x*(.57+.44*t),y*(.57+.44*t),h+.17-.29*t*t,.105,'e0fdfa',.23)
 for j in range(8):
  a.gem(-.43+.21*j,.52*sin(j*2),4.58+.26*j,.61+.23*cos(j),'f4fcf2' if j%2 else 'cdebec',.45)
def cable(g,U,P,R,avoid,reserve):
 rows=[r for r in R if r['kind']=='cable']
 assert len(rows)==2
 raw=np.vstack([r['path'] for r in rows])
 raw=raw[np.argsort(raw[:,1])]
 pts=raw[np.linspace(0,len(raw)-1,6).astype(int)];g.group('District / Moriya cable','mansion')
 v=(pts[-1,:2]-pts[0,:2]);v=v/np.linalg.norm(v);n=np.array([v[1],-v[0]])
 # Both directions run beside the playable route rather than over the stops.
 posts=[]
 for j,(x,y,z) in enumerate(pts):
  q=np.array([x,y])-n*2.67+v*(2.31 if j==0 else -.32 if j==5 else 0)
  if j==5:q=np.array([-66.24,52.52])
  h=U.height('continent',*q)
  b=Kit(g,*q,h,1,math.atan2(n[1],n[0]))
  top=max(z+2.77,h+2.89);posts.append(np.r_[q,top])
  for s in [-1,1]:
   b.rod((s*.415,0,-.19),(s*.19,0,top-h),.075,'4c4c47')
   b.rod((s*.34,0,.71),(-s*.21,0,top-h-.42),.035,'805842')
  b.box(0,0,top-h,1.73,.21,.18,INK)
  reserve.append(Point(q).buffer(.61))
  if j in (0,5):
   b.box(0,0,-.81,2.07,2,1.23,'715c43')
   b.box(0,-1.02,2.05,2,.11,.34,'39515e')
   for s in [-1,1]:lantern(b,s*.76,-1.12,1.78,1.06)
   for i in range(3):b.box(0,-1.45+i*.16,-.26,1.4,.17,.41+.12*i,'a0896b')
   for i in range(3):b.box((i-1)*.29,-1.089,2.17,.178,.023,.094,WA)
   for s in [-1,1]:b.box(.91*s,0,.33,.15,2,1.97,CEDAR)
   gable(b,2.7,2.36,top-h+.14,.63,SLATE)
   P['rope' if j==0 else 'moriya']['station']=[q[0],h,-q[1]]
   if j==0:P['rope']['anchor']=[q[0],h+1.42,-q[1],3]
 for j,(p,q) in enumerate(zip(posts,posts[1:])):
  for s in [-1,1]:
   def point(t):return p*(1-t)+q*t+np.r_[n*.69*s,-.38*sin(pi*t)]
   for i in range(5):g.rod(point(i*.2),point((i+1)*.2),.037,'393344',4)
   if (j+s)%3==0:continue
   b=Kit(g,*point(.54+s*.16),1,math.atan2(n[1],n[0]))
   b.box(0,0,-.417,.062,.08,.42,INK)
   b.box(0,0,-1.19,.78,.93,.43,'c23525' if s>0 else 'e79219')
   b.box(0,0,-.76,.74,.91,.39,'34617a')
   b.box(0,0,-.37,.88,.99,.12,IV)
 # Shops on the approach between the village road and the lower station
 def roadsafe(x,y):return avoid(x,y,.39)
 for j in range(8):
  for sign in (-1,1):
   x=-55.64-j*1.53;y=39+(x+54)*.31+sign*1.59
   if j==0 and sign==1:y-=.48  # leave the uphill bend open
   if roadsafe(x,y):continue
   # Keep the boarding lane clear of the lower station.
   if hypot(x-posts[0][0],y-posts[0][1])<1.42:continue
   b=Kit(g,x,y,U.height('continent',x,y),1.012,.31+(pi if sign<0 else 0))
   b.box(0,0,-.55,1.49,.86,.68,'834637')
   b.stall([RED,'e59132',SEA,'643654'][j%4]);reserve.append(Point(x,y).buffer(.91))
   h=1.46+.25*(j%3)
   b.box(0,.444,-.29,1.43,.71,h+.29,'814d35')
   b.box(0,.077,1.01,1.29,.032,h-1.14,'f8d295')
   for m in [-2,-1,0,1,2]:b.box(m*.245,.052,.98,.05,.052,h-.94,'603829')
   gable(b.at(0,.39,0),1.53,1.16,h,.38,'375061' if j%3 else '703d34')
   if j%2:
    b.box(.54,-.46,.0,.041,.058,1.82,BARK)
    b.box(.405,-.46,1.02,.26,.05,.79,RED if j%3 else SEA)
    b.disc(.402,-.48,1.54,.074,IV)
   lantern(b,-.48,-.45,.67,.75)
def amenities(g,U,Z,P,R,roads,plots,water):
 reserve=[];rng=Random(156);tree=cKDTree([n['xy'] for n in P.values()])
 def avoid(x,y,r):
  return roads.query([x,y])[0]<r+.26 or tree.query([x,y])[0]<r+.92 or any((x-u)**2+(y-v)**2<(r+s)**2 for u,v,s in plots)
 cable(g,U,P,R,avoid,reserve)
 g.group('District / Pilgrim lanes','mansion')
 # A pair of attached, swept-back wings. Keep the open centre on the path.
 p=P['scarletGate'];a=np.array(p['xy'])
 p['anchor']=[a[0],p['z']+1.19,-a[1],3]
 for s in (-1,1):
  axis=np.array([.84,.54])*s
  q=a+axis*1.91
  c=Kit(g,*q,U.height('continent',*q),1,.571)
  c.box(0,0,-.54,.76,.83,3,'a33e3a')
  c.box(0,0,2.45,.93,.96,.18,WA);c.cone(0,0,2.63,.66,1.07,INK,4)
  reserve.append(Point(q).buffer(.84))
  tip=q+axis*1.74+np.array([-.42,.68])
  if not avoid(*tip,.36) and min(roads.query(np.linspace(q,tip,9))[0])>.62:
   end=U.height('continent',*tip)
   for z,r,col in [(.23,.21,'99433e'),(.51,.11,'4e3648'),(1.27,.052,INK)]:
    g.rod((*q,c.z+z),(*tip,end+z),r,col,6)
   for t in np.linspace(.16,.99,9):
    x,y=q+(tip-q)*t
    g.cyl(x,y,c.z+(end-c.z)*t+.34,.04,.99,INK,5)
   g.cyl(*tip,end-.37,.19,1.92,'a33e3a',6)
   g.cone(*tip,end+1.55,.25,.36,INK,6)
   reserve.append(LineString([q,tip]).buffer(.34))
 a=np.array(P['torii']['xy']);v=P['hakurei']['xy']-a
 n=np.array([v[1],-v[0]])/np.linalg.norm(v)
 for q in np.linspace(a,a+v,6)[1:-1]:
  for sign in [-1,1]:
   x,y=q+sign*n*1.44
   if avoid(x,y,.32):continue
   lamp(Kit(g,x,y,U.height('continent',x,y)),0,0,0,1)
   reserve.append(Point(x,y).buffer(.29))
 g.group('Village / Street furniture','mansion')
 # Finish the district threshold, joining the gate to the hall across the court
 xp,zh,yp,rr=P['hakurei']['anchor']
 d0=P['hakurei']['xy'];center=np.array([xp,-yp])
 dv=center-d0;length=np.linalg.norm(dv);dv=dv/length
 for j in range(17):
  for s in [-1,1]:
   x,y=center+np.array([s*5.04+.63*sin(j*4),-4.7+j*.58])
   if roads.query([x,y])[0]<1.12 or tree.query([x,y])[0]<2.34:continue
   z=U.height('continent',x,y)
   b=Kit(g,x,y,z)
   b.cyl(0,0,-.32,.111,1.85,'784131',4)
   for m in range(3):b.cone(0,0,.54+m*.88,1.11-.21*m,2.03-.12*m,['214a42','2b5a4c','3c765b'][m],6)
   reserve.append(Point(x,y).buffer(.81))
 # Timber rail, a little channel and a crossing by the bookshop
 x,_,z,r=P['suzu']['anchor']
 for j in range(18):
  q=np.array([x-3.57+j*.42,-z-2.02+.21*sin(.38*j)])
  if roads.query(q)[0]<.31 or tree.query(q)[0]<1.02:continue
  b=Kit(g,*q,U.height('continent',*q),1,.17*cos(j*.38))
  b.box(0,0,-.04,.453,.429,.071,'7c8365',top='5aada8')
  b.box(0,.211,.007,.44,.072,.096,'90704a')
  if 6<=j<=8:b.box(0,0,.126,.4,.82,.06,'754333')
  reserve.append(Point(q).buffer(.225))
 for j in range(4):
  a=Kit(g,0,0,1.15,1,.785+j*pi/2)
  for s in [-1,1]:a.box(.275*s,-3.4,.01,.079,.32,.18,WOOD)
  a.box(0,-3.4,.19,.844,.36,.062,'b36c37')
  a.box(0,-3.59,.24,.82,.052,.14,'95442a')
 # Short runs of open drainage, benches and trees between the shops.
 for key in ['vN','vW','vS','vE','start','pub','suzu','hieda','school','dango','soba','kyuto','onsen']:
  x,y=P[key]['xy']
  for j in range(12):
   u,v=circle(12,.45)[j];t=3.53 if key=='start' else rng.uniform(1.54,3.28)
   a,b=x+t*u,y+t*v
   if avoid(a,b,.3) or hypot(a-8,b)<4.5:continue
   c=Kit(g,a,b,U.height('continent',a,b),1,j*pi/6)
   if j%5==0:
    c.box(0,0,-.08,.78,.38,.34,'7b4831',top='ce9856')
    if key=='dango':c.at(0,.13,.26,.62).parasol(RED)
    else:lantern(c,0,0,.52,1.31)
   elif j%5==1:
    c.cyl(0,0,0,.33,.39,'917653',8,.29,'4d8f91')
    for s in [-1,1]:c.box(.29*s,0,.36,.049,.07,.69,WOOD)
    gable(c,.91,.67,.99,.31,SLATE)
   elif j%5==2:
    c.box(0,0,0,.38,.43,.32,'775748')
    c.at(0,0,.27,.67).trunk(1.15,'568350')
   elif j%5==3:
    c.box(0,0,.0,.073,.073,1.56,WOOD);c.box(0,0,1.5,.72,.082,.07,WOOD)
    lantern(c,.29,0,1.31,.87)
   else:lamp(c,0,0,0,.96)
   reserve.append(Point(a,b).buffer(.38))
 return reserve
