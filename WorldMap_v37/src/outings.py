"""Places along the route. Bounds are measured in the same space as the stops."""
from architecture import *
from shapely.geometry import Point
from shapely.ops import unary_union
from shapely import contains_xy
from scipy.spatial import cKDTree

def cascade(a):
 for j in range(7):
  x=(j-3)*.93;h=4.8+.31*cos(4*j)
  a.cyl(x,.81,-1.26,.98,h+1.26,'5a5963',6,.74,'76815a')
  a.cone(x,.81,h,.76,.76 if j in [0,6] else .16,'647554',6)
 for i in range(13):
  x=.336*(i-6);w=.173
  def row(y,z):return [(x-w,y,z),(x+w,y,z)]
  old=row(.91,5.31)
  for j,(y,z) in enumerate([(.11,5.29),(-.31,4.86),(-.58,2.51),(-.95,.36),(-2.92,.22)]):
   new=row(y-.112*sin(i*4),z+.063*cos(i*3.82))
   a.quad(*old,*new[::-1],['b1eff1','6bc4cf','64a2cd','edfdf4'][i%4])
   old=new
  a.gem(x,-1.15,.48,.39,'dbf8f9',.33+.21*cos(i*3.3))
 for s in (-1,1):
  maple(a,s*2.53,-.56,3.35,'e25b2b')
  a.at(s*1.96,-2.16,.0,.85).boulder(1.14)
def pit(a,mining):
 for j in range(9):
  q=j*pi/8;t=1.9*cos(q);h=1.9*sin(q)+.12
  a.cyl(t,.35,-.75,.81,h+.87,'65594f',6,.58,'84716a')
  a.gem(t,-.12,h,.69,'6a6061',1.4)
 a.box(0,-.514,.0,2.22,.171,1.79,'211826')
 for s in [-1,1]:
  a.box(s*1.08,-.68,-.18,.18,.23,2.31,'915738')
  if not mining:
   lantern(a,s*.84,-.9,1.63,1.24)
   a.gem(s*1.66,-.67,.17,.63,'7f7367',.7)
   a.rod((s*1.04,-.82,1.14),(s*.45,-.82,1.76),.106,WOOD)
  if mining:
   a.box(.42*s,-1.42,.04,.069,2.62,.066,'7f9495')
   a.gem(s*1.64,-.56,.86,.31,'51d2be' if s>0 else 'd24b7a',1.1)
   lantern(a,s*.86,-.86,1.64,1.27)
 a.box(0,-.73,1.81,2.61,.216,.237,WOOD)
 if mining:
  for j in range(7):a.box(0,-.54-.33*j,0,1.43,.14,.069,'653b26')
  a.box(0,-1.76,.19,1.03,.82,.48,'8c5c4e')
  for i in range(5):a.gem(.32*cos(2.4*i),-1.76+.23*sin(i*2.4),.67,.155,'a881ef')
def petals(a):
 a.cyl(0,0,-1.21,3.5,1.26,'427657',14,3.37,'7dab5f')
 koi(a,0,0,2.93,2.65,.062)
 for j in range(22):
  x,y=circle(22,.13)[j];a.cyl(x*2.26,y*1.96,.142,.336,.037,'6f9e3b',6)
  if j%3==0:a.gem(x*2.26,y*1.96,.31,.212,'ffa2b2')
 a.at(1.89,1.81,.096,.97).hut('37484c',IV,CEDAR,None,.64,True,True)
def mill(a):
 a.box(0,.82,.0,3.17,1.74,1.35,'815036')
 gable(a.at(0,.82,.0),3.48,2.17,1.38,.73,'4e4c49')
 for s in [-1,1]:
  a.cyl(1.14*s,.73,1.48,.186,1.54,'6a5152',8,.171)
  a.cyl(1.14*s,.73,2.56,.193,.166,'e4c3a8')
  a.rod((1.14*s,-.12,.24),(1.14*s,-1.17,.25),.18,'706556',6)
  a.rod((1.14*s,-1.17,.25),(1.14*s,-1.17,-.31),.18,'706556',6)
  a.cyl(1.14*s,-1.17,.24,.23,.09,'c79d5b',8)
 for j in [-2,-1,1,2]:a.box(j*.52,-.063,.47,.36,.17,.5,'ffb454')
 a.box(0,-.1,0,.52,.14,1.06,'38282c')
 a.box(0,-.28,1.06,.82,.59,.114,'6c5145')
def mountains(g,U,Z,P,roads,occupied,water):
 tree=cKDTree([p['xy'] for p in P.values()]);reserve=[]
 g.group('District / Falls and mines','mansion')
 for key,rad in [('fall',4.01),('mine',3.29),('hole',2.7),('chirei',2.9),('frog',3.49),('octo',2.71),('power',3.03),('lift',2.72),('rabbit',1.98),('dorm',1.47),('peony',2.57),('stage',2.41),('cliff',2.68),('ice',2.49),('jizo',1.32),('grave',1.54),('saishi',1.98),('lily',2.57),('moonexpo',2.86),('dream',3.57)]:
  p=P[key]
  if p.get('anchor'):continue
  w=Z[p['zone']]['world']
  d=(np.array(circle(48,.13))[:,None]*np.arange(1.93,9,.39)[None,:,None]).reshape(-1,2)
  q=d+p['xy']
  z=U.at(w,q)
  r=np.minimum(roads.query(q)[0]-.38,tree.query(q)[0]-1.17)
  r=np.minimum(np.minimum(r,water(w,q)[0]+.26),rad)
  scores=r-.164*np.linalg.norm(d,axis=1)+.041*d[:,1]
  scores[(r<1.12)|~np.isfinite(z)|contains_xy(occupied,*q.T)]=-np.inf
  if key in U.lots:
   px,py,rr,_=U.lots[key]
   q=np.vstack((q,[px,py]));r=np.r_[r,rr];scores=np.r_[scores,99]
   z=np.r_[z,U.height(w,px,py)]
  for i in np.argsort(-scores):
   if not np.isfinite(scores[i]):break
   x,y=q[i];radius=r[i];reg=Point(x,y).buffer(radius)
   if occupied.intersects(reg) or any(a.intersects(reg) for a in reserve):continue
   reserve.append(reg)
   g.group('District / Falls and mines','mansion')
   a=Kit(g,x,y,z[i]+.032,radius/3.52)
   if key in ('hole','lift','mine','chirei'):
    angle=math.atan2(p['xy'][0]-x,y-p['xy'][1])
    b=Kit(g,x,y,z[i]+.032,radius,angle)
    a=b.at(0,0,0,1/3.52)
    a.cyl(0,0,-1.37,2.94,1.37,'68554d',10,2.72,'938169')
    p['yaw']=angle
    if key in ('hole','lift'):
     from approaches import link
     runs=[]
     link(g,U,w,key,p,b,runs,roads)
     reserve.extend(Point(i,j).buffer(t) for i,j,t in runs)
     g.group('District / Falls and mines','mansion')
   p['anchor']=[round(float(n),4) for n in [x,z[i]+.36*radius,-y,radius]]
   if key=='fall':cascade(a.at(-.26,.05,0,.82))
   elif key in ['hole','chirei','mine']:
    if key=='mine':
     for j in range(11):
      x=(j-5)*.48;z=2.26+1.75*cos(j*.6-3)+.21*sin(4*j)
      b=a.at(x,1.45+.63*cos(j*1.54),0)
      b.cyl(0,0,-2,.97,z+2,'79504b' if j%2 else '694846',6,.63)
      b.cone(0,0,z,.64,.87,'9e6556',6,.22)
     for sx in [-1,1]:
      for dx,dy,dz in [(2.24,-1.2,0),(2.89,-.84,.02),(2.62,-1.15,.44)]:
       q=a.at(dx*sx,dy,dz,1,.11*sx)
       q.box(0,0,-.18,.56,.63,.55,'714734')
       for h in [.04,.33]:q.box(0,0,h,.62,.67,.058,'bd8455')
       for k in range(3):q.gem((k-1)*.152,cos(k*8)*.13,.39,.127,['6abee1','ae87d4','edbe56'][k],1.41)
     for j in range(7):
      a.gem(.73*cos(j*2),-.7,.39+j*.13,.12,'e67f89' if j%2 else '87ccad')
     for s in [-1,1]:
      a.box(.42*s,-2.29,.16,.07,1.39,.096,'cbbe9f')
      a.cyl(s*1.26,-1.62,-.36,.11,1.25,'754b3c',6)
      lantern(a,s*1.26,-1.62,1.03,.83)
    pit(a,key=='mine')
   elif key in ['frog','octo']:petals(a)
   elif key=='power':
    from places import tech
    tech(a,True)
   elif key=='lift':mill(a)
   elif key=='dorm':a.at(0,0,0,2.4).hut('84532e',temple=True)
   elif key=='jizo':a.at(0,0,0,2.57).stupa()
   elif key=='rabbit':
    a.cyl(0,0,0,1.06,1.44,'aa7645',12,.94,IV)
    a.rod((0,0,1.57),(1.85,0,3.01),.171,WOOD)
    a.rod((1.31,0,3.35),(2.54,0,2.43),.44,'dfb563')
   elif key=='grave':
    for j in range(7):a.at((j%3-1)*1.37,(j//3-1)*1.12,0,.86).stupa()
   elif key=='moonexpo':
    a.at(0,0,0,2.71).lunar_hall()
   elif key=='cliff':
    for j in range(6):a.cyl((j-3)*.84,.63*cos(j),-1,.976,3.6+sin(j),'744349',5,.72,'dc8850')
   elif key=='dream':
    for j in range(8):
     x,y=circle(8,0)[j];a.gem(x*2.04,y*2.23,2+1.66*cos(j*5),.51,'ef6ba5' if j%2 else GOLD,1.75)
     a.rod((x*2.04,y*2.23,.08),(x*2.04,y*2.23,2+1.66*cos(j*5)),.024,IV)
   else:
    for j in range(52):
     x,y=circle(52,0)[j];t=1.67+1.36*cos(j*2.37)
     a.cyl(x*t,y*t,-.12,.038,.61,'356b3e',4);a.gem(x*t,y*t,.56,.186,'fff9df' if key=='lily' else 'd42d3b')
   break
 print('Additional sites',len(reserve),flush=True)
 return unary_union([occupied,*reserve])
