"""Folded foothills and an encircling watershed, stitched to playable terrain."""
import numpy as np
from scipy.spatial import Delaunay,cKDTree
from shapely import contains_xy
from shapely.ops import unary_union
from mesh import rgb

def surround(g,U,P,R):
 land=unary_union([w['poly'] for w in U.D.values()])
 edge=np.vstack([loop for w in U.D.values() for loop in w['seams']]).copy()
 edge[:,2]-=.045
 rng=np.random.default_rng(630)
 grids=[]
 for pitch,lo,hi in [(1.38,0,8),(3.75,8,83),(7.4,83,192)]:
  xy=np.mgrid[-293:294:pitch,-246:247:pitch].reshape(2,-1).T
  xy+=rng.uniform(-.36,.36,xy.shape)*pitch
  d=cKDTree(edge[:,:2]).query(xy)[0]
  grids.append(xy[(d>=lo)&(d<hi)&~contains_xy(land.buffer(.18),*xy.T)])
 xy=np.vstack(grids)
 x,y=xy.T
 d,i=cKDTree(edge[:,:2]).query(xy)
 def ramp(t):
  t=np.clip(t,0,1);return t*t*(3-2*t)
 # Offset ridges and saddles keep the skyline irregular from every bearing.
 s,c=np.sin,np.cos
 u=x+6*s(y*.087+x*.032);v=y+7*c(x*.084-y*.045)
 folds=.48*abs(s(.088*u+.037*v))+.31*abs(c(.119*v-.023*u))+.21*abs(s(.22*u+.13*v))
 crest=33+8*s(.053*u+.032*v)+5*c(.086*v-.037*u)
 h=(18+36*(1-folds)+6*s(.09*v))*np.exp(-((d-crest)/21)**2)
 far=12+24*(1-folds)+9*c(.042*v+.039*u)
 t=ramp(d/15)
 z=(edge[i,2]-np.minimum(3,d*.64))*(1-t)+t*(h+far*ramp((d-40)/39))
 # Recessed clefts below the portals, especially along suspended paths.
 path=np.vstack([r['path'] for r in R])
 dist,k=cKDTree(path[:,:2]).query(xy)
 z=np.minimum(z,path[k,2]-.47+1.46*np.maximum(dist-1.05,0))
 pts=np.vstack([edge,np.column_stack((x,y,z))])
 f=Delaunay(pts[:,:2]).simplices
 mid=pts[f].mean(axis=1)
 f=f[~contains_xy(land,*mid[:,:2].T)&(np.ptp(pts[f,:2],axis=1).max(axis=1)<22)]
 x,y,z=pts[f].mean(axis=1).T
 dist=cKDTree(edge[:,:2]).query(np.c_[x,y])[0]
 rock=z+3*s(x*.13)+2*c(.32*y)+rng.uniform(-1.9,1.9,len(x))
 col=np.tile(np.float64(rgb('605764')),(len(f),1))
 def layer(color,alpha):
  col[:]+=(np.array(rgb(color))-col)*alpha[:,None]
 layer('9a6955',ramp((rock+12)/16))
 layer('777c47',ramp((rock-1)/6))
 layer('c68d48',ramp((rock-7)/9))
 layer('a56149',ramp((rock-13)/9))
 layer('85586a',ramp((rock-18)/11))
 layer('de9480',ramp((rock-24)/11))
 layer('ffe7c0',ramp((rock-31)/6))
 # Let colour and relief spill down the shoulders of each world.
 d0,ii=cKDTree(edge[:,:2]).query(np.c_[x,y])
 pigment=np.vstack([np.tile(rgb(w['base']),(len(loop),1)) for w in U.D.values() for loop in w['seams']])
 alpha=(1-ramp((d0-1.1)/9.2))*(.77+.13*s(.41*x+.17*y))
 col+=(pigment[ii]-col)*alpha[:,None]
 layer('b297aa',ramp((dist-44)/51)*.83)
 g.group('Land / Outer mountains','alpine')
 g.batch(pts[f],np.clip(col*rng.uniform(.94,1.05,(len(f),1)),0,255))
 # Split rock faces straddle both sides of the old shelf edge. Keep
 # the silhouettes away from stations, bridge landings and courtyards.
 gaps=cKDTree(path[:,:2]).query(edge[:,:2])[0]
 plots=[n.get('model') or n.get('anchor') for n in P.values()]
 for p in plots:
  if p:gaps=np.minimum(gaps,np.hypot(edge[:,0]-p[0],edge[:,1]+p[2])-p[3])
 # Broken aprons under the raised realms interrupt the long straight cliff.
 for i,(x,y,h) in enumerate(edge):
  if h<14 or gaps[i]<2.2:continue
  r=min(gaps[i]-.54,2.18+1.37*s(.26*x+.11*y)+rng.uniform(.21,1.6))
  if r<1.08:continue
  stone=tuple(pigment[i]*.44+np.array([126,83,95])*.56)
  g.cyl(x,y,h-16,r*1.04,12+2.6*c(.57*x+.74*y),stone,6,r*.7,top=tuple(pigment[i]*.93))
 for j,(x,y,h) in enumerate(edge):
  strength=.55+.26*s(x*.39+y*.18)+.17*c(y*.71-x*.084)
  r=min(gaps[j]-1.22,(2.41+2.9*strength)*rng.uniform(.56,1.11))
  if r<.84 or strength<.29:continue
  color=pigment[j]*.61+np.array([131,84,74])*.39
  if h<0:color*=.75
  z0=h-.32
  ring=[]
  for a in np.arange(7)*np.pi*2/7:
   b=r*rng.uniform(.73,1)
   ring.append([x+b*c(a),y+b*s(a),z0-r*rng.uniform(.06,.54)])
  cap=[[x+(u-x)*.48+r*.13,y+(v-y)*.44,h+r*rng.uniform(.13,.58)*strength] for u,v,_ in ring]
  toe=[[u,v,h-18] for u,v,_ in ring]
  g.rim(toe,ring,tuple(color*.8))
  g.rim(ring,cap,tuple(color))
  top=(x+.08*r,y-.19*r,h+r*strength*rng.uniform(.61,1.47))
  for i in range(7):g.tri(cap[i-1],cap[i],top,tuple(np.minimum(255,pigment[j]*rng.uniform(.94,1.12))))
 print('RIDGE',len(f),round(z.max(),1))
 return dict(x=164,z=111,lensX=175,lensZ=121)
