// Troca de peças, no meio da jogada: as trincas e cascatas acabaram e há joia guardada. As duas peças que fazem a trinca
// acendem em verde, com a joia pulsando entre elas, e quase um segundo depois o King usa o cetro sozinho: elas trocam de lugar
// (pedido do dono). Um toque nos rolos, e só neles, adianta. No automático é igual.
// O prêmio daqui soma no total da rodada (royal-ui.mjs): o saldo recebe uma vez só, no fim.
// A carteira (swap.mjs) já escolheu a troca; aqui só se mostra.
import {gem} from './royal-art.mjs';
import {record} from '../../ui/park/motion.js';

// Milissegundos, sempre em tempo real, também no turbo: é o momento de o olho seguir a joia.
const FLY=380,HIT=130,CROSS=560,REST=150;
// O tempo de o olho achar as duas peças acesas antes de a joia agir.
const GLOW=950;
// A joia fica no meio das duas vizinhas, em casas.
export const spot=(a,b)=>[(a%3+b%3)/2,(Math.floor(a/3)+Math.floor(b/3))/2];

export function installSwap(fc,{cloud,stage,cells,kit,coins,beam,reduced}){
 const {middle,piece,lift,front,fit,run,tag}=kit,later=ms=>new Promise(resolve=>setTimeout(resolve,ms)),end={fill:'both'};
 const counter=()=>stage.querySelector('.park-key-count-wheel');
 const at=([x,y])=>{const o=middle(0),w=middle(8);return [o[0]+(w[0]-o[0])*x/2,o[1]+(w[1]-o[1])*y/2,1];};
 const self={glow:GLOW,play};

 function light(o,touched){
  const layer=document.createElement('div');let live=true;layer.className='kr-trio kr-offer';
  const g=at(spot(o.a,o.b));
  const parts=[o.a,o.b].map((i,k)=>{
   const orb=piece('kr-orb kr-green',middle(i),layer),light=lift(i,layer,()=>{if(live)cells[i].classList.add('kr-out');});
   run(orb,[{scale:.6,opacity:0},{scale:1.02,opacity:1,offset:.6},{scale:1}],260);
   // As duas se chamam: um passinho na direção da joia, de cada vez.
   const p=middle(i),dx=(g[0]-p[0])*.09,dy=(g[1]-p[1])*.09;
   run(light,[{transform:'none'},{transform:`translate(${dx}px,${dy}px) scale(1.05)`,offset:.18},{transform:'none',offset:.36},{transform:'none'}],1500,{iterations:Infinity,delay:300+k*170,easing:'ease-in-out',fill:'none'});
   tag(i,layer); // A casa ×N continua valendo: o selo fica à vista por cima do medalhão.
   return {i,orb,light};
  });
  // Todo o vidro dos rolos é o botão; a joia só mostra onde olhar. Arrastar o dedo, como em jogo de trocar peças, também vale.
  const all=document.createElement('button');all.type='button';all.className='kr-swap';all.setAttribute('aria-label','A joia vai trocar estas duas peças. Toque para adiantar');
  // As nove casas e nada mais: a camada dos rolos vai do saldo ao SPIN e deixava o King e o cetro tocáveis.
  const [x0,y0]=middle(0),[x8,y8]=middle(8),w=(x8-x0)/2,h=(y8-y0)/2;
  all.style.cssText=`left:${x0-w/2}px;top:${y0-h/2}px;width:${w*3}px;height:${h*3}px`;
  all.onclick=all.onpointerup=touched;layer.append(all);
  const jewel=piece('kr-jewel',g,layer);jewel.innerHTML=`<img alt="" src="${gem}">`;
  // As setas da joia apontam para as duas peças.
  if(o.b-o.a===3)jewel.firstChild.style.rotate='90deg';
  run(jewel,[{scale:.25,opacity:0},{scale:1.22,opacity:1,offset:.6},{scale:1}],320);
  fit();front.append(layer);
  return {layer,parts,jewel,button:all,off(){live=false;layer.remove();for(const {i} of parts)cells[i].classList.remove('kr-out');}};
 }
 function sparks(p,layer,n=9){
  for(let k=0;k<n;k++){
   const s=piece('kr-spark kr-green',p,layer),a=k*Math.PI*2/n+.2,far=58+k%3*16;
   run(s,[{transform:'scale(1.2)'},{transform:`translate(${Math.cos(a)*far}px,${Math.sin(a)*far}px) scale(.2)`,opacity:0}],430,end);
  }
 }
 // Acende, espera e troca. `confirmed` recebe o recibo assim que ele vale, antes dos efeitos: se um deles falhar, o prêmio já está contado.
 // Se o pedido falhar, as peças apagam, a joia continua guardada e a rodada fecha com o que já tinha pago.
 async function play(o,aula,confirmed){
  let touch;const touched=new Promise(resolve=>touch=resolve),{layer,parts,jewel,button,off}=light(o,touch),still=reduced();let reply;
  // O pedido sai já: quando o brilho acaba, a resposta está na mão, mesmo na conta Google.
  const asked=cloud.swap(o.id);asked.catch(()=>{});
  coins.offer();fc.kingSet('happy');record(fc,'swap:offer',{cells:[o.a,o.b]});if(aula)fc._aula.mostra(aula);
  await Promise.race([touched,later(self.glow+(aula?fc._aula.ler:0))]);
  while(document.hidden)await later(300);
  try{reply=await asked;}
  catch(e){off();fc._aula?.some();fc.setState({auto:false});cloud.error(e);return null;}
  const x=reply.outcome,scale=stage.getBoundingClientRect().width/stage.offsetWidth||1;
  fc._cloudSpin=reply;confirmed(x);
  record(fc,'swap:start',{cells:[o.a,o.b]});button.remove();
  fc._parkHoldAward(reply); // Escudo ganho na troca: o contador espera ele pousar.
  fc.setState({peaches:x.peaches},()=>fc._parkRefresh?.());fc.hap?.('spinPress');
  run(counter(),[{scale:1},{scale:.86},{scale:1}],240,{fill:'none'});
  for(const {light} of parts)light.getAnimations().forEach(n=>n.cancel());
  if(still){
   jewel.remove();await later(260);
  }else try{
   // 1. A joia salta para a ponta do cetro enquanto o King levanta o braço.
   coins.swap();fc.kingSet('tap');
   const from=jewel.getBoundingClientRect(),fly=document.createElement('img'),w=from.width;
   fly.src=gem;fly.alt='';fly.className='kr-jewel-fly';fly.style.cssText=`left:${from.x}px;top:${from.y}px;width:${w}px;height:${w}px`;document.body.append(fly);jewel.remove();
   const t0=performance.now(),sx=from.x+w/2,sy=from.y+w/2;
   // O alvo se mexe com o King: a cada quadro a joia mira a ponta do cetro de agora.
   await new Promise(resolve=>{
    const tick=()=>{
     const u=Math.min(1,(performance.now()-t0)/FLY),e=u<.16?-.06*Math.sin(u/.16*Math.PI):Math.pow((u-.16)/.84,1.7),[hx,hy]=beam.spot('green'),s=1+.3*Math.sin(Math.min(1,u*1.6)*Math.PI)-.62*u;
     fly.style.transform=`translate(${(hx-sx)*e-34*scale*Math.sin(Math.PI*u)}px,${(hy-sy)*e}px) rotate(${360*u*u}deg) scale(${s})`;
     if(u<1&&!document.hidden)requestAnimationFrame(tick);else resolve();
    };
    requestAnimationFrame(tick);setTimeout(resolve,FLY+400);
   });
   fly.remove();
   // 2. O cetro acende e o facho verde varre os rolos.
   record(fc,'swap:cast');coins.cast();fc.hap?.('impact');
   beam.shine('green');
   await later(HIT);
   // A tela redesenha as casas quando o giro trava: sem isto, a peça antiga aparecia por baixo da que voa.
   for(const i of [o.a,o.b])cells[i].classList.add('kr-out');
   // 3. As duas peças sobem e se cruzam, cada uma por um lado.
   const [p,q]=[middle(o.a),middle(o.b)],dx=q[0]-p[0],dy=q[1]-p[1],side=.3;
   parts.forEach((part,k)=>{
    const s=k?-1:1,frames=Array.from({length:13},(_,n)=>{
     const u=n/12,e=u*u*(3-2*u),h=Math.sin(Math.PI*u),move=`translate(${s*(dx*e-dy*side*h)}px,${s*(dy*e+dx*side*h)-16*h}px)`;
     return {light:{transform:`${move} rotate(${s*9*Math.sin(2*Math.PI*u)}deg) scale(${1+.3*h})`},orb:{transform:`${move} scale(${1+.16*h})`}};
    });
    part.light.style.zIndex=k?2:3;
    run(part.light,frames.map(f=>f.light),CROSS,{...end,easing:'linear'});run(part.orb,frames.map(f=>f.orb),CROSS,{...end,easing:'linear'});
   });
   await later(CROSS);
   coins.land();fc.hap?.('lastStop');for(const i of [o.a,o.b])sparks(middle(i),layer);
  }catch(e){console.error(e);document.querySelector('.kr-jewel-fly')?.remove();} // A joia já foi gasta: se o efeito falhar, a troca pousa e paga do mesmo jeito.
  record(fc,'swap:land');fc._aula?.some();fc.setState({grid:x.grid.slice()});
  await new Promise(resolve=>{requestAnimationFrame(()=>requestAnimationFrame(resolve));setTimeout(resolve,120);});
  // A peça bate, amassa e assenta enquanto o medalhão verde se apaga por baixo dela.
  for(const {i,light,orb} of parts){
   if(!still)cells[i].classList.add('kr-out');
   const [w,h]=light.style.scale.split(' ').map(Number);
   run(light,[{scale:`${w*1.1} ${h*.88}`},{scale:`${w*.96} ${h*1.06}`,offset:.5},{scale:`${w} ${h}`}],REST,end);run(orb,[{opacity:1},{opacity:0}],REST,end);
  }
  await later(REST);
  for(const {i,light,orb} of parts){cells[i].classList.remove('kr-out');light.remove();orb.remove();}
  setTimeout(()=>layer.remove(),320);
  return reply;
 }
 return self;
}
