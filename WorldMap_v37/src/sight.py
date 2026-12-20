"""Verify the geometry actually shipped, including lines of sight to game pieces."""
from shade import triangle_scene
from pathlib import Path
import sys, numpy as np,json
from collections import Counter
root=Path(__file__).resolve().parents[1]
def test(verbose=False):
 # Exclude playing surfaces from the trace itself. A raised tile must
 # never shield a roof behind it from the visibility check.
 scene,meshes,_=triangle_scene(root/'data/Gensokyo.glb',('Roads','Stops'))
 names=[m[0] for m in meshes]
 atlas=json.loads((root/'data/map.json').read_text(encoding='utf8'))
 coords=np.array([n['xyz'] for n in atlas['nodes']],dtype=np.float32)
 def rays(a,direction):
  rays=np.broadcast_to(np.array(direction,np.float32),a.shape).copy()
  return scene.run(a,rays,output=1)
 def object_name(hit):
  return [names[i] if i!=-1 else '-' for i in hit['geomID']]
 def probe(a,angle):
  r=np.radians(angle)
  hit=rays(a.astype(np.float32),[0,np.sin(r),np.cos(r)])
  stop=np.array([name if name!='-' else '' for name in object_name(hit)])
  return stop
 out={}
 top=coords+[0,.038,0]
 idx=range(1,len(top))
 for angle in (90,74,69,68,65,55,54):
  stop=probe(top,angle)
  blocked=[(atlas['nodes'][i]['id'],stop[i]) for i in idx if stop[i]]
  out['angle'+str(angle)]=[n for n,m in blocked]
  if verbose:
   print(angle,len(blocked),Counter(s for _,s in blocked))
   if angle>=65:print(blocked[:40])
 # The normal walking camera keeps the player's bearing. Test a full
 # revolution in 1-degree increments, plus the lower hub detail view.
 r=np.radians(74)
 hidden_at=[];spawn_hits=[]
 for yaw in range(360):
  az=np.radians(yaw)
  hit=rays(top.astype(np.float32),[np.cos(r)*np.sin(az),np.sin(r),np.cos(r)*np.cos(az)])
  spawns=rays(np.array(atlas['spawns'],np.float32),[np.cos(r)*np.sin(az),np.sin(r),np.cos(r)*np.cos(az)])
  for j in np.flatnonzero(spawns['geomID']!=-1):spawn_hits.append((yaw,int(j)))
  for i in np.flatnonzero(hit['geomID'][1:]!=-1)+1:
   hidden_at.append([yaw,atlas['nodes'][i]['id'],names[hit['geomID'][i]]])
 out['angle74_all_360_headings']=hidden_at
 out['spawn_hits']=spawn_hits
 out['angle45_hubs']=[]
 for i,n in enumerate(atlas['nodes']):
  if not n.get('hub'):continue
  a=n['yaw'] if n['id']=='yume' else 0
  if rays(top[i:i+1].astype(np.float32),[np.sin(a),1,np.cos(a)])['geomID'][0]!=-1:out['angle45_hubs'].append(n['id'])
 if verbose:print('Walk bearings',len(hidden_at),'hub close-up',out['angle45_hubs'])
 along=[];parts=[]
 for road in atlas['roads']:
  for j,p in enumerate(road['path']):
   if min(j%road['stride'],road['stride']-j%road['stride'])<2:continue
   parts.append((road['nodes'][0],road['nodes'][-1],j))
   along.append(p)
 origins=(np.array(along)+[0,.01,0]).astype(np.float32)
 hit=rays(origins,[0,1,0])
 pad=probe(origins,90)
 arches=pad=='Crossings / Walk-through torii'
 if arches.any():
  out['gateHeadroom']=round(float(min(hit['tfar'][arches])),3)
  assert out['gateHeadroom']>1.55,out['gateHeadroom']
  pad[arches]=''
 # Sweep a pawn-width cross section under every lintel, even when it
 # falls between mesh samples on a short segment.
 for n in atlas['nodes']:
  if not n.get('gate'):continue
  x,h,z=n['gate']['center'];yaw=n['gate']['yaw']
  pts=np.array([[x+t*np.cos(yaw)+l*np.sin(yaw),h+.21,z-t*np.sin(yaw)+l*np.cos(yaw)] for t in np.linspace(-.45,.45,19) for l in np.linspace(-.33,.33,23)],np.float32)
  hits=rays(pts,[0,1,0])
  clearance=min(hits['tfar'])
  assert clearance>1.53,(n['id'],clearance)
  out['gateHeadroom']=min(out.get('gateHeadroom',100),round(float(clearance),3))
 hidden=[];fountain=0
 for (a,b,t),name,road_point in zip(parts,pad,along):
  if name=='Village / Dragon fountain' and np.linalg.norm(np.asarray(road_point)[[0,2]])<3.1:
   fountain+=1;continue
  if name:hidden.append((atlas['nodes'][a]['id']+'-'+atlas['nodes'][b]['id'],name))
 if verbose:print('Over trail',sum(bool(x) for x in pad),'of',len(pad),Counter(hidden).most_common(26))
 out['centralFountainSamples']=fountain
 out['trailSamples']=len(pad);out['coveredSamples']=len(hidden)
 out['trailBlockers']=sorted(set(a+' / '+str(b) for a,b in hidden))
 return out
if __name__=='__main__':test(True)
