"""Capture the named evening perspectives from the actual local release."""
from shots import *
out=root/'preview'/'Evening';out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as pw:
 b=launch(pw);page=b.new_page(viewport={'width':1160,'height':720},locale='ja-JP',offline=True,reduced_motion='reduce')
 monitor(page);page.goto((root/'Gensokyo.html').as_uri()+'#journey')
 page.wait_for_selector('#tourTitle',timeout=60000)
 places=page.locator('#tourTitle option').all_inner_texts()
 assert len(places)==62
 for i,n in enumerate(places):
  if len(sys.argv)>1 and str(i+1) not in sys.argv:continue
  page.select_option('#tourTitle',str(i))
  page.evaluate("""()=>new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))""")
  assert page.locator('#tourTitle').input_value()==str(i)
  page.screenshot(path=out/('%02d_%s.png'%(i+1,n)))
 print('tour',len(places))
 b.close()
