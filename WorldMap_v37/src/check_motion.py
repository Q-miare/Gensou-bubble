"""Exercise the same app with deterministic frame times in a temporary test bundle."""
from shots import *
from pack import pack,src
import json
js=(src/'app.js').read_text(encoding='utf8').replace("from './","from '../src/")
tests="""
 window.testWalk=async()=>{
  const checks=[]
  for(const n of nodes.filter(n=>n.gate)){
   const [a,b]=n.gate.nodes.map(k=>id.get(k))
   enterWalk(a)
   chooseNumber(1)
   chooseStep(b)
   if(!travel)throw Error('Missing transition '+n.id)
   const {start,duration}=travel
   const q=view.piece.position
   let closest=Infinity
   for(let j=0;j<=20;j++){
    cancelAnimationFrame(frame)
    draw(start+j*duration/20)
    closest=Math.min(closest,Math.hypot(q.x-n.gate.center[0],q.z-n.gate.center[2]))
   }
   if(closest>.21||q.distanceTo(new view.T.Vector3(...pose(b)))>.001)throw Error(n.id+' '+closest)
   if(new view.T.Vector3(0,1,0).applyQuaternion(view.piece.quaternion).distanceTo(new view.T.Vector3(...nodes[b].normal))>.0001)throw Error('tilt '+n.id)
   checks.push([n.id,closest])
   exitWalk()
  }
  enterTour(0)
  for(let j=0;j<36;j++){
   p.x=399*Math.cos(j);p.z=399*Math.sin(j);p.yaw=j;p.span=120
   restrain();view.update()
   const {x,z}=view.camera.position
   if(!nodes.some(n=>Math.hypot(x-n.xyz[0],z-n.xyz[2])<=23.001))throw Error('lens beyond mountains')
  }
  return {arches:checks,boundaryChecks:36}
 }
"""
js=js.replace(' const init=location.hash',tests+' const init=location.hash')
(tmp/'testwalk.js').write_text(js,encoding='utf8')
dest=tmp/'testwalk.html'
pack(dest,(src/'index.html').read_text(encoding='utf8').replace('/*CSS*/',(src/'style.css').read_text(encoding='utf8')),tmp/'testwalk.js')
with sync_playwright() as pw:
 browser=launch(pw)
 page=browser.new_page(viewport={'width':720,'height':500},offline=True,reduced_motion='no-preference')
 monitor(page);page.goto(dest.as_uri())
 page.wait_for_function("!!window.testWalk",timeout=60000)
 result=page.evaluate('testWalk()')
 assert len(result['arches'])==8
 print(result)
 (tmp/'motion-check.json').write_text(json.dumps(result))
 browser.close()
