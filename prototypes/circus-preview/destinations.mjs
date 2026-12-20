import {openFactory} from './factory.mjs';

const park=`<svg aria-hidden="true" viewBox="0 0 100 92">
 <defs>
 <linearGradient id="fair-rim" x2="0" y2="1"><stop stop-color="#fffabe"/><stop offset=".33" stop-color="#ffb315"/><stop offset=".64" stop-color="#fff39f"/><stop offset="1" stop-color="#ef8a09"/></linearGradient>
 <radialGradient id="fair-hub" cx="35%" cy="28%" r="70%"><stop stop-color="white"/><stop offset=".35" stop-color="#ffdf42"/><stop offset="1" stop-color="#e77b00"/></radialGradient>
 </defs>
 <path d="M25 84L50 40L75 84" stroke="#532077" stroke-width="11" fill="none"/>
 <path d="M25 84L50 40L75 84" stroke="#ffdb52" stroke-width="6" fill="none"/>
 <circle cx="50" cy="40" r="32" fill="#7947bb" stroke="#72204c" stroke-width="7"/>
 <circle cx="50" cy="40" r="32" fill="none" stroke="url(#fair-rim)" stroke-width="4"/>
 ${['#ff395c','#09d4ea','#ff9d26','#ff486e','#50d745','#19c5ff','#ff9532','#ee3cac'].map((color,i)=>{
  const a=i*Math.PI/4;
  return `<g transform="translate(${50+32*Math.sin(a)} ${40-32*Math.cos(a)})">
   <path stroke="#ffe79c" stroke-width="3" d="M0 0l${-32*Math.sin(a)} ${32*Math.cos(a)}"/>
   <rect x="-9" y="-6" width="18" height="16" rx="6" fill="${color}" stroke="#792043" stroke-width="2"/>
   <rect x="-6" y="-4" width="12" height="6" rx="3" fill="#fffbda"/><path d="M-6 5Q-4 8 4 7" stroke="#fff" opacity=".65" stroke-width="2" fill="none"/></g>`;
 }).join('')}
 <circle cx="50" cy="40" r="10" fill="url(#fair-hub)" stroke="#ffef96" stroke-width="3"/>
 <rect x="15" y="80" width="70" height="9" rx="4" fill="#ffbb21" stroke="#9c4930" stroke-width="3"/></svg>`;

export function installDestinations(stage,fc,cloud){
 const entry=document.createElement('button');
 entry.type='button';
 entry.className='rico-park-entry';
 entry.setAttribute('aria-label','Abrir Park');
 entry.innerHTML=`<i class="kr-ad-disc"></i>${park}<span class="kr-ad-pill"><b>Park</b></span>`;
 stage.querySelector('.kr-hud-row').append(entry);
 const dialog=document.createElement('dialog');
 dialog.className='rico-destination';
 dialog.setAttribute('aria-label','Park');
 dialog.innerHTML=`<header><button type="button" aria-label="Voltar ao King Rico">‹</button></header>
 <div class="rico-content"></div>
 <nav class="rico-nav" aria-label="Atividades do parque">
 <button data-area="factory" aria-current="page"><span>Factory</span></button>
 <button data-area="park" disabled aria-label="Parque em breve"><svg aria-hidden="true" width="15" height="16" viewBox="0 0 16 18"><path d="M4 8V5a4 4 0 0 1 8 0v3" fill="none" stroke="currentColor" stroke-width="2.5"/><rect y="7" width="16" height="11" rx="3" fill="currentColor"/></svg><span>Parque</span></button>
 </nav>`;
 document.body.append(dialog);
 const content=dialog.querySelector('.rico-content');
 dialog.classList.add('in-factory');
 let dispose;
 const classic=dialog.querySelector('[data-area=factory]');
 const balls=document.createElement('button');
 balls.textContent='Bolinhas';
 balls.dataset.area='marbles';
 function selectTab(tab){
  classic.removeAttribute('aria-current');
  balls.removeAttribute('aria-current');
  tab.setAttribute('aria-current','page');
 }
 function showFactory(){
  selectTab(classic);
  content.replaceChildren();
  dispose=openFactory(cloud,content,fc);
 }
 if(window.KingRicoPreviewVersion){
  classic.after(balls);
  balls.onclick=()=>{
   if(balls.hasAttribute('aria-current'))return;
   dispose?.();dispose=null;
   selectTab(balls);
   const frame=document.createElement('iframe');
   frame.title='Factory de bolinhas';
   frame.style.cssText='border:0;width:100%;min-width:0;height:100%';
   frame.src='/ui/park/marbles.html?v='+window.KingRicoPreviewVersion;
   content.replaceChildren(frame);
  };
  classic.onclick=()=>{if(balls.hasAttribute('aria-current'))showFactory();};
 }
 entry.onclick=async()=>{
  if(fc.cloudBusy()||fc.state.auto||fc.state.menu||fc.state.pays||fc.state.balPending||
    fc._parkCollecting||cloud.dailyRewardActive||cloud.park?.wheel||fc._royalPlaying)return;
  selectTab(classic);
  dialog.showModal();
  try{
   const session=cloud.startFactory?await cloud.startFactory():cloud;
   if(!dialog.open)return;
   const close=openFactory(session,content,fc);
   const flush=()=>{if(document.hidden)session.flush?.();};
   document.addEventListener('visibilitychange',flush);
   dispose=()=>{document.removeEventListener('visibilitychange',flush);close();session.flush?.();};
  }catch(e){content.textContent='Não foi possível carregar a Factory.';}
 };
 dialog.querySelector('header button').onclick=()=>dialog.close();
 dialog.onclose=()=>{dispose?.();dispose=null;content.replaceChildren();};
 const timer=setInterval(()=>{
  if(!stage.isConnected){clearInterval(timer);dispose?.();dialog.remove();}
 },10000);
}
