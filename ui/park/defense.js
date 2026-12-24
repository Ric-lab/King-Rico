import {paintShields} from './shield-wallet.js';
// The receipt consumes one saved defense and owns the replacement/prize. This is presentation only.
export function installDefense(fc){
 const payout=fc.payout.bind(fc),busy=fc.cloudBusy.bind(fc);
 fc.cloudBusy=(...args)=>!!fc._cedarDefending||busy(...args);
 let shown=null;
 // Toca a cena uma vez por giro e devolve o comando em `then`. Com cascata a rodada continua depois dela:
 // o giro segue aberto e quem acende a trinca é royal-ui.mjs.
 fc._parkDefend=(res,then)=>{
  const o=fc._cloudSpin?.outcome,event=o?.defense,goes=!!o?.cascade;if(!event||shown===o)return then();
  if(fc._cedarDefending)return;shown=o;fc._cedarDefending=true;fc._celebHold=true;
  const wasAuto=fc.state.auto,before=event.beforeGrid||fc.state.grid,cell=event.cell??res.cells[1]??4;
  fc._parkVisibleTickets=(window.KingRicoPark.state.cedros??0)+1;fc._parkRefresh?.();
  fc.setState({...(goes?{}:{spinning:false,auto:false}),grid:before.slice(),winCells:[],winLines:[],barWin:0,balPending:0,winDim:false,hint:''});
  // O risco vermelho do vilão. O resto da cena, em azul, é de royal-guard.mjs.
  const scene=document.createElement('div');scene.className='park-defense-scene';scene.dataset.phase='warning';
  scene.innerHTML='<svg class="park-defense-line" aria-hidden="true"></svg>';document.body.append(scene);
  const svg=scene.firstChild,cells=before.flatMap((v,i)=>v===({tony:12,tucker:13,ray:14}[event.against])?[i]:[]);
  const boxes=cells.map(i=>document.querySelector('[data-sym="'+i+'"]')?.getBoundingClientRect()).filter(Boolean);
  svg.setAttribute('viewBox',`0 0 ${innerWidth} ${innerHeight}`);
  if(boxes.length)svg.innerHTML=`<polyline points="${boxes.map(r=>`${r.x+r.width/2},${r.y+r.height/2}`).join(' ')}"/>`+boxes.map(r=>`<ellipse cx="${r.x+r.width/2}" cy="${r.y+r.height/2}" rx="${r.width*.44}" ry="${r.height*.43}"/>`).join('');
  // Na aula do escudo a frase entra com o Tony na tela, e o escudo só sai depois de dar tempo de ler.
  const ler=o.aula?fc._aula?.ler||0:0;if(ler)fc._aula.mostra(o.aula);
  try{fc.pluck(196,.13,.35);fc.buzz?.([45]);}catch{}
  let ended=false,spent=false;
  const spend=()=>{if(spent)return;spent=true;scene.dataset.phase='impact';fc._parkVisibleTickets=window.KingRicoPark.state.cedros??0;paintShields(document.querySelector('.kr-hud-row .park-shield-wallet'),fc._parkVisibleTickets);fc._parkRefresh?.();};
  const swap=()=>new Promise(resolve=>{fc.setState({grid:o.grid.slice()},resolve);setTimeout(resolve,200);});
  const finish=()=>{if(ended)return;ended=true;spend();scene.remove();fc._aula?.some();fc._cedarDefending=false;fc._celebHold=false;fc.syncCeleb();fc.setState({...(goes?{}:{auto:wasAuto}),grid:o.grid.slice()});then();};
  window.addEventListener('pagehide',finish,{once:true});
  Promise.resolve(fc._parkGuard?.({cell,ler,spend,swap,calm:()=>{svg.style.opacity='0';}})).catch(console.error).finally(finish);
 };
 fc.payout=(res,...args)=>fc._parkDefend(res,()=>payout(res,...args));
}
