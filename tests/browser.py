from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
root=Path(__file__).resolve().parents[1]; html=(root/'public/index.html').read_text(); results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width,height in [(320,740),(390,844),(768,1024),(1440,900)]:
  page=b.new_page(viewport={'width':width,'height':height},device_scale_factor=1,reduced_motion='reduce'); errors=[]; remote=[]
  page.on('pageerror',lambda e:errors.append(str(e)));page.on('request',lambda req:remote.append(req.url) if req.url.startswith(('https:','http:')) else None)
  page.set_content(html,wait_until='load');assert page.locator('#launch').count()==0
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
  assert page.evaluate("typeof document.querySelector('#forma').contentWindow.kelvinFormaUpdate==='function'")
  page.wait_for_function("typeof document.querySelector('#lab-forma').contentWindow.kelvinFormaUpdate==='function'")
  if width<=1100:
   page.locator('.menu').click();assert page.locator('#drawer').is_visible();page.locator('#drawer a[href="#vault"]').click();assert not page.locator('#drawer').is_visible()
  for i in range(3):
   page.locator(f'[data-example="{i}"]').click();page.wait_for_selector('.credential');assert page.locator(f'[data-example="{i}"]').get_attribute('aria-pressed')=='true';assert page.locator('.mask').inner_text()=='••••'
  page.locator('[data-pose="thinking"]').click();assert page.locator('#lab-label').inner_text()=='Размышление';page.locator('[data-color="#7948C5"]').click();assert page.evaluate("getComputedStyle(document.querySelector('.lab')).getPropertyValue('--lab-accent').trim()")=='#7948C5';assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()")=='#7948C5'
  page.locator('#flow-run').click();page.wait_for_function("document.querySelector('#flow-result').textContent.includes('Секрет не передан')");assert page.locator('a[href="/security.html"]').count()>0
  page.locator('.faq summary').first.click();assert page.locator('.faq details').first.get_attribute('open') is not None
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),width
  assert not remote,remote;assert not errors,errors
  if width in (390,1440):
   page.locator('[data-color="#3067EF"]').click();page.evaluate('window.scrollTo({top:0,behavior:"instant"})');page.screenshot(path=f'/mnt/data/kelvin-web-v13-{width}.png')
  results.append({'width':width,'height':height,'reduced_motion':'pass','demo':'3/3','forma_bridge':'pass','palette':'pass','faq':'pass','overflow':'none','remote_requests':len(remote),'errors':errors});page.close()
 p=b.new_page(viewport={'width':390,'height':844});p.set_content(html,wait_until='load');p.wait_for_timeout(1500);assert p.locator('#launch').count()==0;p.locator('[data-example="0"]').click();p.wait_for_selector('.credential');results.append({'normal_motion_splash_and_demo':'pass'});p.set_content((root/'public/security.html').read_text());assert p.evaluate('document.documentElement.scrollWidth <= innerWidth');assert p.locator('.data-list > div').count()==6;results.append({'security_page':'pass'});b.close()
(root/'tests/results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
