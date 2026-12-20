"""Blender 5.3. Import the same board GLB and produce a native editing scene."""
from pathlib import Path
import bpy as B, math,json,sys,re
from mathutils import Matrix,Vector
D=Path(__file__).resolve().parents[1]
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
data=json.loads((D/'data/map.json').read_text(encoding='utf-8'))
nodes=data['nodes']
B.ops.wm.read_factory_settings(use_empty=True)
s=B.context.scene
s.name='幻想郷大絵図'
B.context.preferences.filepaths.save_version=0
B.ops.import_scene.gltf(filepath=str(D/'data/Gensokyo.glb'),import_shading='FLAT',merge_vertices=False)
imported=list(B.data.objects)
assert len(imported)==data['geometry']['meshes']
assert sum(len(o.data.polygons) for o in imported)==data['geometry']['triangles']
def space(x):return Vector((x[0],-x[2],x[1]))
def collection(name,hidden=False):
 a=B.data.collections.new(name);s.collection.children.link(a)
 if hidden:a.hide_viewport=True;a.hide_render=True
 return a
def to(o,c):
 for a in list(o.users_collection):a.objects.unlink(o)
 c.objects.link(o)
def pivot(o,center):
 o.data.transform(Matrix.Translation(-center));o.location=center
ground=collection('01　紙の大地と湖沼')
flora=collection('02　峰・花・森・街')
human=collection('03　人里と街道の景物')
hubs=collection('04　十三の大拠点')
ways=collection('05　街道・渡し・索道')
stops=collection('06　マスと中央広場')
clouds=collection('07　雲と星屑')
props=collection('08　試遊用のポーン',True)
graph=collection('09　編集用の経路と駒の位置',True)
shots=collection('10　カメラ')
studio=collection('11　照明と背景')
s['start_id']='start'
s['map_revision']=data['version']
s['space_count']=len(nodes)
for o in imported:
 assert 'Color' in o.data.color_attributes
 name=o.name
 if name.startswith('Hub '):
  n=next(n for n in nodes if n.get('hub')==int(name[4:6]))
  pivot(o,space(n['model']));o['stop_id']=n['id'];o['model_radius']=n['model'][3]
  to(o,hubs)
 elif name.startswith(('Landscape / sky','Landscape / nether')):to(o,clouds)
 elif name.startswith(('Landscape','City')):to(o,flora)
 elif name.startswith(('Land','Water')):to(o,ground)
 elif name.startswith(('Haze','Wind')):to(o,clouds)
 elif name.startswith(('Roads','Crossings')):to(o,ways)
 elif name.startswith('Stops'):to(o,stops)
 else:to(o,human)
for a in list(B.data.collections):
 if not a.users or (a.name in ['Gensokyo','Collection'] and not len(a.objects)):B.data.collections.remove(a)
assert len(hubs.objects)==13
# Place a separate playing piece at the first of the eight valid spawn points.
B.ops.import_scene.gltf(filepath=str(D/'data/Piece.glb'),import_shading='FLAT')
o=B.context.selected_objects[0];o.location=space(data['spawns'][0]);to(o,props)
for m in list(B.data.materials):
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF')
 if bs is None:continue
 bs.inputs['Roughness'].default_value=.925
 bs.inputs['Specular IOR Level'].default_value=.19
 tex=nt.nodes.new('ShaderNodeTexCoord');tex.location=(-925,-370)
 noise=nt.nodes.new('ShaderNodeTexNoise');noise.location=(-716,-376)
 noise.inputs['Scale'].default_value=19.7;noise.inputs['Detail'].default_value=3.36
 bump=nt.nodes.new('ShaderNodeBump');bump.location=(-420,-310)
 bump.inputs['Strength'].default_value=.136;bump.inputs['Distance'].default_value=.0029
 nt.links.new(tex.outputs['Object'],noise.inputs['Vector'])
 nt.links.new(noise.outputs['Fac'],bump.inputs['Height'])
 nt.links.new(bump.outputs['Normal'],bs.inputs['Normal'])
 if m.name in ('water','sky'):
  nt.links.new(bs.inputs['Base Color'].links[0].from_socket,bs.inputs['Emission Color'])
  bs.inputs['Emission Strength'].default_value=.164
# Exact adjacency and smoothed road samples, for editing. Not in renders.
edges=[(i,j) for i,n in enumerate(nodes) for j in n['links'] if i<j]
def wire(name,vs,es):
 me=B.data.meshes.new(name);me.from_pydata(vs,es,[]);me.update()
 o=B.data.objects.new(name,me);graph.objects.link(o)
 o.show_in_front=True;o.display_type='WIRE';o.hide_render=True
 return o
net=wire('経路 ｜ 1,200点・1,415辺',[space(n['xyz']) for n in nodes],edges)
for title,values in [
 ('node_index',range(len(nodes))),
 ('kind',[['start','gain','property','event'].index(p['kind']) for p in nodes]),
 ('hub',[n.get('hub',0) for n in nodes]),
 ('neighbor_count',[len(n['links']) for n in nodes])]:
 a=net.data.attributes.new(title,'INT','POINT')
 a.data.foreach_set('value',list(values))
net.color=(1,.58,.13,1)
vs=[];es=[]
for r in data['roads']:
 offset=len(vs);vs.extend(space(p) for p in r['path'])
 es.extend((i,i+1) for i in range(offset,len(vs)-1))
track=wire('移動用カーブの標本 ｜ 全街道',vs,es)
track.color=(.2,.8,.99,1)
for p in nodes:
 if not p.get('hub') and p['id']!='start':continue
 o=B.data.objects.new('拠点マス ｜ '+p['name'],None)
 o.location=space(p['xyz']);o.empty_display_type='CIRCLE';o.empty_display_size=1.222
 o.show_in_front=True;o.show_name=True;o['id']=p['id'];graph.objects.link(o)
for j,xyz in enumerate(data['spawns']):
 o=B.data.objects.new('出発位置 %d'%(j+1),None);o.location=space(xyz)
 o.empty_display_size=.27;o.show_in_front=True;graph.objects.link(o)
B.data.texts.new('map.json').write((D/'data/map.json').read_text(encoding='utf-8'))
B.data.texts.new('案内.txt').write('幻想バブル　幻想郷大絵図\n01〜07 が盤面。＋Xが東、＋Yが北、＋Zが高さ。\n08はポーン、09は編集確認用で初期非表示。\n経路の node_index が map.json の nodes の添字。kind は0が広場、1が無印、2が物件、3がイベント。\n経路を編集するときは JSON と見た目の一致を保つため、同梱の生成元も更新してください。')
# Studio and a non-reflective, softly coloured backing below the floating sheets.
B.ops.mesh.primitive_plane_add(size=900,location=(0,0,-17.2))
backing=B.context.object;backing.name='紙の雲海 ｜ 背景';to(backing,studio)
mat=B.data.materials.new('雲海');mat.use_nodes=True;backing.data.materials.append(mat)
tree=mat.node_tree;sh=tree.nodes.get('Principled BSDF');sh.inputs['Roughness'].default_value=1
tex=tree.nodes.new('ShaderNodeTexCoord');tex.location=(-950,90)
sp=tree.nodes.new('ShaderNodeSeparateXYZ');sp.location=(-710,121)
ramp=tree.nodes.new('ShaderNodeValToRGB');ramp.location=(-457,171)
a,b=ramp.color_ramp.elements;a.position=.35;b.position=.64;a.color=(.39,.142,.073,1);b.color=(1,.826,.53,1)
tree.links.new(tex.outputs['Generated'],sp.inputs[0]);tree.links.new(sp.outputs['Y'],ramp.inputs[0])
tree.links.new(ramp.outputs[0],sh.inputs['Base Color']);tree.links.new(ramp.outputs[0],sh.inputs['Emission Color'])
sh.inputs['Emission Strength'].default_value=.58
def point(o,center,position):
 o.location=position;o.rotation_euler=(Vector(center)-Vector(position)).to_track_quat('-Z','Y').to_euler()
def sun(name,power,color,angle,position):
 lamp=B.data.lights.new(name,'SUN');lamp.energy=power;lamp.color=color;lamp.angle=angle
 o=B.data.objects.new(name,lamp);studio.objects.link(o)
 point(o,(0,0,0),position)
sun('西日',4.38,(1,.808,.59),.192,(-107,-68,147))
sun('照り返し',1.14,(.89,.88,1),.46,(91,138,105))
s.world=B.data.worlds.new('昼の空');s.world.color=(.93,.94,1.18)
def cam(name,x,y,z,width,deg,yaw,ortho=True):
 d=372 if ortho else width*.592
 el=math.radians(deg)
 c=B.data.cameras.new(name);c.type='ORTHO' if ortho else 'PERSP'
 if ortho:c.ortho_scale=width
 else:c.lens=21.312
 c.clip_end=970;c.clip_start=.125
 o=B.data.objects.new(name,c);shots.objects.link(o)
 point(o,(x,y,z),(x+math.sin(yaw)*d*math.cos(el),y-math.cos(yaw)*d*math.cos(el),z+d*math.sin(el)))
 return o
overview=cam('00 ｜ 全景',0,0,3.7,374,68,0)
opening=cam('01 ｜ 中央広場',0,0,1.39,51,55,0)
plain=cam('02 ｜ 鳥瞰',-1,17,3,126,37,.041)
cam('03 ｜ 真上',0,0,2,375,90,0)
for p in nodes:
 if not p.get('hub'):continue
 x,y,z=space(p['model'])
 x2,y2,z2=space(p['xyz'])
 cam('拠点 %02d ｜ '%p['hub']+p['name'],.72*x+.28*x2,.72*y+.28*y2,z+.55,max(26,3.23*p['model'][3]),37,p['yaw']+.19)
s.camera=overview
B.ops.object.select_all(action='DESELECT')
s.render.engine='CYCLES';s.cycles.samples=24
s.cycles.use_denoising=True;s.cycles.max_bounces=4
try:
 pref=B.context.preferences.addons['cycles'].preferences
 pref.compute_device_type='OPTIX';pref.get_devices()
 for device in pref.devices:device.use=device.type=='OPTIX'
 if any(dev.use for dev in pref.devices):s.cycles.device='GPU'
except Exception as error:print('CPU rendering',error)
s.render.resolution_percentage=100;s.render.resolution_x=4800;s.render.resolution_y=3200
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGB'
s.render.filepath='//preview/Studio.png'
for area in [a for win in B.context.window_manager.windows for a in win.screen.areas if a.type=='VIEW_3D']:
 view=area.spaces.active;view.overlay.show_overlays=False
 view.shading.type='SOLID';view.shading.color_type='VERTEX';view.shading.light='STUDIO'
 view.clip_end=1275;view.region_3d.view_distance=198
 view.region_3d.view_perspective='CAMERA';view.region_3d.view_camera_zoom=4
(D/'preview').mkdir(exist_ok=True)
B.ops.wm.save_as_mainfile(filepath=str(D/'Gensokyo.blend'),compress=True)
print('BLEND',len(imported),'objects',len(ways.objects),'road meshes',len(net.data.vertices),'stops',len(shots.objects),'cameras',s.cycles.device,flush=True)
if args:
 for a in args:
  s.camera={'world':overview,'village':opening,'plain':plain}[a]
  s.render.filepath=str(D/'.work'/('studio-'+a+'.png'))
  s.render.resolution_percentage=34;s.cycles.samples=9
  B.ops.render.render(write_still=True)
