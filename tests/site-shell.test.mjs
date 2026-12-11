import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync,existsSync} from 'node:fs';
import {siteShell} from '../src/site-shell.mjs';
const pages=['index','security','tools','playground','trust','privacy','disclosure','account','security-center','status'];
const read=name=>readFileSync(new URL('../public/'+name+'.html',import.meta.url),'utf8');
test('all 10 pages share exactly one shell, details menu and footer',()=>{
 for(const p of pages){const html=read(p);assert.equal((html.match(/class="nav site-nav"/g)||[]).length,1,p);assert.equal((html.match(/class="footer site-footer"/g)||[]).length,1,p);assert.match(html,/<details class="site-mobile">[\s\S]*<nav id="drawer"/);assert.doesNotMatch(html,/__SITE_(HEADER|FOOTER)__/);}
});
test('all shell links resolve to actual documents and anchors',()=>{
 for(const p of pages){const html=read(p);const shell=[html.match(/<header class="nav site-nav">.*?<\/header>/s)[0],html.match(/<footer class="footer site-footer">.*?<\/footer>/s)[0]].join('');for(const [,href] of shell.matchAll(/href="([^"]+)"/g)){const [path,hash]=href.split('#');const file=path?(path==='/'?'index.html':path.slice(1)):p+'.html';assert.ok(existsSync(new URL('../public/'+file,import.meta.url)),`${p}: ${href}`);if(hash)assert.ok(readFileSync(new URL('../public/'+file,import.meta.url),'utf8').includes(`id="${hash}"`),`${p}: ${href}`);}}
});
test('no script added to static privacy and trust pages',()=>{for(const p of ['privacy','trust','disclosure']){const html=read(p);assert.match(html,/script-src 'none'/);assert.match(html,/connect-src 'none'/);assert.doesNotMatch(html,/<script\b/);}});
test('missing source placeholders fail the build',()=>{assert.throws(()=>siteShell('<main></main>',{logo:'/kelvin-mark.png'}));});
