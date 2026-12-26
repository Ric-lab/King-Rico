// O poder das joias do King é uma cena só, em duas cores (pedido do dono): verde, da joia do cetro, na troca de peças
// (royal-swap.mjs); azul, da joia da coroa, quando o escudo barra o vilão (royal-guard.mjs). Mudou aqui, mudou nas duas.
// 1. acende: medalhão da cor atrás da peça e o ícone pulsando. 2. solta: o ícone salta para a joia do King, ela estoura em luz
// e o facho varre os rolos. 3. cruza: as peças trocam de lugar em arco. 4. assenta: bate, amassa e o medalhão se apaga.

import {solta as tira} from './royal-trio.mjs';
// Milissegundos, sempre em tempo real, também no turbo: é o momento de o olho seguir a joia.
const FLY=380,HIT=130,CROSS=560,REST=150;
// O tempo de o olho achar as peças acesas antes de a joia ou o escudo agir.
export const GLOW=950;
export const later=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const end={fill:'both'};

export function installPower(fc,{stage,cells,kit,coins,beam,reduced}){
 const {middle,piece,lift,front,fit,run,tag}=kit;

 // `list`: casas que acendem. `src` é o ícone, em `at`, na medida dos rolos.
 function acende(tone,list,src,at){
  const layer=document.createElement('div');let live=true;layer.className='kr-trio kr-power';
  const parts=list.map((i,k)=>{
   const p=middle(i),orb=piece('kr-orb kr-'+tone,p,layer),light=lift(i,layer,()=>{if(live)cells[i].classList.add('kr-out');});
   run(orb,[{scale:.6,opacity:0},{scale:1.02,opacity:1,offset:.6},{scale:1}],260);
   // Um passinho na direção do ícone, uma peça de cada vez.
   const dx=(at[0]-p[0])*.09,dy=(at[1]-p[1])*.09;
   run(light,[{transform:'none'},{transform:`translate(${dx}px,${dy}px) scale(1.05)`,offset:.18},{transform:'none',offset:.36},{transform:'none'}],1500,{iterations:Infinity,delay:300+k*170,easing:'ease-in-out',fill:'none'});
   tag(i,layer); // A casa ×N continua valendo: o selo fica à vista por cima do medalhão.
   return {i,orb,light};
  });
  const icon=piece('kr-jewel kr-'+tone,at,layer);icon.innerHTML=`<img alt="" src="${src}">`;
  run(icon,[{scale:.25,opacity:0},{scale:1.22,opacity:1,offset:.6},{scale:1}],320);
  fit();front.append(layer);coins.offer();fc.kingSet('happy');
  return {tone,src,layer,parts,icon,off(){live=false;tira(layer);for(const {i} of parts)cells[i].classList.remove('kr-out');}};
 }
 async function solta({tone,src,parts,icon},counter){
  fc.hap?.('spinPress');run(counter,[{scale:1},{scale:.86},{scale:1}],240,{fill:'none'});
  for(const {light} of parts)light.getAnimations().forEach(n=>n.cancel());
  if(reduced()){icon.remove();return;}
  const scale=stage.getBoundingClientRect().width/stage.offsetWidth||1;
  coins.swap();fc.kingSet('tap');
  const from=icon.getBoundingClientRect(),fly=document.createElement('img'),w=from.width;
  fly.src=src;fly.alt='';fly.className='kr-jewel-fly';fly.style.cssText=`left:${from.x}px;top:${from.y}px;width:${w}px;height:${w}px`;document.body.append(fly);icon.remove();
  try{
   const t0=performance.now(),sx=from.x+w/2,sy=from.y+w/2;
   // O alvo se mexe com o King: a cada quadro o ícone mira a joia de agora.
   await new Promise((resolve,reject)=>{
    const tick=()=>{try{
     const u=Math.min(1,(performance.now()-t0)/FLY),e=u<.16?-.06*Math.sin(u/.16*Math.PI):Math.pow((u-.16)/.84,1.7),[hx,hy]=beam.spot(tone),s=1+.3*Math.sin(Math.min(1,u*1.6)*Math.PI)-.62*u;
     fly.style.transform=`translate(${(hx-sx)*e-34*scale*Math.sin(Math.PI*u)}px,${(hy-sy)*e}px) rotate(${360*u*u}deg) scale(${s})`;
     if(u<1&&!document.hidden)requestAnimationFrame(tick);else resolve();
    }catch(e){reject(e);}};
    requestAnimationFrame(tick);setTimeout(resolve,FLY+400);
   });
  }finally{fly.remove();}
  coins.cast();fc.hap?.('impact');beam.shine(tone);
  await later(HIT);
 }
 // Cada peça sai de `from` e pousa em `to`, na medida dos rolos; as duas sobem e se cruzam, cada uma por um lado.
 // `size`: quanto ela mede em cada ponta. A que some no King encolhe; a que vem dele cresce.
 async function cruza({tone,layer},moves){
  if(reduced())return later(260);
  // A tela redesenha as casas quando o giro trava: sem isto, a peça antiga aparecia por baixo da que voa.
  for(const {part} of moves)cells[part.i].classList.add('kr-out');
  moves.forEach(({part,from,to,size=[1,1]},k)=>{
   const home=middle(part.i),dx=to[0]-from[0],dy=to[1]-from[1],side=.3,frames=Array.from({length:13},(_,n)=>{
    const u=n/12,e=u*u*(3-2*u),h=Math.sin(Math.PI*u),g=size[0]+(size[1]-size[0])*e;
    const move=`translate(${from[0]-home[0]+dx*e-dy*side*h}px,${from[1]-home[1]+dy*e+dx*side*h-16*h}px)`,opacity=Math.min(1,g*2.5);
    return {light:{opacity,transform:`${move} rotate(${(k?-9:9)*Math.sin(2*Math.PI*u)}deg) scale(${g*(1+.3*h)})`},orb:{opacity,transform:`${move} scale(${g*(1+.16*h)})`}};
   });
   part.light.style.zIndex=k?2:3;
   run(part.light,frames.map(f=>f.light),CROSS,{...end,easing:'linear'});run(part.orb,frames.map(f=>f.orb),CROSS,{...end,easing:'linear'});
  });
  await later(CROSS);
  coins.land();fc.hap?.('lastStop');
  for(const {to,size} of moves)if(!(size?.[1]<1))for(let n=0;n<9;n++){
   const s=piece('kr-spark kr-'+tone,to,layer),a=n*Math.PI*2/9+.2,far=58+n%3*16;
   run(s,[{transform:'scale(1.2)'},{transform:`translate(${Math.cos(a)*far}px,${Math.sin(a)*far}px) scale(.2)`,opacity:0}],430,end);
  }
 }
 async function assenta({layer},parts){
  await new Promise(resolve=>{requestAnimationFrame(()=>requestAnimationFrame(resolve));setTimeout(resolve,120);});
  for(const {i,light,orb} of parts){
   if(!reduced())cells[i].classList.add('kr-out');
   const [w,h]=light.style.scale.split(' ').map(Number);
   run(light,[{scale:`${w*1.1} ${h*.88}`},{scale:`${w*.96} ${h*1.06}`,offset:.5},{scale:`${w} ${h}`}],REST,end);run(orb,[{opacity:1},{opacity:0}],REST,end);
  }
  await later(REST);
  for(const {i,light,orb} of parts){cells[i].classList.remove('kr-out');light.remove();orb.remove();}
  setTimeout(()=>tira(layer),320);
 }
 // Uma peça a mais dentro da cena: a que o King manda no lugar do vilão.
 const nova=({tone,layer},i)=>({i,orb:piece('kr-orb kr-'+tone,middle(i),layer),light:lift(i,layer,()=>{})});
 // Ponto da tela na medida dos rolos.
 const local=([x,y])=>{const c=cells[0],r=c.getBoundingClientRect(),s=r.width/c.offsetWidth||1;return [(x-r.x)/s+c.offsetLeft,(y-r.y)/s+c.offsetTop];};
 return {acende,solta,cruza,assenta,nova,local};
}
