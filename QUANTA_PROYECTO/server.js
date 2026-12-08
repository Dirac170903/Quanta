#!/usr/bin/env node
'use strict';
/** Servidor QUANTA sin OAuth. PIN con scrypt, cookies HttpOnly, puntuación validada del lado del servidor. */
const http=require('node:http');
const fs=require('node:fs');
const path=require('node:path');
const crypto=require('node:crypto');

// Se admite archivo .env sin depender de servicios de configuración externos.
const envFile=path.join(__dirname,'.env');
if(fs.existsSync(envFile))for(const line of fs.readFileSync(envFile,'utf8').split(/\r?\n/)){
  const m=line.match(/^\s*([A-Z][A-Z0-9_]*)\s*=\s*(.*?)\s*$/);if(!m||process.env[m[1]]!==undefined)continue;
  process.env[m[1]]=m[2].replace(/^['"]|['"]$/g,'');
}
const PORT=Number(process.env.QUANTA_PORT||3000);
// 2026-12-10T03:00:00Z = 2026-12-10 00:00:00 UTC (fin del 9 de diciembre en Chile -03:00)
const END=Date.parse(process.env.QUANTA_TOURNAMENT_END||'2026-12-10T03:00:00Z');
const ADMIN_KEY=String(process.env.QUANTA_ADMIN_KEY||'');
const RESET_SCORES=String(process.env.QUANTA_RESET_SCORES||'').toLowerCase()==='true';
const DATA_DIR=path.resolve(__dirname,process.env.QUANTA_DATA_DIR||'private-data');
const DB_PATH=path.join(DATA_DIR,'accounts.json');
const cleanMath=s=>String(s||'')
  .replace(/\x0c(rac)/g,'\\f$1')
  .replace(/\x09(heta|imes|au|ext)/g,'\\t$1')
  .replace(/\x0d(ho|ight)/g,'\\r$1')
  .replace(/\\\\([a-zA-Z]+)/g,'\\$1');
const RAW_BANK=JSON.parse(fs.readFileSync(path.join(__dirname,'data','questions.json'),'utf8'));
const seenQuestions=new Set();
const BANK=(Array.isArray(RAW_BANK)?RAW_BANK:RAW_BANK.questions||[]).reduce((acc,q)=>{
  const question=cleanMath(String(q.question||'').replace(/\s*\([^)]*#\d+\)\s*$/,'').trim());
  const norm=question.toLocaleLowerCase('es').replace(/\s+/g,' ');
  if(!question||seenQuestions.has(norm))return acc;
  seenQuestions.add(norm);
  acc.push({
    ...q,
    id:acc.length+1,
    topic:String(q.topic||q.category||'General').replace(/\s*#\d+\s*$/,'').trim(),
    question,
    options:(q.options||[]).map(o=>cleanMath(o)),
    explanation:cleanMath(q.explanation||''),
    correct:q.correct!==undefined?q.correct:q.answerIndex
  });
  return acc;
},[]);
const BANKMAP=new Map(BANK.map(x=>[x.id,x]));
const QUESTION_COUNT=10;
const RESPONSE_MS=20000;
const DAY_ATTEMPTS=3;
const MAX_BODY=16000;
const publicHtml=path.join(__dirname,'public','index.html');
const userNameKey=n=>String(n||'').trim().toLocaleLowerCase('es');
const pinValid=n=>typeof n==='string'&&/^\d{4}$/.test(n);
const emailValid=s=>typeof s==='string'&&s.length<255&&/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(s);
const nameValid=s=>typeof s==='string'&&/^[\p{L}\p{N}_. -]{3,24}$/u.test(s.trim());
const randomToken=n=>crypto.randomBytes(n).toString('hex');
const hexHash=s=>crypto.createHash('sha256').update(s).digest('hex');
const scryptHash=(pin,salt)=>crypto.scryptSync(pin+(process.env.QUANTA_PIN_PEPPER||''),salt,64,{N:16384,r:8,p:1,maxmem:64*1024*1024}).toString('hex');
const pinMatches=(pin,user)=>{
  const got=Buffer.from(scryptHash(pin,user.salt),'hex'),expected=Buffer.from(user.pinHash,'hex');
  return expected.length===got.length&&crypto.timingSafeEqual(expected,got);
};
const localDay=()=>{
  const parts=new Intl.DateTimeFormat('en-GB',{timeZone:'America/Santiago',day:'2-digit',month:'2-digit',year:'numeric'}).formatToParts(new Date());
  const p=Object.fromEntries(parts.map(x=>[x.type,x.value]));return `${p.year}-${p.month}-${p.day}`;
};
fs.mkdirSync(DATA_DIR,{recursive:true,mode:0o700});
let db;
try{db=JSON.parse(fs.readFileSync(DB_PATH,'utf8'));}catch(e){if(e.code!=='ENOENT')throw e;db={version:1,users:{},sessions:{},recoveries:{}};}
if(db.version!==1||typeof db.users!=='object')throw Error('Estructura de datos incompatible.');
function save(){
  const tmp=DB_PATH+'.tmp';
  fs.writeFileSync(tmp,JSON.stringify(db),{encoding:'utf8',mode:0o600});fs.renameSync(tmp,DB_PATH);
}
if(RESET_SCORES){
  const today=localDay();
  for(const u of Object.values(db.users||{})){
    u.total=0;u.best=0;u.rounds=0;u.seen=[];u.active=null;delete u.lastResult;
    u.daily={date:today,used:0};
  }
  save();
  console.log('Puntajes reiniciados en todos los usuarios (cuentas y correos conservados).');
}
function respond(res,status,payload){
  res.writeHead(status,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});res.end(JSON.stringify(payload));
}
function error(res,status,message){respond(res,status,{error:message});}
function getCookie(req,name){const text=req.headers.cookie||'';const m=text.split(';').map(x=>x.trim()).find(x=>x.startsWith(name+'='));return m?decodeURIComponent(m.slice(name.length+1)):null;}
function setSession(req,res,user){
  const token=randomToken(32),hash=hexHash(token);
  db.sessions[hash]={userId:user.id,until:Date.now()+14*86400000};
  const secure=(req.socket.encrypted||req.headers['x-forwarded-proto']==='https')?'; Secure':'';
  res.setHeader('Set-Cookie',`quanta_session=${token}; Path=/; Max-Age=1209600; HttpOnly; SameSite=Strict${secure}`);
  save();
}
function clearSession(req,res){
  const token=getCookie(req,'quanta_session');if(token)delete db.sessions[hexHash(token)];
  const secure=(req.socket.encrypted||req.headers['x-forwarded-proto']==='https')?'; Secure':'';
  res.setHeader('Set-Cookie',`quanta_session=; Path=/; Max-Age=0; HttpOnly; SameSite=Strict${secure}`);save();
}
function logged(req){
  const token=getCookie(req,'quanta_session');if(!token)return null;
  const session=db.sessions[hexHash(token)];
  if(!session||session.until<Date.now())return null;
  return db.users[session.userId]||null;
}
function requireUser(req,res){const user=logged(req);if(!user)error(res,401,'Inicia sesión para participar.');return user;}
function rollover(u){if(!u.daily||u.daily.date!==localDay())u.daily={date:localDay(),used:0};}
function profile(u){rollover(u);return {name:u.name,total:u.total||0,best:u.best||0,seen:u.seen.length,remaining:BANK.length-u.seen.length,attempts:u.daily.used,rounds:u.rounds||0};}
function leaderboard(){return Object.values(db.users).sort((a,b)=>(b.total||0)-(a.total||0)||(b.best||0)-(a.best||0)).slice(0,10).map(u=>({name:u.name,total:u.total||0,best:u.best||0}));}
function questionPublic(q){return {id:q.id,question:q.question,options:q.options,topic:q.topic};}
function activePublic(u){
  if(!u.active)return null;
  const r=u.active,q=BANKMAP.get(r.ids[r.index]);if(!q)return null;
  return {index:r.index,score:r.score,number:r.ids.length,question:questionPublic(q),deadline:r.started+RESPONSE_MS};
}
function draw10(user){
  const seen=new Set(user.seen);
  const unseen=BANK.filter(q=>!seen.has(q.id));
  const pools=new Map();
  for(const q of shuffle(unseen)){
    if(!pools.has(q.topic))pools.set(q.topic,[]);pools.get(q.topic).push(q);
  }
  const cats=shuffle([...pools.keys()]),selection=[];
  while(selection.length<QUESTION_COUNT&&cats.length){
    for(const cat of [...cats]){
      if(selection.length>=QUESTION_COUNT)break;
      const stack=pools.get(cat);
      if(stack.length)selection.push(stack.pop());
      if(!stack.length)cats.splice(cats.indexOf(cat),1);
    }
  }
  return selection;
}
function shuffle(arr){for(let i=arr.length-1;i>0;i--){const r=crypto.randomInt(i+1);[arr[i],arr[r]]=[arr[r],arr[i]];}return arr;}
function finishRound(u){
  const r=u.active;if(!r)return null;
  const result={score:r.score,correct:r.correct,questions:r.ids.length};
  u.total=(u.total||0)+r.score;u.best=Math.max(u.best||0,r.score);u.rounds=(u.rounds||0)+1;
  u.lastResult=result;u.active=null;return result;
}
function syncStale(u){
  if(!u.active)return;
  if(Date.now()-u.active.started>120000){finishRound(u);save();}
}
const RATE=new Map();
function rate(ip,key,max,windowMs){
  const now=Date.now(),which=ip+'|'+key,old=RATE.get(which)||[];
  const hits=old.filter(n=>now-n<windowMs);
  if(hits.length>=max){RATE.set(which,hits);return false;}
  hits.push(now);RATE.set(which,hits);
  if(RATE.size>10000){for(const [k,v] of RATE)if(v[v.length-1]<now-3600000)RATE.delete(k);}
  return true;
}
async function bodyJson(req){return new Promise((resolve,reject)=>{
  let size=0,data='';
  req.on('data',chunk=>{size+=chunk.length;if(size>MAX_BODY){reject(Error('El envío supera el tamaño permitido.'));req.destroy();return;}data+=chunk.toString('utf8');});
  req.on('end',()=>{try{resolve(data?JSON.parse(data):{});}catch{reject(Error('JSON inválido.'));}});
  req.on('error',reject);
});}
const smtpEnabled=Boolean(process.env.QUANTA_SMTP_HOST&&process.env.QUANTA_SMTP_USER&&process.env.QUANTA_SMTP_PASS&&process.env.QUANTA_SMTP_FROM);
let mailer=null;
if(smtpEnabled){try{mailer=require('nodemailer').createTransport({host:process.env.QUANTA_SMTP_HOST,port:Number(process.env.QUANTA_SMTP_PORT||587),secure:String(process.env.QUANTA_SMTP_PORT)==='465',auth:{user:process.env.QUANTA_SMTP_USER,pass:process.env.QUANTA_SMTP_PASS}});}catch(e){throw Error('Instala dependencias con npm install para habilitar SMTP: '+e.message);}}
async function sendRecovery(to,name,code){
  if(!mailer)throw Error('La recuperación por correo no está configurada en este servidor.');
  await mailer.sendMail({from:process.env.QUANTA_SMTP_FROM,to,subject:'QUANTA — Código para restablecer tu PIN',text:`Hola, ${name}.\n\nTu código de recuperación QUANTA es: ${code}\n\nVálido por 10 minutos. Si no solicitaste este cambio, ignora este correo.\n\nNunca compartas este código.`});
}
function verifyOrigin(req){
  const origin=req.headers.origin;
  if(!origin)return true;
  try{const url=new URL(origin);return url.host===req.headers.host&&['http:','https:'].includes(url.protocol);}catch{return false;}
}
async function route(req,res){
  const url=new URL(req.url,'http://localhost');
  const p=url.pathname,method=req.method;
  if(p==='/'&&method==='GET'){
    res.writeHead(200,{'Content-Type':'text/html; charset=utf-8','Cache-Control':'no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer'});
    return fs.createReadStream(publicHtml).pipe(res);
  }
  if(p==='/favicon.ico'){res.writeHead(204);return res.end();}
  if(!p.startsWith('/api/'))return error(res,404,'No encontrado.');
  if(method==='POST'&&!verifyOrigin(req))return error(res,403,'Origen no autorizado.');
  const ip=req.socket.remoteAddress||'unknown';
  if(p==='/api/admin/export'&&method==='GET'){
    const key=url.searchParams.get('key')||'';
    if(!ADMIN_KEY||key!==ADMIN_KEY)return error(res,404,'No encontrado.');
    const users=Object.values(db.users||{}).map(u=>{
      rollover(u);
      return {name:u.name,email:u.email,total:u.total||0,best:u.best||0,rounds:u.rounds||0,attemptsToday:u.daily.used};
    }).sort((a,b)=>(b.total||0)-(a.total||0));
    return respond(res,200,{count:users.length,exportedAt:new Date().toISOString(),users});
  }
  if(p==='/api/health'&&method==='GET')return respond(res,200,{mode:'server',mailEnabled:smtpEnabled,questionCount:BANK.length,endsAt:new Date(END).toISOString()});
  if(p==='/api/me'&&method==='GET'){const u=logged(req);if(u){syncStale(u);return respond(res,200,{profile:profile(u)});}return respond(res,200,{profile:null});}
  if(p==='/api/ranking'&&method==='GET')return respond(res,200,{ranking:leaderboard()});
  if(!['POST','GET'].includes(method))return error(res,405,'Método no permitido.');
  let body={};if(method==='POST'){try{body=await bodyJson(req);}catch(e){return error(res,400,e.message);}}
  if(p==='/api/register'&&method==='POST'){
    if(!rate(ip,'register',12,3600000))return error(res,429,'Demasiados registros desde esta conexión.');
    const name=String(body.name||'').trim(),pin=body.pin,email=String(body.email||'').trim().toLowerCase();
    if(!nameValid(name)||!pinValid(pin)||!emailValid(email))return error(res,400,'Indica un nombre válido, PIN de 4 números y correo válido.');
    if(Object.values(db.users).some(u=>userNameKey(u.name)===userNameKey(name)))return error(res,409,'El nombre ya está en uso.');
    // La cuenta no se vincula a servicios ajenos; el email solo sirve para recuperación por SMTP.
    const uid=randomToken(16),salt=randomToken(16);
    const user={id:uid,name,email,salt,pinHash:scryptHash(pin,salt),total:0,best:0,seen:[],rounds:0,daily:{date:localDay(),used:0},active:null};
    db.users[uid]=user;setSession(req,res,user);
    return respond(res,201,{profile:profile(user)});
  }
  if(p==='/api/login'&&method==='POST'){
    const name=userNameKey(body.name),pin=body.pin;
    if(!rate(ip,'login',35,900000)||!rate(ip,'login:'+name,8,900000))return error(res,429,'Demasiados intentos. Vuelve a intentarlo en 15 minutos.');
    const u=Object.values(db.users).find(x=>userNameKey(x.name)===name);
    if(!u||!pinValid(pin)||!pinMatches(pin,u))return error(res,401,'Nombre o clave incorrectos.');
    syncStale(u);setSession(req,res,u);return respond(res,200,{profile:profile(u)});
  }
  if(p==='/api/logout'&&method==='POST'){clearSession(req,res);return respond(res,200,{ok:true});}
  if(p==='/api/recovery/request'&&method==='POST'){
    if(!mailer)return error(res,503,'La recuperación por correo requiere configurar el servidor SMTP.');
    if(!rate(ip,'recover',5,900000))return error(res,429,'Se alcanzó el límite de solicitudes. Inténtalo más tarde.');
    const name=userNameKey(body.name),email=String(body.email||'').trim().toLowerCase();
    const u=Object.values(db.users).find(x=>userNameKey(x.name)===name&&x.email===email);
    if(u){
      const code=String(crypto.randomInt(100000,1000000));const salt=randomToken(12);
      db.recoveries[u.id]={hash:hexHash(salt+code),salt,expires:Date.now()+10*60000,fails:0};save();
      try{await sendRecovery(u.email,u.name,code);}catch(e){console.error('SMTP:',e.message);return error(res,503,'No fue posible enviar el correo. Comprueba la configuración SMTP.');}
    }
    return respond(res,200,{message:'Si los datos corresponden a una cuenta, recibirás un código en tu correo.'});
  }
  if(p==='/api/recovery/confirm'&&method==='POST'){
    if(!rate(ip,'recover-confirm',12,900000))return error(res,429,'Demasiados intentos.');
    const name=userNameKey(body.name),code=String(body.code||''),newPin=body.newPin;
    const u=Object.values(db.users).find(x=>userNameKey(x.name)===name),entry=u&&db.recoveries[u.id];
    if(!pinValid(newPin)||!/^\d{6}$/.test(code)||!entry||entry.expires<Date.now()||entry.fails>=5)return error(res,400,'El código no es válido o ha caducado.');
    entry.fails++;
    const actual=Buffer.from(hexHash(entry.salt+code),'hex'),expected=Buffer.from(entry.hash,'hex');
    if(!crypto.timingSafeEqual(actual,expected)){save();return error(res,400,'El código no es válido o ha caducado.');}
    u.pinHash=scryptHash(newPin,u.salt);delete db.recoveries[u.id];
    for(const [s,sid] of Object.entries(db.sessions))if(sid.userId===u.id)delete db.sessions[s];
    save();return respond(res,200,{ok:true});
  }
  if(p==='/api/tournament/status'&&method==='GET'){
    const u=requireUser(req,res);if(!u)return;
    syncStale(u);return respond(res,200,{profile:profile(u),active:activePublic(u)});
  }
  if(p==='/api/tournament/start'&&method==='POST'){
    const u=requireUser(req,res);if(!u)return;
    syncStale(u);rollover(u);
    if(Date.now()>END)return error(res,403,'El torneo ya finalizó.');
    if(u.active)return error(res,409,'Ya tienes una ronda activa.');
    if(u.daily.used>=DAY_ATTEMPTS)return error(res,403,'Ya utilizaste tus tres intentos de hoy.');
    const pick=draw10(u);if(pick.length!==QUESTION_COUNT)return error(res,409,'No quedan 10 preguntas inéditas para tu perfil.');
    u.seen.push(...pick.map(q=>q.id));u.daily.used++;
    u.active={ids:pick.map(q=>q.id),index:0,score:0,correct:0,started:Date.now()};
    save();return respond(res,200,{profile:profile(u),active:activePublic(u)});
  }
  if(p==='/api/tournament/answer'&&method==='POST'){
    const u=requireUser(req,res);if(!u)return;
    const r=u.active;if(!r)return error(res,409,'No hay una ronda activa.');
    const q=BANKMAP.get(r.ids[r.index]);if(body.id!==q.id)return error(res,409,'Pregunta fuera de secuencia.');
    const choice=Number(body.choice);
    if(!Number.isInteger(choice)||choice< -1||choice>3)return error(res,400,'Alternativa no válida.');
    const msLeft=r.started+RESPONSE_MS-Date.now();
    const valid=choice===q.correct&&msLeft>0;
    const earned=valid?100+10*Math.max(0,Math.min(20,Math.ceil(msLeft/1000))):0;
    if(valid){r.score+=earned;r.correct++;}
    const feedback={correct:valid,correctIndex:q.correct,explanation:q.explanation,earned};
    r.index++;
    if(r.index===r.ids.length){const final=finishRound(u);save();return respond(res,200,{finished:true,feedback,final,profile:profile(u)});}
    r.started=Date.now()+2200;save();return respond(res,200,{finished:false,feedback,active:activePublic(u),profile:profile(u)});
  }
  return error(res,404,'Ruta API no encontrada.');
}
const server=http.createServer((req,res)=>{
  Promise.resolve(route(req,res)).catch(e=>{console.error(e);if(!res.headersSent)error(res,500,'Error interno del servidor.');else res.end();});
});
server.listen(PORT,process.env.QUANTA_HOST||'0.0.0.0',()=>{
  console.log(`QUANTA activo: http://0.0.0.0:${PORT}`);
  console.log(`Preguntas: ${BANK.length} · SMTP: ${smtpEnabled?'configurado':'no configurado'} · cierre: ${new Date(END).toISOString()}`);
  console.log('No publiques esta aplicación sin HTTPS, copias de seguridad y una revisión de seguridad.');
});
