from shots import *
import json, math
dest=root/'preview'/'Sites';dest.mkdir(exist_ok=True,parents=True)
a=json.loads((root/'data/map.json').read_text(encoding='utf8'))
with sync_playwright() as pw:
 b=launch(pw)
 page=b.new_page(viewport={'width':968,'height':668},offline=True)
 monitor(page);page.goto((tmp/'draft.html').as_uri())
 page.wait_for_function('window.atlasDemo || window.failure',timeout=60000)
 def capture(key,row):
  page.evaluate("""([x,y,z,span,elev,yaw])=>{Object.assign(atlasDemo.params,{x,y,z,span,elev,yaw});atlasDemo.draw();atlasDemo.renderer.getContext().finish()}""",row)
  page.screenshot(path=dest/(key+'.png'))
 capture('basin',[0,3,0,408,62,-.25])
 for n in a['nodes']:
  key=n['id']
  if key not in 'onsen mari scarlet hakugyoku hole lift garden palace reactor scarletGate'.split():continue
  x,y,z,r=n.get('anchor') or n['model']
  X,Y,Z=n['xyz']
  yaw=n.get('yaw',math.atan2(X-x,Z-z))
  if key=='onsen':yaw=-.66
  if key=='scarletGate':yaw=.56
  row=[x*.64+X*.36,y*.64+Y*.36,z*.64+Z*.36,max(r*3.2,1.99*math.hypot(X-x,Z-z)+.61*r,11),51 if key in ('onsen','garden','scarletGate') else 35,yaw+.31]
  if key=='hakugyoku':row[-2:]=[48,yaw-.36]
  if key in ('reactor','lift'):row[-2:]=[54,-.29]
  if key=='hole':row[-2:]=[42,yaw-.21]
  capture(key,row)
 b.close()
