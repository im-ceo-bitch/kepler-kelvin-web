from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os
root=Path(__file__).resolve().parents[1]; results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width,height in [(320,740),(390,844),(768,1024),(1440,900)]:
  page=b.new_page(viewport={'width':width,'height':height},reduced_motion='reduce');errors=[];external=[]; requests=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  # Offline harness: direct navigation is blocked by the execution environment.
  # Embed the exact generated assets; production CSP remains intact on disk.
  import base64, re, html
  source=(root/'public/playground.html').read_text();assert "connect-src 'none'" in source and 'sandbox="allow-scripts"' in source
  css=(root/'public/playground.css').read_text();core=(root/'public/playground-core.mjs').read_text().replace('export ','');ui=(root/'public/playground-ui.mjs').read_text().split('\n',1)[1]
  source=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>','',source).replace('<link rel="stylesheet" href="/playground.css">','<style>'+css+'</style>').replace('src="/kelvin-mark.png"','src="data:image/png;base64,'+base64.b64encode((root/'public/kelvin-mark.png').read_bytes()).decode()+'"').replace('src="/playground-forma.html"','srcdoc="'+html.escape((root/'public/playground-forma.html').read_text(),quote=True)+'"').replace('<script type="module" src="/playground-ui.mjs"></script>','')
  page.on('request',lambda r:external.append(r.url) if r.url.startswith(('http:','https:')) else None)
  page.set_content(source,wait_until='load');page.add_script_tag(content="(()=>{"+core+"\n"+ui+"})()")
  page.wait_for_function("document.querySelector('#dialog').textContent.includes('Здравствуйте')")
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()")=='#7948C5'
  assert page.locator('#records .play-record').count()==1
  child=page.frame_locator('#play-forma');child.locator('svg').wait_for();
  for sid in ['find','save','memory','reminder','document']:
   page.locator(f'[data-scenario="{sid}"]').click();page.wait_for_function("!document.querySelector('#dialog').textContent.includes('Подготавливаю')")
   assert page.locator('#payload').text_content().startswith('{')
   if sid=='find': assert page.locator('#confirm-area').is_hidden();continue
   before=page.locator('#records .play-record').count();assert page.locator('#confirm-area').is_visible();page.locator('#cancel').click();assert page.locator('#records .play-record').count()==before
   page.locator(f'[data-scenario="{sid}"]').click();page.locator('#confirm').click();assert page.locator('#records .play-record').count()==before+1
   page.locator(f'[data-scenario="{sid}"]').click();page.wait_for_function("!document.querySelector('#dialog').textContent.includes('Подготавливаю')");assert page.locator('#confirm-area').is_hidden()
  assert page.locator('#records .play-record').count()==5
  assert child.locator('svg').get_attribute('data-state')=='wink'
  assert child.locator('svg').get_attribute('data-animating')=='false'
  assert page.evaluate('document.querySelectorAll("input,textarea,[contenteditable]").length')==0
  assert not re.search(r'\b(?:localStorage|sessionStorage|indexedDB|fetch)\b',ui)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  if width in (390,1440):
   page.evaluate('window.scrollTo(0,0)');page.screenshot(path=f'/mnt/data/kelvin-playground-{width}.png',full_page=True)
  page.locator('#reset').click();assert page.locator('#records .play-record').count()==1;assert page.locator('#payload').text_content()=='—'
  page.set_content(source,wait_until="load");page.add_script_tag(content="(()=>{"+core+"\n"+ui+"})()");assert page.locator("#records .play-record").count()==1
  assert not external,external;assert not errors,errors
  results.append({'width':width,'scenarios':5,'confirmation_cancel_reset':'pass','forma':'pass','storage':'no storage APIs in UI','external_requests':len(external),'overflow':'none','page_errors':errors});page.close()
 b.close()
(root/'tests/playground-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
