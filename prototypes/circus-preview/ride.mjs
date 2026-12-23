// ANTIGO, AINDA LIGADO (docs/JOGO-ATUAL.md). Não é referência do jogo e não deve crescer.
import {IRON_PRICE} from './forge.mjs';
// Trial values in wallet units. One coin per minute, capped at two hours.
export const RIDE={price:100000,period:60000,capacity:12000};
export function rideIncome(ride,now){
 return Math.min(RIDE.capacity,Math.max(0,Math.floor((now-ride.since)/RIDE.period))*100);
}

export function openRide(cloud,host,toFactory){
 const dialog=document.createElement(host?'section':'dialog');
 const cabins=Array.from({length:10},(_,i)=>{
  const angle=i*Math.PI/5,x=160+110*Math.sin(angle),y=135-110*Math.cos(angle);
  return '<path d="M160 135L'+x+' '+y+'" stroke="#fff5bc" stroke-width="4"/>'+
   '<g transform="translate('+x+' '+y+')"><g class="cabin"><path d="M-12 16V3H12V16" fill="#cffbff" stroke="#743265" stroke-width="3"/><path d="M-18 4Q0 -14 18 4Z M-16 14H16Q16 31 0 31T-16 14Z" fill="'+['#ff4066','#874cff','#05ccb5','#ff9225','#388fff'][i%5]+'" stroke="#713262" stroke-width="2"/></g></g>';
 }).join('');
 dialog.innerHTML=`<style>
 #rico-ride{width:min(90vw,380px);max-height:90dvh;overflow:auto;padding:0;border:4px solid #ffce51;border-radius:28px;background:#49137b;color:white;text-align:center;font:700 18px/1.25 'Baloo 2',sans-serif;box-shadow:0 14px 45px #14062a88}
 #rico-ride::backdrop{background:#160529cf}
 #rico-ride h2{margin:14px 0;color:#ffdf77;font-size:25px}
 #rico-ride svg{display:block;width:100%;max-height:40dvh;background:linear-gradient(#33a9fe,#cdf6ff 76%,#99df48 77%,#57b338)}
 #rico-ride .rotor{transform-origin:160px 135px}
 #rico-ride.owned :is(.rotor,.cabin){animation:rico-orbit 26s linear infinite}
 #rico-ride.owned .cabin{animation-direction:reverse}
 @keyframes rico-orbit{to{transform:rotate(360deg)}}
 @media(prefers-reduced-motion:reduce){#rico-ride.owned :is(.rotor,.cabin){animation:none}}
 #rico-ride p{margin:12px;font-size:16px}
 #rico-ride button{font:inherit;color:#472051;background:linear-gradient(#fff7a5,#ffb62b);border:2px solid #ffde71;border-radius:24px;padding:10px 22px;min-height:44px;cursor:pointer}
 #rico-ride button:disabled{opacity:.65}
 #rico-ride button+button{background:none;border:none;color:white;display:block;margin:6px auto}
 </style><h2>Roda-gigante</h2>
 <svg viewBox="0 0 320 310" aria-hidden="true">
 <ellipse cx="160" cy="288" rx="108" ry="12" fill="#237645" opacity=".45"/>
 <path d="M83 284L160 132L237 284" stroke="#66349a" stroke-width="19" fill="none"/>
 <g class="rotor"><circle cx="160" cy="135" r="110" fill="none" stroke="#c54e89" stroke-width="12"/>
 <circle cx="160" cy="135" r="110" fill="none" stroke="#ffdb59" stroke-width="6"/>${cabins}</g>
 <circle cx="160" cy="135" r="22" fill="#7f35bb" stroke="#ffcf44" stroke-width="7"/>
 <path d="M149 128L155 133L160 124L165 133L171 128L168 142H152Z" fill="#ffe887"/>
 <rect x="63" y="277" width="194" height="13" rx="6" fill="#ffa12b"/></svg>
 <p></p><p>Guarda 1 moeda por minuto, até 120, mesmo com o jogo fechado.</p>
 <p role="status"></p><button></button><button>Voltar</button>`;
 dialog.id='rico-ride';
 const [action,back]=dialog.querySelectorAll('button'),[info,,message]=dialog.querySelectorAll('p');
 const fmt=n=>n.toLocaleString('pt-BR');
 let pending=false;
 function render(){
  const ride=cloud.park.ferris,balance=cloud.player.balance,price=RIDE.price/100;
  const amount=ride?rideIncome(ride,Date.now())/100:0;
  dialog.classList.toggle('owned',!!ride);
  info.textContent='Saldo '+fmt(balance)+' · '+(ride?'Cofre '+amount+'/120':balance>=price?'Após a compra '+fmt(balance-price):'Faltam '+fmt(price-balance));
  if(toFactory&&!ride){
   const iron=cloud.park.forge?.iron??0;
   info.textContent=fmt(iron)+' de '+IRON_PRICE+' barras de ferro';
   action.textContent=iron>=IRON_PRICE?'Construir por '+IRON_PRICE+' barras':'Produzir ferro';
   action.disabled=pending;
   return;
  }
  action.textContent=ride?'Recolher '+amount:'Comprar por '+fmt(price);
  action.disabled=pending||(ride?!amount:balance<price);
 }
 action.onclick=async()=>{
  if(pending)return;
  if(toFactory&&!cloud.park.ferris&&(cloud.park.forge?.iron??0)<IRON_PRICE)return toFactory();
  pending=true;render();
  try{
   const r=await cloud.previewRide(cloud.park.ferris?'collect':toFactory?'build':'buy');
   message.textContent=r.collected?'+'+r.collected+' no saldo':'A roda-gigante é sua!';
  }catch(e){message.textContent=e.message;}
  finally{pending=false;render();}
 };
 back.onclick=()=>dialog.close();
 const timer=setInterval(render,1000);
 if(host){
  back.remove();host.append(dialog);
  render();
  return ()=>clearInterval(timer);
 }
 dialog.onclose=()=>{clearInterval(timer);dialog.remove();};
 document.body.append(dialog);render();dialog.showModal();
}
