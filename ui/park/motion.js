import {shieldTarget} from './shield-wallet.js';
// Royal Rico reserves the opening stake and result in the shared round.
function openControllerGame(fc){
 if(fc._royalPlaying||document.getElementById('kr-controller-game')||!window.KingRicoPark.state.royal||fc.cloudBusy()||fc.isCeleb()||fc.state.showWin||window.KingRicoCloud.dailyRewardActive)return;
 fc._royalPlaying=true;fc.setState({auto:false});
 import('./game-pick.js').then(m=>m.pickGame(fc)).then(id=>!id?{won:false,skipped:true}:id==='bubble'?import('./bubble.js').then(m=>m.openBubble(fc,{round:window.KingRicoPark.state.royal})):import('./trinca.js').then(m=>m.openTrinca(fc,{round:window.KingRicoPark.state.royal}))).catch(e=>window.KingRicoCloud.error(e)).finally(()=>{fc._royalPlaying=false;if(!fc.cloudBusy())fc.applyCloudPlayer?.();});
}
const STOPS=[[0,[142,36,255]],[.13,[104,48,255]],[.27,[23,79,255]],[.40,[0,207,255]],[.54,[0,242,123]],[.70,[255,218,36]],[.86,[255,148,0]],[1,[255,21,94]]];
const reduced=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;

export function record(fc,type,details={}){const log=fc._parkMotionLog ||= [];log.push({type,at:performance.now(),...details});if(log.length>80)log.shift();}
export function colorAt(v){const i=Math.max(1,STOPS.findIndex(([p])=>p>=v)),a=STOPS[i-1],b=STOPS[i],t=Math.max(0,Math.min(1,(v-a[0])/(b[0]-a[0])));return `rgb(${a[1].map((c,j)=>Math.round(c+(b[1][j]-c)*t)).join(',')})`;}
// Cosmetic sub-level only: repeated pours approach the next real level smoothly.
// A real level change or a new cycle always owns the boundary and completion.
export function nextPourLevel(before,target,shown=before){
 const base=before>=10?0:before;
 const start=before>=10?0:Math.max(base,Math.min(Number.isFinite(shown)?shown:base,base+.98));
 // The first dose must clear the gauge's rounded foot, including a new cycle.
 const show=target!==base?target:Math.max(base===0?.65:base,start+(base+.98-start)*.3);
 return {from:start,show};
}
export function installMotion(fc,rails,{refresh,showWheel}){
 const busy=fc.cloudBusy.bind(fc);fc.cloudBusy=(...a)=>!!fc._royalPlaying||busy(...a);fc._parkOpenRoyal=()=>openControllerGame(fc);
 fc._parkMeterLevel=window.KingRicoPark.state.spins;fc._parkVisibleTickets=window.KingRicoPark.state.cedros;
 if(fc._parkMeterLevel>=10){fc._parkMeterLevel=0;fc._parkShown=0;fc._parkFeatureFill=0;fc._parkAfterGoodLuck=true;}
 const spinButton=document.querySelector('[data-spin-btn]');
 const spinSurface=spinButton?.querySelector('.park-spin-aperture');
 const rim=spinButton?.querySelector('.park-spin-rim'),rimLight=spinButton?.querySelector('.park-spin-rim-pulse');let rimFlash;
 const spinPaint=()=>(spinButton&&getComputedStyle(spinButton).getPropertyValue('--park-spin-paint').trim())||'rgb(100,12,36)';
 const commitSpinColor=level=>spinSurface?.style.setProperty('--park-spin-base-color',spinPaint());
 commitSpinColor(fc._parkMeterLevel);
 fc._parkPreparePulseColor=(level=Math.min(10,fc._parkMeterLevel+1))=>{
  const color=spinPaint();
  // This static layer keeps its paint when the native button updates its inline style.
  spinSurface?.style.setProperty('--park-spin-pulse-color',color);
  rim?.style.setProperty('--park-rim-pulse-color','#ffdf70');
  spinSurface?.style.setProperty('--park-spin-pulse-glow',color.replace('rgb(','rgba(').replace(')',',.5)'));
 };
 fc._parkPreparePulseColor();
 fc._parkSyncIdlePulseColor=()=>{
  if(spinButton?.dataset.spinActive!=='0'||spinButton.hasAttribute('data-tactile-held')||fc._parkMeterBusy||fc.cloudBusy())return;
  if(spinSurface.querySelector('.park-spin-wash')?.getAnimations().some(a=>a.playState==='running'||a.playState==='paused'))return;
  commitSpinColor(fc._parkMeterLevel);
  fc._parkPreparePulseColor();
 };
 const syncColor=level=>{rails.querySelectorAll('.park-meter').forEach(t=>{t.style.setProperty('--park-pour-color',colorAt(Math.max(.05,level/10)));t.classList.toggle('is-empty',level===0&&!(fc._parkShown>0));});};syncColor(fc._parkMeterLevel);
 fc._parkFlashRim=(delay=0)=>{
  try{rimFlash?.cancel();rimFlash=rimLight?.animate([{opacity:1},{opacity:1,offset:.48},{opacity:0}],{delay:Math.max(0,Number(delay)||0),duration:reduced()?80:100,easing:'ease-out'});}catch{/* Decorative only. */}
 };
 const nativePulse=fc.lightsPulse.bind(fc);let pulseNo=0,lastPulse=0,queuedCharge;
 fc.lightsPulse=(delay=0)=>{fc._parkPreparePulseColor();fc._parkPulse={at:performance.now(),delay,seq:++pulseNo};nativePulse(delay);
  if(!fc._parkRimTouch)fc._parkFlashRim(delay);
  fc._parkRimTouch=false;
  schedule();};
 const nativeBusy=fc.isCeleb.bind(fc);fc.isCeleb=(...args)=>!!(fc._parkTicketsPlaying||fc._parkCloverCelebrating||fc._parkWheelVisible)||nativeBusy(...args);
 const nativeSpin=fc.doSpin.bind(fc);fc.doSpin=(...args)=>{if(fc._parkTicketsPlaying){fc._parkAutoAfterTickets=!!fc.state.auto;return;}return nativeSpin(...args);};
 const nativePayout=fc.payout.bind(fc);fc.payout=(res,...args)=>{
  // Com a máquina da prévia, royal-ui.mjs já comemorou e entregou o escudo antes do pagamento.
  const x=fc._cloudSpin?.outcome,cloverLines=x&&fc._parkShieldShown===x?[]:x?.cedarLines||[];
  if(cloverLines.length){const cells=cloverLines.flatMap(i=>[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]][i]);res={...res,cells:[...new Set([...res.cells,...cells])],lines:[...new Set([...res.lines,...cloverLines])]};}
  const wheelLines=fc._cloudSpin?.outcome?.cascade?[]:fc._cloudSpin?.outcome?.wheelLines||[];
  if(wheelLines.length){const cells=wheelLines.flatMap(i=>[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]][i]);res={...res,cells:[...new Set([...res.cells,...cells])],lines:[...new Set([...res.lines,...wheelLines])]};}
  nativePayout(res,...args);
  if(cloverLines.length){fc.setState({winDim:true,winCalm:false});celebrateClover(fc,cloverLines);}
if(fc._cloudSpin?.outcome?.controllerLines?.length)setTimeout(()=>openControllerGame(fc),900);if(fc._parkTicketAward&&res.win<=0&&!fc._cloudSpin?.outcome?.feature)flyTickets(fc,refresh);};
 fc._parkChargeConfirmed=(before,response,actual)=>{
  if(response.park.royal)fc.setState({auto:false});
  if(actual&&fc._parkAfterGoodLuck){fc._parkFeatureFill=null;fc._parkAfterGoodLuck=false;fc._parkMeterLevel=0;fc._parkShown=0;before=10;}
  if(!actual&&fc._parkAfterGoodLuck){fc._parkVisibleTickets=response.park.cedros;refresh();return;}
  if(!actual){fc._parkMeterLevel=response.park.spins;fc._parkShown=response.park.spins;rails.style.setProperty('--park-fill',response.park.spins*10+'%');fc._parkVisibleTickets=response.park.cedros;syncColor(response.park.spins);if(!fc._parkMeterBusy)commitSpinColor(response.park.spins);refresh();return;}
  if(response.outcome.cedarAward){const count=response.outcome.cedarAward;fc._parkTicketAward={before:response.park.cedros-count,after:response.park.cedros,count,cells:response.outcome.cedarLines.map(li=>[0,1,2,3,4,5,6,7][li]).flatMap(li=>[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]][li].slice(1,2)).slice(0,count)};fc._parkVisibleTickets=response.park.cedros-count;}
  {const target=response.park.spins,visual=response.outcome.triples!=null?{from:before>=10?0:before,show:target}:nextPourLevel(before,target,fc._parkShown);
   queuedCharge={before,target,...visual};}fc._parkMeterBusy=true;fc._parkPreparePulseColor(response.park.spins);
  // Keep the circular cover until the confirmed color becomes the new base.
  spinButton?.setAttribute('data-color-pending','1');
  const pending=queuedCharge;pending.fallback=setTimeout(()=>{if(queuedCharge===pending){fc._parkPulse={at:performance.now(),delay:0,seq:++pulseNo};schedule();}},450);
  schedule();
 };
 function schedule(){
  const cue=fc._parkPulse;
  if(!queuedCharge||!cue||cue.seq<=lastPulse)return;
  const charge=queuedCharge;queuedCharge=null;clearTimeout(charge.fallback);lastPulse=cue.seq;
  const tubes=[...rails.querySelectorAll('.park-meter')],animations=[],timers=[];let done=false,finished=0;
  const finish=()=>{if(done)return;done=true;timers.forEach(clearTimeout);animations.forEach(a=>a.cancel());tubes.forEach(t=>t.classList.remove('is-pouring'));commitSpinColor(charge.target);spinButton?.removeAttribute('data-color-pending');fc._parkMeterBusy=false;fc._parkMeterLevel=charge.target;fc._parkShown=charge.show??charge.target;rails.style.setProperty('--park-fill',(charge.show??charge.target)*10+'%');refresh();record(fc,'charge:done',{level:charge.target});if(charge.target===10)celebrateFull();};
  const baseBefore=charge.before>=10?0:(charge.from??charge.before);
  for(const [side,tube]of tubes.entries()){
   const fill=tube.querySelector('.park-meter-fill'),stream=tube.querySelector('.park-liquid-stream'),drops=[...tube.querySelectorAll('.park-liquid-drop')];
   const track=tube.querySelector('.park-meter-track'),h=track.clientHeight,from=h*baseBefore/10,to=h*(charge.show??charge.target)/10,x=tube.offsetLeft+track.offsetLeft+track.clientWidth/2,y=tube.offsetTop+track.offsetTop+h-from,originY=722-(fc.machineCut?.()||0);
   // The exact origin, distance and propagation speed used by Circus.lightsPulse.
   const arrival=cue.at+Number(cue.delay||0)+Math.hypot(x-223.5,y-originY)/2.2;
   const delay=Math.max(0,arrival-performance.now()),pourLead=Math.min(150,delay),startDelay=Math.max(0,delay-pourLead);
   record(fc,'charge:scheduled',{side,arrival,level:charge.target,pulse:cue.at,pulseDelay:cue.delay,surfaceY:y});
   const color=colorAt(Math.min(1,(charge.show??charge.target)/10));tube.style.setProperty('--park-pour-color',color);
   tube.classList.toggle('is-empty',(charge.show??charge.target)===0);
   stream.style.height=Math.max(4,h-from)+'px';drops.forEach(d=>d.style.top=(h-from-2)+'px');
   const calm=reduced();
   try{
    // A short impact, sustained incoming volume, then a damped surface.
    // The old rainbow stays fixed in the glass; only the new top layer is stirred.
    const a=fill.animate(calm?[{height:from+'px'},{height:to+'px'}]:[{height:from+'px'},{height:(from+2)+'px',offset:.08},{height:Math.min(h,to+2.5)+'px',offset:.68},{height:Math.max(from,to-1.5)+'px',offset:.83},{height:to+'px'}],{delay,duration:calm?450:1050,easing:'linear',fill:'both'});animations.push(a);
    a.finished.then(()=>{if(++finished===2)finish();}).catch(()=>{});
    const streamDuration=pourLead+(calm?350:850),impactOffset=Math.max(.025,pourLead/streamDuration);
    animations.push(stream.animate([{clipPath:'inset(0 0 100% 0 round 3px)',opacity:0},{clipPath:'inset(0 0 0% 0 round 3px)',opacity:1,offset:impactOffset},{clipPath:'inset(0 0 0% 0 round 3px)',opacity:.95,offset:.72},{clipPath:'inset(100% 0 0 0 round 3px)',opacity:0}],{delay:startDelay,duration:streamDuration,fill:'both'}));
    if(!calm){
    const cap=fill.querySelector('.park-liquid-cap');if(cap)animations.push(cap.animate([{height:'0px',opacity:0},{height:'14px',opacity:.85,offset:.22},{height:'20px',opacity:.7,offset:.62},{height:'8px',opacity:0}],{delay,duration:1050,fill:'both'}));
    const surface=fill.querySelector('.park-liquid-surface');if(surface)animations.push(surface.animate([{transform:'translateY(0) scaleY(.6)'},{transform:'translateY(-1px) scaleY(1.6)',offset:.15},{transform:'translateY(.5px) scaleY(.7)',offset:.35},{transform:'translateY(-.5px) scaleY(1.2)',offset:.6},{transform:'translateY(0) scaleY(1)'}],{delay,duration:1050,fill:'both'}));
    drops.forEach((d,i)=>animations.push(d.animate([{transform:'translate(0,0) scale(.3)',opacity:0},{opacity:1,offset:.12},{transform:`translate(${(i-1)*3}px,${-12-i*3}px) scale(1)`,opacity:1,offset:.45},{transform:`translate(${(i-1)*4}px,4px) scale(.2)`,opacity:0}],{delay:delay+i*25,duration:390,fill:'both',easing:'ease-out'})));
    }
   }catch{/* A failed decorative animation still reaches the timed final state. */}
   timers.push(setTimeout(()=>{if(done)return;tube.classList.add('is-pouring');fc._parkMeterLevel=charge.target;record(fc,'charge:arrived',{side,level:charge.target});},delay));
  }
  // Final state never depends on Web Animations, image loading or a visible tab.
  timers.push(setTimeout(finish,Math.max(0,cue.at+Number(cue.delay||0)+450-performance.now())+1500));
  rails.style.setProperty('--park-fill',(charge.show??charge.target)*10+'%');
 }
 function celebrateFull(){
  if(fc._parkFillCelebrating)return;fc._parkFillCelebrating=true;rails.classList.add('is-overflowing');record(fc,'reservoir:full');
  const end=()=>{rails.classList.remove('is-overflowing');fc._parkFillCelebrating=false;record(fc,'reservoir:celebrated');if(fc._parkWheelWaiting){fc._parkWheelWaiting=false;showWheel();}};
  setTimeout(end,reduced()?250:2200);
 }
 fc._parkAfterCoinFlight=done=>{
  record(fc,'coins:done');
  if(fc._parkTicketAward){record(fc,'tickets:waiting-for-balance');waitCounter(fc).then(()=>{record(fc,'coins:counter-settled');flyTickets(fc,refresh,done);});}else done();
 };
 fc._parkFlyTickets=done=>flyTickets(fc,refresh,done);
 const originalFly=fc.coinFly.bind(fc);fc._parkOriginalFly=originalFly;
 fc.coinFly=(amount,done)=>{
  const state=window.KingRicoPark.state;
  if(state.wheel?.prizeVersion>=3&&!fc._parkCollecting){fc._parkPrizeFlight={amount,done};fc.setState({auto:false});showWheel();return;}
  record(fc,'coins:start',{amount});originalFly(amount,()=>fc._parkAfterCoinFlight(done));
 };
}
// Decorative only: bounded nodes and independent cleanup, never part of crediting.
export function confetti(root,origins,{count=24,spread=100}={}){
 if(reduced()||!root)return;
 const layer=document.createElement('div');layer.className='park-confetti';layer.setAttribute('aria-hidden','true');root.append(layer);
 const colors=['#ffe79a','#ffca3a','#ff4c7c','#4de4e9','#ac79ff'];
 try{for(let i=0;i<count;i++){
  const o=origins[i%origins.length],p=document.createElement('i'),t=(i*.61803398875)%1,dx=origins.length>1?(i%origins.length===0?1:-1)*(25+t*spread):(t-.5)*spread*2,dy=-45-((i*37)%90),drift=(i%2?1:-1)*(20+i%20);
  p.style.background=colors[i%colors.length];p.style.width=(i%4===0?7:4)+'px';p.style.height=(i%4===0?7:9)+'px';p.style.borderRadius=i%4===0?'50%':'1px';layer.append(p);
  p.animate([{transform:`translate(${o.x}px,${o.y}px) rotate(0deg)`,opacity:0},{opacity:1,offset:.08},{transform:`translate(${o.x+dx}px,${o.y+dy}px) rotate(${i*43}deg)`,opacity:1,offset:.38},{transform:`translate(${o.x+dx+drift}px,${o.y+100+i%55}px) rotate(${i*43+280}deg)`,opacity:0}],{duration:1450+i%5*100,delay:i%7*25,easing:'cubic-bezier(.18,.6,.42,1)',fill:'both'});
 }}catch{}setTimeout(()=>layer.remove(),2200);
}
function waitCounter(fc){
 return new Promise(resolve=>{
  let ended=false;const finish=()=>{if(ended)return;ended=true;clearTimeout(safety);resolve();};
  const safety=setTimeout(finish,1100);
  const tick=()=>{if(ended)return;const el=document.querySelector('.kr-hud-row [data-kr-wallet-value]');
   const n=el?Number(el.textContent.replaceAll('.','').replace(',','.').replace(/[^0-9.-]/g,'')):NaN;
   if(!el||Math.abs(n-fc.shownBalance())<.005){setTimeout(finish,100);return;}requestAnimationFrame(tick);
  };requestAnimationFrame(tick);
 });
}
// O mesmo sinal de chegada para escudo e bola: nota, vibração e salto do contador.
export function counterCue(fc,counter){
 try{fc.bell?.(1760,0.4,0.07,0.04);fc.pluck?.(880,0.06,0.25);}catch{}
 try{fc.hap?.('basketIn');}catch{}
 counter?.animate?.([{transform:'scale(1)'},{transform:'scale(1.22)'},{transform:'scale(1)'}],{duration:230,easing:'ease-out'});
}
// O mesmo voo para escudo e bola: arco que sobe 65, gira 360°, encolhe 1.15→0.6 em 520 ms e brilha no destino.
// Com "nodes", quem chamou limpa tudo de uma vez no fim da entrega.
export function flyToCounter({src,from,to,nodes,anims=[],landed=()=>{}}){
 const end=to.getBoundingClientRect(),source=from?.getBoundingClientRect(),calm=reduced();
 const tx=end.x+end.width/2,ty=end.y+end.height/2,sx=source?source.x+source.width/2:innerWidth/2,sy=source?source.y+source.height/2:innerHeight*.5;
 const stg=document.querySelector('.park-circus-stage')?.getBoundingClientRect(),sc=stg?.width?stg.width/453:1,S=64*sc,H=S/2,dx=tx-sx,dy=ty-sy;
 const node=document.createElement('img');node.src=src;node.alt='';node.className='park-flying-ticket';node.style.cssText='position:fixed;left:0;top:0;width:'+S+'px;height:'+S+'px;object-fit:contain;pointer-events:none;z-index:9999;opacity:0;will-change:transform,opacity';
 const pop=document.createElement('i');pop.style.cssText='position:fixed;left:'+(tx-H)+'px;top:'+(ty-H)+'px;width:'+S+'px;height:'+S+'px;border-radius:50%;pointer-events:none;z-index:9999;opacity:0;background:radial-gradient(circle,rgba(255,240,180,.95),rgba(255,190,60,0) 70%)';
 document.body.append(node,pop);nodes?.push(node,pop);
 const frames=Array.from({length:11},(_,k)=>{const u=k/10,e=u*u*(3-2*u),lift=-65*sc*Math.sin(Math.PI*u);return {offset:u,opacity:u<.05?u*20:1,transform:`translate(${(sx-H+dx*e).toFixed(1)}px,${(sy-H+dy*e+lift).toFixed(1)}px) rotate(${(360*e).toFixed(0)}deg) scale(${(1.15-.55*e).toFixed(2)})`};});
 const simple=[{transform:`translate(${sx-H}px,${sy-H}px) scale(.8)`,opacity:0,offset:0},{transform:`translate(${sx-H}px,${sy-H}px) scale(.8)`,opacity:1,offset:.125},{transform:`translate(${tx-H}px,${ty-H}px) scale(.6)`,opacity:1,offset:1}];
 const flight=node.animate(calm?simple:frames,{duration:calm?300:520,easing:calm?'linear':'cubic-bezier(.5,0,.6,1)',fill:'both'});anims.push(flight);
 // The opaque endpoint is held until its note/count cue has run, even on a late frame.
 const arrival=flight.finished.then(landed),done=arrival.then(()=>{
  node.animate([{opacity:1},{opacity:0}],{duration:100,fill:'forwards'});
  const fade=pop.animate([{transform:'scale(.3)',opacity:0},{transform:'scale(1.2)',opacity:1,offset:.3},{transform:'scale(1.8)',opacity:0}],{duration:420,fill:'forwards'});anims.push(fade);return fade.finished;
 }).catch(()=>{}).finally(()=>{if(!nodes){node.remove();pop.remove();}});
 return {arrival,done};
}
function flyTickets(fc,refresh,done=()=>{}){
 const award=fc._parkTicketAward;
 if(!award||fc._parkTicketsPlaying){done();return;}
 fc._parkTicketsPlaying=true;fc.setState({});record(fc,'tickets:start');
 const targetFor=i=>shieldTarget(award.before+i),nodes=[],anims=[],arrived=new Set();let ended=false;
 const land=i=>{if(ended||arrived.has(i))return;arrived.add(i);fc._parkVisibleTickets=award.before+arrived.size;refresh();record(fc,'tickets:arrived',{index:i,count:fc._parkVisibleTickets});counterCue(fc,document.querySelector('.park-key-count-shield')||targetFor(i));};
 const finish=()=>{if(ended)return;ended=true;clearTimeout(safety);anims.forEach(a=>a.cancel());nodes.forEach(n=>n.remove());fc._parkVisibleTickets=award.after;fc._parkTicketAward=null;fc._parkTicketsPlaying=false;if(!(fc._cloudSpin?.outcome?.res.win>0))fc.setState({winCalm:true,winDim:false});refresh();if(!arrived.size&&award.after>award.before)try{fc.sfxTicket?.(0);}catch{}fc.setState({});record(fc,'tickets:done',{count:award.after});done();const resume=fc._parkAutoAfterTickets;fc._parkAutoAfterTickets=false;if(resume&&fc.state.auto)fc.doSpin();};
 const calm=reduced(),duration=calm?300:520,lead=Math.max(0,(fc._parkCloverUntil||0)-performance.now());
 const cells=award.cells.slice(0,award.count||3),safety=setTimeout(finish,lead+duration*cells.length+1200);
 try{fc.ac?.();}catch{}
 (async()=>{
  if(lead)await new Promise(r=>setTimeout(r,lead));
  for(const [i,cell]of cells.entries()){
   if(ended)return;
   const target=targetFor(i);if(!target?.getBoundingClientRect().width){finish();return;}
   const flight=flyToCounter({src:'/assets/symbols/shield-defense-blue-cross-v1.webp',from:fc.lightsRef.current.parentElement.querySelector(`[data-sym="${cell}"]`),to:target,nodes,anims,landed:()=>{if(!ended)land(i);}});
   await flight.arrival;if(ended)return;await flight.done;
  }
  finish();
 })().catch(finish);
}

function celebrateClover(fc,lines){
 const delay=Math.max(0,(fc._wheelAudioUntil||0)-performance.now());
 if(delay>0){fc._parkCloverCelebrating=true;fc._parkCloverUntil=performance.now()+delay+(reduced()?500:1200);setTimeout(()=>celebrateClover(fc,lines),delay);return;}
 const cells=[...new Set(lines.flatMap(i=>[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]][i]))],nodes=[];
 const duration=reduced()?500:1200;fc._parkCloverCelebrating=true;fc._parkCloverUntil=performance.now()+duration;
 record(fc,'clover:celebrate',{cells});
 for(const cell of cells){const sym=document.querySelector('[data-sym="'+cell+'"]');if(!sym)continue;const r=sym.getBoundingClientRect();
  const glow=document.createElement('i');glow.className='park-clover-burst';glow.style.cssText=`left:${r.x-10}px;top:${r.y-10}px;width:${r.width+20}px;height:${r.height+20}px`;document.body.append(glow);nodes.push(glow);
  sym.animate(reduced()?[{filter:'brightness(1)'},{filter:'brightness(1.5)'},{filter:'brightness(1)'}]:[{transform:'scale(1) rotate(0deg)'},{transform:'scale(1.2) rotate(160deg)',offset:.4},{transform:'scale(1.06) rotate(360deg)',offset:.82},{transform:'scale(1) rotate(360deg)'}],{duration,easing:'cubic-bezier(.2,.7,.3,1)'});
 }
 try{[523.25,659.25,783.99].forEach((f,i)=>fc.bell(f,.5,.07,i*.16));fc.buzz?.([35,45,70]);}catch{}
 setTimeout(()=>{nodes.forEach(n=>n.remove());fc._parkCloverCelebrating=false;if(!(fc._cloudSpin?.outcome?.res.win>0)&&!fc._parkTicketsPlaying)fc.setState({winCalm:true,winDim:false});},duration);
}
