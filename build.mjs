import {readFile,writeFile,mkdir} from 'node:fs/promises';
const root=new URL('./',import.meta.url),get=p=>readFile(new URL(p,root),'utf8');const [html,css,js]=await Promise.all([get('src/index.html'),get('src/style.css'),get('src/engine.js')]);await mkdir(new URL('public/',root),{recursive:true});await writeFile(new URL('public/index.html',root),html.replace('/*__CSS__*/',()=>css).replace('/*__JS__*/',()=>js));console.log('Built public/index.html');

await writeFile(new URL('public/security.html',root),(await get('src/security.html')).replace('/*__CSS__*/',()=>css));
const {copyFile}=await import('node:fs/promises');
await writeFile(new URL('public/tools.html',root),await get('src/tools.html'));
await writeFile(new URL('public/tools.css',root),css+'\n'+await get('src/tools.css'));
for(const name of ['tools-core.mjs','tools-ui.mjs'])await copyFile(new URL('src/'+name,root),new URL('public/'+name,root));
const logo=html.match(/<img[^>]*alt="Kelvin"[^>]*src="data:image\/png;base64,([A-Za-z0-9+/=]+)"/);
if(!logo)throw new Error('Missing original Kelvin logo');
await writeFile(new URL('public/kelvin-mark.png',root),Buffer.from(logo[1],'base64'));

await writeFile(new URL('public/playground.css',root),css+'\n'+await get('src/playground.css'));
for(const name of ['playground.html','playground-core.mjs','playground-ui.mjs','playground-forma.html','forma-license.txt'])await copyFile(new URL('src/'+name,root),new URL('public/'+name,root));

await writeFile(new URL('public/trust.css',root),css+'\n'+await get('src/trust.css'));
for(const name of ['trust.html','privacy.html','disclosure.html','trust-status.json','vulnerability-report.txt'])await copyFile(new URL('src/'+name,root),new URL('public/'+name,root));

await writeFile(new URL('public/account.css',root),css+'\n'+await get('src/trust.css')+'\n'+await get('src/account.css'));
for(const name of ['account.html','security-center.html','status.html','account-core.mjs','account-ui.mjs','status-ui.mjs'])await copyFile(new URL('src/'+name,root),new URL('public/'+name,root));
