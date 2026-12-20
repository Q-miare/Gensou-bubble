from architecture import *
from shapely import contains_xy,prepare
from shapely.geometry import Point,Polygon
from shapely.ops import unary_union
from scipy.spatial import cKDTree

def grove(g,U,P,roads,occupied,water):
 # At each lane leave a narrow verge. Duplicate neither the road silhouette
 # nor the same plant every metre. Long, bent blades form a continuous canopy.
 rng=np.random.default_rng(357)
 tree=cKDTree([p['xy'] for p in P.values()])
 q=rng.uniform([15,-64],[71,-21],(13500,2));x,y=q.T
 f=((x-43)/26)**2+((y+41)/19.3)**2
 q=q[(f<1+.116*np.cos(x*.56)+.07*np.sin(y*.8)) & ~contains_xy(occupied.buffer(.17),x,y)]
 d,idx=tree.query(q);gap=roads.query(q)[0];wet,_=water('continent',q)
 z=U.at('continent',q);sites=set()
 ds,indices=tree.query(q,k=5)
 cap=(1.92*ds+np.array([p['z'] for p in P.values()])[indices]).min(axis=1)-z
 g.group('Landscape / Bamboo thickets')
 for i,((x,y),h) in enumerate(zip(q,z)):
  if wet[i]<.39 or gap[i]<1.11 or d[i]<1.68 or not np.isfinite(h):continue
  j=int(x/.60),int(y/.60)
  if j in sites:continue
  sites.add(j)
  H=min(4.74+1.06*sin(x*.42)+.64*cos(y*.55)+rng.uniform(-1.36,1.23),max(.74,2.21*(d[i]-.48)))
  c=str(rng.choice(['2d723f','399450','63994a','277456','517e43','7a9e44']))
  vx,vy=rng.uniform(-.36,.36,2)
  if gap[i]<1.94 or d[i]<2.4:vx*=.19;vy*=.19
  size=min(.98,(d[i]-.51)*.54,(gap[i]-.66)*.72)
  H=min(H,1.91*(d[i]-size-hypot(vx,vy)-.27),cap[i]-1.9*(size+hypot(vx,vy)+.21))
  if H<.51:continue
  # Keep a sightline through the southern grove to the entrance and its token.
  if abs(x-49)<2.71 and -51<y<-42:H=min(H,.65+.47*abs(x-49)+abs(y+44)*.14)
  if 47<x<51.8 and -44<y<-40.8:H=min(H,.64+.39*abs(x-49.4))
  r=rng.uniform(.059,.122)
  # One leaning three-facet culm, pale node lashings at intervals
  g.rod((x,y,h-.24),(x+vx,y+vy,h+H),r,c,3,.51*r,cap=False)
  if i%3==0:
   for s in (.33,.58):
    g.cyl(x+s*vx,y+s*vy,h+s*H,r,.051,'afbc69',4,top=False)

  for m in range(3):
   t=H*(.54+.19*m)
   a=x+vx*t/H;b=y+vy*t/H;z0=h+t
   ang=i*2.39+m*2.28;dx=cos(ang)*size;dy=sin(ang)*size
   leaf=tint(c,1.11+m*.127)
   base=(a,b,z0);tip=(a+dx,b+dy,z0+.24*size)
   fold=(a+.47*dx,b+.47*dy,z0+.48*size)
   g.tri(base,(a+.46*dx-.23*dy,b+.46*dy+.23*dx,z0+.32*size),fold,leaf)
   g.tri(base,tip,fold,tint(leaf,.83))
   g.tri(fold,(a+.46*dx+.28*dy,b+.46*dy-.28*dx,z0+.31*size),tip,leaf)
   if m==2:
    g.tri(fold,(a-dy,b+dx,z0+.08*size),(a-dx*.37,b-dy*.37,z0+.14*size),leaf)
    g.tri(fold,(a+dy,b-dx,z0+.12*size),(a-dx*.82,b-dy*.82,z0+.18*size),tint(leaf,.85))
 print('BAMBOO',len(sites))

def paddies(g,U,P,roads,occupied,water):
 # Slightly rotated strips of the same width share retaining banks and irrigation.
 g.group('Landscape / Rice fields')
 rng=Random(648);taken=[];fields=0
 stop=cKDTree([p['xy'] for p in P.values()])
 # Each flight follows one contour. All its fields share their risers.
 grid=np.mgrid[-42:43:1.,-42:43:1.].reshape(2,-1).T
 grid=grid[(np.linalg.norm(grid,axis=1)>25)&(np.linalg.norm(grid,axis=1)<42)]
 margin=np.minimum(roads.query(grid)[0]-.8,stop.query(grid)[0]-1)
 goal=np.array(P['paddy']['xy'])
 flights=[]
 for j in np.argsort(-margin+np.linalg.norm(grid-goal,axis=1)*.39):
  if len(flights)==15:break
  if margin[j]<2.17:continue
  q=grid[j];v=q/np.linalg.norm(q);u=np.array([v[1],-v[0]])
  if any(np.linalg.norm(q-q0)<7 for q0 in flights):continue
  for W,N in [(8.2,5),(6.35,4),(4.65,3),(3.8,3)]:
   d=1.21 if W>=4.65 else .93
   rect=Polygon([q+u*x*W*.52+v*y*(N*d*.5+.49) for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]])
   if rect.intersects(occupied) or any(rect.intersects(r) for r in taken):continue
   pts=np.array([q+u*x+v*y for x in np.linspace(-W/2,W/2,12) for y in np.linspace(-N*d*.5-.4,N*d*.5+.4,10)])
   if roads.query(pts)[0].min()<.65 or stop.query(pts)[0].min()<1.21 or water('continent',pts)[0].min()<.28:continue
   heights=U.at('continent',pts)
   if np.ptp(heights)>1.65:continue
   level=max(np.max(heights.reshape(12,-1)[:,:4])+.14,max(heights)-.26*(N-1))
   yaw=math.atan2(*u[::-1])
   b=Kit(g,*q,level,1,yaw)
   for i in range(N):
    h=i*.426
    def contour(t):return .285*sin(t*4.12+j*.43)+.09*t
    for m in range(12):
     l=m/12-.5;r=l+1/12
     f=(i-N*.5)*d+contour(l);t=(i-N*.5)*d+contour(r)
     x=l*W;y=r*W
     def ribbon(L,R,z,Z,col):
      b.quad((x,f+L,z),(y,t+L,z),(y,t+R,Z),(x,f+R,Z),col)
     ribbon(0,.053,h-.68,h-.056,'866148' if m%3 else '996e4d')
     ribbon(.053,.131,h-.056,h+.076,'b8aa4b')
     ribbon(.131,.196,h+.076,h,'657838')
     ribbon(.196,d,h,h,['68ada4','8dbdad','5a9b92'][i%3])
     if m in (0,11):
      X,F=(x,f) if not m else (y,t)
      b.quad((X,F,-.91),(X,F+d,-.91),(X,F+d,h),(X,F,h),'806340')
      b.box(X,F+.614,-.68,.117,d+.04,h+.789,'927043',top='9d9a40')
     if i==N-1:ribbon(d,d,-.63,h,'805836')
     if m<11:
      for dy in (.32*d,.57*d,.82*d):
       z=h+.195+.064*cos(m*.8)
       b.tri((x+.045,f+dy,h),(y-.05,t+dy,h),(x+.13,f+dy,z),'e3b23c' if i%3 else 'a4bf43')
       b.tri((x+.12,f+dy,h),(y,t+dy,h),(y-.072,t+dy,z+.045),'ffdc77' if i%3 else 'dce077')
     else:
      for k in range(3):b.box(y-W/24,t+d*(k+.5)/3,-.74,W/12,d/3-.003,h+.674+k*.14,'a47851',top='c9aa67')
   if not flights:print('PADDY VIEW',q,W);P['paddy']['anchor']=[float(q[0]),float(level+.8),float(-q[1]),W/2];P['paddy']['yaw']=yaw
   fields+=N;taken.append(rect);flights.append(q);print('PLOT',q,W,N);break
 print('TERRACE FLIGHTS',len(flights))
 for mx,my,rot,m,n in [(-12,-26,.075,8,5),(13,-25,.23,7,4),(24,18,-.32,7,6),(-12,24,.17,8,6),(1,26,-.14,5,5),(-31,5,.22,5,8),(30,-5,-.24,5,8),(-8,-35,.11,5,3)]:
  u=np.array([cos(rot),sin(rot)]);v=np.array([-sin(rot),cos(rot)])
  w=rng.uniform(3.26,4.31);d=rng.uniform(1.85,2.35)
  for ix in range(m):
   for iy in range(n):
    q=[mx,my]+w*(ix-m*.5)*u+d*(iy-n*.5)*v
    for scale in [1,.72,.48]:
     W=w*scale;D=d*scale
     x=.5*W*u;y=.5*D*v
     pts=np.array([q+x+y,q-x+y,q-x-y,q+x-y,q,q+x,q-x,q+y,q-y])
     if stop.query(pts)[0].min()<.97 or roads.query(pts)[0].min()<.55:continue
     if water('continent',pts)[0].min()<.28:continue
     rect=Polygon(pts[:4])
     if rect.intersects(occupied) or any(r.overlaps(rect) or r.contains(rect) for r in taken):continue
     zs=U.at('continent',pts)
     if np.ptp(zs)>.47:continue
     level=max(zs)+.018; a=Kit(g,*q,level,1,rot)
     a.box(0,0,-.7,W*.994,D*.996,.7,'ae864c',top='a29b4b')
     irrigated=(iy//2+ix//4)%3!=0
     c=rng.choice(['7ab2a3','8fc5b6','66a3a0']) if irrigated else rng.choice(['dbaf44','d49026','c7aa37'])
     a.box(0,0,-.01,W-.19,D-.16,.044,c)
     a.box(0,-D*.47,.012,W-.02,.094,.014,'579d9a')
     for side in [-1,1]:
      a.box(0,side*(D/2-.039),.021,W,.071,.099,'989039')
      a.box(side*(W/2-.038),0,.021,.073,D,.093,'b3a353')
     for j in range(max(2,round(W/.28))):
      X=(W-.34)*(j/max(1,round(W/.28)-1)-.5)
      for l in (1,-1):
       a.quad((X-.046,l*.036,.042),(X+.053,l*.036,.042),(X+.041,l*(D/2-.16),.12),(X-.053,l*(D/2-.16),.12),'609d49' if irrigated else 'fbd866')
      for t in range(max(2,round(D/.31))):
       Y=(D-.44)*(t/(max(2,round(D/.31))-1)-.5)
       h=.18 if irrigated else .32
       for sign in (-1,1):
        a.tri((X-.053,Y,.044),(X+.049,Y+.046,.053),(X+.109*sign,Y+.021*sign,h+.071*sin(j)), '628218' if irrigated else 'facc3d')
       if not irrigated:a.tri((X,Y-.057,.09),(X+.051,Y+.052,.13),(X+.082,Y-.12,h+.07),'ffea82')
     if not irrigated and fields%2==0:
      for m in range(2):
       b=a.at(-W*.28+.43*m,.14,0)
       b.cone(0,0,.036,.25,.65,'be7828',7)
       b.cyl(0,0,.45,.13,.088,WOOD);b.cone(0,0,.532,.093,.21,'fac949')
     if fields%8==0:
      a.box(-.36*W,0,0,.061,.067,.85,WOOD)
      a.box(-.36*W,0,.65,.52,.056,.05,WOOD)
      a.box(-.36*W,0,.31,.22,.19,.39,'405378')
      a.gem(-.36*W,0,.768,.109,WA)
      a.cone(-.36*W,0,.81,.227,.17,'e2b152',6)
     fields+=1;taken.append(rect.buffer(-.008));break
 print('PADDIES',fields)
 return unary_union([occupied,*taken])
