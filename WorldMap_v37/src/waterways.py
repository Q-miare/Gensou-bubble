"""The village's moat and feeder channels share banks with the existing waterways."""
from architecture import *
from craft import Tangent
from shapely.geometry import Point,LineString
from shapely.ops import unary_union
from scipy.spatial import cKDTree

def willow(a):
 a.rod((0,0,-.21),(.27,0,2.33),.159,'645134',6,.093)
 for j,(x,y) in enumerate(circle(8,.34)):
  z=2.67+.32*sin(j*5);p=(.29+x*.84,y*.81,z)
  a.rod((.23,0,1.71),p,.069,'5b6433',5,.038)
  a.gem(*p,.59,'60933b' if j%2 else '80a844',.53)
  for n in range(3):
   u,v,w=p;u+=.32*sin(n*2);v+=.33*cos(2*n)
   h=1.36+.73*sin(j*3+n*.78)
   for l in range(4):
    b=(u+.082*(x+.32),v+.041*y,w-h*.25)
    a.rod((u,v,w),b,.033,'799a39',3)
    a.tri((u-.083,v,w+.11),(u+.081,v+.019,w),b,'abc948')
    u,v,w=b

def waterworks(g,U,P,R,roads,occupied,streams):
 reserved=[];tree=cKDTree([p['xy'] for p in P.values()])
 def can(q,r):
  return roads.query(q)[0]>.32+r and tree.query(q)[0]>.97+r and not occupied.intersects(Point(q).buffer(r))
 def bed(q):return U.height('continent',*q)
 def line(nodes,width,col):
  track=LineString(nodes)
  pts=np.array([track.interpolate(t).coords[0] for t in np.linspace(0,track.length,round(track.length/.21)+1)])
  n=np.gradient(pts,axis=0)[:,::-1]*[-1,1];n/=np.linalg.norm(n,axis=1)[:,None]
  # Lay water on each triangle and keep road crossings below the decks.
  sides=[]
  for v in [-1,-.52,0,.52,1]:
   xy=pts+v*n*width;z=U.at('continent',xy)+.043
   sides.append(np.c_[xy,z])
  for i in range(1,len(pts)):
   for a,b in zip(sides,sides[1:]):g.quad(a[i-1],a[i],b[i],b[i-1],col)
  reserved.append(track.buffer(width+.13))
  return pts,n
 g.group('Water / Village and willows','water')
 jade=next(r for r in streams if r[1]=='jade')
 _,_,path,normals,h,w=jade
 for i,(q,n,z,r) in enumerate(zip(path,normals,h,w)):
  if not 13<q[0]<47:continue
  if i:
   p=path[i-1];m=normals[i-1];v=h[i-1];s=w[i-1]
   g.quad((* (p-s*m),v+.058),(*(p+s*m),v+.058),(*(q+r*n),z+.058),(*(q-r*n),z+.058),'44976f')
  for side in [-1,1]:
   b=q+side*n*(r+.34)
   if can(b,.34):
    a=Kit(g,*b,bed(b),1,math.atan2(-n[0],n[1]))
    a.box(0,0,-.28,.51,.74,.325,'5e765c',top='999e80' if i%3 else 'bdba91')
    a.box(0,-.34*side,-.26,.51,.134,.37,'60724d')
   b=q+side*n*(r+.91)
   if i%6==(2 if side==1 else 0) and can(b,.87):
    willow(Kit(g,*b,bed(b),.93,math.atan2(-side*n[1],-side*n[0])))
    reserved.append(Point(b).buffer(.75))
  if i%3==0:
   b=q+n*.55*sin(i*7)
   a=Kit(g,*b,z+.081,1,i)
   for j in range(5):
    t=tau*j/5;a.tri((0,0,0),(.034,.027,.004),(.136*cos(t),.136*sin(t),.015),'eecc63')
   a.box(0,.23,.003,.42,.024,.008,'a3d792')
 P['canal']['anchor']=[28,1.36,14.4,4.5]
 # The Jade river already protects the west and south sides of the settlement.
 walls=[(-23.9,13),(-16.65,19.81),(-6.4,21.1),(12,20.55),(21.7,16.3),(25.71,8.1),(26.5,-6),(24.11,-14.42)]
 pts,n=line(walls,.54,'479a99')
 west=path[(path[:,1]<=13)&(path[:,0]<24.2)&(path[:,1]>-26)]
 rim=LineString(walls+west[::-1].tolist()+[walls[0]])
 g.group('Village / Plaster wall','mansion')
 # Shared cross-sections mitre the corners; leave clean openings at roads.
 track=LineString(walls).offset_curve(-.91,join_style='round',quad_segs=4)
 last=None
 for i,t in enumerate(np.linspace(0,track.length,1+round(track.length/.52))):
  q=np.array(track.interpolate(t).coords[0])
  v=np.array(track.interpolate(min(t+.25,track.length)).coords[0])-track.interpolate(max(t-.25,0)).coords[0]
  n=np.array([v[1],-v[0]])/np.linalg.norm(v)
  if not can(q,.32) or np.min(np.linalg.norm(path-q,axis=1)-w)<1.1:
   last=None;continue
  levels=[(-.31,.29),(.21,.29),(.21,.18),(.85,.18),(.85,.33),(.97,.33)]
  section=np.array([[(* (q+n*d*s),bed(q)+z) for s in [-.5,.5]] for z,d in levels])
  if last is not None:
   for l,c in enumerate(['817060','817060','edd4aa',SLATE,SLATE]):
    for j in range(2):
     g.quad(last[l,j],section[l,j],section[l+1,j],last[l+1,j],c)
   g.quad(*last[-1],*section[-1,::-1],SLATE)
  for l,c in enumerate(['817060',None,'edd4aa',None,SLATE]):
   if c:g.quad(*section[l],*section[l+1,::-1],c)
  if i%5==0:Kit(g,*q,bed(q),1,math.atan2(v[1],v[0])).box(0,0,.09,.095,.24,.79,BARK)
  last=section;reserved.append(Point(q).buffer(.26))
 g.group('Water / Mountain channels','water')
 # From the apron of the falls, across the two paths to the spring river.
 x,z,y,r=P['fall']['anchor'];scale=r/3.52*.82
 p=[x-.26*r/3.52,-y+.05*r/3.52-2.74*scale]
 end=min(next(s[2] for s in streams if s[1]=='spring'),key=lambda q:np.linalg.norm(q-[-33,45]))
 coords,normal=line([p,(-34.86,50.5),(-34.16,48.7),(-33.68,47.5),end],.984,'55b5c6')
 # Extend each strip of the elevated apron down to the actual stream bed.
 startZ=z-.36*r+.032
 for i in range(13):
  def lip(t):
   return x-.26*r/3.52+(.336*(i-6)+t)*scale,-y+.05*r/3.52-(2.92+.112*sin(i*4))*scale,startZ+(.22+.063*cos(i*3.82))*scale
  old=[lip(-.173),lip(.173)]
  for j in range(6):
   row=[]
   for u in [-.5,.5]:
    q=coords[j]+normal[j]*(i-6+u)*(.15+.12*(1-j/5))
    row.append((*q,bed(q)+.069))
   g.quad(*old,*row[::-1],['65c9d4','99e2da','78c5d1'][i%3])
   old=row
  if i%2==0:
   q=coords[1]+normal[1]*(i-6)*.218
   Kit(g,*q,bed(q)).gem(0,0,.15,.225,'d4f8ec',.28)
 # Cascade lip, stones flanking the reach and whitewater at successive drops.
 for i,q in enumerate(coords):
  if i%2==0 and can(q,.44):
   a=Kit(g,*q,bed(q)+.052,1,.39)
   a.box(.23*sin(i),0,0,.62,.13,.047,'b4edeb')
  for s in [-1,1]:
   b=q+normal[i]*s*1.04
   if i%3==0 and can(b,.34):Kit(g,*b,bed(b)).gem(0,0,.03,.39,'646576',.31)
 # The basalt cleft frames the actual head of the Jade river.
 x,y=-17.97,42
 for s in [-1,1]:
  for i in range(6):
   q=np.array([x+s*(.84+.42*i),y+1.06+.46*sin(i)])
   if not can(q,.31):continue
   a=Kit(g,*q,bed(q))
   H=1.18+.53*cos(i*1.68)+.31*i
   a.cyl(0,0,-.55,.459,H+.55,'445178' if i%2 else '576793',6,.41,'739157')
   if i%2:
    a.rod((0,-.47,.11),(0,-.47,H*.78),.061,'8ea6c6',6)
    a.rod((0,-.47,H*.78),(-s*.58,-.47,H*.78),.061,'879ebc',6)
   reserved.append(Point(q).buffer(.45))
 for x in [-19.55,-18.69,-18.08,-17.51,-16.3,-15.61,-14.9]:
  if not can([x,43.69],.24):continue
  b=Kit(g,x,43.69,bed([x,43.69]))
  b.cyl(0,0,-.58,.59,2.14,'414a6a',6,.57,'697e40')
  b.rod((0,-.62,.97),(.45,-.62,.97),.055,'b2c6de',6)
  b.rod((0,-.62,.97),(0,-.62,1.56),.055,'b2c6de',6)
 for side in [-1,1]:
  for j in range(6):
   q=[-17.94+side*(.79+j*.395),42.67+.11*sin(j)]
   if not can(q,.24):continue
   a=Kit(g,*q,bed(q))
   a.gem(0,0,.19,.44,'5e6b89',.71)
   if j==2 or j==4:a.gem(.09,0,.47,.39,'7a8b43',.36)
  for j in [1,3]:
   x=-17.94+side*(.55+j*.41)
   a=Kit(g,x,42.84,bed([x,42.84]))
   if not can([x,42.84],.16):continue
   a.rod((0,.03,.21),(0,.03,1.17),.054,'8ca7d7',6)
   a.rod((0,.03,1.17),(side*.67,.03,1.17),.054,'8ca7d7',6)
   a.rod((side*.67,.03,1.17),(side*.67,.36,1.41),.054,'8ca7d7',6)
 base=jade[4][0]-3.4
 for i in range(-3,4):
  x=-17.97+i*.148
  g.quad((x,43.31,5.54+base),(x+.157,43.31,5.54+base),(x+.157,42.59,3.63+base),(x,42.59,3.63+base),'d4ffff' if i%2 else '83dfe7')
  g.quad((x,42.59,3.63+base),(x+.157,42.59,3.63+base),(x+.68,41.44,3.49+base),(x+.523,41.44,3.49+base),'8bdcea')
  Kit(g,x,42.6,3.64+base).gem(0,0,.09,.196,'d2faff',.17)
 P['genbu']['anchor']=[-17.97,4.57+base,-42.55,3.62]
 for i in range(21):
  q=np.array([-53+5.19*cos(i*.25+1.29),56+3.69*sin(i*.25+1.29)])
  if can(q,.34):g.cyl(*q,next(k[4][0] for k in streams if k[1]=='spring')-.43,.128,2.01+.57*cos(i*3),'976342',7,top=WA)
 return unary_union([occupied,*reserved])

def side_streets(g,U,P,R,roads,occupied):
 from places import steam
 tree=cKDTree([p['xy'] for p in P.values()]);reserved=[];counts={}
 def safe(q,r):
  return roads.query(q)[0]>.28+r and tree.query(q)[0]>1+r and not occupied.intersects(Point(q).buffer(r)) and not any(t.distance(Point(q))<r for t in reserved[-24:])
 def add(q,r,name):
  counts[name]=counts.get(name,0)+1;reserved.append(Point(q).buffer(r))
 g.group('District / Streets and lights','mansion')
 for j,row in enumerate(R):
  for i in range(3,len(row['xy'])-3,6):
   p=row['xy'][i];x,y=p;n=row['normal'][i]
   urban=108<x<158 and -34<y<42
   old=-156<x<-102 and -22<y<10
   village=abs(x)<23 and abs(y)<18
   if not (urban or old or village):continue
   for s in [1,-1]:
    q=p+s*n*.812
    if not safe(q,.19):continue
    z=U.height('continent',*q)
    if not np.isfinite(z):continue
    b=Kit(g,*q,z,1,math.atan2(-s*n[0],s*n[1]))
    m=(i//6+3*j+s)%5
    if urban:
     if m in (1,3):
      if not all(safe(q+d*n[::-1]*[-1,1],.184) for d in [-.4,.4]):continue
      b.g=Tangent(g,q,U.grade(q))
      new=y>18
      b.box(0,0,.059,.98,.41,.179,'dee5db' if new else [RED,IV,BLUE,GOLD][j%4])
      b.box(0,0,.237,.67,.37,.145,'286579' if new else '344251')
      b.box(0,0,.38,.61,.39,.038,IV)
      for t in [-1,1]:
       b.disc(t*.31,-.188,.115,.103,INK)
       b.box(.504,t*.114,.16,.03,.09,.053,'ffffbf')
      add(q,.41,'car')
     else:
      b.cyl(0,0,-.08,.038,1.53,INK,5)
      b.box(0,-.18,1.42,.051,.43,.059,INK)
      if m==0:
       b.box(0,-.33,1.27,.55,.136,.21,INK)
       for t in [-1,0,1]:b.at(.17*t,-.42,1.38,.6).disc(0,0,0,.106,['38d2ad','ffb632','ff4231'][t+1])
       add(q,.19,'signal')
      else:
       b.box(0,-.39,1.37,.22,.18,.11,'fff0b3')
       add(q,.19,'streetlamp')
    elif m==1:
     lamp(b,0,0,0,1.03);add(q,.19,'stone')
    elif m==2 or old and m==3:
     b.box(0,0,-.11,.074,.081,1.32,BARK);b.box(0,-.068,1.21,.43,.22,.075,BARK)
     lantern(b,0,-.12,.962,1.15,'f64c29');add(q,.21,'lantern')
    elif m==0 and safe(q+s*n*.43,.41) and np.linalg.norm(q-[8,0])>4.5:
     b.cyl(0,.37,-.11,.391,.51,'796859',9,top='337581')
     for t in [-1,1]:b.box(t*.31,.37,.32,.061,.061,.74,WOOD)
     b.rod((-.36,.37,1.02),(.36,.37,1.02),.05,WOOD)
     gable(b.at(0,.37,0),.95,.73,1.09,.32,TILE)
     add(q,.44,'well')
 # The dry bank has small offerings clustered at the forks of the river.
 for i in range(84):
  q=np.array([-106+4.76*cos(i*1.73),82+.107*(i-42)])
  if not safe(q,.27):continue
  a=Kit(g,*q,U.height('continent',*q))
  a.box(0,0,-.15,.097,.133,.61+.226*sin(i),'ceaf77',i)
  for j in range(3):a.gem(.15,0,.074+.113*j,.159-.024*j,'91867a',.11)
  for j in range(4):a.gem(-.13+.084*cos(j*1.61),.093*sin(j*1.61),.19,.067,['ffaa6e','fe9296','83bfb9','f2d9a4'][j])
  add(q,.32,'sai')
 # Shards and iridescent blooms above the two countries of the sealed world.
 for i in range(170):
  q=np.array([-133+21*sin(i*1.18),-68+12*cos(i*2.36+.083*i)])
  if not safe(q,1.16):continue
  b=Kit(Tangent(g,q,U.grade(q)),*q,U.height('continent',*q))
  b.cyl(0,0,-.51,1.22,.58,'3c2946',7,.96,['732040','3b294d','334d90'][i%3])
  b.gem(.42,0,.21,.45,'88304f' if i%2 else '273d78',.42)
  for t in range(3):b.gem(.55*sin(i*t),.62*cos(i*t),.56+.31*t,.063,'53bafb',.17)
  add(q,1.16,'makai')
 print('Street details',counts)
 return unary_union([occupied,*reserved])

def verges(g,U,Z,P,roads):
 # Fit a sloping border to the local terrain. Low plantings sit on the
 # border, leaving the south open at the walk into each courtyard.
 g.group('District / Thresholds and banks','mansion')
 tree=cKDTree([n['xy'] for n in P.values()])
 homes='temple zenko shinsen villa watatsuki mari alice signal fire kourin stage school2 onsen palace reactor ice tengu casino grave'.split()
 for key in homes+['scarlet','hakurei','moriya','hakugyoku','eientei','moon','yume']:
  p=P[key];x,z,y,r=p.get('anchor') or p.get('model')
  theta=p.get('yaw',0)
  a=Kit(g,x,-y,z-r*(.47 if p['hub'] else .32),r,theta)
  world=Z[p['zone']]['world']
  greenery=key in 'villa mari alice signal kourin moriya eientei hakurei temple'.split()
  snow=key in ['moon','ice','watatsuki','hakugyoku']
  soil='d7d5c6' if snow else '686353' if key in ('palace','onsen','reactor','grave') else '9b9d5c' if greenery else 'c39366'
  sx,sy,h=(.785,.665,.038) if not p['hub'] else (.717,.61,.004)
  if key=='hakurei':sx,sy,h=.73,.71,0
  if key in ('temple','villa','alice','zenko','mari','watatsuki','shinsen','hakurei','palace','scarlet','hakugyoku','eientei','moriya','moon','yume'):continue
  for edge in range(4):
   prev=None
   for j in range(13):
    u=(j-6)/6
    dx,dy=[(u,-1),(1,u),(-u,1),(-1,-u)][edge]
    X=dx*sx;Y=dy*sy
    inner=a.p(X,Y,h+.0004)
    out=1.25+.073*sin(1.63*j+edge)
    q=a.p(X*out,Y*out,0)[:2]
    level=U.height(world,*q)
    if not np.isfinite(level) or tree.query(q)[0]<.99 or roads.query([inner[:2],q])[0].min()<.76 or (not edge and abs(u)<.25 and 'approach' in p):
     prev=None;continue
    ends=[inner,(*q,level+.023)]
    if prev:g.quad(*prev,*ends[::-1],tint(soil,.97+.045*sin(j)))
    prev=ends
    if edge and greenery and j%2:
     a.gem(X*1.024,Y*1.024,h,.108,'677c3a' if j%4==1 else '48613b',.17)
    elif edge and j%3==1:
     a.gem(X*1.04,Y*1.04,h-.01,.082,'74645c' if not snow else 'afa8ae',.11)
