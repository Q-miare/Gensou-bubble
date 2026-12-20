"""Pack all material, route data and licensed renderer into an offline HTML."""
import os,gzip,base64,subprocess,sys,json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tmp=root/'.work';src=root/'src'
def enc(path):return base64.b64encode(gzip.compress((root/'data'/path).read_bytes(),compresslevel=5,mtime=0)).decode()
def bundle(entry):
 dep=tmp/'node_modules'
 target=tmp/'bundle.js'
 cmd=[str(dep/'.bin'/('esbuild.cmd' if os.name=='nt' else 'esbuild')),str(entry),'--bundle','--target=es2021','--minify','--format=iife','--legal-comments=inline','--outfile='+str(target)]
 subprocess.run(cmd,env={**os.environ,'NODE_PATH':str(dep)},check=True)
 return target.read_text(encoding='utf8').replace('</script','<\\/script')
def pack(dest,head,script):
 licence=(tmp/'node_modules/three/LICENSE').read_text(encoding='utf8')
 html=head+'\n<!--\n'+licence+'\n-->\n<script type="application/octet-stream" id="atlas">'+enc('map.json')+'</script>\n<script type="application/octet-stream" id="piece">'+enc('Piece.glb')+'</script>\n<script type="application/octet-stream" id="world">'+enc('Gensokyo.glb')+'</script>\n<script>'+bundle(script)+'</script>\n</body></html>'
 dest.write_text(html,encoding='utf8')
 print(dest.name,round(dest.stat().st_size/1e6,1),'MB')
if __name__=='__main__':
 if 'draft' in sys.argv:
  (tmp/'draft.js').write_text("import {createScene} from '../src/scene.js';createScene(document.getElementById('map')).then(x=>{window.atlasDemo=x;x.draw()}).catch(e=>{window.failure=e.message; console.error(e)})")
  pack(tmp/'draft.html','<!DOCTYPE html><html lang="ja"><meta charset="utf-8"><style>body{margin:0}canvas{width:100vw;height:100vh;display:block}</style><body><canvas id="map"></canvas>',tmp/'draft.js')
 else:pack(root/'Gensokyo.html',(src/'index.html').read_text(encoding='utf8').replace('/*CSS*/',(src/'style.css').read_text(encoding='utf8')),src/'app.js')

