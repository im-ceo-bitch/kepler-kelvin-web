import {readFile,writeFile,mkdir,copyFile} from 'node:fs/promises';
import {siteShell} from './src/site-shell.mjs';
const root=new URL('./',import.meta.url),get=p=>readFile(new URL(p,root),'utf8');
const [css,chrome,js,logo]=await Promise.all([get('src/style.css'),get('src/site-shell.css'),get('src/engine.js'),readFile(new URL('src/kelvin-mark.png',root))]);
await mkdir(new URL('public/',root),{recursive:true});
const embedded='data:image/png;base64,'+logo.toString('base64');
await writeFile(new URL('public/kelvin-mark.png',root),logo);
for(const name of ['index','security']){
 const html=siteShell(await get('src/'+name+'.html'),{logo:embedded,home:name==='index'});
 await writeFile(new URL('public/'+name+'.html',root),html.replace('/*__CSS__*/',()=>css+'\n'+chrome).replace('/*__JS__*/',()=>js));
}
const styles={tools:['tools'],playground:['playground'],trust:['trust'],account:['trust','account']};
for(const [name,parts] of Object.entries(styles)){
 const local=await Promise.all(parts.map(p=>get('src/'+p+'.css')));
 await writeFile(new URL('public/'+name+'.css',root),[css,...local,chrome].join('\n'));
}
for(const name of ['tools','playground','trust','privacy','disclosure','account','security-center','status']){
 const html=siteShell(await get('src/'+name+'.html'),{logo:'/kelvin-mark.png'});
 await writeFile(new URL('public/'+name+'.html',root),html);
}
for(const name of ['tools-core.mjs','tools-ui.mjs','playground-core.mjs','playground-ui.mjs','playground-forma.html','forma-license.txt','trust-status.json','vulnerability-report.txt','account-core.mjs','account-ui.mjs','status-ui.mjs'])await copyFile(new URL('src/'+name,root),new URL('public/'+name,root));
console.log('Built Kelvin Web 1.6: 10 public pages');
