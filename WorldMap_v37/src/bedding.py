"""Check the exported surfaces against the actual triangles, including road banking."""
from mesh import glbread
from pathlib import Path
from embreex import rtcore_scene
from embreex.mesh_construction import TriangleMesh
import json
import numpy as np
root=Path(__file__).resolve().parents[1]
def check():
 data=json.loads((root/'data/map.json').read_text(encoding='utf8'))
 doc,arr=glbread(root/'data/Gensokyo.glb')
 def vertices(name):
  m=next(m for m in doc['meshes'] if m['name'].startswith(name))
  p=m['primitives'][0]
  return arr(p['attributes']['POSITION']),arr(p['indices']).reshape(-1,3).astype(np.int32)
 scene=rtcore_scene.EmbreeScene()
 mesh=TriangleMesh(scene,*vertices('Land /'))
 def above(q):
  h=q.astype(np.float32).copy()
  h[:,1]=130
  directions=np.tile(np.float32([0,-1,0]),(len(h),1))
  return q[:,1]-130+scene.run(h,directions,output=1)['tfar']
 nodes=data['nodes']
 pads=np.array([i['xyz'] for i in nodes])
 normals=np.array([n['normal'] for n in nodes])
 grade=np.rad2deg(np.arccos(np.clip(normals[:,1],0,1)))
 path=np.vstack([r['path'] for r in data['roads']])
 for r in data['roads']:
  indices=r['nodes']
  assert np.allclose(r['path'][::r['stride']],pads[indices],atol=.00012)
  assert np.allclose(r['normals'][::r['stride']],normals[indices],atol=.000012)
 gap=above(path)-.205
 # For each stop, test the normal, top and the buried foot of its outer rim.
 stops,_=vertices('Stops /')
 from scipy.spatial import cKDTree
 tree=cKDTree(stops[:,[0,2]])
 bases=[];tops=[];errors=[]
 for i,n in enumerate(nodes):
  if i==0:continue
  a=pads[i];r=1.2 if n.get('hub') else dict(event=.86,gain=.623,property=.90)[n['kind']]
  parts=stops[tree.query_ball_point(a[[0,2]],r+.0001)]
  radius=np.linalg.norm((parts-a)[:,[0,2]],axis=1)
  plane=(parts-a)@normals[i]/normals[i,1]
  face=np.abs(radius-.83*r)<.00009
  outer=np.abs(radius-r)<.00009
  base=outer&(plane<-.33)
  top=face&(plane>-.05)
  expected=8 if n.get('hub') else 12 if n['kind']=='gain' else 4
  foot=np.unique(parts[base],axis=0)
  assert len(foot)==expected and top.sum()>=expected,(n['id'],len(foot),top.sum())
  errors.extend(abs(plane[top]+.015))
  bases.extend(foot);tops.extend(parts[top])
 low=above(np.array(bases));high=above(np.array(tops))
 road,_=vertices('Roads /')
 # Side walls are taken below ground on both edges of every section.
 bed=above(road)
 report=dict(stops=len(nodes)-1,tiltedOverOneDegree=int((grade>1).sum()),maximumDegrees=round(float(grade.max()),3),
             pathSamples=len(gap),maxTrackAboveBed=round(float(gap.max()),4),medianTrackAboveBed=round(float(np.median(gap)),4),
             baseCorners=len(low),unsupportedBaseCorners=int((low>0).sum()),buriedSurfaceCorners=int((high<0).sum()),
             planeError=round(float(max(errors)),6),roadVertices=len(bed),roadVerticesInSoil=int((bed<0).sum()))
 print(report)
 return report
if __name__=='__main__':check()
