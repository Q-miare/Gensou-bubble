"""Regression checks on the exported files and a UTF-8 guide table."""
from pathlib import Path
import csv,json,re,base64,gzip,hashlib,collections
import networkx as nx
from plateproof import verify
from sight import test
from bedding import check as bedding_check
from proto_build import is_short_connection
root=Path(__file__).resolve().parents[1]
def read(f):return json.loads((root/f).read_text(encoding='utf8'))
atlas=read('data/map.json');base=read('inputs/roads_v32.json')
nodes=atlas['nodes'];z={a['id']:a for a in atlas['zones']};p={n['id']:n for n in nodes}
assert len(p)==len(nodes)==1200 and len(z)==28 and len(atlas['spawns'])==8
assert all(atlas[k]==base[k] for k in ('start','spawns','outlines','zones'))
assert all(a['xyz'][::2]==b['xyz'][::2] for a,b in zip(nodes,base['nodes']))
for a,b in zip(atlas['roads'],base['roads'],strict=True):
 assert all(a[k]==b[k] for k in ('kind','crossing','nodes','stride'))
 assert [p[::2] for p in a['path']]==[p[::2] for p in b['path']]
assert sum('gate' in n for n in nodes)==8
assert all(n['approach'] for n in nodes if n.get('hub'))
assert all(a.get(f)==b.get(f) for a,b in zip(nodes,base['nodes']) for f in ('id','links','hub'))
net=nx.Graph();short=[];road_edges=set()
for i,n in enumerate(nodes):
 assert all(i in nodes[j]['links'] for j in n['links'])
 assert bool(n.get('cite'))==(n['kind']!='gain')
 net.add_edges_from((i,j) for j in n['links'])
for road in atlas['roads']:
 ids=road['nodes'];a,b=[nodes[i]['id'] for i in (ids[0],ids[-1])]
 if is_short_connection(dict(a=a,b=b,kind=road['kind']),z,p):short.append(len(ids)-1)
 for i,j in zip(ids,ids[1:]):road_edges.add(tuple(sorted([i,j])))
assert road_edges=={tuple(sorted(e)) for e in net.edges}
assert len(short)==37 and min(short)==2 and max(short)==3
assert nx.is_biconnected(net) and nx.is_planar(net)
assert sorted(n['hub'] for n in nodes if n.get('model'))==list(range(1,14))
assert len(atlas['roads'])==578 and net.size()==1415
seen=set()
with (root/'data/地点台帳.csv').open('w',encoding='utf-8-sig',newline='') as fp:
 w=csv.writer(fp);w.writerow(['地点名','マスID','停車先','地域','区分','中央広場からの最短マス','作品','案内','参照先','別名'])
 for i,n in enumerate(nodes):
  if not n.get('cite'):continue
  for j,page in enumerate([n,*n.get('inside',[])]):
   assert page['cite'] and page['note'] and page['source'].startswith(('https://thwiki.cc/','https://gunjokikai.com/'))
   assert page['name'] not in seen
   seen.add(page['name'])
   kind='施設内・関連地' if j else ('大拠点' if n.get('hub') else dict(start='出発点',property='物件',event='イベント')[n['kind']])
   w.writerow([page['name'],n['id'],n['name'],z[n['zone']]['name'],kind,nx.shortest_path_length(net,0,i),page['cite'],page['note'],page['source'],'／'.join(page.get('aliases',[]))])
assert len(seen)==265
html=(root/'Gensokyo.html').read_text(encoding='utf8')
for id,name in [('atlas','map.json'),('world','Gensokyo.glb'),('piece','Piece.glb')]:
 raw=re.search('id="'+id+'">([A-Za-z0-9/+=]+)</script>',html).group(1)
 assert gzip.decompress(base64.b64decode(raw))==(root/'data'/name).read_bytes()
for name in ('Gensokyo.glb','Piece.glb'):
 issues=read('.work/'+name+'.validation.json')['issues']
 assert issues['numErrors']==issues['numWarnings']==0
s=test()
for f in ['spawn_hits','angle74_all_360_headings','angle90','angle68','angle69','angle65','angle45_hubs','coveredSamples']:assert not s[f],(f,str(s[f])[:280])
proof=read('.work/plate-validation.json')
assert proof['issueCount']==0
pictures={k:verify(root/'preview'/k,atlas,proof['rows']) for k in ('Atlas.png','Overview.png')}
bl=read('.work/blender-check.json')
assert bl['sha256']==hashlib.sha256((root/'Gensokyo.blend').read_bytes()).hexdigest() and bl['embedded_map_identical']
views={}
for folder,expected in [('Evening',62),('Hubs',13)]:
 files=sorted((root/'preview'/folder).glob('*.png'))
 assert [int(f.stem.split('_')[0]) for f in files]==list(range(1,expected+1))
 assert all(f.stat().st_size>10000 for f in files)
 views[folder]=len(files)
assert read('.work/ui-check.json')['errors']==[]
assert read('.work/tested-paths.json')['ordered_pairs']==len(nodes)**2
motion=read('.work/motion-check.json')
assert len(motion['arches'])==8 and motion['boundaryChecks']==36
bed=bedding_check()
assert bed['unsupportedBaseCorners']==0 and bed['buriedSurfaceCorners']==0 and bed['stops']==len(nodes)-1
report=dict(motion=motion,bedding=bed,views=views,stops=net.order(),edges=net.size(),roads=len(atlas['roads']),shortConnections=dict(collections.Counter(short)),unchangedFrom32=['xz','links','roadPlan','zones','outlines','spawns','hub'],planar=True,biconnected=True,kind=dict(collections.Counter(n['kind'] for n in nodes)),guide=len(seen),geometry=atlas['geometry']['triangles'],blender=bl,visibility=s,routes=read('.work/tested-paths.json'),UI=read('.work/ui-check.json'),printProof=pictures,packedDataMatches=True)
(root/'docs/verification.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
print('OK',report['kind'],report['shortConnections'],s['spawn_hits'],s['centralFountainSamples'],len(seen))
