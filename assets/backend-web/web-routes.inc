// Kelvin Web adapter. No access to vault, snapshot, model or device secrets.
const WEB_ORIGIN='https://kelvin.ac', WEB_PREFIX='/v1/web/', WEB_CALLBACK=origin+WEB_PREFIX+'google/callback';
const WEB_COOKIE='__Host-kelvin_web', FLOW_COOKIE='__Host-kelvin_flow';
const cookie=(req,name)=>{const matches=(req.headers.get('Cookie')||'').split(';').map(x=>x.trim()).filter(x=>x.startsWith(name+'='));return matches.length===1?matches[0].slice(name.length+1):''};
const cookieHeader=(name,value,age,sameSite='Strict')=>`${name}=${value}; Path=/; Max-Age=${age}; Secure; HttpOnly; SameSite=${sameSite}`;
function webResponse(data,status=200,headers={}){return Response.json(data,{status,headers:{'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer', 'Access-Control-Allow-Origin':WEB_ORIGIN,'Access-Control-Allow-Credentials':'true','Vary':'Origin',...headers}})}
function webRedirect(location,cookies=[]){const headers=new Headers({'Location':location,'Cache-Control':'no-store','Referrer-Policy':'no-referrer'});for(const c of cookies)headers.append('Set-Cookie',c);return new Response(null,{status:303,headers})}
async function webAuth(req,env){const token=cookie(req,WEB_COOKIE);if(!digest32(token))fail(401,'SIGN_IN_REQUIRED');const digest=await hash(token);const row=await stmt(env,"SELECT u.id,u.email,u.provider,m.method,m.issued_at FROM kelvin_identity_sessions s JOIN kelvin_identity_users u ON u.id=s.user_id JOIN kelvin_session_security m ON m.digest=s.digest WHERE s.digest=? AND s.expires>? AND m.method='web_google'",digest,now()).first();if(!row)fail(401,'SESSION_EXPIRED');return {u:{id:row.id,email:row.email,provider:row.provider},digest,issued:row.issued_at}}
async function webIssue(env,u){const token=random(),digest=await hash(token),issued=now();await env.DB.batch([stmt(env,'INSERT INTO kelvin_identity_sessions(digest,user_id,expires) VALUES(?,?,?)',digest,u.id,issued+86400),stmt(env,"INSERT INTO kelvin_session_security(digest,public_id,method,issued_at) VALUES(?,?,?,?)",digest,crypto.randomUUID(),'web_google',issued)]);return token}
async function webRoutes(req,env){const url=new URL(req.url),path=url.pathname.slice(WEB_PREFIX.length),method=req.method;
 // The redirect callback is the sole cross-site exception; state is bound to a short-lived HttpOnly browser cookie and consumed atomically.
 if(path==='google/callback'&&method==='GET'){
  const clear=cookieHeader(FLOW_COOKIE,'',0,'Lax');const failure=()=>webRedirect(WEB_ORIGIN+'/account.html?result=failed',[clear]);
  try{const state=url.searchParams.get('state'),code=url.searchParams.get('code'),verifier=cookie(req,FLOW_COOKIE);if(!digest32(state)||!digest32(verifier)||!str(code,4096)||!env.GOOGLE_CLIENT_ID||!env.GOOGLE_CLIENT_SECRET)return failure();const c=await findChallenge(env,state,'web_google');if(!c||c.verifier_hash!==await hash(verifier)||!await take(env,state,'web_google'))return failure();
   const response=await providerFetch('GOOGLE_TOKEN',{method:'POST',headers:{'Content-Type':'application/x-www-form-urlencoded','Accept':'application/json'},body:new URLSearchParams({code,client_id:env.GOOGLE_CLIENT_ID,client_secret:env.GOOGLE_CLIENT_SECRET,redirect_uri:WEB_CALLBACK,grant_type:'authorization_code',code_verifier:verifier})});if(!response.ok)return failure();const claims=await verifyJWT((await response.json()).id_token,'google',env,c.nonce);const u=await user(env,'google',claims);const old=cookie(req,WEB_COOKIE);if(digest32(old))await stmt(env,"DELETE FROM kelvin_identity_sessions WHERE digest=? AND digest IN (SELECT digest FROM kelvin_session_security WHERE method='web_google')",await hash(old)).run();const token=await webIssue(env,u);return webRedirect(WEB_ORIGIN+'/account.html?result=ok',[clear,cookieHeader(WEB_COOKIE,token,86400)]);
  }catch{return failure()}
 }
 if(req.headers.get('Origin')!==WEB_ORIGIN)return new Response(null,{status:403,headers:{'Cache-Control':'no-store'}});
 if(method==='OPTIONS')return new Response(null,{status:204,headers:{'Access-Control-Allow-Origin':WEB_ORIGIN,'Access-Control-Allow-Credentials':'true','Access-Control-Allow-Methods':'GET, POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Access-Control-Max-Age':'300','Vary':'Origin','Cache-Control':'no-store'}});
 try{
  if(path==='status'&&method==='GET'){
   let database=false,configuration=false;try{await stmt(env,'SELECT id FROM kelvin_identity_users LIMIT 1').first();database=true;await dataKey(env);configuration=true}catch{}
   return webResponse({version:1,identity:database&&configuration?'operational':'unknown',google:!!(env.GOOGLE_CLIENT_ID&&env.GOOGLE_CLIENT_SECRET)?'configured':'unconfigured',apple:'unverified',sync:'unknown',intelligence:'unknown',notifications:'unknown',checkedAt:new Date().toISOString()});
  }
  if(path==='capabilities'&&method==='GET')return webResponse({version:1,google:!!(env.GOOGLE_CLIENT_ID&&env.GOOGLE_CLIENT_SECRET),apple:false});
  if(path==='google/start'&&method==='POST'){
   const b=await body(req,1024);if(!keys(b,[])||Object.keys(b).length)fail(400,'INVALID_REQUEST');if(!env.GOOGLE_CLIENT_ID||!env.GOOGLE_CLIENT_SECRET)fail(503,'GOOGLE_NOT_CONFIGURED');
   const verifier=random(),c=await challenge(env,'web_google',await hash(verifier));const u=new URL('https://accounts.google.com/o/oauth2/v2/auth');u.search=new URLSearchParams({client_id:env.GOOGLE_CLIENT_ID,redirect_uri:WEB_CALLBACK,response_type:'code',scope:'openid email profile',state:c.id,nonce:c.nonce,code_challenge:await hash(verifier),code_challenge_method:'S256',prompt:'select_account'});return webResponse({url:u.toString()},200,{'Set-Cookie':cookieHeader(FLOW_COOKIE,verifier,600,'Lax')});
  }
  // Only this allowlist can reach authentication and D1. No vault or snapshots.
  if(!((method==='GET'&&(path==='me'||path==='sessions'))||(method==='POST'&&(path==='sessions/revoke'||path==='logout'))))return webResponse({error:'NOT_FOUND'},404);
  const {u,digest}=await webAuth(req,env);
  if(path==='me')return webResponse(u);
  if(path==='sessions'){const r=await listSessions(env,u,digest);const value=await r.json();return webResponse({sessions:value.sessions.map(({id,method,issued_at,expires,current})=>({id,method,issued_at,expires,current}))});}
  if(path==='sessions/revoke'){const r=await revokeSession(req,env,u,digest);return webResponse(await r.json(),r.status);}
  if(path==='logout'){const b=await body(req,1024);if(!keys(b,[])||Object.keys(b).length)fail(400,'INVALID_REQUEST');await stmt(env,'DELETE FROM kelvin_identity_sessions WHERE digest=?',digest).run();return webResponse({ok:true},200,{'Set-Cookie':cookieHeader(WEB_COOKIE,'',0)});}
 }catch(e){return webResponse({error:e instanceof Failure?e.message:'INTERNAL_ERROR'},e instanceof Failure?e.status:500)}
}
