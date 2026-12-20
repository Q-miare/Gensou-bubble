import sys,os
from playwright.sync_api import sync_playwright
from pathlib import Path
root=Path(__file__).resolve().parents[1]
tmp=root/'.work'
views=dict(
 world=(0,1,0,308,67,0),
 plaza=(0,1,0,43,52,.09),
 red=(-46,2,-22,51,41,-.32),
 shrines=(69,3,-4,48,42,-.4),
 hell=(-110,0,6,71,50,.2),
 top=(-36,6,-49,65,44,.21),
 sky=(36,11,-75,55,39,-.23),
 moon=(101,10,65,59,45,.31),
 forest=(9,3,-36,53,52,-.22),
 bamboo=(35,3,33,54,46,.16),
 temple=(-29,2,24,62,45,-.15),
 nether=(91,11,-73,56,43,.25),
 flower=(2,2,41,46,38,.16),
 doors=(7,6,71,52,43,.24),
 town=(0,1,0,28,34,.6),
)
def launch(pw):
 return pw.chromium.launch(channel='chrome',headless=True,args=['--no-first-run','--disable-background-timer-throttling','--enable-unsafe-swiftshader','--disable-dev-shm-usage'])
def monitor(page):
 page.on('pageerror',lambda m:print('JS ERROR',m,flush=True))
 page.on('console',lambda m:print(m.type,m.text[:1300],flush=True) if m.type in ['error','warning'] else None)
if __name__=='__main__':
 with sync_playwright() as pw:
  b=launch(pw)
  page=b.new_page(viewport={'width':int(os.getenv('W','1300')),'height':int(os.getenv('H','840'))})
  monitor(page);page.goto((tmp/'draft.html').as_uri())
  page.wait_for_function('window.atlasDemo || window.failure',timeout=60000)
  print(page.evaluate('window.failure || atlasDemo.renderer.info.render'),flush=True)
  for k in sys.argv[1:] or ['world','plaza']:
   row=views[k] if k in views else list(map(float,k.split(',')))
   page.evaluate('''([x,y,z,span,elev,yaw])=>{Object.assign(atlasDemo.params,{x,y,z,span,elev,yaw});atlasDemo.draw();atlasDemo.renderer.getContext().finish()}''',row)
   page.screenshot(path=tmp/(k+'.png'),timeout=45000)
   print(k,flush=True)
  b.close()
