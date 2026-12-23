import {createKingRig} from './king-rig.js';
import {beginVillainHold,confirmVillainHold} from './villain-loss.js';
import {paintShields} from './shield-wallet.js';
import {createWheelSound} from './wheel-sound.js';
import circusProfile from '../../cloud/engine.cjs';
import {createEntryFlow} from './entry-flow.js';
import {openDailyReward} from './daily-reward.js';
import {installRay} from './ray.js';
import {installTucker} from './tucker.js';
import {installTony} from './tony.js';
import {installBigWinFlight} from './bigwin-flight.js';
import {installCircusSfx} from './circus-sfx.js';
import {installCircusMusic} from './circus-music.js';
import {pocketColors,WHEEL_POCKETS} from './wheel-palette.js';
import layout from '../../games/fingo/layout.cjs';
import {installMotion} from './motion.js';
import {installSpinTactility} from './spin-tactility.js';
import {installRecharge} from './recharge.js';
import {installDefense} from './defense.js';
import {installCloverFreeSpin} from './clover-free-spin.js';
import {installGoodLuckEnergy} from './goodluck-energy.js';
import {createWheelScene,enterWheel,enterGameRight} from './wheel-transition.js';
import {holdMultiplier,applyMultiplier,flyMultipliedPrize} from './wheel-award.js';
import {installCircusAaaFx} from './circus-aaa-fx.js';
const Cloud=window.KingRicoCloud,id=()=>crypto.randomUUID();
const empty=()=>({version:1,revision:0,tickets:0,spins:0,wheel:null,passes:{},price:25,meterSpins:10});
let state=Cloud.park||empty();
function sync(){state={...(Cloud.park||empty()),passes:{...(Cloud.park?.passes||{})}};for(const [game,pass]of Object.entries(state.passes))if(pass.started&&!Cloud.player?.[game+'Round'])delete state.passes[game];window.dispatchEvent(new CustomEvent('park-update',{detail:{player:Cloud.player,park:state}}));}
Cloud.watch(sync);
async function call(data){let r;if(data.action==='entry')r=await Cloud.parkEntry(data.game,data.method);else if(data.action==='wheel')r=await Cloud.parkBonus(data.wheelId);else if(data.action==='wheel-close'){try{r=await Cloud.parkBonusClose(data.wheelId);}catch(e){if(e.code==='king-rico/recovered'&&!Cloud.park.wheel)r={player:Cloud.player,park:Cloud.park};else throw e;}}else throw Error('Ação indisponível.');sync();return r;}
const nativeSpin=Cloud.spin;
Cloud.spin=async(...args)=>{
 const fc=window.__fc,before=state.spins,actual=!!fc?._cloudRequest;
 if(args[0]==='circus'&&actual)beginVillainHold(fc,state.cedros,Cloud.player?.peaches);
 try{const r=await nativeSpin(...args);if(args[0]==='circus'){
  const o=r.outcome;confirmVillainHold(fc,o);
  r.ticket=o.ticketAward===3;
 }sync();if(args[0]==='circus')fc?._parkChargeConfirmed?.(before,r,actual);return r;}catch(e){if(fc)delete fc._parkVillainHold;throw e;}
};
const game=document.querySelector('meta[name="king-rico-game"]')?.content;
Cloud.parkMode=['clown','penalty','flying','fingo','bounce'].includes(game);
for(const [name,betIndex]of [['clown',0],['penalty',1],['flying',1],['fingo',1],['bounce',1]]){const native=Cloud[name];Cloud[name]=async(...args)=>{let round=Cloud.player?.[name+'Round'];if(!round&&!state.passes[name]){if(!await entry(name))throw Object.assign(Error('Escolha uma entrada.'),{code:'king-rico/round-conflict'});round=Cloud.player?.[name+'Round'];}args[betIndex]=round?round.betUnits/100:25;const r=await native(...args);sync();return r;};}
function toast(text){let e=document.querySelector('.park-toast');if(!e){e=document.createElement('div');e.className='park-toast';e.setAttribute('role','status');document.body.append(e);}e.textContent=text;e.hidden=false;clearTimeout(e._timer);e._timer=setTimeout(()=>e.hidden=true,4000);}
window.createKingRig=createKingRig;
export const format=n=>Number(n).toLocaleString('pt-BR',{maximumFractionDigits:2});
const names={clown:'Fortune Clown',penalty:'Fortune Pênalti',flying:'Flying Clown',fingo:'Fingo rápido',bounce:'Fortune Bounce'};
const images={bounce:'/ui/park/covers/bounce.svg',clown:'/assets/clown/clown.webp',penalty:'/assets/penalty/clown-keeper-v3.webp',flying:'/assets/brand/covers/flying.webp'};
const ticket='<span class="park-ticket" aria-hidden="true"><span>★</span></span>';
function modal(html,label){const el=document.createElement('div');el.className='park-modal';el.innerHTML=`<section class="park-panel" role="dialog" aria-modal="true" aria-label="${label}">${html}</section>`;const prev=document.activeElement;document.body.append(el);el.addEventListener('keydown',ev=>{if(ev.key==='Tab'){const all=[...el.querySelectorAll('button:not(:disabled),a[href]')];const a=all[0],z=all.at(-1);if(ev.shiftKey&&document.activeElement===a){ev.preventDefault();z.focus();}else if(!ev.shiftKey&&document.activeElement===z){ev.preventDefault();a.focus();}}});el.close=()=>{el.remove();prev?.focus();};el.querySelector('button:not(:disabled)')?.focus();return el;}
const entryFlow=createEntryFlow({snapshot:()=>({player:Cloud.player,park:state}),authorize:(game,method)=>call({action:'entry',game,method,requestId:id()}),prompt:showEntry});
function entry(game){return entryFlow.ensure(game);}
function showEntry(game,confirm){
 return new Promise(resolve=>{
 const pic=game==='fingo'?'<img src="/assets/brand/cover-fingo-plinko.webp" alt="">':`<img src="${images[game]}" alt="">`;
 const el=modal(`<a class="park-close" href="/park" aria-label="Voltar ao parque">×</a><div class="park-entry-art">${pic}</div><p class="park-eyebrow">UMA PARTIDA NO PARQUE</p><h2>${names[game]}</h2><p>Escolha como jogar</p><button class="park-action" data-ticket ${state.tickets<1?'disabled':''}>${ticket}<span>USAR 1 INGRESSO<small>Você tem ${state.tickets}</small></span></button><button class="park-action park-action-blue" data-coins ${Cloud.player.balance<state.price?'disabled':''}><img src="/assets/symbols/sym-coin.webp" alt=""><span>JOGAR POR ${state.price} MOEDAS</span></button><p class="park-footnote">Depois, cada nova partida usa 1 ingresso ou 25 moedas automaticamente.</p>`,names[game]);
 const choose=async method=>{el.querySelectorAll('button').forEach(b=>b.disabled=true);try{await confirm(method);el.close();resolve(true);}catch(e){el.close();Cloud.error(e);resolve(null);}};
 el.querySelector('[data-ticket]').onclick=()=>choose('ticket');el.querySelector('[data-coins]').onclick=()=>choose('coins');
 });
}
window.KingRicoPark={Cloud,layout,get state(){return state;},set state(v){state=v;},call,entry,toast,format,ticket,modal};

function boot(){

 const daily=openDailyReward(Cloud).catch(e=>Cloud.error(e));

 if(document.querySelector('meta[name="king-rico-game"]')?.content==='circus')bootCircus();
 const game=document.querySelector('meta[name="king-rico-game"]')?.content;
 if(['clown','penalty','flying','fingo','bounce'].includes(game))Cloud.ready.then(async()=>{
  await daily;
  // The loading screen captures clicks while art is decoding. Show the entry
  // only after that screen leaves, so the first choice always reaches its button.
  if(document.getElementById('kr-boot-screen'))await new Promise(resolve=>{
   const observer=new MutationObserver(()=>{if(!document.getElementById('kr-boot-screen')){observer.disconnect();resolve();}});
   observer.observe(document.body,{childList:true});
  });
  entry(game).catch(e=>Cloud.error(e));
 });
 document.addEventListener('click',e=>{const a=e.target.closest('.kr-hud-home');if(a){e.preventDefault();e.stopImmediatePropagation();location.href='/circus';}},true);
 if(['clown','penalty','flying','fingo','bounce'].includes(game)){
  const note=document.createElement('a');note.className='park-attraction-tag';note.href='/park';note.textContent='‹ PARQUE · ENTRADA INCLUÍDA';document.body.append(note);
 }
}
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',boot);else boot();
let displayState,wheelOpen=false;
function bootCircus(){
 const timer=setInterval(()=>{
 const fc=window.__fc;if(!fc||!Cloud.player||!state)return;
 if(!fc._parkHook){
  globalThis.KingRicoCircusEconomy={symbols:circusProfile.slotSymbols,pick:circusProfile.pick,tier:circusProfile.circusProfile.tier,lineMultiplier:circusProfile.lineMultiplier,cashIds:circusProfile.cashIds};
  fc._parkHook=true;fc.setState({homeOpen:false});
  const stage=fc.lightsRef.current.parentElement;
  Cloud.installDestinations?.(stage,fc,Cloud);
  const backdrop=[...document.querySelectorAll('div')].find(e=>e.style.backgroundImage.includes('stage-bleed-v5-lossless.webp'));
  if(backdrop){backdrop.classList.add('park-circus-backdrop');const scene=backdrop.parentElement;scene.classList.add('park-circus-scene');[...scene.children].find(e=>e.style.filter.includes('blur(34px)'))?.classList.add('park-circus-ambient');fc.lightsBleedRef?.current?.classList.add('park-circus-bleed-lights');}
  fc._parkPrizeTarget=[...stage.querySelectorAll('span')].find(n=>n.parentElement.style.top==='180px'&&n.parentElement.style.left==='165.333px')?.parentElement;fc._parkPrizeTarget?.setAttribute('data-park-prize','');
  const rails=document.createElement('div');rails.className='park-circus-rails';rails.innerHTML=`<div class="park-meter park-meter-left" role="progressbar" aria-label="Progresso do Good Luck" aria-valuemin="0" aria-valuemax="10"><div class="park-meter-track"><div class="park-meter-fill"><i class="park-liquid-cap"></i><svg class="park-liquid-surface" viewBox="0 0 10 9" preserveAspectRatio="none" aria-hidden="true"><path d="M0 4Q2 1 5 4T10 4V9H0Z"/><path class="park-surface-glint" d="M1 4Q3 2 5 4T9 4"/></svg><i class="park-liquid-bubble"></i><i class="park-liquid-bubble"></i></div><i class="park-liquid-stream"></i><i class="park-liquid-drop"></i><i class="park-liquid-drop"></i><i class="park-liquid-drop"></i></div></div><div class="park-meter park-meter-right" aria-hidden="true"><div class="park-meter-track"><div class="park-meter-fill"><i class="park-liquid-cap"></i><svg class="park-liquid-surface" viewBox="0 0 10 9" preserveAspectRatio="none" aria-hidden="true"><path d="M0 4Q2 1 5 4T10 4V9H0Z"/><path class="park-surface-glint" d="M1 4Q3 2 5 4T9 4"/></svg><i class="park-liquid-bubble"></i><i class="park-liquid-bubble"></i></div><i class="park-liquid-stream"></i><i class="park-liquid-drop"></i><i class="park-liquid-drop"></i><i class="park-liquid-drop"></i></div></div><div class="park-meter-dimmer" aria-hidden="true"></div><a class="park-pocket" href="#defesas" aria-label="Escudos de defesa"><span class="park-ticket-wallet-face"><span data-shield-slot="0"><img class="park-ticket-wallet-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""></span><span data-shield-slot="1"><img class="park-ticket-wallet-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""></span><span data-shield-slot="2"><img class="park-ticket-wallet-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""></span><span data-shield-slot="3"><img class="park-ticket-wallet-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""></span><span data-shield-slot="4"><img class="park-ticket-wallet-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""></span><b data-tickets aria-hidden="true">0/5</b></span></a>`;stage.append(rails);

  rails.querySelectorAll('.park-meter').forEach(tube=>{const goal=document.createElement('span');goal.className='park-meter-goal';goal.innerHTML='<img class="park-goal-bolt" src="/assets/machine/meter-bolt-rainbow-v1.webp" alt="Good Luck">';tube.append(goal);});
  const shieldWallet=rails.querySelector('.park-pocket');shieldWallet.classList.add('park-shield-wallet');
  (document.querySelector('.kr-hud-row')||rails).append(shieldWallet);
  const originalVals=fc.renderVals.bind(fc);
  fc.renderVals=(...args)=>{const vals=originalVals(...args);if(fc._parkWheelVisible)vals.winAnim='none';rails.style.setProperty('--park-shade-opacity',vals.frameOff==='100%'?'0':'.28');rails.style.setProperty('--park-goal-brightness',vals.frameOff==='100%'?'1':'.82');rails.style.setProperty('--park-light-y',vals.frameOff);rails.style.setProperty('--park-light-transition',vals.frameOffT);rails.style.setProperty('--park-basket-top',(84-(fc.state.hudD||0))+'px');
   const prize=stage.querySelector('.park-prize-block');
   if(prize){prize.style.setProperty('--park-light-y',vals.frameOff);prize.style.setProperty('--park-light-transition',vals.frameOffT);}
   return vals;};
  fc.renderVals();
  installMotion(fc,rails,{refresh:renderRails,showWheel});fc._parkRefresh=renderRails;
  installSpinTactility(fc);
  installCircusSfx(fc);installCircusMusic(fc);installBigWinFlight(fc);
  installTony(fc);
  installTucker(fc);
  installRay(fc);
  installDefense(fc,rails);installGoodLuckEnergy(fc,rails,{refresh:renderRails});installCloverFreeSpin(fc);installRecharge(fc);installCircusAaaFx(fc,stage);
  shieldWallet.onclick=e=>{e.preventDefault();const m=modal('<img class="park-defense-art" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""><h2>Seus escudos</h2><p>Guarde até 5 escudos.</p><p>Um escudo é gasto automaticamente quando bloqueia um ataque.</p><button class="park-action park-action-blue">ENTENDI</button>','Escudos de defesa');m.querySelector('button').onclick=m.close;};
  Cloud.installRoyal?.(fc,Cloud);
  const original=fc.spin;fc.spin=()=>{if(state.wheel&&!fc.cloudBusy()&&!fc.state.showWin){showWheel();return;}original();};
  // Native save keeps sound, vibration and stake preferences in the shared account.
 }
 if(state.wheel?.prizeVersion>=3&&fc.state.showWin&&!wheelOpen&&!fc._parkBigWinFlight){
  fc._parkDismissAt ||= performance.now()+1500;
  if(performance.now()>=fc._parkDismissAt){fc._spinAfterFly=false;fc.dismissWin();fc._parkDismissAt=0;}
 }
 if(!fc.state.spinning&&!fc.state.queued){displayState=state;if(!fc._parkMeterBusy&&fc._parkFeatureFill==null)fc._parkMeterLevel=state.spins;renderRails();}
 if(fc.cloudBusy()||fc.isCeleb()||fc.state.showWin||fc.state.homeOpen||Cloud.dailyRewardActive)return;

 if(state.royal){fc._parkOpenRoyal?.();return;}
 if(state.wheel){fc.setState({auto:false});showWheel();}
 },160);
 window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
}
function renderRails(){const el=document.querySelector('.park-circus-rails');if(!el||!displayState)return;
 const fc=window.__fc;if(fc?._parkFeatureFill!=null){el.style.setProperty('--park-fill',fc._parkFeatureFill*10+'%');el.querySelectorAll('.park-meter').forEach(t=>t.classList.toggle('is-empty',fc._parkFeatureFill===0));}else if(!fc?._parkMeterBusy){const real=fc?._parkMeterLevel??displayState.spins,level=(fc?._parkShown!=null&&fc._parkShown>=real&&fc._parkShown<real+1)?fc._parkShown:real;el.style.setProperty('--park-fill',Math.min(100,level/displayState.meterSpins*100)+'%');el.querySelectorAll('.park-meter').forEach(t=>t.classList.toggle('is-empty',level===0));}
 const meter=el.querySelector('[role=progressbar]'),goal=displayState.luckGoal||displayState.meterSpins;
 const level=fc?._parkFeatureFill??displayState.spins;
 const progress=displayState.luckGoal?Math.round(level*goal/10):level;
 meter.setAttribute('aria-valuemax',goal);
 meter.setAttribute('aria-valuenow',progress);
 meter.setAttribute('aria-valuetext',`${progress} de ${goal}${displayState.luckGoal?' trincas':''} no Good Luck`);
 const tickets=fc?._parkVillainHold?.shields??fc?._parkVisibleTickets??displayState.cedros??0;const count=tickets+'/5';paintShields(document.querySelector('.kr-hud-row .park-shield-wallet'),tickets);
 {const st=document.querySelector('.park-circus-stage');if(st){const mk=(cls,src)=>{let n=st.querySelector('.'+cls);if(!n){n=document.createElement('div');n.className='park-key-count '+cls;n.setAttribute('aria-hidden','true');n.innerHTML='<img alt="" src="'+src+'"><b></b>';if(cls==='park-key-count-shield'||cls==='park-key-count-wheel'){n.setAttribute('role','button');n.removeAttribute('aria-hidden');n.tabIndex=0;n.setAttribute('aria-label',cls==='park-key-count-shield'?'Escudos de defesa':'Suas roletas');n.onclick=()=>{if(cls==='park-key-count-shield')document.querySelector('.park-shield-wallet')?.click();else{const m=modal('<img class="park-defense-art" src="/assets/wheel/wheel-symbol-v1.webp" alt=""><h2>Suas roletas</h2><p>Guarde até 5 roletas.</p><p>Ao completar 5, você abre a roleta bônus.</p><button class="park-action park-action-blue">ENTENDI</button>','Suas roletas');m.querySelector('button').onclick=m.close;}};n.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();n.click();}};}st.appendChild(n);}return n.querySelector('b');};
  mk('park-key-count-shield','/assets/symbols/shield-defense-blue-cross-v1.webp').textContent=tickets+'/5';
  mk('park-key-count-wheel','/assets/wheel/wheel-symbol-v1.webp').textContent=Math.min(5,fc?._parkVillainHold?.wheels??fc?.state?.peaches??0)+'/5';}}
 {const sp=document.querySelector('.park-circus-stage [data-spin-btn]');if(sp){let g=sp.querySelector('.park-spin-luck');if(!g){sp.insertAdjacentHTML('beforeend','<svg class="park-spin-luck" viewBox="0 0 277 165" aria-hidden="true"><defs><linearGradient id="park-luck-rainbow" gradientUnits="userSpaceOnUse" x1="28" y1="0" x2="249" y2="0"><stop offset="0.000" stop-color="#8e24ff"/><stop offset="0.083" stop-color="#6830ff"/><stop offset="0.167" stop-color="#174fff"/><stop offset="0.250" stop-color="#008dff"/><stop offset="0.333" stop-color="#00cfff"/><stop offset="0.417" stop-color="#00e7bc"/><stop offset="0.500" stop-color="#00c65a"/><stop offset="0.583" stop-color="#91df21"/><stop offset="0.667" stop-color="#ffdf22"/><stop offset="0.750" stop-color="#ffb314"/><stop offset="0.833" stop-color="#ff861c"/><stop offset="0.917" stop-color="#ff4c36"/><stop offset="1.000" stop-color="#f52364"/></linearGradient></defs><path class="park-spin-luck-track" d="M28 137Q138.5 154 249 137" pathLength="100"/><path class="park-spin-luck-fill" d="M28 137Q138.5 154 249 137" pathLength="100"/><image class="park-spin-luck-bolt" href="/assets/machine/meter-bolt-rainbow-v1.webp" x="241" y="125" width="20" height="20"/></svg>');g=sp.querySelector('.park-spin-luck');}
  const pct=Math.max(0,Math.min(100,parseFloat(el.style.getPropertyValue('--park-fill'))||0));g.querySelector('.park-spin-luck-fill').style.strokeDashoffset=String(100-pct);g.classList.toggle('is-full',pct>=100);}}
 el.style.setProperty('--park-ticket-font',count.length>5?'17px':count.length>3?'20px':'28px');
 document.querySelector('.park-shield-wallet').setAttribute('aria-label',`${tickets} de 5 escudos de defesa`);
 el.classList.toggle('is-ready',!!displayState.wheel);
 el.classList.toggle('has-lit-goals',(fc?._parkMeterLevel??displayState.spins)>=10||!!fc?.state?.feature);
 fc?._parkSyncIdlePulseColor?.();
}
function showWheel(){
 if(wheelOpen||!state.wheel)return;if(window.__fc?._parkMeterBusy||window.__fc?._parkFillCelebrating){window.__fc._parkWheelWaiting=true;return;}wheelOpen=true;const wheelId=state.wheel.id;
 const fc=window.__fc;
 // Hold only money actually credited: the v6 wheel base is not a payment.
 // Keep the ordinary spin prize pending too, until the single final coin flight.
 const visibleBalance=fc?.shownBalance()??Cloud.player.balance;
 const pendingCredit=()=>Math.max(0,Math.round((Cloud.player.balance-visibleBalance)*100)/100);
 if(fc){fc._parkWheelVisible=true;fc.setState({balance:Cloud.player.balance,balPending:pendingCredit(),auto:false});}
 if(Cloud.openPig&&state.wheel.shots!=null){
  const w=state.wheel,flight=fc._parkPrizeFlight;
  Cloud.openPig(fc,w,()=>{
   wheelOpen=false;fc._parkPrizeFlight=null;fc._parkCollecting=true;
   fc.setState({balance:Cloud.player.balance,balPending:pendingCredit(),peaches:Cloud.player.peaches,peachShownBase:null,peachShownAdd:0});
   flyMultipliedPrize(fc,w,flight,()=>Cloud.player);
  });
  return;
 }
 const values=state.wheel.pockets||WHEEL_POCKETS,n=values.length,seg=360/n;
 const colors=pocketColors(n,values);
 const gradient=colors.map((c,i)=>`${c} ${i*seg}deg ${(i+1)*seg}deg`).join(',');
 const el=createWheelScene(fc.lightsRef.current.parentElement,`<div class="park-wheel-heading"><img src="/ui/park/wheel-marquee.svg" alt=""><h2>Bonus</h2></div><div class="park-wheel-wrap"><div class="park-wheel-machine"><div class="park-wheel-rays"></div><div class="park-wheel-rim"></div>${Array.from({length:24},(_,i)=>`<i class="park-wheel-bulb" style="--bulb-angle:${i*15}deg;--bulb-delay:${-i*.08}s"></i>`).join('')}<div class="park-wheel" style="background:conic-gradient(from ${-seg/2}deg,${gradient})">${values.map((v,i)=>`<span style="--a:${i*seg}deg;--half:${seg/2}deg;--pocket-ink:#fff3c4"><b>×${v}</b></span>`).join('')}</div><div class="park-wheel-hub"><strong aria-live="polite">×?</strong></div><div class="park-wheel-hub-ring"></div><div class="park-wheel-pointer"></div></div></div><button class="park-action" data-wheel-spin>GIRAR ROLETA</button>`);
 const entrance=enterWheel(el);
 const btn=el.querySelector('[data-wheel-spin]'),rotor=el.querySelector('.park-wheel');let busy=false,ready=false,spun=false,wheelAngle=0,direction=1,drag=null;
 const machine=el.querySelector('.park-wheel-machine'),wheelSound=createWheelSound(fc,rotor,n);
 async function finish(w){
  el.querySelector('.park-wheel-machine').classList.add('is-spinning');
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  const stop=-w.result.index*seg;
  // Reduced motion keeps the meaningful result turn, without repeated laps.
  const end=reduced?wheelAngle+direction*((direction*(stop-wheelAngle)%360+360)%360||360):stop+360*(direction>0?Math.ceil((wheelAngle-stop)/360)+6:Math.floor((wheelAngle-stop)/360)-6);
  const duration=reduced?900:4200;
  wheelSound.start();
  const anim=rotor.animate([{transform:`rotate(${wheelAngle}deg)`},{transform:`rotate(${end}deg)`}],{duration,easing:'cubic-bezier(.12,.75,.15,1)',fill:'forwards'});
  await Promise.race([anim.finished.catch(()=>{}),new Promise(r=>setTimeout(r,duration+400))]);wheelSound.stop();anim.cancel();rotor.style.transform=`rotate(${end}deg)`;
  el.querySelector('.park-wheel-machine').classList.remove('is-spinning');
  const winner=rotor.children[w.result.index];winner?.classList.add('is-winning');
  const highlight=document.createElement('i');highlight.className='park-wheel-winner';highlight.style.background=`conic-gradient(from ${(w.result.index-.5)*seg}deg,#fff2a0aa 0deg,#ffc54a88 ${seg}deg,transparent ${seg}deg)`;rotor.append(highlight);
  machine.style.setProperty('--park-result-color',colors[w.result.index]);
  machine.classList.add('is-won');try{window.__fc?.sfxWin?.(w.result.multiplier>=5);}catch{}
  el.querySelector('.park-wheel-hub strong').textContent='×'+w.result.multiplier;
  btn.hidden=true;
  const collect=async()=>{if(busy)return;busy=true;btn.disabled=true;try{
   const fc=window.__fc,flight=fc?._parkPrizeFlight;
   if(fc){fc._parkCollecting=true;clearInterval(fc.counter);fc.setState({balance:Cloud.player.balance,balPending:pendingCredit(),showWin:false,barWin:w.baseUnits/100,displayWin:w.baseUnits/100,auto:false});}
   await call({action:'wheel-close',wheelId,requestId:id()});
   const source=holdMultiplier(el.querySelector('.park-wheel-hub strong'),w.result.multiplier,colors[w.result.index]);
   try{const pan=enterGameRight(el,source);source.target=pan.target;source.duration=pan.duration;source.lateral=0;source.grow=pan.grow;source.coverScale=pan.coverScale;
    if(fc){fc._parkPrizeFlight=null;fc._spinAfterFly=false;await applyMultiplier(fc,w,source);}
    await pan.finished;await el.close();
    if(fc)flyMultipliedPrize(fc,w,flight,()=>Cloud.player);
   }finally{source.node.remove();}
   wheelOpen=false;
  }catch(e){Cloud.error(e);if(window.__fc)window.__fc._parkCollecting=false;btn.hidden=false;btn.textContent='TENTAR NOVAMENTE';btn.disabled=false;busy=false;}};
  btn.onclick=collect;
  // Reading time belongs to the result, including reduced motion and restored bonuses.
  await new Promise(resolve=>setTimeout(resolve,1500));
  if(el.isConnected&&!el._hoist.cleaned)await collect();
 }
 async function startSpin(){
  if(busy||!ready||spun)return;wheelSound.start();spun=true;busy=true;btn.disabled=true;btn.textContent='GIRANDO…';machine.classList.add('is-spinning');
  const coast=matchMedia('(prefers-reduced-motion: reduce)').matches?null:rotor.animate([{transform:`rotate(${wheelAngle}deg)`},{transform:`rotate(${wheelAngle+direction*720}deg)`}],{duration:1200,iterations:Infinity,easing:'linear'});
  const settle=()=>{if(!coast)return;try{const m=new DOMMatrix(getComputedStyle(rotor).transform);wheelAngle=Math.atan2(m.b,m.a)*180/Math.PI;}finally{coast.cancel();rotor.style.transform=`rotate(${wheelAngle}deg)`;}};
  try{const r=await call({action:'wheel',wheelId,requestId:id()});settle();busy=false;await finish(r.wheel);}
  catch(e){wheelSound.stop();settle();machine.classList.remove('is-spinning');Cloud.error(e);btn.disabled=false;btn.textContent='TENTAR NOVAMENTE';busy=false;spun=false;}
 }
 btn.onclick=startSpin;
 machine.onpointerdown=e=>{
  if(!e.isPrimary||busy||!ready||spun||drag)return;
  const r=machine.getBoundingClientRect(),cx=r.x+r.width/2,cy=r.y+r.height/2;
  drag={id:e.pointerId,x:e.clientX,y:e.clientY,cx,cy,last:Math.atan2(e.clientY-cy,e.clientX-cx),distance:0};
  machine.setPointerCapture(e.pointerId);machine.classList.add('is-dragging');e.preventDefault();
 };
 machine.onpointermove=e=>{
  if(!drag||drag.id!==e.pointerId)return;
  const angle=Math.atan2(e.clientY-drag.cy,e.clientX-drag.cx),delta=Math.atan2(Math.sin(angle-drag.last),Math.cos(angle-drag.last));
  wheelAngle+=delta*180/Math.PI;drag.last=angle;drag.distance=Math.max(drag.distance,Math.hypot(e.clientX-drag.x,e.clientY-drag.y));rotor.style.transform=`rotate(${wheelAngle}deg)`;e.preventDefault();
 };
 function release(e,cancel=false){
  if(!drag||drag.id!==e.pointerId)return;const distance=drag.distance;drag=null;machine.classList.remove('is-dragging');
  if(machine.hasPointerCapture(e.pointerId))machine.releasePointerCapture(e.pointerId);
  if(!cancel&&distance>=22){direction=Math.sign(wheelAngle)||1;startSpin();}
  else{rotor.animate([{transform:`rotate(${wheelAngle}deg)`},{transform:'rotate(0deg)'}],{duration:180,easing:'ease-out'});wheelAngle=0;rotor.style.transform='rotate(0deg)';}
 }
 machine.onpointerup=e=>release(e);machine.onpointercancel=e=>release(e,true);machine.onlostpointercapture=e=>release(e,true);
 btn.disabled=true;
 entrance.finally(()=>{ready=true;if(state.wheel?.result){spun=true;finish(state.wheel);}else btn.disabled=false;});
}
