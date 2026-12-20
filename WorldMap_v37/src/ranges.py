"""One triangulated surface for all realms. Floor elevations, road heights and
terrain rendering use the exact same triangles. Planning polygons bound land use only."""
import json
from pathlib import Path
import numpy as np
from scipy.interpolate import LinearNDInterpolator
from scipy.ndimage import gaussian_filter, distance_transform_edt, map_coordinates
from scipy.spatial import Delaunay, cKDTree
from shapely import contains_xy
from mesh import rgb

def ramp(t):
 t=np.clip(t,0,1)
 return t*t*(3-2*t)

def envelope(field,step):
 # Approximate the lower envelope of cones in eight directions. Moving
 # both abutments spreads a climb over the valley instead of lifting a road.
 z=field.copy()
 for _ in range(68):
  old=z.copy()
  for a,b in ((1,0),(0,1),(1,1),(1,-1)):
   u=z[max(a,0):z.shape[0]+min(a,0),max(b,0):z.shape[1]+min(b,0)]
   v=z[max(-a,0):z.shape[0]-max(a,0),max(-b,0):z.shape[1]-max(b,0)]
   dh=step*np.hypot(a,b)
   np.minimum(u,v+dh,out=u);np.minimum(v,u+dh,out=v)
  if np.array_equal(old,z):break
 return z

class Ground:
 def __init__(self,D,g,P,roads,surface,water,streams,lakes):
  self.D=D
  self.lots=json.loads((Path(__file__).resolve().parents[1]/'inputs/lots.json').read_text())
  rng=np.random.default_rng(138)
  # Elevation and colour extend across the old polygon boundaries. Blur across
  # passes before carving the rivers so that both shores meet the water.
  x,y=np.mgrid[-236:237,-187:188]
  base=np.zeros((*x.shape,4));used=np.zeros(x.shape,bool)
  for key,w in D.items():
   mask=contains_xy(w['poly'],x,y)
   z,col=surface(key,w,np.c_[x[mask],y[mask]])
   base[mask]=np.c_[z,col]
   used|=mask
  nearest=distance_transform_edt(~used,return_distances=False,return_indices=True)
  base=base[tuple(nearest)]
  broad=gaussian_filter(base,(6.5,6.5,0))
  local=gaussian_filter(base,(1.7,1.7,0))
  # Wide saddles between realms and along the western descent.
  mix=np.maximum.reduce([ramp((abs(y)-46)/25),ramp((-x-67)/21),ramp((x-73)/27)])
  base=local+(broad-local)*mix[:,:,None]
  origin=np.array([236,187])
  def sample(q):
   return np.stack([map_coordinates(ch,(q+origin).T,order=1,mode='nearest') for ch in base.transpose(2,0,1)],axis=1)
  def waterline(q):
   d,h=water('continent',q);dm,hm=water('moon_terrace',q)
   return np.minimum(d,dm),np.where(d<dm,h,hm)
  wd,wh=waterline(np.c_[x.ravel(),y.ravel()])
  bank=wd.reshape(x.shape)<.48
  high=wh.reshape(x.shape)
  lo=-envelope(np.where(bank,-high,1000.),.38)
  hi=envelope(np.where(bank,high,1000.),.38)
  src=base[:,:,0]
  src[:]=gaussian_filter(np.clip(.5*(envelope(src,.349)-envelope(-src,.349)),lo,hi),1.55)
  self.levels={}
  for key,(px,py,r,angle) in self.lots.items():
   p=P[key];stop=np.array(p['xy']);q=np.array([px,py]);dist=np.linalg.norm(stop-q)
   floor,landing=sample(np.stack([q,stop]))[:,0]
   wet,wh=waterline(np.stack([q,stop]))
   if wet[1]<.4:landing=wh[1]+.15
   if key not in ('ship','castle','rainbow','garden','pond','geyser','eastSpring'):
    floor=np.clip(floor,landing-.2,landing+min(.55,.12*(dist-r)+.18))
   if wet[0]<.93*r:floor=max(floor,wh[0]+.08)
   self.levels[key]=floor
  # Jittered vertices of successively coarser pitch out into the distance.
  grids=[]
  for step,minrad,maxrad in [(1.69,0,1),(3.89,1,1.43),(7.22,1.43,2.4)]:
   q=np.mgrid[-300:301:step,-254:255:step].reshape(2,-1).T
   q+=rng.uniform(-.28,.28,q.shape)*step
   rho=np.maximum(abs(q[:,0])/166,abs(q[:,1])/112)
   grids.append(q[(rho>=minrad)&(rho<maxrad)])
  for key,(px,py,r,angle) in self.lots.items():
   for scale in [.78,1,1.27]:
    t=np.arange(22)*(2*np.pi/22)
    grids.append([px,py]+r*scale*np.c_[np.cos(t),np.sin(t)])
  for j,(_,px,py,rx,ry,*_) in enumerate(lakes):
   t=np.arange(64)*(2*np.pi/64)
   for scale in (.91,1.04,1.26):
    grids.append([px,py]+scale*np.c_[rx*np.cos(t),ry*np.sin(t)]*(1+.075*np.sin(3*t+j)+.042*np.sin(5*t-j))[:,None])
  for _,_,q,n,_,r in streams:
   for f in [-1.28,-.94,0,.94,1.28]:grids.append(q+n*(r[:,None]*f))
  xy=np.unique(np.round(np.vstack(grids),4),axis=0)
  x,y=xy.T
  d=roads.query(xy)[0]
  z,*colors=sample(xy).T
  col=np.stack(colors,axis=1)
  wet,wh=waterline(xy)
  # Oblique ridgelines, radial saddles and secondary spurs. No distance
  # field based on the rectangular extents of the previous board.
  s,c=np.sin,np.cos
  u=x+9*s(y*.085+x*.035);v=y+8*c(x*.088-y*.045)
  theta=np.arctan2(y*1.37,x)
  rho=np.hypot(x,1.37*y)
  warp=10*c(7*theta+.31)+6*s(11*theta)+4*s(.125*u+.061*v)
  crest=183+warp+12*c(4*theta-.7)
  ridge=.47*abs(s(.068*u+.037*v))+.36*abs(c(.114*v-.029*u))+.17*abs(s(.22*u+.13*v))
  main=(22+37*(1-ridge)+8*s(.089*v))*np.exp(-((rho-crest)/34)**2)
  outer=(17+31*(1-ridge)+8*c(.042*v+.039*u))*ramp((rho-189)/46)
  inner=ramp((rho+warp-91)/65)
  t=ramp((d-2.1)/(15+4*c(.067*v)))
  relief=np.minimum(main+outer+inner*7*(1-ridge),np.maximum(0,d-2)*1.44)
  # Fade the substrate into the crags gradually. Spill forest colours
  # past the last road and across narrow clefts between neighbouring regions.
  fade=ramp((d-2.3)/17)*ramp((rho+warp-105)/46)
  # Folds break away from the main arc and die out on either side of
  # a pass. Keep the summits irregular even where the last road runs straight.
  spurs=np.zeros_like(x)
  for a,b,angle,l,w,h in [(-61,-111,.93,27,8,19),(51,-107,-.82,26,10,14),
                         (95,-89,.28,24,8,12),(-127,99,-.39,27,9,21),
                         (-151,-78,.93,23,11,19),(68,99,-.54,28,9,13),
                         (159,42,.45,22,7,12),(-26,106,-.37,25,8,9)]:
   i=(u-a)*c(angle)+(v-b)*s(angle);j=(v-b)*c(angle)-(u-a)*s(angle)
   spurs+=h*np.exp(-(i/l)**2-((j+1.62*s(i*.22))/w)**2)
  z=z*(1-fade*.83)+relief*t+spurs*ramp((d-3)/12)*(.67+.64*ridge)
  rock=z+3*s(x*.13)+2*c(.32*y)+rng.uniform(-1.8,1.8,len(x))
  stone=np.tile(np.float64(rgb('685266')),(len(x),1))
  for h,c0 in [(-12,'905646'),(0,'636e44'),(7,'b68043'),(14,'98574d'),(21,'815d76'),(27,'d98c78'),(33,'ffe9c6')]:
   stone+=(rgb(c0)-stone)*ramp((rock-h)/7)[:,None]
  stone+=(rgb('af95a3')-stone)*ramp((rho-206)/53)[:,None]*.72
  alpha=ramp((d+2*s(.19*x+.094*y)+2*c(.24*y)-1.5)/14)*inner
  col+=(stone-col)*alpha[:,None]
  # Grade each plot around its entrance. The shoulder eases back to the
  # slope beyond the outer wall; no tower-shaped rectangular plinth.
  index=cKDTree(xy)
  for key,(px,py,r,angle) in self.lots.items():
   if key in ('castle','ship','rainbow','doorW','doorE'):continue
   shoulder=np.clip(r*.58,1.3,4.2)
   ix=np.asarray(index.query_ball_point([px,py],r+shoulder),dtype=int)
   dx=np.hypot(x[ix]-px,y[ix]-py)
   f=ramp((r+shoulder-dx)/(shoulder+.07*r))*ramp((d[ix]-.9)/2.07)
   z[ix]+=(self.levels[key]-z[ix])*f
  # Gentle banks. Keep the water bed lower than the water mesh.
  z+=(wh-.094+np.clip(wet,-1,1.8)*.14-z)*ramp((2.75-wet)/2.75)
  # Smooth the transition to the western basin across a wide band. Keep
  # the road's crossfall, but ease the cliff directly below any junction.
  grid=np.mgrid[-184:185,-135:136]
  smooth=LinearNDInterpolator(xy,z)(*grid)
  blurred=gaussian_filter(smooth,1.66)
  bed=map_coordinates(blurred,(xy+[184,135]).T,order=1,mode='nearest')
  z+=(bed-z)*ramp((3.36-d)/2.08)*ramp((wet-.06)/1.77)
  keep=ramp((np.maximum(abs(x)/22.5,abs(y)/18)-.78)/.26)
  z=1.15+(z-1.15)*keep
  self.tri=Delaunay(xy)
  self.interp=LinearNDInterpolator(self.tri,z)
  faces=self.tri.simplices
  xyz=np.c_[xy,z]
  colors=col[faces].mean(axis=1)*rng.uniform(.969,1.031,(len(faces),1))
  g.group('Land / Gensokyo watershed')
  g.batch(xyz[faces],np.clip(colors,0,255))
  print('RIDGE',len(faces),round(z.max(),1))
  # Woodland extends into the valleys beyond the last villages.
  g.group('Landscape / Mountain foothills')
  keep=np.where((rho>112)&(d>8)&(d<31)&(wet>1)&(rock<26)&
                (s(u*.3+v*.19)+c(v*.31)>.12))[0]
  centers=np.array([[px,py] for px,py,r,a in self.lots.values()])
  radii=np.array([r for px,py,r,a in self.lots.values()])
  for j in keep:
   if np.any(np.linalg.norm(centers-xy[j],axis=1)<radii+1.82):continue
   if rng.random()>.72:continue
   h=rng.uniform(.82,2.9)
   color=rng.choice(['31564c','46614c','6c703b','8c683e','a4462b'])
   g.cyl(x[j],y[j],z[j]-.36,.072*h,.63*h,'673c30',4)
   g.cone(x[j],y[j],z[j]+.19*h,.38*h,h,color,5)
  self.boundary=dict(x=164,z=111,lensX=175,lensZ=121)
 def at(self,k,p):
  q=np.asarray(p).reshape(-1,2)
  return np.where(contains_xy(self.D[k]['poly'],*q.T),self.interp(q),np.nan)
 def all(self,p):return self.interp(p)
 def height(self,k,x,y):return float(self.interp([[x,y]])[0])
 def grade(self,q,r=.46):
  e=np.eye(2)*r
  return (self.all(q+e)-self.all(q-e))/(2*r)
