"""Exercise the packed local file without network access."""
from shots import *
import json
out=root/'preview'
out.mkdir(exist_ok=True)
with sync_playwright() as pw:
 b=launch(pw)
 errors=[];report={}
 for w,h,label in [(1536,960,'PC'),(390,844,'Mobile'),(844,390,'Landscape')]:
  page=b.new_page(viewport=dict(width=w,height=h),locale='ja-JP',reduced_motion='reduce',offline=True)
  page.on('pageerror',lambda error:errors.append(error.stack))
  page.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  page.set_default_timeout(12000)
  page.goto((root/'Gensokyo.html').as_uri(),timeout=60000)
  monitor(page);page.wait_for_selector('#browse',timeout=60000)
  def shot(name):
   page.evaluate('''()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve(true))))''')
   page.screenshot(path=(out if label=='PC' else tmp)/(name+('' if label=='PC' else label)+'.png'))
  def click(k):page.locator('#'+k).click()
  def txt(k):return page.locator('#'+k).inner_text()
  def find(k):
   click('browse');page.fill('#query',k);page.locator('#entries button').first.click()
  shot('Village_UI')
  click('all');shot('Board')
  click('browse');assert txt('count')=='265 件',txt('count')
  click('filter [value=hubs]');assert txt('count')=='13 件'
  click('filter [value=all]');page.fill('#query','大図書館');click('entries button')
  assert txt('place')=='紅魔館大図書館',txt('place')
  assert '23 マス' in txt('planTitle') and page.locator('#source').get_attribute('href').startswith('https://thwiki.cc/')
  shot('Library')
  click('plan');click('showPlace');assert txt('place')=='紅魔館大図書館'
  page.select_option('#inside','0');assert txt('place')=='紅魔館'
  click('plan');shot('Route');click('follow');click('numbers [value="6"]');click('advance');click('accept')
  click('numbers [value="3"]');click('reach');page.locator('#landingList option').nth(1).wait_for(state='attached');page.select_option('#landingList',index=1);click('accept');click('exitWalk')
  find('蚕食鯢呑亭');assert '看板' in txt('note')
  click('exitCard');find('輝針城天守閣');assert txt('place')=='輝針城天守閣'
  click('journey');shot('Evening');click('nextScene')
  assert page.locator('#tourTitle option').count()==62
  page.select_option('#tourTitle',label='索道前商店町')
  assert '33 ／ 62' in txt('tourNo')
  page.select_option('#tourTitle',label='菫子の時代')
  assert '60 ／ 62' in txt('tourNo')
  page.select_option('#tourTitle',label='外輪の峰々')
  click('nextScene');assert page.locator('#tourTitle').input_value()=='0'
  click('finishTour')
  click('help');click('exitGuide')
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  assert not errors,errors
  report[label]=[w,h]
  print(label,'OK',flush=True)
  page.close()
 b.close()
(tmp/'ui-check.json').write_text(json.dumps({'offlineViews':report,'errors':errors}))
