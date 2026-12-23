// The real game stays mounted. Only the bonus scene occupies the viewport.
const calm=()=>matchMedia('(prefers-reduced-motion: reduce)').matches;
async function settle(animations,deadline){
 let timer;try{await Promise.race([Promise.allSettled(animations.map(a=>a.finished)),new Promise(r=>timer=setTimeout(r,deadline))]);}finally{clearTimeout(timer);}
}
const viewport=()=>({width:innerWidth,height:innerHeight});
function hideItems(s){for(const n of s.items)n.dataset.wheelHidden='true';}
function restoreItems(s){for(const n of s.items)delete n.dataset.wheelHidden;}
export function createWheelScene(stage,html){
 const el=document.createElement('section');el.className='park-wheel-scene';el.setAttribute('role','region');el.setAttribute('aria-label','Roleta multiplicadora');
 el.innerHTML=`<div class="park-wheel-backdrop" aria-hidden="true"></div><div class="park-panel park-wheel-panel">${html}</div>`;
 // A fixed child of the scaled cabinet is STILL cabinet-sized. Portal to body,
 // like the villain table; background and contents now share one viewport.
 const counters=[...(stage.closest('.park-circus-stage')?.querySelectorAll('.park-key-count')||[])].filter(n=>!stage.contains(n));
 const items=[...stage.children].filter(n=>!n.classList.contains('kr-hud-row')).concat(counters);
 const inert=items.map(n=>n.inert);items.forEach(n=>{n.classList.add('park-hoisted-item');n.inert=true;});
 const game=stage.closest('.park-circus-scene')||stage.closest('.park-circus-stage')||stage;
 const gameInert=game.inert,previous=document.activeElement;game.inert=true;
 // Kept as a hidden compatibility marker while the zoom replaces the ropes.
 const rig=document.createElement('div');rig.className='park-hoist-rig';rig.hidden=true;rig.setAttribute('aria-hidden','true');
 stage.classList.add('park-hoist-deck');stage.append(rig);document.body.append(el);
 const state={stage,rig,items,inert,game,gameInert,previous,animations:[],transients:new Set(),observer:null,closed:false};el._hoist=state;
 const cleanup=()=>{
  if(state.cleaned)return;state.cleaned=true;
  state.animations.forEach(a=>a.cancel());state.observer?.disconnect();
  state.transients.forEach(n=>n.remove());delete stage.dataset.hoist;stage.classList.remove('park-hoist-deck');
  restoreItems(state);items.forEach((n,i)=>{n.classList.remove('park-hoisted-item','park-prize-early');n.inert=inert[i];});
  game.inert=gameInert;rig.remove();el.remove();if(state.previous?.isConnected)state.previous.focus?.({preventScroll:true});window.removeEventListener('pagehide',cleanup);
 };
 window.addEventListener('pagehide',cleanup,{once:true});
 el.close=async()=>{if(state.closed)return;state.closed=true;try{if(stage.dataset.hoist!=='game-ready')await leaveWheel(el);}finally{cleanup();}};
 return el;
}
export async function enterWheel(el){
 const s=el._hoist,{stage}=s,wrap=el.querySelector('.park-wheel-wrap'),wheel=el.querySelector('.park-wheel-machine');
 const panel=el.querySelector('.park-wheel-panel'),bg=el.querySelector('.park-wheel-backdrop');
 const fit=()=>wheel.style.setProperty('--park-wheel-scale',String(wrap.clientWidth/386));fit();s.observer=new ResizeObserver(fit);s.observer.observe(wrap);
 stage.dataset.hoist='zooming';el.dataset.phase='entering';
 let zoom;
 try{
  try{window.__fc?.sfxWhoosh?.();window.__fc?.buzz?.([30,30,60]);}catch{}
  if(calm()){
   for(const n of [bg,panel])s.animations.push(n.animate([{opacity:0},{opacity:1}],{duration:160,fill:'both'}));
   await settle(s.animations,450);return;
  }
  const src=stage.closest('.park-circus-stage')?.querySelector('.park-key-count-wheel img');
  const r=src?.getBoundingClientRect(),v=viewport(),start=r?.width?r:{x:v.width/2-40,y:v.height/2-40,width:80,height:80};
  zoom=document.createElement('img');zoom.src='/assets/wheel/wheel-symbol-v1.webp';zoom.alt='';zoom.className='park-villain-zoom park-wheel-zoom';
  zoom.style.cssText=`left:${start.x}px;top:${start.y}px;width:${start.width}px;height:${start.height}px;`;
  el.append(zoom);s.transients.add(zoom);try{await zoom.decode();}catch{}
  if(s.cleaned)return;
  const duration=calm()?180:1300,dx=v.width/2-start.x-start.width/2,dy=v.height/2-start.y-start.height/2;
  // Cover the diagonal, including transparent padding in the wheel asset.
  const cover=Math.hypot(v.width,v.height)*1.4/Math.min(start.width,start.height);
  const grow=zoom.animate([{transform:'translate(0,0) scale(1)'},{transform:`translate(${dx}px,${dy}px) scale(${cover})`}],{duration,easing:'cubic-bezier(.45,.05,.3,1)',fill:'forwards'});
  s.animations.push(grow);
  for(const n of [bg,panel])s.animations.push(n.animate([{opacity:0},{opacity:1}],{delay:duration*.65,duration:duration*.35,fill:'both'}));
  await settle(s.animations,duration+400);
  if(s.cleaned)return;
  hideItems(s);bg.style.opacity='1';panel.style.opacity='1';
  // Reveal the new scene only after the expanding icon has covered the screen.
  const reveal=zoom.animate([{opacity:1},{opacity:0}],{duration:calm()?80:220,fill:'forwards'});s.animations.push(reveal);
  await settle([reveal],500);
 }catch{/* A saved bonus remains playable if decorative animation is unavailable. */}
 finally{
  zoom?.remove();if(zoom)s.transients.delete(zoom);
  if(s.cleaned)return;
  hideItems(s);bg.style.opacity='1';panel.style.opacity='1';stage.dataset.hoist='wheel';el.dataset.phase='ready';
  s.animations.forEach(a=>a.cancel());s.animations=[];el.querySelector('button')?.focus({preventScroll:true});
 }
}
export function enterGameRight(el,source){
 const s=el._hoist;s.stage.dataset.hoist='panning-game';el.dataset.phase='returning';el.classList.add('is-disc-detached');
 // No legacy translate(-920px): the target keeps its actual game coordinates.
 restoreItems(s);
 const target=s.stage.querySelector('[data-park-prize]')?.getBoundingClientRect();
 const reduced=calm(),duration=reduced?700:1900,animations=[];
 try{
  // The travelling result covers the viewport at 38–52% of this same timeline.
  // Change scenes underneath it, preserving native cabinet transforms/opacity.
  const delay=reduced?0:duration*.4,fade=reduced?200:duration*.1;
  for(const n of s.items)animations.push(n.animate([{opacity:0},{opacity:getComputedStyle(n).opacity}],{delay,duration:fade,fill:'both'}));
  animations.push(el.animate([{opacity:1},{opacity:0}],{delay,duration:fade,fill:'both'}));
 }catch{}
 s.animations.push(...animations);
 const finished=settle(animations,duration+350).finally(()=>{
  if(s.cleaned)return;
  s.stage.dataset.hoist='game-ready';el.style.opacity='0';animations.forEach(a=>a.cancel());
 });
 const diameter=parseFloat(source?.node?.style.getPropertyValue('--park-multiplier-disc-size'))||320;
 const v=viewport(),coverScale=Math.hypot(v.width,v.height)*1.25/diameter;
 return {duration,target,offset:0,grow:!reduced,coverScale,finished};
}
async function leaveWheel(el){
 const s=el._hoist;s.stage.dataset.hoist='returning';restoreItems(s);
 try{
  const duration=calm()?160:300,animations=s.items.map(n=>n.animate([{opacity:0},{opacity:getComputedStyle(n).opacity}],{duration,fill:'both'}));
  animations.push(el.animate([{opacity:1},{opacity:0}],{duration,fill:'both'}));s.animations.push(...animations);
  await settle(animations,duration+300);
 }catch{}
}
