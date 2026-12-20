"""Reopen the saved Blender scene, verify parity and render the native high-res views."""
from pathlib import Path
import json,sys,bpy as B
p=Path(__file__).resolve().parents[1]
s=B.context.scene
a=json.loads(B.data.texts['map.json'].as_string())
assert a==json.loads((p/'data/map.json').read_text(encoding='utf-8'))
net=next(o for o in B.data.objects if o.name.startswith('経路 ｜'))
assert len(net.data.vertices)==1200 and len(net.data.edges)==1415
assert len(s.collection.children)==11
cameras=[o for o in B.data.objects if o.type=='CAMERA']
assert len(cameras)==17
edges={tuple(sorted(e.vertices)) for e in net.data.edges}
assert edges=={(i,j) for i,n in enumerate(a['nodes']) for j in n['links'] if i<j}
assert [v.value for v in net.data.attributes['node_index'].data]==list(range(1200))
assert sorted([n['hub'] for n in a['nodes'] if 'hub' in n])==list(range(1,14))
assert all((i==int(v.index) and (v.co.x-xyz[0])**2+(v.co.y+xyz[2])**2+(v.co.z-xyz[1])**2<1e-7) for i,(v,xyz) in enumerate(zip(net.data.vertices,[n['xyz'] for n in a['nodes']])))
draw=[o for c in s.collection.children if c.name[:2] in ['01','02','03','04','05','06','07'] for o in c.objects if o.type=='MESH']
assert len(draw)==a['geometry']['meshes'] and sum(len(o.data.polygons) for o in draw)==a['geometry']['triangles']
assert len(next(c for c in s.collection.children if c.name.startswith('04')).objects)==13
assert not any(im.filepath and not im.packed_file for im in B.data.images)
print('Verified',s.name,len(net.data.vertices),len(net.data.edges),len(draw),s.cycles.device,flush=True)
try:
 pref=B.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.get_devices()
 for device in pref.devices:device.use=device.type=='OPTIX'
 s.cycles.device='GPU' if any(dev.use for dev in pref.devices) else 'CPU'
 print('Cycles backend',pref.compute_device_type,'active devices',[d.name for d in pref.devices if d.use],flush=True)
except Exception as e:
 s.cycles.device='CPU';print(e,flush=True)
from hashlib import sha256
report=dict(version=B.app.version_string,collections=len(s.collection.children),cameras=len(cameras),embedded_map_identical=True,
            vertices=len(net.data.vertices),edges=len(edges),mesh_count=len(draw),triangles=sum(len(o.data.polygons) for o in draw),
            sha256=sha256((p/'Gensokyo.blend').read_bytes()).hexdigest())
(p/'.work'/'blender-check.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
if '--' not in sys.argv:sys.exit()
choices=dict(World=('00',3840,2560,12),Heart=('02',2700,1800,12),Village=('01',2400,1600,14))
for key in sys.argv[sys.argv.index('--')+1:]:
 prefix,w,h,samples=choices[key]
 s.camera=next(o for o in B.data.objects if o.type=='CAMERA' and o.name.startswith(prefix))
 s.render.resolution_percentage=100;s.render.resolution_x=w;s.render.resolution_y=h
 s.cycles.samples=samples;s.cycles.use_auto_tile=True;s.cycles.tile_size=1536
 s.render.filepath=str(p/'preview'/(key+'.png'))
 B.ops.render.render(write_still=True)
