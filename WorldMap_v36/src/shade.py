"""Short range ambient occlusion stored in the linear vertex colour of the asset.
No textures, extra UVs, network connection or run-time AO pass are needed.
"""
import json,struct,time
import numpy as np
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
from mesh import glbread
from pathlib import Path
def triangle_scene(path,exclude=()):
 doc,arr=glbread(path)
 scene=rtcore_scene.EmbreeScene()
 meshes=[]
 for group in doc['meshes']:
  if group['name'].startswith(exclude):continue
  prim=group['primitives'][0]
  v=arr(prim['attributes']['POSITION'])
  ix=arr(prim['indices']).reshape(-1,3).astype(np.int32)
  mesh=TriangleMesh(scene,v,ix)
  meshes.append((group['name'],v,ix,prim,mesh))
 return scene,meshes,doc
def normals(v,f):
 a=v[f[:,0]]
 n=np.cross(v[f[:,1]]-a,v[f[:,2]]-a)
 n/=np.maximum(np.linalg.norm(n,axis=1),1e-8)[:,None]
 out=np.zeros_like(v)
 for j in range(3):
  for k in range(3):out[:,k]+=np.bincount(f[:,j],weights=n[:,k],minlength=len(v))
 out/=np.maximum(np.linalg.norm(out,axis=1),.00001)[:,None]
 return out
def exposure(scene,v,n,radius,count,amount):
 # A spherical Fibonacci distribution avoids grain on flat patches of paper.
 a=v+.022*n
 a[:,1]+=.005
 d=np.empty_like(v)
 weights=np.full(len(v),.001,dtype=np.float32)
 occlusion=np.zeros(len(v),np.float32)
 for j in range(count):
  y=1-(j+.5)*2/count
  b=np.sqrt(1-y*y);phi=j*2.39996323
  r=np.array([np.cos(phi)*b,y,np.sin(phi)*b],np.float32)
  value=(n*r).sum(axis=1)
  sel=value>.015
  w=value[sel]*(1+y*.46)
  dirs=np.broadcast_to(r,(len(w),3)).copy()
  dist=scene.run(a[sel],dirs,dists=np.full(len(w),radius,np.float32),query='DISTANCE')
  occlusion[sel]+=w*(1-np.minimum(dist/radius,1.))**1.48
  weights[sel]+=w
 shade=np.clip(occlusion/weights,0,1)
 return np.clip(1.-amount*shade[:,None]*[1,.93,.765],.24,1.)
def bake(path,count=32):
 started=time.perf_counter()
 scene,meshes,doc=triangle_scene(path)
 buf=bytearray(path.read_bytes())
 data_offset=28+struct.unpack_from('<I',buf,12)[0]
 for name,v,f,pr,mesh in meshes:
  if name.startswith(('Wind','Haze','Water')):continue
  normal=normals(v,f)
  if name.startswith('Land'):
   radius,amt=2.55,.85
  elif name.startswith(('Paths','Stops')):radius,amt=.93,.51
  elif name.startswith(('Hub','Human','Local')):radius,amt=1.45,.80
  else:radius,amt=1.7,.754
  shade=exposure(scene,v,normal,radius,count,amt)
  acc=doc['accessors'][pr['attributes']['COLOR_0']]
  view=doc['bufferViews'][acc['bufferView']]
  col=np.frombuffer(buf,dtype='<u2',count=4*len(v),offset=data_offset+view['byteOffset']).reshape(-1,4)
  # Keep a limited palette in dark areas for file size and a cut-paper look.
  col[:,:3]=np.rint(col[:,:3]*np.round(shade*44.)/44.)
 path.write_bytes(buf)
 print('Baked contact shade',count,'directions,',round(time.perf_counter()-started,2),'s',flush=True)
if __name__=='__main__':
 import sys
 bake(Path(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 32)

