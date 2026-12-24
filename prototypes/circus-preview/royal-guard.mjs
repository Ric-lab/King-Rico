// O escudo em ação: a mesma cena da troca de peças (royal-power.mjs), em azul (pedido do dono). O vilão do meio acende com o
// escudo pulsando na divisa da casa, o escudo salta para a joia da coroa, o raio azul varre os rolos e o King troca o vilão pela
// peça que fecha a trinca. O giro, o contador e o aviso vermelho são de ui/park/defense.js.
import {shield} from './royal-art.mjs';
import {GLOW,later} from './royal-power.mjs';
import {record} from '../../ui/park/motion.js';

// Os três vilões aparecem riscados de vermelho antes de o escudo responder.
const WARN=600;

export function installGuard(fc,{stage,middle,power,beam}){
 // `ler`: tempo da frase da aula. `calm` apaga o risco vermelho, `spend` baixa o contador, `swap` põe a peça nova na grade.
 return async({cell,ler,calm,spend,swap})=>{
  await later(WARN);calm();
  // Como a joia entre duas peças, o escudo fica na divisa e não tapa o vilão.
  const [x,y,column]=middle(cell),step=middle(3)[1]-middle(0)[1],home=[x,y];
  const scene=power.acende('blue',[cell],shield,[x,y+step*(cell>5?-.5:.5),column]);record(fc,'defense:light');
  await later(GLOW+ler);spend();
  const [villain]=scene.parts;let coming;
  try{
   await power.solta(scene,stage.querySelector('.park-key-count-shield'));record(fc,'defense:beam');
   await swap();
   coming=power.nova(scene,cell);
   const crown=power.local(beam.spot('blue'));
   await power.cruza(scene,[{part:coming,from:crown,to:home,size:[.2,1]},{part:villain,from:home,to:crown,size:[1,.2]}]);
  }catch(e){console.error(e);await swap();} // O escudo já foi gasto: se o efeito falhar, a peça entra do mesmo jeito.
  record(fc,'defense:land');
  if(coming){villain.light.remove();villain.orb.remove();}
  await power.assenta(scene,[coming||villain]);
 };
}
