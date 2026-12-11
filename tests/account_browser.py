from pathlib import Path
from playwright.sync_api import sync_playwright
import json,os,base64,re
root=Path(__file__).resolve().parents[1];public=root/'public';results=[]
css=(public/'account.css').read_text();logo=base64.b64encode((public/'kelvin-mark.png').read_bytes()).decode();core=(public/'account-core.mjs').read_text().replace('export ','')
mock='''window.testState={auth:true,other:true,fail:false,requests:[]};window.fetch=async (u,o)=>{const s=window.testState;const p=new URL(u).pathname.replace('/v1/web/','');s.requests.push(p);const id='b1913815-6761-43a5-b81e-a205217d685e',other='a1913815-6761-43a5-b81e-a205217d685e';const r=(v,status=200)=>({ok:status===200,status,json:async()=>v});if(s.fail)return r({},503);if(p==='capabilities')return r({version:1,google:true,apple:false});if(p==='status'){if(o.credentials!=='omit')throw Error('status credentials');return r({version:1,checkedAt:new Date().toISOString(),identity:'operational',google:'configured'})}if(!s.auth)return r({},401);if(p==='me')return r({id,email:'example@example.test',provider:'google'});if(p==='sessions')return r({sessions:[{id,method:'web_google',issued_at:1796990000,expires:1797076400,current:true},...(s.other?[{id:other,method:'apple',issued_at:1796990000,expires:1797076400,current:false}]:[])]});if(p==='sessions/revoke'){if(JSON.parse(o.body).id!==other)throw Error('wrong id');s.other=false;return r({ok:true})}if(p==='logout'){s.auth=false;return r({ok:true})}throw Error('unknown route')};'''
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox'])
 for width in [320,390,768,1440]:
  for name in ['account','security-center','status']:
   p=b.new_page(viewport={'width':width,'height':900},reduced_motion='reduce');errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
   html=(public/(name+'.html')).read_text().replace("style-src 'self'","style-src 'unsafe-inline'").replace("img-src 'self'","img-src data:").replace('<link rel="stylesheet" href="/account.css">','<style>'+css+'</style>').replace('src="/kelvin-mark.png"','src="data:image/png;base64,'+logo+'"');html=re.sub(r'<script type="module" src="/[^"]+"></script>','',html)
   p.set_content(html);p.evaluate('()=>{'+mock+'}');ui=(public/('status-ui.mjs' if name=='status' else 'account-ui.mjs')).read_text();ui=re.sub(r'^import[^\n]+\n','',ui,count=1);p.evaluate('()=>{'+core+'\n'+ui+'\n}')
   if name=='account':
    p.locator('#signed-in').wait_for();assert p.locator('#profile-email').inner_text()=='example@example.test';assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.locator('#logout').click();p.locator('#signed-out').wait_for();p.wait_for_function("!document.querySelector('#google').disabled");assert p.locator('#profile-email').inner_text()==''
   elif name=='security-center':
    p.locator('#signed-in').wait_for();assert p.locator('#session-list .account-row').count()==2;p.get_by_role('button',name='Отозвать',exact=True).click();p.locator('#cancel-revoke').click();assert p.evaluate('testState.other');p.get_by_role('button',name='Отозвать',exact=True).click();p.locator('#confirm-revoke').click();p.wait_for_function("document.querySelectorAll('#session-list .account-row').length===1");assert not p.evaluate('testState.other');assert p.evaluate('document.documentElement.scrollWidth<=innerWidth');p.locator('#logout').click();p.locator('#signed-out').wait_for();assert not p.evaluate('testState.auth')
   else:
    p.locator('#check-status').click();p.wait_for_function("document.querySelector('#state-identity').textContent==='Проверка пройдена'");p.evaluate('testState.fail=true');p.locator('#check-status').click();p.wait_for_function("document.querySelector('#state-identity').textContent==='Нет данных'")
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(width,name);assert p.evaluate("getComputedStyle(document.documentElement).getPropertyValue('--accent').trim()")=='#7948C5';assert not errors,errors
   assert set(p.evaluate('testState.requests'))<=set(['me','sessions','sessions/revoke','logout','capabilities','status']);results.append({'page':name,'width':width,'result':'pass','network':'offline mocked API, inlined CSS/JS harness; production CSP not exercised'});p.close()
 b.close()
(root/'tests/account-results.json').write_text(json.dumps(results,indent=2)+'\n');print('Account browser checks:',len(results))
