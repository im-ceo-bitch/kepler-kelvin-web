from pathlib import Path
from playwright.sync_api import sync_playwright
import os,json,re
root=Path(__file__).resolve().parents[1]; results=[]
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width,height in [(320,740),(390,844),(768,1024),(1440,900)]:
  p=b.new_page(viewport={'width':width,'height':height},reduced_motion='reduce'); external=[]; errors=[]; mode=['found'];
  # Browser navigation is blocked in this environment. Inline the same generated assets
  # for an offline UI harness; cryptographic SHA-1 is independently tested in Node.
  html=(root/'public/tools.html').read_text();css=(root/'public/tools.css').read_text();core=(root/'public/tools-core.mjs').read_text().replace('export ','');ui=(root/'public/tools-ui.mjs').read_text().split('\n',1)[1];logo=__import__('base64').b64encode((root/'public/kelvin-mark.png').read_bytes()).decode()
  assert "connect-src https://api.pwnedpasswords.com" in html and "script-src 'self'" in html
  html=re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>','',html).replace('<link rel="stylesheet" href="/tools.css">','<style>'+css+'</style>').replace('src="/kelvin-mark.png"','src="data:image/png;base64,'+logo+'"').replace('<script type="module" src="/tools-ui.mjs"></script>','')
  p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(html)
  p.evaluate("""()=>{window.calls=[];window.mode='found';if(!crypto.subtle)Object.defineProperty(crypto,'subtle',{value:{digest:async(alg,bytes)=>{if(alg!=='SHA-1'||new TextDecoder().decode(bytes)!=='password')throw Error('unexpected test vector');return Uint8Array.from('5BAA61E4C9B93F3F0682250B6CF8331B7EE68FD8'.match(/../g),x=>parseInt(x,16)).buffer}}});window.fetch=async(url,opts)=>{window.calls.push({url,headers:opts.headers,body:opts.body||null});return {ok:window.mode!=='failure',text:async()=> '1E4C9B93F3F0682250B6CF8331B7EE68FD8:'+ (window.mode==='found'?42:0)+'\\r\\n'+'A'.repeat(35)+':0'};}}""")
  p.add_script_tag(content=core+'\n'+ui);p.wait_for_function("document.querySelector('#password-out').textContent!=='—'");assert len(p.locator('#password-out').inner_text())==24;assert len(p.locator('#phrase-out').inner_text().split('-'))==10
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
  p.locator('#upper').uncheck();p.locator('#digits').uncheck();p.locator('#symbols').uncheck();assert re.fullmatch('[a-z]{24}',p.locator('#password-out').inner_text());p.locator('#strength-input').fill('password12345');assert 'Слабый' in p.locator('#strength-label').inner_text();p.locator('#strength-clear').click();assert p.locator('#strength-input').input_value()==''
  assert p.evaluate("calls.length===0")
  for m in ['found','clear','failure']:
   p.evaluate('(m)=>window.mode=m',m);p.locator('#breach-input').fill('password');assert p.locator('#breach-run').is_disabled();p.locator('#consent').check();p.locator('#breach-run').click();p.wait_for_function("['found','clear','error'].includes(document.querySelector('#breach-result').dataset.state)");assert p.locator('#breach-result').get_attribute('data-state')==('error' if m=='failure' else m);assert p.locator('#breach-input').input_value()=='';assert not p.locator('#consent').is_checked()
  assert p.evaluate("calls.length===3&&calls.every(c=>c.url==='https://api.pwnedpasswords.com/range/5BAA6'&&c.headers['Add-Padding']==='true'&&c.body===null)");assert not errors,errors
  p.locator('.guide-check').first.check();assert p.locator('#guide-count').inner_text()=='1 / 5';assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  if width in (390,1440):
   p.locator('#upper').check();p.locator('#digits').check();p.locator('#symbols').check();p.locator('#breach-clear').click();p.locator('.guide-check').first.uncheck();p.evaluate('window.scrollTo(0,0)');p.screenshot(path=f'/mnt/data/kelvin-v13-tools-{width}.png')
  p.locator('#strength-input').fill('demo-secret');p.evaluate("window.dispatchEvent(new PageTransitionEvent('pagehide'))");assert p.locator('#strength-input').input_value()=='';assert p.locator('#password-out').inner_text()=='—';assert not re.search(r'localStorage|sessionStorage|indexedDB',ui+core);results.append({'width':width,'local_generation':'pass','strength':'pass','breach_found_clear_failure':'mock pass','request_only_prefix':'pass','pagehide_clear':'pass','no_storage_api':'static pass','harness':'offline inline; CSP static; SHA1 Node' ,'overflow':'none','errors':errors});p.close()
 b.close()
(root/'tests/tools-results.json').write_text(json.dumps(results,indent=2)+'\n');print(json.dumps(results,indent=2))
