from pathlib import Path
from playwright.sync_api import sync_playwright
import json, os, re, base64, mimetypes
from urllib.parse import urlparse
root=Path(__file__).resolve().parents[1]; public=root/'public'; results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width,height in [(320,740),(390,844),(768,1024),(1440,900)]:
  for name in ['trust','privacy','disclosure']:
   page=b.new_page(viewport={'width':width,'height':height},reduced_motion='reduce'); errors=[]; remote=[]; requests=[]
   page.on('pageerror',lambda e:errors.append(str(e)))
   # Offline visual harness: top-level HTTP navigation is blocked by environment.
   source=(public/(name+'.html')).read_text()
   assert "connect-src 'none'" in source and "script-src 'none'" in source
   css=(public/'trust.css').read_text();logo=base64.b64encode((public/'kelvin-mark.png').read_bytes()).decode()
   source=source.replace("style-src 'self'", "style-src 'unsafe-inline'").replace("img-src 'self'", "img-src data:").replace('<link rel="stylesheet" href="/trust.css">','<style>'+css+'</style>').replace('src="/kelvin-mark.png"','src="data:image/png;base64,'+logo+'"')
   page.on('request',lambda req:remote.append(req.url) if req.url.startswith(('http:','https:')) else None)
   page.set_content(source,wait_until='load')
   assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,name)
   assert page.locator('h1').count()==1
   assert page.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()")=='#7948C5'
   assert page.locator('script,form,input,textarea').count()==0
   assert page.locator('meta[http-equiv="Content-Security-Policy"]').get_attribute('content').find("connect-src 'none'")>=0
   assert page.locator('.brand img').evaluate('(el)=>el.complete&&el.naturalWidth>0')
   if name=='trust':
    page.locator('.trust-detail summary').first.click();assert page.locator('.trust-detail').first.get_attribute('open') is not None
    page.locator('.trust-detail summary').first.click();assert page.locator('.trust-detail').first.get_attribute('open') is None
    assert page.locator('.trust-jumps a[href="#keys"]').count()==1 and page.locator('#keys').count()==1
    page.evaluate('window.scrollTo(0,0)')
    if width in (390,1440):page.screenshot(path=f'/mnt/data/kelvin-trust-{width}.png')
   assert not errors and not remote,(errors,remote)
   results.append({'page':name,'width':width,'overflow':'none','page_errors':errors,'external_requests':remote,'csp':'source verified; inline visual harness','local_assets':'loaded'})
   page.close()
 b.close()
(root/'tests/trust-results.json').write_text(json.dumps(results,indent=2)+'\n');print('Trust checks:',len(results))
