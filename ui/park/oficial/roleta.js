// SÓ VERSÃO OFICIAL (conta Google). NÃO É O JOGO ATUAL: na prévia cada joia guardada faz o King trocar duas peças.
// Roleta multiplicadora de tela cheia. Sai daqui no dia em que a troca de peças valer para contas reais.
import {createWheelSound} from './wheel-sound.js';
import {pocketColors,WHEEL_POCKETS} from './wheel-palette.js';
import {createWheelScene,enterWheel,enterGameRight} from './wheel-transition.js';
import {holdMultiplier,applyMultiplier} from './wheel-award.js';
const Cloud=window.KingRicoCloud;
async function closeBonus(id){
 try{await Cloud.parkBonusClose(id);}
 catch(e){if(e.code!=='king-rico/recovered'||Cloud.park.wheel)throw e;}
}
// `done(prêmio)` devolve o controle para a tela da slot, que manda as moedas para o saldo.
export function openWheel(fc,w0,done,pendingCredit){
 const values=w0.pockets||WHEEL_POCKETS,n=values.length,seg=360/n;
 const colors=pocketColors(n,values);
 const gradient=colors.map((c,i)=>`${c} ${i*seg}deg ${(i+1)*seg}deg`).join(',');
 const el=createWheelScene(fc.lightsRef.current.parentElement,`<div class="park-wheel-heading"><img src="/ui/park/oficial/wheel-marquee.svg" alt=""><h2>Bonus</h2></div><div class="park-wheel-wrap"><div class="park-wheel-machine"><div class="park-wheel-rays"></div><div class="park-wheel-rim"></div>${Array.from({length:24},(_,i)=>`<i class="park-wheel-bulb" style="--bulb-angle:${i*15}deg;--bulb-delay:${-i*.08}s"></i>`).join('')}<div class="park-wheel" style="background:conic-gradient(from ${-seg/2}deg,${gradient})">${values.map((v,i)=>`<span style="--a:${i*seg}deg;--half:${seg/2}deg;--pocket-ink:#fff3c4"><b>×${v}</b></span>`).join('')}</div><div class="park-wheel-hub"><strong aria-live="polite">×?</strong></div><div class="park-wheel-hub-ring"></div><div class="park-wheel-pointer"></div></div></div><button class="park-action" data-wheel-spin>GIRAR ROLETA</button>`);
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
  machine.classList.add('is-won');try{fc.sfxWin?.(w.result.multiplier>=5);}catch{}
  el.querySelector('.park-wheel-hub strong').textContent='×'+w.result.multiplier;
  btn.hidden=true;
  const collect=async()=>{if(busy)return;busy=true;btn.disabled=true;try{
   fc._parkCollecting=true;clearInterval(fc.counter);fc.setState({balance:Cloud.player.balance,balPending:pendingCredit(),showWin:false,barWin:w.baseUnits/100,displayWin:w.baseUnits/100,auto:false});
   await closeBonus(w0.id);
   const source=holdMultiplier(el.querySelector('.park-wheel-hub strong'),w.result.multiplier,colors[w.result.index]);
   try{const pan=enterGameRight(el,source);source.target=pan.target;source.duration=pan.duration;source.lateral=0;source.grow=pan.grow;source.coverScale=pan.coverScale;
    fc._spinAfterFly=false;await applyMultiplier(fc,w,source);
    await pan.finished;await el.close();done(w);
   }finally{source.node.remove();}
  }catch(e){Cloud.error(e);fc._parkCollecting=false;btn.hidden=false;btn.textContent='TENTAR NOVAMENTE';btn.disabled=false;busy=false;}};
  btn.onclick=collect;
  // Reading time belongs to the result, including reduced motion and restored bonuses.
  await new Promise(resolve=>setTimeout(resolve,1500));
  if(el.isConnected&&!el._hoist.cleaned)await collect();
 }
 async function startSpin(){
  if(busy||!ready||spun)return;wheelSound.start();spun=true;busy=true;btn.disabled=true;btn.textContent='GIRANDO…';machine.classList.add('is-spinning');
  const coast=matchMedia('(prefers-reduced-motion: reduce)').matches?null:rotor.animate([{transform:`rotate(${wheelAngle}deg)`},{transform:`rotate(${wheelAngle+direction*720}deg)`}],{duration:1200,iterations:Infinity,easing:'linear'});
  const settle=()=>{if(!coast)return;try{const m=new DOMMatrix(getComputedStyle(rotor).transform);wheelAngle=Math.atan2(m.b,m.a)*180/Math.PI;}finally{coast.cancel();rotor.style.transform=`rotate(${wheelAngle}deg)`;}};
  try{const r=await Cloud.parkBonus(w0.id);settle();busy=false;await finish(r.wheel);}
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
 entrance.finally(()=>{ready=true;if(w0.result){spun=true;finish(w0);}else btn.disabled=false;});
}
