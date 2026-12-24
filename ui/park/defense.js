import {paintShields,shieldTarget} from './shield-wallet.js';
// The receipt consumes one saved defense and owns the replacement/prize. This is presentation only.
export function installDefense(fc,rails){
 const payout=fc.payout.bind(fc),busy=fc.cloudBusy.bind(fc);
 fc.cloudBusy=(...args)=>!!fc._cedarDefending||busy(...args);
 let shown=null;
 // Toca a cena uma vez por giro e devolve o comando em `then`. Com cascata (prévia) a rodada continua depois dela:
 // o giro segue aberto e quem acende a trinca é royal-ui.mjs.
 fc._parkDefend=(res,then)=>{
  const o=fc._cloudSpin?.outcome,event=o?.defense,goes=!!o?.cascade;if(!event||shown===o)return then();
  if(fc._cedarDefending)return;shown=o;fc._cedarDefending=true;fc._celebHold=true;
  const wasAuto=fc.state.auto,before=event.beforeGrid||fc.state.grid,cell=event.cell??res.cells[1]??4;
  fc._parkVisibleTickets=(window.KingRicoPark.state.cedros??0)+1;fc._parkRefresh?.();
  fc.setState({...(goes?{}:{spinning:false,auto:false}),grid:before.slice(),winCells:[],winLines:[],barWin:0,balPending:0,winDim:false,hint:''});
  const scene=document.createElement('div');scene.className='park-defense-scene is-replacement';scene.dataset.phase='warning';
  scene.innerHTML='<svg class="park-defense-line" aria-hidden="true"></svg><img class="park-defense-flying" src="/assets/symbols/shield-defense-blue-cross-v1.webp" alt=""><i class="park-defense-impact"></i>';
  document.body.append(scene);
  // Na aula do escudo a frase entra com o Tony na tela, e o escudo só sai depois de dar tempo de ler.
  const ler=o.aula?fc._aula?.ler||0:0;if(ler)fc._aula.mostra(o.aula);
  const svg=scene.querySelector('svg'),fly=scene.querySelector('img'),cells=before.flatMap((v,i)=>v===({tony:12,tucker:13,ray:14}[event.against])?[i]:[]);
  const box=i=>document.querySelector('[data-sym="'+i+'"]')?.getBoundingClientRect(),boxes=cells.map(box).filter(Boolean),target=box(cell),source=shieldTarget(fc._parkVisibleTickets-1)?.getBoundingClientRect();
  svg.setAttribute('viewBox',`0 0 ${innerWidth} ${innerHeight}`);
  if(boxes.length)svg.innerHTML=`<polyline points="${boxes.map(r=>`${r.x+r.width/2},${r.y+r.height/2}`).join(' ')}"/>`+boxes.map(r=>`<ellipse cx="${r.x+r.width/2}" cy="${r.y+r.height/2}" rx="${r.width*.44}" ry="${r.height*.43}"/>`).join('');
  try{fc.pluck(196,.13,.35);fc.buzz?.([45]);}catch{}
  let ended=false,hit=false;const timers=[],animations=[];const later=(fn,ms)=>timers.push(setTimeout(fn,ms));
  const impact=()=>{if(hit||ended)return;hit=true;scene.dataset.phase='impact';svg.style.opacity='0';if(target){const spark=scene.querySelector('.park-defense-impact');spark.style.left=(target.x+target.width/2)+'px';spark.style.top=(target.y+target.height/2)+'px';} fc._parkVisibleTickets=window.KingRicoPark.state.cedros??0;paintShields(document.querySelector('.kr-hud-row .park-shield-wallet'),fc._parkVisibleTickets);fc._parkRefresh?.();
   fc.setState({grid:o.grid.slice(),...(goes?{}:{winCells:res.cells,winLines:res.lines,winDim:res.win>0})});
   try{fc.bell(1046.5,.4,.09);fc.buzz?.([65]);animations.push(fly.animate([{opacity:1},{opacity:0}],{duration:420,fill:'forwards'}),fly.animate([{transform:'scale(1)'},{transform:'scale(1.35)'}],{duration:420,fill:'forwards',composite:'add'}));const sym=document.querySelector('[data-sym="'+cell+'"]');if(sym)animations.push(sym.animate([{filter:'brightness(2)',transform:'scale(.65)'},{filter:'brightness(1.2)',transform:'scale(1.08)',offset:.65},{filter:'brightness(1)',transform:'scale(1)'}],{duration:460,easing:'ease-out'}));}catch{}
  };
  const finish=()=>{if(ended)return;impact();ended=true;timers.forEach(clearTimeout);animations.forEach(a=>a.cancel());scene.remove();fc._aula?.some();fc._cedarDefending=false;fc._celebHold=false;fc.syncCeleb();fc.setState({...(goes?{}:{auto:wasAuto}),grid:o.grid.slice()});then();};
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches;
  // O escudo chega na frente do vilão, a joia da coroa do King acende e o raio azul varre os rolos até o impacto (royal-ui.mjs).
  const ray=!reduced&&target&&fc._parkCrown;if(ray)later(()=>{scene.dataset.phase='ray';try{ray([target.x+target.width/2,target.y+target.height/2]);}catch(e){console.error(e);}},1250+ler);
  if(source&&target)try{
   const sx=source.x+source.width/2-32,sy=source.y+source.height/2-32,tx=target.x+target.width/2-32,ty=target.y+target.height/2-32,frames=[];
   // Continuous arc with a gentle turn, rather than a spinning sticker.
   for(let i=0;i<=40;i++){
    const t=i/40,x=(1-t)*(1-t)*sx+2*(1-t)*t*(sx+tx)/2+t*t*tx,y=(1-t)*(1-t)*sy+2*(1-t)*t*(Math.min(sy,ty)-65)+t*t*ty;
    frames.push({transform:`translate(${x}px,${y}px) scale(${.6+.55*Math.sin(t*Math.PI/2)}) rotate(${-12+24*t}deg)`,opacity:Math.min(1,t*10),offset:t});
   }
   animations.push(fly.animate(frames,{delay:500+ler,duration:reduced?300:ray?760:1100,easing:'cubic-bezier(.3,0,.3,1)',fill:'both'}));
  }catch{}
  later(impact,(reduced?800:1600)+ler);later(finish,(reduced?1250:2150)+ler);window.addEventListener('pagehide',finish,{once:true});
 };
 fc.payout=(res,...args)=>fc._parkDefend(res,()=>payout(res,...args));
}
