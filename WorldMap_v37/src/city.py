"""Subdivide buildable land into frontages, courtyards and setbacks."""
from architecture import *
from places import steam
from shapely.geometry import Point,Polygon,LineString
from shapely.ops import unary_union
from shapely import affinity,prepare,contains_xy
from scipy.spatial import cKDTree
from collections import Counter
from proto_build import mrr_axes
LIMITS={
 'village':[(-23,-11),(-19,-16),(-11,-18),(13,-18),(22,-12),(23,10),(14,17),(-12,19),(-22,12)],
 'old':[(-157,-21),(-151,-24),(-136,-19),(-105,-23),(-104,9),(-120,11),(-157,9)],
 'animal':[(-158,18),(-105,17),(-106,56),(-121,60),(-158,53)],
 'outside':[(106,-31),(123,-39),(151,-33),(159,-13),(159,30),(141,43),(119,44),(106,33)],
 'moon':[(106,-96),(137,-100),(154,-86),(152,-57),(134,-52),(111,-57)]}
def face(a,x,y,z,w,h,c,axis=0):
 u,v=(w/2,0) if not axis else (0,w/2)
 a.quad((x-u,y-v,z),(x+u,y+v,z),(x+u,y+v,z+h),(x-u,y-v,z+h),c)
def tower(a,w,d,H,animal,rng):
 # Deep street base, setbacks, lit facades. Storey lines are paper insets.
 c=rng.choice(['252438','383041','4b3442','302941','494151'] if animal else ['577284','427087','8b9f9e','557788','718793','987765'])
 light='ff5340' if animal else rng.choice(['fff0bc','afe4e9','d0edeb','ffca6b'])
 shade='972d39' if animal else tint(c,1.41)
 style=rng.randrange(4)
 lower=min(2.17,H*.23);w0=w;d0=d
 a.box(0,0,-.44,w,d,lower+.44,tint(c,.82),top=tint(c,1.28))
 for s in [-1,1]:
  face(a,0,s*d*.503,.14,w*.92,lower*.52,shade)
  face(a,s*w*.503,0,.16,d*.9,lower*.51,shade,1)
 w*=rng.uniform(.72,.94);d*=rng.uniform(.73,.96)
 a.box(0,0,lower,w,d,H-lower,c,top=tint(c,1.43))
 n=max(2,round((H-lower)/.69));step=(H-lower)/n
 for j in range(n):
  z=lower+step*(j+.19)
  for s in (-1,1):
   for axis in (0,1):
    size=(d if axis else w)
    run=3 if (animal or style==2) and H>5 else 1
    for i in range(run):
     mid=((i+.5)/run-.5)*size;u,v=mid,s*d*.504
     if axis:u,v=s*w*.504,mid
     col=light if rng.random()<(.31 if animal else .26) else shade if rng.random()<.68 else tint(c,.59)
     face(a,u,v,z,size*.81/run,step*(.38 if style else .57),col,axis)
 if style in (0,2) or H>7:
  for s in [-1,1]:
   for t in [-1,1]:
    a.box(s*w*.48,t*d*.48,lower,.095,.095,H-lower+.14,tint(c,1.42))
 if style==3 and H>6:
  a.box(0,0,H-.38,w*1.04,d*1.05,.26,light)
 if H>3:
  a.box(w*.074,0,H,w*.48,d*.58,.39,tint(c,.8))
  if H>8:
   a.cyl(.071*w,0,H+.32,.06,.86,tint(c,.79),5,.043)
   a.gem(.071*w,0,H+1.23,.08,'ff3934')
def nagaya(a,w,d,h,zone,rng,idx):
 old=zone=='old';lunar=zone=='moon'
 c=rng.choice(['28415b','365884','2d5579','203750'] if old else ['3c6580','487f88'] if lunar else ['344356','51434a','55413c','48535c','796044','435966'])
 wood='6b3631' if old else '634032'
 wall='faf0da' if lunar else rng.choice(['e8bf92','dbac71','edce9c','f7dbb8','ae7550'])
 trim=rng.choice(['ba3825','c0672a','2e6460','313e61','734157'])
 a.box(0,0,-.35,w*.964,d*.87,h+.35,wall)
 lean=rng.random()>.56
 gable(a,w,d,h,min(.88,d*(.26 if lean else .35)),c,wood,.71 if lunar else .31 if lean else .02,.049 if lunar else .006)
 for s in [-1,1]:
  face(a,0,s*d*.439,.083,w*.89,h*.42,wood)
  face(a,w*.14,s*d*.445,.16,w*.45,h*.27,'ffbe62' if old else 'e2b773')
  for i in range(3):face(a,w*(.012+i*.122),s*d*.449,.16,.04,h*.31,wood)
  if h>1.4:face(a,0,s*d*.44,h*.64,w*.71,h*.22,wood)
  if not lunar:
   for i in [-1,1]:face(a,w*(-.28+i*.083),s*d*.452,h*.23,w*.15,h*.23,trim)
 else:
  a.box(0,0,h*.48,w*.999,d*.982,.068,c)
 if old:
  for u in (-1,1):
   for j in range(3):
    x=w*(j-1)*.31
    a.cyl(x,u*d*.494,h*.47,.096,.17,'ff8a2b' if j==1 else 'e64525',5,.09)
  if idx%6==0:
   a.box(0,0,h+.27,w*.26,.32,.65,'97523b')
   gable(a.at(0,0,h+.88),w*.35,.46,0,.17,c)
 elif zone=='village':
  if idx%3==1:
   a.box(w*.38,-.51*d,.39,.096,.091,.79,wood)
   face(a,w*.31,-.518*d,.51,w*.225,.54,trim)
  if idx%4==0:lantern(a,-w*.35,-d*.504,h*.45,.73)
  if idx%6==0:a.box(.32*w,0,h+.18,.27,.31,.6,'865745')
 if lunar:a.box(0,0,h*.48,w*.99,d*.94,.06,'549395')
def build_city(g,U,Z,P,R,plots,roads,water,reserved):
 rng=Random(52341)
 taken=[Point(x,y).buffer(r,quad_segs=8) for x,y,r in plots]+reserved
 occupied=unary_union(taken);out=[];counts=Counter();tall=Counter();highest=Counter()
 tree=cKDTree([p['xy'] for p in P.values()]);points=list(P.values())
 streets=unary_union([r['line'].simplify(.12) for r in R])
 clearance=streets.buffer(.496,quad_segs=2,join_style=2)
 stops=unary_union([Point(p['xy']).buffer(1.34 if p['hub'] else .86,quad_segs=3) for p in P.values()])
 for zone,bounds in LIMITS.items():
  world=Z[zone]['world'];city=Polygon(bounds).intersection(U.D[world]['poly'].buffer(-.69))
  road_blocks=city.difference(clearance).difference(stops).difference(occupied)
  high=zone in ('animal','outside')
  g.group('City / '+zone,'mansion')
  for block in sorted(getattr(road_blocks,'geoms',[road_blocks]),key=lambda a:-a.area):
   if block.area<1.2 or block.geom_type!='Polygon':continue
   u,v,L,W,mid=mrr_axes(block)
   yaw=math.atan2(u[1],u[0])
   # Build in rows along the shared street. End lots shrink to fit irregular corners.
   step=rng.uniform(3.2,4.85) if high else rng.uniform(1.51,2.21) if zone=='village' else rng.uniform(1.8,2.84)
   nx=max(1,round(L/step));ny=max(1,round(W/step))
   bw=L/nx;bd=W/ny
   free=block
   lots=[]
   for ix in range(nx):
    for iy in range(ny):
     q=mid+u*((ix+.5)*bw-L*.5)+v*((iy+.5)*bd-W*.5)
     if not block.contains(Point(q)):continue
     if nx>=4 and ny>=3 and ix==nx//2 and iy==ny//2:continue
     for sw,sd in ((.988,.977),(.94,.76),(.69,.96),(.69,.7),(.52,.48)):
      w,d=sw*bw,sd*bd
      if min(w,d)<.87:break
      x,y=u*w*.5,v*d*.5
      rect=Polygon([q-x-y,q+x-y,q+x+y,q-x+y])
      if block.covers(rect):
       lots.append((q,w,d,yaw,rect));break
   if lots:free=block.difference(unary_union([a[-1] for a in lots]))
   # Fill residual street frontages in the local street's own direction.
   for part in getattr(free,'geoms',[free]):
    if part.area<1.44 or part.geom_type!='Polygon':continue
    strip=part.buffer(-.47,quad_segs=1)
    if strip.is_empty:continue
    for cell in getattr(strip,'geoms',[strip]):
     if cell.geom_type!='Polygon' or cell.area<.04:continue
     ax,ay,l,b,q=mrr_axes(cell)
     l+=.88;b+=.88
     slices=max(1,round(l/(2.63 if high else 1.78)))
     for m in range(slices):
      c=q+ax*l*((m+.5)/slices-.5)
      if not cell.contains(Point(c)):continue
      for scale in (.97,.73,.49):
       w,d=l/slices*scale,min(2.82,b)*scale
       if min(w,d)<.78:break
       x,y=ax*w/2,ay*d/2
       rect=Polygon([c-x-y,c+x-y,c+x+y,c-x+y])
       if part.covers(rect):
        lots.append((c,w,d,math.atan2(ax[1],ax[0]),rect));break
   if not lots:continue
   samples=np.array([a[0] for a in lots]);elev=U.at(world,samples);wd,_=water(world,samples)
   for (q,w,d,theta,rect),z,wet in zip(lots,elev,wd):
    x,y=q
    if not np.isfinite(z) or wet<min(w,d)*.46:continue
    if zone=='old' and z>-3.95:continue
    if zone=='animal' and z>-.7:continue
    if zone=='outside' and x<108:continue
    if zone=='animal' and hypot(x+128,y-32)<9.23:continue
    if zone=='outside' and 24<y<36 and 108<x<120 and rng.random()<.64:continue
    if high and zone=='outside' and ((y>20 and x<117) or (y<13 and x<141 and int(3*x+7*y)%4!=0)):
     style='suburb'
    else:style=zone
    # Cut lots on the high side and support the downhill facade with stone.
    corners=U.all(np.array(rect.exterior.coords)[:4])
    if np.ptp(corners)>min(1.45,.43*min(w,d)+.24):continue
    z=max(z,float(corners.max())-.052)
    ceiling=22
    for i in tree.query_ball_point(q,13):
     p=points[i];s=rect.distance(Point(p['xy']))
     delta=p['z']+.19-z
     # Keep a conical clearance to every token. Also reserve a north-facing atlas projection.
     ceiling=min(ceiling,s*3.36+delta-.2)
     if p['xy'][1]>y and abs(x-p['xy'][0])<.54*hypot(w,d)+.29:
      ceiling=min(ceiling,2.1*s+delta-.12)
    if ceiling<1.15:continue
    a=Kit(g,x,y,z,1,theta)
    if style in ('animal','outside'):
     h=rng.uniform(4.3,19.5) if min(w,d)>1.98 else rng.uniform(2.8,7.65)
     if zone=='outside' and y>18:h*=1.28
     h=min(ceiling-.46,h)
     if h<1.07:continue
     tower(a,w,d,h,zone=='animal',rng)
     if zone=='outside' and y>18:
      a.box(0,0,h-.21,w*.72,d*.74,.49,'dbebe8')
      a.cyl(0,0,h+.21,.071,.94,'599999',5)
      for j in range(4):a.box(0,-d*.506,h*(.23+.18*j),w*.87,.032,.087,'76dfd6')
     if h>7:tall[zone]+=1
     highest[zone]=max(highest[zone],round(h,1))
    else:
     h=min(ceiling-.52,rng.uniform(1.01,2.32) if style=='village' else rng.uniform(1.42,3.33))
     if h<.79:continue
     if style=='suburb':
      a.box(0,0,-.36,w*.95,d*.91,h+.36,'e7d4b6')
      gable(a,w,d,h,.59,SLATE if counts[zone]%3 else '884434',PLASTER,.04)
      for t in [-1,1]:
       a.box(.18*w,t*d*.46,h*.49,.42*w,.05,.26*h,'54737a')
       a.box(-.26*w,t*d*.46,.0,.212*w,.04,.55*h,WOOD)
     elif zone=='old' and counts[zone]%9==3:
      h=.12;a.box(0,0,-.43,w*.94,d*.89,.61,'694739')
      for u,v in circle(13,0):a.gem(u*w*.41,v*d*.36,.21,.18,'695859',.22)
     else:nagaya(a,w,d,h,style,rng,counts[zone])
     if zone=='old' and counts[zone]%4==1 and ceiling>h+1.67:
      a.cyl(0,0,h,.132,1.45,'6a4a48',6,.11)
      a.cyl(0,0,h+1.42,.161,.112,INK)
      if ceiling>h+3.96 and counts[zone]%3:steam(a,0,0,h+1.76)
     if zone=='old' and counts[zone]%9==3:
      a.cyl(0,0,h+.08,min(w,d)*.384,.08,'b1e1d9',10)
      if ceiling>h+2.43:steam(a,0,0,h+.21)
    low=float(corners.min())-z-.18
    if low<-.3:
     a.box(0,0,low,w*.99,d*.98,.033-low,'60504a' if zone=='old' else '827261',top='baa88f')
    counts[zone]+=1;out.append(rect)
 print('TOWNS',dict(counts),'high',dict(tall),'tallest',dict(highest),flush=True)
 return unary_union([occupied,*out])
