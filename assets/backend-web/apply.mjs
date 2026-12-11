// Run in the native backend repo: node /path/to/apply.mjs /path/to/backend/src/index.mjs
import {readFileSync,writeFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
const target=process.argv[2];if(!target)throw Error('Pass the path to backend/src/index.mjs');
let src=readFileSync(target,'utf8');const digest=createHash('sha256').update(src).digest('hex');
if(digest!=='64c9a89c5ba1b0945ead478c69cf20dadf10856a5be53a6892a7cf6fe2ad0acf')throw Error('Backend source mismatch; review and merge manually. No file changed.');
const inc=readFileSync(new URL('./web-routes.inc',import.meta.url),'utf8');
const anchor='export default {async fetch(req,env){try{const url=new URL(req.url),p=url.pathname,m=req.method;';
if(src.split(anchor).length!==2)throw Error('Worker entry point mismatch');
src=src.replace(anchor,()=>inc+'\n'+anchor+"\n if(p.startsWith(WEB_PREFIX))return await webRoutes(req,env);");
const guard="let row=await read();if(!row)fail(401,'SESSION_EXPIRED');";
// Only change native auth, not web auth or other matching sites.
const authStart=src.indexOf('async function auth(req,env)');const authEnd=src.indexOf('async function listSessions',authStart);const auth=src.slice(authStart,authEnd);
if(auth.split(guard).length!==2)throw Error('Native auth guard mismatch');
src=src.slice(0,authStart)+auth.replace(guard,"let row=await read();if(!row||row.method==='web_google')fail(401,'SESSION_EXPIRED');")+src.slice(authEnd);
writeFileSync(target,src);console.log('Adapter applied. Review diff; test and deploy separately.');
