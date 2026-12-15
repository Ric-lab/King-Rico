import {openBubble} from '../../ui/park/bubble.js';
import {openRide,rideIncome} from './ride.mjs';

const factory=`<svg aria-hidden="true" viewBox="0 0 100 92">
 <defs>
  <linearGradient id="forge-wall" x2="0" y2="1"><stop stop-color="#ffd662"/><stop offset=".55" stop-color="#ff891a"/><stop offset="1" stop-color="#c5400d"/></linearGradient>
  <linearGradient id="forge-gold" x2=".3" y2="1"><stop stop-color="#fffadd"/><stop offset=".27" stop-color="#ffbe12"/><stop offset=".51" stop-color="#fff299"/><stop offset=".8" stop-color="#ffac05"/><stop offset="1" stop-color="#b75002"/></linearGradient>
  <linearGradient id="forge-stack"><stop stop-color="#862249"/><stop offset=".35" stop-color="#ff6867"/><stop offset=".68" stop-color="#e62c40"/><stop offset="1" stop-color="#88183b"/></linearGradient>
 </defs>
 <g stroke="#6b2c32" stroke-width="3" stroke-linejoin="round">
 <path fill="url(#forge-stack)" d="M62 59L66 9H84L88 59Z"/>
 <path stroke="none" fill="#fff3d3" d="M67 19H83L84 27H66Z M65 33H85L86 41H64Z"/>
 <rect x="62" y="6" width="26" height="10" rx="4" fill="url(#forge-wall)"/>
 <path fill="url(#forge-wall)" d="M9 46L36 28V44L61 28V46H89V83H9Z"/>
 <path stroke="#ffef91" stroke-width="5" fill="none" d="M10 47L34 32V48L59 32V48H88"/>
 <path fill="#4deaff" stroke="#773632" d="M16 55H29V69H16Z M36 55H49V69H36Z"/>
 <path d="M18 56H28L18 66Z M38 56H48L38 66Z" fill="#fff" opacity=".78" stroke="none"/>
 <path d="M15 49L33 38V50L58 38V50H84" stroke="#fff6a5" opacity=".75" fill="none"/>
 <rect x="5" y="76" width="89" height="10" rx="4" fill="#7846b7"/>
 <circle cx="73" cy="67" r="18" fill="#8141c7" stroke="#401860" stroke-width="5"/>
 <circle cx="73" cy="67" r="17" stroke="url(#forge-gold)" stroke-width="9" stroke-dasharray="7 6.35" fill="none"/>
 <circle cx="73" cy="67" r="11" stroke="url(#forge-gold)" stroke-width="7" fill="#703381"/>
 </g></svg>`;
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
 dialog.innerHTML=`<header><button type="button" aria-label="Voltar ao King Rico">‹</button>Park</header>
 <div class="rico-content"></div>
 <nav class="rico-nav" aria-label="Atividades do parque">
 <button data-area="factory">${factory}<span>Factory</span></button>
 <button data-area="park">${park.replaceAll('fair-','inside-fair-')}<span>Coletar</span></button>
 <button data-area="play"><img alt="" src="/assets/symbols/sym-gem.png"><span>Jogar</span></button>
 </nav>`;
 document.body.append(dialog);
 const content=dialog.querySelector('.rico-content'),nav=dialog.querySelector('nav');
 let dispose,playing=false;
 function updateIncome(){
  const ride=cloud.park?.ferris;
  const ready=!!ride&&rideIncome(ride,Date.now())>0;
  entry.classList.toggle('ready',ready);
  nav.querySelector('[data-area="park"]').classList.toggle('ready',ready);
 }
 function go(id){
  if(playing)return;
  dispose?.();dispose=null;content.replaceChildren();
  for(const tab of nav.children){
   if(tab.dataset.area===id)tab.setAttribute('aria-current','page');
   else tab.removeAttribute('aria-current');
  }
  if(id==='park')dispose=openRide(cloud,content);
  else if(id==='factory'){
   content.innerHTML=`<section class="rico-foundry"><h2>Factory</h2>${factory.replaceAll('forge-','large-forge-')}<strong>Em construção</strong><p>Aqui você vai transformar moedas em barras de ferro para construir o Park.</p></section>`;
  }else{
   content.innerHTML=`<section class="rico-foundry"><h2>Bubble Rico</h2>
    <img src="/assets/symbols/sym-gem.png" alt=""><strong>Jogo livre</strong>
    <p>Junte 3 bolhas iguais e encha a barra em 12 tiros. Sem custo ou prêmio em moedas.</p>
    <button type="button">Jogar agora</button></section>`;
   const start=content.querySelector('button');
   start.onclick=async()=>{
    if(playing)return;
    playing=true;start.disabled=true;
    content.inert=nav.inert=dialog.querySelector('header').inert=true;
    try{await openBubble(fc,{practiceHost:dialog});}
    finally{
     content.inert=nav.inert=dialog.querySelector('header').inert=false;
     playing=false;start.disabled=false;start.focus({preventScroll:true});
    }
   };
  }
  content.scrollTop=0;
  updateIncome();
 }
 entry.onclick=()=>{
  if(fc.cloudBusy()||fc.state.auto||fc.state.menu||fc.state.pays||fc.state.balPending||
    fc._parkCollecting||cloud.dailyRewardActive||cloud.park?.wheel||fc._royalPlaying)return;
  go('park');dialog.showModal();
 };
 dialog.querySelector('header button').onclick=()=>dialog.close();
 dialog.oncancel=e=>{
  if(!playing)return;
  e.preventDefault();
  dialog.querySelector('#kr-controller-game [aria-label="Fechar e voltar"]')?.click();
 };
 dialog.onclose=()=>{dispose?.();dispose=null;content.replaceChildren();updateIncome();};
 nav.onclick=e=>{
  const tab=e.target.closest('[data-area]');
  if(tab&&!tab.hasAttribute('aria-current'))go(tab.dataset.area);
 };
 updateIncome();
 const timer=setInterval(()=>{
  if(!stage.isConnected){clearInterval(timer);dispose?.();dialog.remove();return;}
  updateIncome();
 },10000);
}
