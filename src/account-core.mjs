export const API='https://api.kelvin.ac/v1/web/';
const allowed=new Set(['capabilities','me','sessions','sessions/revoke','logout','google/start','status']);
export async function request(path,{method='GET',body,signal,fetcher=fetch}={}){
 if(!allowed.has(path)||!['GET','POST'].includes(method))throw Error('Invalid route');
 const r=await fetcher(API+path,{method,credentials:path==='status'||path==='capabilities'?'omit':'include',cache:'no-store',redirect:'error',referrerPolicy:'no-referrer',signal,...(method==='POST'?{headers:{'Content-Type':'application/json'},body:JSON.stringify(body??{})}:{})});
 if(!r.ok){const e=Error('HTTP '+r.status);e.status=r.status;throw e;}
 return r.json();
}
export function providerURL(value){const u=new URL(value);if(u.origin!=='https://accounts.google.com'||u.pathname!=='/o/oauth2/v2/auth'||u.username||u.password||u.searchParams.get('redirect_uri')!==API+'google/callback'||u.searchParams.get('code_challenge_method')!=='S256')throw Error('Unexpected provider URL');return u.href;}
const uuid=/^[a-f0-9]{8}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{4}-[a-f0-9]{12}$/i;
export function profile(v){if(!v||!uuid.test(v.id)||!['google','apple','spyder'].includes(v.provider)||!(v.email===null||typeof v.email==='string'&&v.email.length<=320))throw Error('Invalid account');return {id:v.id,email:v.email,provider:v.provider};}
export function sessions(v){if(!Array.isArray(v?.sessions)||v.sessions.length>100)throw Error('Invalid sessions');const seen=new Set();let current=0;const list=v.sessions.map(s=>{if(!s||typeof s.id!=='string'||!(uuid.test(s.id)||/^[a-f0-9]{32}$/.test(s.id))||seen.has(s.id)||typeof s.current!=='boolean'||typeof s.method!=='string'||!Number.isSafeInteger(s.issued_at)||s.issued_at<0||!Number.isSafeInteger(s.expires)||s.expires<=s.issued_at)throw Error('Invalid session');seen.add(s.id);current+=Number(s.current);return {id:s.id,method:s.method,issued_at:s.issued_at,expires:s.expires,current:s.current};});if(current!==1)throw Error('Missing current session');return list;}
export function statusModel(v){if(v?.version!==1||typeof v.checkedAt!=='string'||!Number.isFinite(Date.parse(v.checkedAt))||Math.abs(Date.now()-Date.parse(v.checkedAt))>300000)throw Error('Invalid or stale status');const pick=(key,values)=>values.includes(v[key])?v[key]:'unknown';return {checkedAt:v.checkedAt,identity:pick('identity',['operational','unknown']),google:pick('google',['configured','unconfigured']),apple:'unverified',sync:'unknown',intelligence:'unknown',notifications:'unknown'};}
