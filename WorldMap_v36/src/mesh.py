"""Flat folded sheets; shared geometry for the engine GLB and the offline viewer.
Authoring frame: east,north,up. glTF frame: east,up,south. Colours in source are sRGB.
"""
import math,struct,json,glob
from pathlib import Path
from collections import defaultdict
import numpy as np
from math import sin,cos,pi,tau,hypot,sqrt
from functools import lru_cache
@lru_cache(None)
def rgb(h):return tuple(bytes.fromhex(h))
def tint(c,k):
 col=rgb(c) if isinstance(c,str) else c
 return tuple(max(0,min(255,int(t*k))) for t in col)
def mix(c,d,f):
 if isinstance(c,str):c=rgb(c)
 if isinstance(d,str):d=rgb(d)
 return tuple(int(t+(u-t)*f) for t,u in zip(c,d))
def linear(colors):
 c=np.asarray(colors,dtype=np.float32)/255
 return np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4).astype('<f4')
class Sheet:
 def __init__(self):
  self.groups=defaultdict(list);self.tags={};self.name='';self.tris=[];self.colors=[];self.offset=0
 def group(self,name,tag='paper'):
  self.flush();self.name=name;self.tags[name]=tag
 def flush(self):
  if self.tris:
   self.groups[self.name].append((np.array(self.tris,np.float32),np.array(self.colors,np.uint8)))
   self.tris=[];self.colors=[]
 def batch(self,v,c):
  self.flush()
  self.groups[self.name].append((np.asarray(v,dtype=np.float32),np.asarray(c,dtype=np.uint8)))
 def tri(self,a,b,c,col):
  self.tris.append((a,b,c));self.colors.append(rgb(col) if isinstance(col,str) else col)
  if len(self.tris)>19000:self.flush()
 def quad(self,a,b,c,d,col):
  self.tri(a,b,c,col);self.tri(a,c,d,col)
 def cap(self,pts,c):
  for i in range(2,len(pts)):self.tri(pts[0],pts[i-1],pts[i],c)
 def rim(self,A,B,c):
  for j in range(len(A)):
   self.quad(A[j-1],A[j],B[j],B[j-1],c if type(c)!=list else c[j])
 def block(self,A,B,c,top=None,bot=False):
  self.rim(A,B,c)
  if top!=False:self.cap(B,top or c)
  if bot:self.cap(A[::-1],c)
 def cyl(self,x,y,z,r,h,c,n=8,t=None,ang=0,top=None,bot=False):
  self.block(ring(x,y,z,r,n,ang),ring(x,y,z+h,t if t is not None else r,n,ang),c,top,bot)
 def box(self,x,y,z,w,d,h,c,ang=0,top=None,bot=False):
  self.block(rect(x,y,z,w,d,ang),rect(x,y,z+h,w,d,ang),c,top,bot)
 def cone(self,x,y,z,r,h,c,n=6,ang=0,dx=0,dy=0):
  loop=ring(x,y,z,r,n,ang)
  for i in range(n):self.tri(loop[i-1],loop[i],(x+dx,y+dy,z+h),c if type(c)!=list else c[i])
 def rod(self,a,b,r,c,n=5,t=None,cap=True):
  x,y,z=b[0]-a[0],b[1]-a[1],b[2]-a[2]
  l=hypot(x,y);h=hypot(l,z)
  if h<1e-5:return
  u,v=(y/l,-x/l) if l>1e-8 else (1.,0.)
  q,d,e=-z*v/h,z*u/h,(x*v-y*u)/h
  def row(p,s):
   return [(p[0]+s*(u*g+q*k),p[1]+s*(v*g+d*k),p[2]+s*e*k) for g,k in circle(n,0)]
  self.block(row(a,r),row(b,t if t!=None else r),c,bot=cap,top=None if cap else False)
 def folded(self,points,base,cols):
  for j in range(len(points)):self.tri(points[j-1],points[j],base,cols[j%len(cols)])
 def glb(self,path):
  self.flush()
  data=bytearray();views=[];acc=[];nodes=[];meshes=[];mats=[]
  out=dict(asset=dict(version='2.0',generator='Gensou Bubble / Paper Atlas'),scene=0,scenes=[dict(nodes=[],name='Gensokyo')],meshes=meshes,nodes=nodes,materials=mats,bufferViews=views,accessors=acc)
  tags=list(dict.fromkeys(self.tags[name] for name in self.groups))
  for name in tags:
   m=dict(name=name,doubleSided=True,pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=.91 if name!='water' else .66))
   if name=='light':m['emissiveFactor']=[.48,.205,.035]
   mats.append(m)
  def push(a,kind,channel,usage=34962,bounds=False,normalized=False):
   while len(data)%4:data.append(0)
   views.append(dict(buffer=0,byteOffset=len(data),byteLength=a.nbytes,target=usage))
   data.extend(a.tobytes())
   obj=dict(bufferView=len(views)-1,componentType=channel,count=len(a),type=kind)
   if bounds:obj.update(min=a.min(axis=0).tolist(),max=a.max(axis=0).tolist())
   if normalized:obj['normalized']=True
   acc.append(obj)
   return len(acc)-1
  nt=nv=0;chunks={}
  for name,blocks in self.groups.items():
   v=np.concatenate([x[0] for x in blocks]);c=np.concatenate([x[1] for x in blocks])
   assert v.shape==(len(c),3,3) and np.isfinite(v).all(),name
   valid=(np.abs(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0])).max(axis=1)>1e-7)
   v=v[valid];c=c[valid]
   # Remove exact copies including any two-sided repetitions. DoubleSided
   # is already set in the material. Blender would discard these on import.
   corner=v.copy().view('V12').reshape(-1,3)
   corner.sort(axis=1)
   key=np.concatenate((corner.view('u1').reshape(-1,36),c),axis=1).view('V39').ravel()
   keep=np.unique(key,return_index=True)[1]
   if len(keep)<len(v):
    keep.sort();v=v[keep];c=c[keep]
   # Keep one editable mesh per family. Contiguous triangle ranges allow the
   # offline renderer to skip distant neighborhoods without copying vertex data.
   if len(v)>17000 and (np.ptp(v[:,:,0])>41 or np.ptp(v[:,:,1])>41):
    key=((v[:,:,:2].mean(axis=1)+14)//28).astype(int)
    region=key[:,0]*100+key[:,1]
    order=np.argsort(region,kind='stable')
    v=v[order];c=c[order]
    bounds=np.r_[0,np.where(np.diff(region[order])!=0)[0]+1,len(v)]
    cells=[]
    for s,t in zip(bounds,bounds[1:]):
     lo=v[s:t].min(axis=(0,1));hi=v[s:t].max(axis=(0,1))
     x,y,z=(hi+lo)*.5
     cells.append([int(s*3),int((t-s)*3),round(float(x),4),round(float(z),4),round(float(-y),4),round(float(np.linalg.norm(hi-lo)*.5)+.02,4)])
    chunks[len(nodes)]=cells
   # glTF defaults to flat normals when the NORMAL attribute is absent.
   pos=v.reshape(-1,3)[:,[0,2,1]].copy();pos[:,2]*=-1
   col=np.repeat(c,3,axis=0)
   sig=np.concatenate([pos.view('u1').reshape(-1,12),col],axis=1).view('V15').ravel()
   _,ids,rev=np.unique(sig,return_index=True,return_inverse=True)
   pos=pos[ids];col=col[ids];nv+=len(pos);nt+=len(v)
   xyz=push(pos,'VEC3',5126,bounds=True)
   # normalized 16-bit RGBA keeps the dark tones distinct, with 4-byte alignment.
   attrs=np.full((len(col),4),65535,dtype='<u2');attrs[:,:3]=np.rint(linear(col)*65535)
   cc=push(attrs,'VEC4',5123,normalized=True)
   short=len(pos)<65535
   ind=push(rev.astype('<u2' if short else '<u4'),'SCALAR',5123 if short else 5125,34963)
   meshes.append(dict(name=name,primitives=[dict(attributes=dict(POSITION=xyz,COLOR_0=cc),indices=ind,material=tags.index(self.tags[name]))]))
   out['scenes'][0]['nodes'].append(len(nodes));nodes.append(dict(mesh=len(meshes)-1,name=name))
  while len(data)%4:data.append(0)
  out['buffers']=[dict(byteLength=len(data))]
  desc=json.dumps(out,separators=(',',':'),ensure_ascii=False).encode()
  desc+=b' '*(-len(desc)%4)
  with open(path,'wb') as f:
   f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(desc)+len(data),len(desc),b'JSON'));f.write(desc)
   f.write(struct.pack('<I4s',len(data),b'BIN\0'));f.write(data)
  print('GLB',len(nodes),'meshes',nv,'vertices',nt,'triangles',len(data)//1024,'KiB')
  return dict(meshes=len(nodes),vertices=nv,triangles=nt,chunks=chunks)
@lru_cache(maxsize=2048)
def circle(n,a):
 return [(cos(a+i*tau/n),sin(a+i*tau/n)) for i in range(n)]
def ring(x,y,z,r,n=8,a=0,ry=None):
 return [(x+r*u,y+(ry if ry!=None else r)*v,z) for u,v in circle(n,a)]
def rect(x,y,z,w,d,a=0):
 cs,sn=cos(a),sin(a)
 return [(x+i*cs-j*sn,y+i*sn+j*cs,z) for i,j in [(-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)]]
def glbread(path):
 with open(path,'rb') as f:
  h=f.read(20);d=json.loads(f.read(struct.unpack_from('<I',h,12)[0]));f.read(8);buf=f.read()
 def arr(index):
  a=d['accessors'][index];v=d['bufferViews'][a['bufferView']]
  typ={5126:'<f4',5121:'u1',5123:'<u2',5125:'<u4'}[a['componentType']]
  n={'SCALAR':1,'VEC3':3,'VEC2':2,'VEC4':4}[a['type']]
  return np.frombuffer(buf,dtype=typ,count=n*a['count'],offset=v.get('byteOffset',0)+a.get('byteOffset',0)).reshape(-1,n)
 return d,arr
def import_hub(g,path,x,y,z,r,rotation):
 d,arr=glbread(path)
 for prim in d['meshes'][0]['primitives']:
  co=arr(prim['attributes']['POSITION'])
  ix=arr(prim['indices']).reshape(-1,3)
  v=co[:,[0,2,1]].copy();v[:,1]*=-1
  col=rgb(d['materials'][prim['material']]['name'])
  cs,sn=cos(rotation),sin(rotation)
  v=(v@np.array([[cs,sn,0],[-sn,cs,0],[0,0,1]]))*r/3.6+np.array([x,y,z])
  g.batch(v[ix],np.tile(np.array(col,'u1'),(len(ix),1)))

