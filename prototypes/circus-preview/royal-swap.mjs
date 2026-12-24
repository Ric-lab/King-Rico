// Troca de peças, no meio da jogada: as trincas e cascatas acabaram e há joia guardada. As duas peças que fazem a trinca
// acendem em verde, com a joia pulsando entre elas, e quase um segundo depois o King usa o cetro sozinho: elas trocam de lugar
// (pedido do dono). Um toque nos rolos, e só neles, adianta. No automático é igual.
// O prêmio daqui soma no total da rodada (royal-ui.mjs): o saldo recebe uma vez só, no fim.
// A carteira (swap.mjs) já escolheu a troca; aqui só se mostra. A cena é a mesma do escudo (royal-power.mjs).
import {gem} from './royal-art.mjs';
import {GLOW,later} from './royal-power.mjs';
import {record} from '../../ui/park/motion.js';

// A joia fica no meio das duas vizinhas, em casas.
export const spot=(a,b)=>[(a%3+b%3)/2,(Math.floor(a/3)+Math.floor(b/3))/2];

export function installSwap(fc,{cloud,stage,middle,power}){
 const at=([x,y])=>{const o=middle(0),w=middle(8);return [o[0]+(w[0]-o[0])*x/2,o[1]+(w[1]-o[1])*y/2,1];};
 const self={glow:GLOW,play};

 function light(o,touched){
  const scene=power.acende('green',[o.a,o.b],gem,at(spot(o.a,o.b)));scene.layer.classList.add('kr-offer');
  // As setas da joia apontam para as duas peças.
  if(o.b-o.a===3)scene.icon.firstChild.style.rotate='90deg';
  // Todo o vidro dos rolos é o botão; a joia só mostra onde olhar. Arrastar o dedo, como em jogo de trocar peças, também vale.
  const all=scene.button=document.createElement('button');all.type='button';all.className='kr-swap';all.setAttribute('aria-label','A joia vai trocar estas duas peças. Toque para adiantar');
  // As nove casas e nada mais: a camada dos rolos vai do saldo ao SPIN e deixava o King e o cetro tocáveis.
  const [x0,y0]=middle(0),[x8,y8]=middle(8),w=(x8-x0)/2,h=(y8-y0)/2;
  all.style.cssText=`left:${x0-w/2}px;top:${y0-h/2}px;width:${w*3}px;height:${h*3}px`;
  all.onclick=all.onpointerup=touched;scene.layer.append(all);
  return scene;
 }
 // Acende, espera e troca. `confirmed` recebe o recibo assim que ele vale, antes dos efeitos: se um deles falhar, o prêmio já está contado.
 // Se o pedido falhar, as peças apagam, a joia continua guardada e a rodada fecha com o que já tinha pago.
 // `aula`: a 1ª aula, que põe a frase na tela e dá tempo de ler. A do escudo já falou antes.
 async function play(o,aula,confirmed){
  let touch;const touched=new Promise(resolve=>touch=resolve),scene=light(o,touch);let reply;
  // O pedido sai já: quando o brilho acaba, a resposta está na mão, mesmo na conta Google.
  const asked=cloud.swap(o.id);asked.catch(()=>{});
  record(fc,'swap:offer',{cells:[o.a,o.b]});if(aula)fc._aula.mostra(1);
  await Promise.race([touched,later(self.glow+(aula?fc._aula.ler:0))]);
  while(document.hidden)await later(300);
  try{reply=await asked;}
  catch(e){scene.off();fc._aula?.some();fc.setState({auto:false});cloud.error(e);return null;}
  const x=reply.outcome;
  fc._cloudSpin=reply;confirmed(x);
  record(fc,'swap:start',{cells:[o.a,o.b]});scene.button.remove();
  fc._parkHoldAward(reply); // Escudo ganho na troca: o contador espera ele pousar.
  fc.setState({peaches:x.peaches},()=>fc._parkRefresh?.());
  try{
   await power.solta(scene,stage.querySelector('.park-key-count-wheel'));
   const [a,b]=scene.parts,p=middle(o.a),q=middle(o.b);
   await power.cruza(scene,[{part:a,from:p,to:q},{part:b,from:q,to:p}]);
  }catch(e){console.error(e);} // A joia já foi gasta: se o efeito falhar, a troca pousa e paga do mesmo jeito.
  record(fc,'swap:land');fc._aula?.some();fc.setState({grid:x.grid.slice()});
  await power.assenta(scene,scene.parts);
  return reply;
 }
 return self;
}
