/* QUANTA Challenge — perfil local o servidor propio, sin proveedores OAuth. */
(() => {
'use strict';
const $ = id => document.getElementById(id);
const END = new Date('2026-12-06T02:59:59Z').getTime(); // 05-dic-2026 23:59:59 Chile.
const DBKEY = 'quanta_profiles_v3';
const LOCAL_QUESTION_BANK = window.QUANTA_LOCAL_BANK || [];
const ROUND_SIZE = 10, MAX_ATTEMPTS = 3, SECONDS = 15;
let online = false, mailEnabled = false, user = null, localKey = null;
let current = null, answering = false, tick = null, feedbackTimeout = null, modeReady = false;
const state = { db: null, tab: 'sim', authTab: 'login' };
const enc = new TextEncoder();
const today = () => {
  const parts = new Intl.DateTimeFormat('en-GB', {timeZone:'America/Santiago',day:'2-digit',month:'2-digit',year:'numeric'}).formatToParts(new Date());
  const p = Object.fromEntries(parts.map(x=>[x.type,x.value]));
  return `${p.year}-${p.month}-${p.day}`;
};
const setText = (id, value) => { const node=$(id); if(node) node.textContent=String(value); };
const show = (id, yes) => $(id).classList.toggle('hidden', !yes);
function status(msg, danger=false) { setText('toast',msg); $('toast').className = 'text-xs min-h-5 mt-2 '+(danger?'text-orange-400':'text-cyan-300'); }
function authError(msg, ok=false) { setText('authError',msg); $('authError').className='text-xs min-h-5 '+(ok?'text-cyan-400':'text-orange-400'); }
function rand(size) { const out = new Uint8Array(size); crypto.getRandomValues(out); return Array.from(out, x=>x.toString(16).padStart(2,'0')).join(''); }
function randomInt(n){const a=new Uint32Array(1);crypto.getRandomValues(a);return a[0]%n;}
function shuffle(a) { for(let i=a.length-1;i>0;i--){let j=randomInt(i+1);[a[i],a[j]]=[a[j],a[i]];}return a; }
async function derive(secret,salt) {
  const key=await crypto.subtle.importKey('raw',enc.encode(secret),'PBKDF2',false,['deriveBits']);
  const hash=await crypto.subtle.deriveBits({name:'PBKDF2',hash:'SHA-256',iterations:160000,salt:enc.encode(salt)},key,256);
  return Array.from(new Uint8Array(hash), x=>x.toString(16).padStart(2,'0')).join('');
}
function loadDb(){try{const val=JSON.parse(localStorage.getItem(DBKEY)); if(val&&val.version===3&&val.users)return val;}catch{}return {version:3,users:{},session:null};}
function saveDb(){try{localStorage.setItem(DBKEY,JSON.stringify(state.db));return true;}catch(e){status('El navegador impide guardar datos. Revisa permisos o almacenamiento.',true);return false;}}
function keyName(name){return String(name||'').trim().toLocaleLowerCase('es');}
function goodUsername(n){return /^[\p{L}\p{N}_. -]{3,24}$/u.test(n.trim());}
function goodPin(pin){return /^\d{4}$/.test(pin);}
function goodMail(mail){return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(mail)&&mail.length<=254;}
function localProfile(){return (localKey&&state.db.users[localKey])||null;}
function localStatus(){
  const p=localProfile();if(!p)return {profile:null,active:null};
  if(!p.daily||p.daily.date!==today())p.daily={date:today(),used:0};
  return {profile:{name:p.name,total:p.total||0,best:p.best||0,seen:(p.seen||[]).length,attempts:p.daily.used,rounds:p.rounds||0,remaining:Math.max(0,1000-(p.seen||[]).length)},active:p.active||null};
}
function listRanking(){
  const players=Object.values(state.db.users).map(p=>({name:p.name,total:p.total||0,best:p.best||0}));
  return players.sort((a,b)=>b.total-a.total||b.best-a.best).slice(0,10);
}
async function api(path,method='GET',body){
  const res=await fetch('/api'+path,{method,credentials:'same-origin',headers: body?{'Content-Type':'application/json'}:{},body:body?JSON.stringify(body):undefined,cache:'no-store'});
  let payload={};try{payload=await res.json();}catch{}
  if(!res.ok)throw Error(payload.error||`Error HTTP ${res.status}`);
  return payload;
}
function chooseTen(bank,seen){
  const left=bank.filter(q=>!seen.has(q.id));
  const groups = new Map();
  shuffle(left);
  for(const q of left) {if(!groups.has(q.topic))groups.set(q.topic,[]);groups.get(q.topic).push(q);}
  const topics=shuffle(Array.from(groups.keys()));let result=[];
  while(result.length<ROUND_SIZE && topics.length){
    for(const topic of [...topics]){
      if(result.length===ROUND_SIZE)break;
      const arr=groups.get(topic);if(arr&&arr.length)result.push(arr.pop());
      if(!arr||!arr.length)topics.splice(topics.indexOf(topic),1);
    }
  }
  return result;
}
function localPublicQuestion(){
  const p=localProfile();if(!p||!p.active)return null;
  const q=LOCAL_QUESTION_BANK.find(x=>x.id===p.active.ids[p.active.index]);
  return q?{id:q.id,question:q.question,options:q.options,topic:q.topic}:null;
}
function localAdvanceExpired(){
  const p=localProfile();if(!p?.active)return;
  const r=p.active;
  if(Date.now()-r.started>120000){localFinish();return;}
  // La pregunta vencida sigue en pantalla; el tiempo límite se aplica al responder.
}
function localFinish(){
  const p=localProfile(),r=p?.active;if(!r)return;
  p.total=(p.total||0)+r.score;p.best=Math.max(p.best||0,r.score);p.rounds=(p.rounds||0)+1;
  p.lastResult={score:r.score,correct:r.correct,questions:r.ids.length};p.active=null;saveDb();
}
async function register(data){
  const name=data.name.trim(), mail=data.email.trim().toLowerCase();
  if(!goodUsername(name))throw Error('El nombre debe tener entre 3 y 24 caracteres (letras, números, espacios, guion o punto).');
  if(!goodPin(data.pin))throw Error('La clave debe contener exactamente 4 números.');
  if(!goodMail(mail))throw Error('Introduce un correo electrónico válido.');
  if(online)return api('/register','POST',{name,email:mail,pin:data.pin});
  const key=keyName(name);
  if(state.db.users[key])throw Error('Ese nombre ya existe en este navegador.');
  const salt=rand(12),recovery=rand(12).toUpperCase();
  state.db.users[key]={name,email:mail,salt,pinHash:await derive(data.pin,salt),recoveryHash:await derive(recovery,salt),total:0,best:0,seen:[],daily:{date:today(),used:0},rounds:0,active:null};
  state.db.session=key;localKey=key;saveDb();
  return {recovery,profile:localStatus().profile};
}
async function login(data){
  if(online)return api('/login','POST',{name:data.name,pin:data.pin});
  const key=keyName(data.name),p=state.db.users[key];
  if(!p)throw Error('Nombre o clave incorrectos.');
  if(p.blockUntil&&Date.now()<p.blockUntil)throw Error('Demasiados intentos. Intenta nuevamente más tarde.');
  const hash=await derive(data.pin,p.salt);
  if(hash!==p.pinHash){p.fails=(p.fails||0)+1;if(p.fails>=5){p.blockUntil=Date.now()+15*60000;p.fails=0;}saveDb();throw Error('Nombre o clave incorrectos.');}
  p.fails=0;p.blockUntil=0;state.db.session=key;localKey=key;saveDb();return {profile:localStatus().profile};
}
async function logout(){
  if(online){await api('/logout','POST',{});}else{state.db.session=null;saveDb();localKey=null;}
  user=null;current=null;setAccountUI();await refreshStatus();
}
function openAuth(tab='login'){
  state.authTab=tab;for(const b of document.querySelectorAll('[data-auth-tab]')){
    b.className='px-3 py-2 rounded-lg text-xs font-mono '+(b.dataset.authTab===tab?'bg-purple-600 text-white':'bg-slate-800 text-slate-300');
  }
  ['login','register','recover'].forEach(t=>show('form-'+t,t===tab));
  if(!online){setText('recoveryHint','Modo local: el correo se guarda como referencia, pero no se pueden enviar mensajes. Para recuperar la clave necesitas el código de respaldo que se muestra al crear la cuenta.');}
  else if(!mailEnabled)setText('recoveryHint','El servidor todavía no tiene el envío SMTP habilitado. Contacta al administrador para configurar la recuperación por correo.');
  else setText('recoveryHint','Te enviaremos un código temporal al correo asociado a tu cuenta. No se utiliza Google ni otra cuenta externa para iniciar sesión.');
  authError('');show('authModal',true);
}
function closeAuth(){show('authModal',false);}
function setAccountUI(){
  const signed=!!user;
  setText('accountButton',signed?`👤 ${user.name}`:'Crear cuenta / Iniciar sesión');
  show('logoutButton',signed);
  show('btnBackup',signed&&!online);
  show('quizGate',!signed);
  show('quizLogged',signed);
  setText('modeBadge',online?'Cuenta privada · servidor':'Cuenta local · este navegador');
  setText('dataPrivacy',online?'Los puntajes se almacenan en el servidor QUANTA; el correo no aparece en el ranking.':'Los puntajes se conservan únicamente en este navegador. Exporta un respaldo para no perderlos.');
}
function formatNum(x){return Number(x||0).toLocaleString('es-CL');}
function updateProfile(p){
  user=p;
  if(p){
    setText('playerName',p.name);
    setText('totalScore',formatNum(p.total));setText('bestScore',formatNum(p.best));
    setText('attemptCount',`${p.attempts}/${MAX_ATTEMPTS}`);
    setText('seenCount',`${p.seen}/1.000`);
    $('seenBar').style.width=`${Math.min(100,100*(p.seen||0)/1000)}%`;
    setText('remainingCount',p.remaining??(1000-(p.seen||0)));
  }
  setAccountUI();
}
function renderRanking(players){
  const area=$('rankingList');area.replaceChildren();
  if(!players||!players.length){const p=document.createElement('p');p.className='text-slate-500 text-xs py-4';p.textContent='Todavía no hay participantes con cuenta.';area.append(p);return;}
  players.forEach((u,i)=>{
    const row=document.createElement('div');row.className='flex items-center justify-between gap-3 p-3 rounded-xl bg-slate-900/60 border border-slate-800';
    const left=document.createElement('span');left.className='text-slate-200 truncate text-xs';
    left.textContent=`${i+1}. ${u.name}`;
    const right=document.createElement('strong');right.className='text-cyan-300 font-mono text-xs whitespace-nowrap';right.textContent=`${formatNum(u.total)} pts`;
    row.append(left,right);area.append(row);
  });
}
async function refreshRanking(){
  try{renderRanking(online?(await api('/ranking')).ranking:listRanking());}
  catch(e){status('No se pudo cargar el ranking: '+e.message,true);}
}
function displayGate(text){
  show('questionPanel',false);show('roundResult',false);show('startPanel',true);
  setText('startNote',text);
  $('startButton').disabled=Date.now()>END||!user||(user.attempts>=MAX_ATTEMPTS)||(user.remaining<ROUND_SIZE);
  $('startButton').textContent=user?.remaining<ROUND_SIZE?'Banco agotado':user?.attempts>=MAX_ATTEMPTS?'Intentos diarios agotados':'Comenzar ronda de 10 preguntas';
}
async function refreshStatus(){
  if(!user){displayGate('Inicia sesión o crea una cuenta para acumular puntaje.');await refreshRanking();return;}
  try{
    if(online){
      const res=await api('/tournament/status');updateProfile(res.profile);current=res.active||null;
    }else{localAdvanceExpired();const st=localStatus();updateProfile(st.profile);current=st.active?{index:st.active.index,score:st.active.score,question:localPublicQuestion(),deadline:st.active.started+SECONDS*1000,number:st.active.ids.length}:null;saveDb();}
    if(current){renderQuestion(current);}else{
      const label=user.attempts>=MAX_ATTEMPTS?'Ya utilizaste los tres intentos de hoy. Vuelve mañana.':
        user.remaining<ROUND_SIZE?'Ya completaste las 1.000 preguntas de esta edición. No se repetirán.':
        'Cada ronda contiene 10 preguntas inéditas para tu cuenta, con 15 segundos por respuesta.';
      displayGate(label);
    }
    await refreshRanking();
  }catch(e){status(e.message,true);}
}
async function startRound(){
  if(!user||Date.now()>END)return;
  try{
    $('startButton').disabled=true;
    if(online){const res=await api('/tournament/start','POST',{});updateProfile(res.profile);current=res.active;}
    else{
      const p=localProfile();if(p.daily.date!==today())p.daily={date:today(),used:0};
      if(p.active)throw Error('Ya hay una ronda en curso.');
      if(p.daily.used>=MAX_ATTEMPTS)throw Error('Has agotado tus tres intentos de hoy.');
      const chosen=chooseTen(LOCAL_QUESTION_BANK,new Set(p.seen));
      if(chosen.length<ROUND_SIZE)throw Error('No quedan 10 preguntas nuevas. Banco completado.');
      p.seen.push(...chosen.map(x=>x.id));p.daily.used+=1;
      p.active={ids:chosen.map(x=>x.id),index:0,score:0,correct:0,started:Date.now()};
      saveDb();updateProfile(localStatus().profile);
      current={index:0,score:0,question:localPublicQuestion(),deadline:p.active.started+SECONDS*1000,number:ROUND_SIZE};
    }
    renderQuestion(current);
  }catch(e){status(e.message,true);if(user)displayGate(e.message);}
}
function renderQuestion(round){
  if(!round?.question){displayGate('No hay ninguna pregunta activa.');return;}
  clearTimeout(feedbackTimeout);clearInterval(tick);answering=false;
  show('startPanel',false);show('roundResult',false);show('questionPanel',true);show('feedbackBox',false);
  setText('qCount',`${round.index+1}/${round.number||ROUND_SIZE}`);
  setText('currentScore',formatNum(round.score));setText('qTopic',round.question.topic);
  setText('questionText',round.question.question);
  const area=$('optionsContainer');area.replaceChildren();
  round.question.options.forEach((opt,i)=>{
    const btn=document.createElement('button');btn.type='button';btn.textContent=`${'ABCD'[i]}.  ${opt}`;
    btn.className='option-btn w-full text-left p-3.5 rounded-xl bg-slate-900/75 border border-slate-700 hover:border-cyan-400 text-sm text-slate-200 transition focus:outline-none focus:ring-2 focus:ring-cyan-500';
    btn.onclick=()=>answer(i);
    area.append(btn);
  });
  function count(){const ms=Math.max(0,round.deadline-Date.now());setText('timerBadge',`${(ms/1000).toFixed(1)} s`);$('timerBadge').classList.toggle('text-orange-400',ms<=5000);if(ms<=0){clearInterval(tick);if(!answering)answer(-1);}}
  count();tick=setInterval(count,100);
}
async function answer(choice){
  if(answering||!current)return;
  answering=true;clearInterval(tick);
  const buttons=[...document.querySelectorAll('.option-btn')];buttons.forEach(b=>b.disabled=true);
  try{
    let response;
    if(online){response=await api('/tournament/answer','POST',{id:current.question.id,choice});updateProfile(response.profile);}
    else{
      const p=localProfile(),r=p?.active;
      if(!r)throw Error('La ronda ya no está activa.');
      const q=LOCAL_QUESTION_BANK.find(q=>q.id===r.ids[r.index]);
      const secondsLeft=Math.max(0,Math.ceil((r.started+SECONDS*1000-Date.now())/1000));
      const valid=choice===q.correct&&secondsLeft>0;
      if(valid){r.score+=100+10*secondsLeft;r.correct+=1;}
      const fb={correct:valid,correctIndex:q.correct,explanation:q.explanation,earned:valid?100+10*secondsLeft:0};
      r.index+=1;
      if(r.index>=r.ids.length){const final={score:r.score,correct:r.correct,questions:r.ids.length};localFinish();response={feedback:fb,finished:true,final,profile:localStatus().profile};}
      else{r.started=Date.now();saveDb();response={feedback:fb,finished:false,active:{index:r.index,score:r.score,number:r.ids.length,question:localPublicQuestion(),deadline:r.started+SECONDS*1000},profile:localStatus().profile};}
      updateProfile(response.profile);
    }
    const fb=response.feedback;
    if(choice>=0 && buttons[choice])buttons[choice].classList.add(fb.correct?'!border-emerald-400':'!border-red-400');
    if(buttons[fb.correctIndex])buttons[fb.correctIndex].classList.add('!border-emerald-400','!bg-emerald-500/15');
    show('feedbackBox',true);setText('feedbackLabel',fb.correct?`Correcto · +${fb.earned} puntos`:(choice===-1?'Tiempo agotado':'Respuesta incorrecta'));
    setText('feedbackReason',fb.explanation);
    feedbackTimeout=setTimeout(async()=>{
      if(response.finished){showResult(response.final);await refreshRanking();}
      else{current=response.active;renderQuestion(current);}
    },2200);
  }catch(e){answering=false;status(e.message,true);await refreshStatus();}
}
function showResult(final){
  current=null;show('questionPanel',false);show('startPanel',false);show('roundResult',true);
  setText('resultScore',`${formatNum(final.score)} puntos`);
  setText('resultDetails',`${final.correct} respuestas correctas de ${final.questions}. Tu puntaje se ha incorporado al total acumulado.`);
  setText('resultTotal',formatNum(user?.total));
  $('nextRoundButton').disabled=user?.attempts>=MAX_ATTEMPTS||user?.remaining<ROUND_SIZE||Date.now()>END;
  $('nextRoundButton').textContent=user?.attempts>=MAX_ATTEMPTS?'Vuelve mañana':'Nueva ronda';
}
function startCountdown(){
  const paint=()=>{
    const diff=END-Date.now();
    if(diff<=0){setText('countdown','Torneo finalizado');if($('startButton'))$('startButton').disabled=true;return;}
    const d=Math.floor(diff/86400000),h=Math.floor(diff/3600000)%24,m=Math.floor(diff/60000)%60,s=Math.floor(diff/1000)%60;
    setText('countdown',`${d}d ${h}h ${m}m ${s}s`);
  };
  paint();setInterval(paint,1000);
}
function switchTab(target){
  state.tab=target;show('simSection',target==='sim');show('educationalSection',target==='sim');show('quizSection',target==='quiz');
  for(const [id,tab] of [['tabSimBtn','sim'],['tabQuizBtn','quiz']]){
    $(id).className='px-3 py-2 rounded-lg font-mono text-xs font-semibold transition '+(target===tab?'bg-gradient-to-r from-orange-500 via-purple-600 to-cyan-500 text-white':'text-slate-400 hover:text-white');
  }
  if(target==='sim')window.dispatchEvent(new Event('resize'));
  else refreshStatus();
}
function downloadBackup(){
  const p=localProfile();if(!p)return;
  const blob=new Blob([JSON.stringify({format:'quanta-backup-v3',user:p},null,2)],{type:'application/json'});
  const url=URL.createObjectURL(blob),a=document.createElement('a');a.href=url;a.download=`QUANTA_respaldo_${keyName(p.name).replaceAll(' ','_')}.json`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1500);
}
async function importBackup(file){
  try{
    const parsed=JSON.parse(await file.text());
    if(parsed.format!=='quanta-backup-v3'||!parsed.user?.name||!parsed.user?.pinHash||!Array.isArray(parsed.user.seen)||parsed.user.seen.length>1000||!parsed.user.salt)throw Error('Archivo de respaldo no válido.');
    const key=keyName(parsed.user.name);
    if(state.db.users[key]&&!confirm(`Ya existe ${parsed.user.name}. ¿Reemplazar la información local de esta cuenta con el respaldo?`))return;
    const allowed=new Set(LOCAL_QUESTION_BANK.map(q=>q.id));parsed.user.seen=[...new Set(parsed.user.seen.filter(x=>allowed.has(x)))];
    // Rondas antiguas podrían referir IDs fuera del banco actual; se descartan.
    parsed.user.active=null;state.db.users[key]=parsed.user;state.db.session=null;saveDb();
    status('Respaldo importado. Ahora inicia sesión con tu nombre y PIN.');openAuth('login');
  }catch(e){status(e.message,true);}
}
async function boot(){
  state.db=loadDb();
  try{const ctrl=new AbortController();const timeout=setTimeout(()=>ctrl.abort(),1100);
    const res=await fetch('/api/health',{signal:ctrl.signal,cache:'no-store'});clearTimeout(timeout);
    if(res.ok){const h=await res.json();online=h.mode==='server';mailEnabled=!!h.mailEnabled;}
  }catch{}
  if(!online && LOCAL_QUESTION_BANK.length!==1000){
    setText('systemNotice','Esta versión está preparada para conectarse al servidor QUANTA. Para abrir sin servidor utiliza QUANTA_Standalone.html.');show('systemNotice',true);
  }
  if(online){
    try{const response=await api('/me');if(response.profile)user=response.profile;}catch{}
  }else{
    localKey=state.db.session;
    if(localKey&&!localProfile()){localKey=null;state.db.session=null;saveDb();}
    if(localKey){localAdvanceExpired();user=localStatus().profile;}
  }
  setAccountUI();if(user)updateProfile(user);
  await refreshStatus();startCountdown();
  $('tabSimBtn').onclick=()=>switchTab('sim');$('tabQuizBtn').onclick=()=>switchTab('quiz');
  $('accountButton').onclick=()=>openAuth(user?'login':'login');
  $('logoutButton').onclick=async()=>{try{await logout();}catch(e){status(e.message,true);}};
  $('btnOpenAuth').onclick=()=>openAuth('register');
  $('closeAuth').onclick=closeAuth;
  $('authModal').addEventListener('click',e=>{if(e.target===$('authModal'))closeAuth();});
  document.querySelectorAll('[data-auth-tab]').forEach(b=>b.onclick=()=>openAuth(b.dataset.authTab));
  $('startButton').onclick=startRound;$('nextRoundButton').onclick=async()=>{await refreshStatus();if(user?.attempts<MAX_ATTEMPTS&&user?.remaining>=ROUND_SIZE)startRound();};
  $('resultCloseButton').onclick=refreshStatus;
  $('btnBackup').onclick=downloadBackup;$('backupImport').onchange=e=>{if(e.target.files?.[0])importBackup(e.target.files[0]);e.target.value='';};
  $('form-login').onsubmit=async e=>{
    e.preventDefault();authError('Validando...');try{const res=await login({name:$('loginName').value,pin:$('loginPin').value});
      if(online){updateProfile(res.profile);}else{updateProfile(localStatus().profile);}
      $('loginPin').value='';closeAuth();await refreshStatus();
    }catch(err){authError(err.message);}
  };
  $('form-register').onsubmit=async e=>{
    e.preventDefault();authError('Creando cuenta...');
    try{const res=await register({name:$('registerName').value,pin:$('registerPin').value,email:$('registerEmail').value});
      updateProfile(res.profile);$('registerPin').value='';
      if(!online && res.recovery){$('recoveryCode').textContent=res.recovery;show('offlineRecoveryCode',true);authError('Cuenta local creada. Guarda este código de respaldo antes de cerrar.',true);}
      else{closeAuth();await refreshStatus();}
    }catch(err){authError(err.message);}
  };
  $('btnRecoveryRequest').onclick=async()=>{
    authError('');if(!online){authError('Modo local: utiliza el código de respaldo para restablecer tu PIN.');return;}
    try{const res=await api('/recovery/request','POST',{name:$('recoverName').value,email:$('recoverEmail').value});authError(res.message||'Si los datos coinciden, recibirás un código.',true);}catch(e){authError(e.message);}
  };
  $('form-recover').onsubmit=async e=>{
    e.preventDefault();try{
      const name=$('recoverName').value,pin=$('recoverNewPin').value,code=$('recoverCode').value.trim();
      if(!goodPin(pin))throw Error('El nuevo PIN debe tener cuatro dígitos.');
      if(online){await api('/recovery/confirm','POST',{name,code,newPin:pin});}
      else{
        const p=state.db.users[keyName(name)];if(!p)throw Error('Cuenta o código incorrectos.');
        if((await derive(code.toUpperCase(),p.salt))!==p.recoveryHash)throw Error('Cuenta o código incorrectos.');
        p.pinHash=await derive(pin,p.salt);p.fails=0;p.blockUntil=0;saveDb();
      }
      authError('Clave actualizada. Inicia sesión con tu nuevo PIN.',true);$('recoverNewPin').value='';$('recoverCode').value='';
    }catch(err){authError(err.message);}
  };
  $('btnCopyRecovery').onclick=()=>navigator.clipboard?.writeText($('recoveryCode').textContent).then(()=>authError('Código copiado.',true)).catch(()=>{});
  $('btnRecoveryDone').onclick=()=>{show('offlineRecoveryCode',false);closeAuth();refreshStatus();};
  modeReady=true;
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
})();
