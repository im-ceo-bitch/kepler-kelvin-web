from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os
root=Path(__file__).resolve().parents[1]; html=(root/'public/index.html').read_text(); results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width,height in [(320,740),(390,844),(768,1024),(1440,900)]:
  p=b.new_page(viewport={'width':width,'height':height}); errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html,wait_until='load'); p.wait_for_timeout(500)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  nav=p.locator('.site-nav'); initial=nav.bounding_box(); assert 57<=initial['height']<=59
  if width<1241:
   p.locator('summary.menu').click();p.wait_for_timeout(100);mid=nav.bounding_box()['height'];p.wait_for_timeout(400);end=nav.bounding_box()['height']; assert initial['height']<mid<end,(width,initial,mid,end)
   assert p.locator('.site-mobile').get_attribute('open') is not None
   assert abs(nav.bounding_box()['x']-initial['x'])<1 and abs(nav.bounding_box()['width']-initial['width'])<1
   if width==390:p.screenshot(path='/tmp/kw16/expanded.png')
   p.locator('summary.menu').click();p.wait_for_timeout(100);closing=nav.bounding_box()['height'];p.wait_for_timeout(400);assert initial['height']<closing<end,(width,closing,end);assert abs(nav.bounding_box()['height']-initial['height'])<1
   p.locator('summary.menu').click();p.wait_for_timeout(450);p.keyboard.press('Escape');p.wait_for_timeout(450);assert p.locator('.site-mobile').get_attribute('open') is None
   p.locator('summary.menu').click();p.wait_for_timeout(450);p.locator('#drawer a[href="#vault"]').click();p.wait_for_timeout(450);assert p.locator('.site-mobile').get_attribute('open') is None
  else: assert p.locator('.site-desktop').is_visible()
  if width in (390,1440):
   p.locator('.site-footer').scroll_into_view_if_needed();p.locator('.site-footer').screenshot(path=f'/tmp/kw16/footer-{width}.png')
  assert not errors,errors;results.append({'width':width,'navigation':'animated open and close' if width<1241 else 'desktop','overflow':'none','errors':errors});p.close()
 b.close()
(root/'tests/site-shell-results.json').write_text(json.dumps(results,indent=2)+'\n');print('Shell browser checks:',len(results))
