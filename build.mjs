import {readFile,writeFile,mkdir} from 'node:fs/promises';
const root=new URL('./',import.meta.url),get=p=>readFile(new URL(p,root),'utf8');const [html,css,js]=await Promise.all([get('src/index.html'),get('src/style.css'),get('src/engine.js')]);await mkdir(new URL('public/',root),{recursive:true});await writeFile(new URL('public/index.html',root),html.replace('/*__CSS__*/',()=>css).replace('/*__JS__*/',()=>js));console.log('Built public/index.html');

await writeFile(new URL('public/security.html',root),(await get('src/security.html')).replace('/*__CSS__*/',()=>css));
