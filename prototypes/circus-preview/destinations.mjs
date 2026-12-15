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
 const nav=document.createElement('nav');
 nav.className='rico-nav';
 nav.setAttribute('aria-label','Áreas do jogo');
 nav.innerHTML=[['factory','Factory',factory],['slot','King Rico','<img alt="" src="/assets/symbols/sym-crown-lossless.webp">'],['park','Park',park]]
  .map(([id,label,art])=>`<button type="button" data-area="${id}">${art}<span>${label}</span></button>`).join('');
 const dock=document.createElement('div');
 dock.className='rico-dock';
 stage.append(dock);
 dock.append(nav);
 const dialog=document.createElement('dialog');
 dialog.className='rico-destination';
 const content=document.createElement('div');
 content.className='rico-content';
 dialog.append(content);
 document.body.append(dialog);
 const tab=id=>nav.querySelector('[data-area="'+id+'"]');
 let current='slot',dispose;
 function mark(id){
  tab(current).removeAttribute('aria-current');
  current=id;tab(id).setAttribute('aria-current','page');
  updateIncome();
 }
 function fit(){
  const box=dock.getBoundingClientRect();
  dialog.style.setProperty('--dock-y',box.y+'px');
  dialog.style.setProperty('--dock-scale',box.width/453);
 }
 function go(id){
  if(id===current)return;
  if(current==='slot'&&(fc.cloudBusy()||fc.state.auto||fc.state.menu||fc.state.pays||
    fc.state.balPending||fc._parkCollecting||cloud.dailyRewardActive||cloud.park?.wheel))return;
  dispose?.();dispose=null;content.replaceChildren();
  if(id==='slot'){
   dock.append(nav);dialog.close();
  }else{
   if(!dialog.open){fit();dialog.append(nav);dialog.showModal();}
   dialog.setAttribute('aria-label',id==='factory'?'Factory':'Park');
   if(id==='factory'){
    content.innerHTML=`<section class="rico-foundry"><h2>Factory</h2>${factory.replaceAll('forge-','large-forge-')}<strong>Em construção</strong><p>Aqui você vai transformar moedas em barras de ferro para construir o Park.</p></section>`;
   }else dispose=openRide(cloud,content);
   content.scrollTop=0;
  }
  mark(id);
  tab(id).focus({preventScroll:true});
 }
 dialog.oncancel=e=>{e.preventDefault();go('slot');};
 nav.onclick=e=>{const b=e.target.closest('[data-area]');if(b)go(b.dataset.area);};
 new MutationObserver(()=>{if(dialog.open)fit();}).observe(stage,{attributes:true,attributeFilter:['style']});
 function updateIncome(){
  const ride=cloud.park?.ferris;
  tab('park').classList.toggle('ready',!!ride&&rideIncome(ride,Date.now())>0);
 }
 mark('slot');
 const timer=setInterval(()=>{if(!stage.isConnected){clearInterval(timer);dispose?.();dialog.remove();return;}
  updateIncome();
 },10000);
}
