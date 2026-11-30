// The real cabinet stays mounted: lifting never touches reels, stake or wallet state.
const calm=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
const fc_sfx=()=>{const fc=window.__fc;fc?.sfxWhoosh?.();try{navigator.vibrate?.([30,30,60]);}catch{}};
async function settle(animations,deadline){
 let timer;try{await Promise.race([Promise.allSettled(animations.map(a=>a.finished)),new Promise(r=>timer=setTimeout(r,deadline))]);}finally{clearTimeout(timer);}
}
export function createWheelScene(stage,html){
 const el=document.createElement('section');el.className='park-wheel-scene';el.setAttribute('role','region');el.setAttribute('aria-label','Roleta multiplicadora');el.innerHTML=`<div class="park-panel park-wheel-panel">${html}</div>`;
 const rig=document.createElement('div');rig.className='park-hoist-rig';rig.setAttribute('aria-hidden','true');rig.innerHTML='<i></i><i></i><b></b>';
 // The lower counters live on the outer stage, beside the cabinet wrapper.
 // Include them in the same motion without moving their layout coordinates.
 const counters=[...(stage.closest('.park-circus-stage')?.querySelectorAll('.park-key-count')||[])].filter(n=>!stage.contains(n));
 const items=[...stage.children].filter(n=>!n.classList.contains('kr-hud-row')).concat(counters);
 const inert=items.map(n=>n.inert);items.forEach(n=>{n.classList.add('park-hoisted-item');n.inert=true;});
 stage.classList.add('park-hoist-deck');stage.append(rig,el);
 const bg=document.createElement('div');bg.className='park-wheel-backdrop';bg.setAttribute('aria-hidden','true');bg.style.cssText='position:fixed;inset:0;z-index:0;pointer-events:none;background:linear-gradient(180deg,rgba(30,6,50,.15),rgba(30,6,50,.45)),#2a0a4a url(/assets/bleed/stage-bleed.webp) center 100%/cover no-repeat;opacity:0;transition:opacity .5s';document.body.prepend(bg);requestAnimationFrame(()=>bg.style.opacity='1');el._wheelBg=bg;
 // Cordas presas no topo REAL da máquina (o layout v7 mudou a altura): mede a moldura dos rolos na hora.
 // Mede o topo VISÍVEL da máquina: os 3 tambores (sempre visíveis). A moldura antiga pode estar oculta (largura 0)
 // e .park-reels ocupa o palco inteiro — por isso a corda ficava na altura errada.
 try{const s=stage.getBoundingClientRect(),k=s.width/453||1,sh=[...stage.querySelectorAll('.park-reel-shell')].map(n=>n.getBoundingClientRect()).filter(r=>r.width>0);
  if(sh.length){const top=(Math.min(...sh.map(r=>r.top))-s.top)/k,left=(Math.min(...sh.map(r=>r.left))-s.left)/k,right=(Math.max(...sh.map(r=>r.right))-s.left)/k;
   rig.style.left=(left-10)+'px';rig.style.width=(right-left+20)+'px';rig.style.height=(top+720-6)+'px';}}catch{}
 const state={stage,rig,items,inert,animations:[],observer:null,closed:false};el._hoist=state;
 const cleanup=()=>{if(state.cleaned)return;state.cleaned=true;state.animations.forEach(a=>a.cancel());state.observer?.disconnect();delete stage.dataset.hoist;stage.classList.remove('park-hoist-deck');items.forEach((n,i)=>{n.classList.remove('park-hoisted-item','park-prize-early');n.inert=inert[i];n.style.opacity='';});rig.remove();el.remove();window.removeEventListener('pagehide',cleanup);};
 window.addEventListener('pagehide',cleanup,{once:true});
 el.close=async()=>{if(state.closed)return;state.closed=true;try{if(stage.dataset.hoist!=='game-ready')await leaveWheel(el);}finally{cleanup();}};
 return el;
}
export async function enterWheel(el){
 const s=el._hoist,{stage,rig,items}=s,wrap=el.querySelector('.park-wheel-wrap'),wheel=el.querySelector('.park-wheel-machine');
 const fit=()=>wheel.style.setProperty('--park-wheel-scale',String(wrap.clientWidth/386));fit();s.observer=new ResizeObserver(fit);s.observer.observe(wrap);
 stage.dataset.hoist='zooming';
 try{
  // Igual aos vilões: a roleta (5/5) sai do contador e cresce até cobrir a tela; por baixo a máquina some e abre a roleta.
  rig.style.display='none';
  const src=stage.closest('.park-circus-stage')?.querySelector('.park-key-count-wheel img')||stage.querySelector('[data-sym]');
  const r=src?.getBoundingClientRect(),start=r&&r.width?r:{x:innerWidth/2-40,y:innerHeight/2-40,width:80,height:80};
  const zoom=document.createElement('img');zoom.src='/assets/wheel/wheel-symbol-v1.webp';zoom.alt='';zoom.className='park-villain-zoom';
  zoom.style.cssText=`position:fixed;z-index:9500;left:${start.x}px;top:${start.y}px;width:${start.width}px;height:${start.height}px;object-fit:contain;pointer-events:none;transform-origin:center`;document.body.append(zoom);
  const dur=calm()?180:1300,dx=innerWidth/2-start.x-start.width/2,dy=innerHeight/2-start.y-start.height/2,cover=Math.max(innerWidth/start.width,innerHeight/start.height)*1.6;
  try{fc_sfx(stage);}catch{}
  const grow=zoom.animate([{transform:'translate(0,0) scale(1) rotate(0deg)'},{transform:`translate(${dx}px,${dy}px) scale(${cover}) rotate(180deg)`}],{duration:dur,easing:'cubic-bezier(.45,.05,.3,1)',fill:'forwards'});
  s.animations.push(grow);
  for(const n of items)s.animations.push(n.animate([{opacity:1},{opacity:0}],{delay:dur*.5,duration:dur*.3,fill:'both'}));
  s.animations.push(el.animate([{opacity:0,transform:'scale(.92)'},{opacity:1,transform:'scale(1)'}],{delay:dur*.6,duration:dur*.5,easing:'cubic-bezier(.2,.8,.25,1)',fill:'both'}));
  await settle([grow],dur+300);
  s.animations.push(zoom.animate([{opacity:1},{opacity:0}],{duration:450,fill:'forwards'}));
  await settle(s.animations,dur*1.2+300);zoom.remove();
  if(s.cleaned)return;
  for(const n of items)n.style.opacity='0';
 }catch{/* The confirmed bonus still opens when animation is unavailable. */}
 finally{if(s.cleaned)return;stage.dataset.hoist='wheel';s.animations.forEach(a=>a.cancel());s.animations=[];el.querySelector('button')?.focus({preventScroll:true});}
}
export function enterGameRight(el){
 const s=el._hoist;s.stage.dataset.hoist='panning-game';el.classList.add('is-disc-detached');
 const target=s.stage.querySelector('[data-park-prize]')?.getBoundingClientRect();
 const duration=calm()?700:1500,animations=[];
 try{
  // Igual aos vilões: nada desliza. A roleta some no lugar e a máquina volta; o disco cresce e encolhe até o prêmio.
  for(const n of s.items){n.style.opacity='';animations.push(n.animate([{opacity:0,transform:'scale(.96)'},{opacity:1,transform:'scale(1)'}],{delay:duration*.25,duration:duration*.4,easing:'ease-out',fill:'both'}));}
  animations.push(el.animate([{opacity:1,transform:'scale(1)'},{opacity:0,transform:'scale(.94)'}],{duration:duration*.35,fill:'both',easing:'ease-in'}));
 }catch{/* The ready game remains available if decorative motion fails. */}
 const finished=settle(animations,duration+350).finally(()=>{s.stage.dataset.hoist='game-ready';el.style.opacity='0';animations.forEach(a=>a.cancel());});
 return {duration,target,offset:0,grow:true,finished};
}
async function leaveWheel(el){
 const s=el._hoist;s.stage.dataset.hoist='returning';
 try{
  // Returning the cabinet explains where the prize goes, including reduced motion.
  const duration=calm()?200:420;
  for(const n of s.items.filter(n=>!n.classList.contains('park-prize-early'))){n.style.opacity='';s.animations.push(n.animate([{opacity:0,transform:'scale(.96)'},{opacity:1,transform:'scale(1)'}],{duration,easing:'ease-out',fill:'both'}));}
  s.animations.push(el.animate([{opacity:getComputedStyle(el).opacity,transform:'scale(1)'},{opacity:0,transform:'scale(.92)'}],{duration:260,fill:'both',easing:'ease-in'}));
  await settle(s.animations,duration+400);
 }catch{/* Cleanup always restores the cabinet before the prize flies. */}
}
