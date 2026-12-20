from shots import *
import json
dest=root/'preview'/'Hubs';dest.mkdir(exist_ok=True,parents=True)
a=json.loads((root/'data/map.json').read_text(encoding='utf8'))
with sync_playwright() as pw:
 b=launch(pw)
 page=b.new_page(viewport={'width':1060,'height':710})
 monitor(page);page.goto((tmp/'draft.html').as_uri())
 page.wait_for_function('window.atlasDemo || window.failure',timeout=60000)
 for n in a['nodes']:
  if not n.get('model'):continue
  x,y,z,r=n['model']
  row=[x,y+(2.35 if n['id']=='castle' else .6),z,max(32 if n['id']=='castle' else 21,3.15*r),36 if n['id']!='garden' else 57,n['yaw']+.22]
  page.evaluate("""([x,y,z,span,elev,yaw])=>{Object.assign(atlasDemo.params,{x,y,z,span,elev,yaw});atlasDemo.draw();atlasDemo.renderer.getContext().finish()}""",row)
  page.screenshot(path=dest/('%02d_%s.png'%(n['hub'],n['name'])))
 b.close()
