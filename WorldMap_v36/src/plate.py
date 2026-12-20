"""Typeset a north-up map, preserving all actual stops, routes and points of interest."""
import json,sys
from shots import root,tmp,launch,monitor,sync_playwright
from pack import pack,src
from plateproof import verify
def render(quick=False):
 head="""<!DOCTYPE html><html lang="ja"><head><meta charset="utf-8"><title>幻想郷大絵図</title>
 <style>body{margin:0}canvas{position:absolute;inset:0;width:100%;height:100%;display:block}</style></head>
 <body><canvas id="map"></canvas><canvas id="ink"></canvas>"""
 (root/'preview').mkdir(exist_ok=True)
 pack(tmp/'plate.html',head,src/'plate.js')
 width=1800 if quick else 7200
 height=width*7//10
 dest=root/'preview'/('Overview.png' if quick else 'Atlas.png')
 with sync_playwright() as pw:
  browser=launch(pw)
  page=browser.new_page(viewport=dict(width=width,height=height),device_scale_factor=1,locale='ja-JP')
  monitor(page)
  page.goto((tmp/'plate.html').as_uri(),timeout=60000)
  page.wait_for_function('window.plateResult || window.plateError',timeout=100000)
  data=page.evaluate('window.plateResult || window.plateError')
  if isinstance(data,str):raise ValueError(data)
  atlas=json.loads((root/'data/map.json').read_text(encoding='utf8'))
  expected_labels=sum(1 for i,n in enumerate(atlas['nodes']) if n.get('cite') or i==0)
  assert data['labels']==expected_labels and not data['issueCount'] and data['triangles']==atlas['geometry']['triangles']+2,(data['labels'],expected_labels,data.get('triangles'))
  print('labels',data['labels'],'triangles',data['triangles'],'longest leaders',[(s[1],s[-2]) for s in sorted(data['rows'],key=lambda a:-a[-2])[:8]],flush=True)
  (tmp/'plate-validation.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
  page.screenshot(path=dest,timeout=115000)
  proof=verify(dest,atlas,data['rows'])
  print(dest.name,dest.stat().st_size,'bytes, verified',proof['tile_locations_verified'],'stops',flush=True)
  browser.close()
if __name__=='__main__':
 render('--quick' in sys.argv)
