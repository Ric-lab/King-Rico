// Troca de peças: a trinca de esmeraldas guarda uma joia (até 5). Quando as trincas e cascatas acabam, com prêmio ou sem,
// uma joia faz o King trocar duas peças vizinhas e completar mais uma trinca. Uma joia por giro (regra do dono, 23/12).
// É a mesma jogada (dono, 24/12): o multiplicador da roleta e as casas ×N que já estavam acesas valem para ela.
import engine from '../../cloud/engine.cjs';
import {blastOf,cascade,marksAfter} from './cascade.mjs';

export const STOCK=5;
// Regra de swipe (dono, 23/12): só com a peça ao lado, na horizontal ou na vertical. Nunca na diagonal nem pulando casa.
export const PAIRS=[[0,1],[1,2],[3,4],[4,5],[6,7],[7,8],[0,3],[3,6],[1,4],[4,7],[2,5],[5,8]];
// Quanto vale um escudo na hora de escolher, em apostas: entre a trinca comum e a boa.
export const SHIELD_WORTH=2;
// A joia não vale prêmio de festa: em apostas, antes do número da roleta. Só passa disso se nenhuma outra troca existir.
const HIGH=20,TRIES=240;
const PLAIN=Array(9).fill(1);
const swapped=(grid,a,b)=>{const next=grid.slice();[next[a],next[b]]=[next[b],next[a]];return next;};
export const shieldLines=grid=>engine.ALL_LINES.flatMap((line,i)=>line.every(c=>grid[c]===engine.SHIELD)?[i]:[]);
function worth(grid,bet,marks){
 const lines=engine.evaluate(grid,bet).lines;
 const tenths=lines.reduce((sum,i)=>sum+Math.round(engine.SYMBOLS[grid[engine.ALL_LINES[i][0]]].pay*10)*engine.lineMultiplier(i)*Math.max(...engine.ALL_LINES[i].map(c=>marks[c])),0);
 return Math.round(engine.units(bet)*tenths*(blastOf(grid,lines)?.times||1)/10);
}
// Joia, vilão ou escudo sem lugar no contador alinhados pela troca não fariam nada: esse par não serve.
const idle=(grid,room)=>engine.ALL_LINES.some(([a,b,c])=>grid[a]===grid[b]&&grid[b]===grid[c]&&!engine.CASH.includes(grid[a])&&!(grid[a]===engine.SHIELD&&room));
// Se existe troca que fecha trinca de dinheiro ou de escudo com lugar no contador, ela acontece, por menor que seja
// (dono, 24/12: "tem horas que tem esmeralda e não faz a troca que poderia"). Entre várias, a que vale mais.
export function bestSwap(grid,bet,{spinX=1,room=0,marks=PLAIN}={}){
 const stake=engine.units(bet);let best=null;
 for(const [a,b] of PAIRS){
  if(grid[a]===grid[b])continue;
  const next=swapped(grid,a,b);if(idle(next,room))continue;
  const units=worth(next,bet,marks)*spinX,shield=shieldLines(next).length>0;if(!units&&!shield)continue;
  const score=units>stake*spinX*HIGH?-units:units+(shield?SHIELD_WORTH*stake:0);
  if(!best||score>best.score)best={a,b,units,shield,score};
 }
 return best;
}
// Vale sobre a grade em que a rodada terminou, depois das trincas e cascatas dela, também quando o escudo barrou um vilão
// ou quando o giro ganhou outro grátis (dono, 24/12): a troca fecha este, e o grátis sai em seguida.
// Vilão que atacou e Good Luck seguem sozinhos: ali a joia fica guardada. `shields` são os que o jogador já tem.
// `floor` é quanto falta para a jogada toda devolver a aposta: a trinca da troca pode ser pequena, o total não.
export function offerFor(x,bet,id,shields=5){
 if(!x.peaches||x.feature||!x.defense&&(x.tony||x.tucker||x.ray))return null;
 const grid=x.cascade?.grid||x.grid,spinX=x.cascade?.spinX||1,marks=marksAfter(x.cascade),best=bestSwap(grid,bet,{spinX,room:5-shields,marks}),floor=engine.units(bet)-x.winUnits;
 return best&&{id,bet,a:best.a,b:best.b,grid:grid.slice(),spinX,...(floor>0?{floor}:{}),...(marks.some(m=>m>1)?{marks}:{})};
}
export function playSwap({grid,a,b,bet,spinX,floor=0,refill=[],marks=PLAIN},rng){
 const start=swapped(grid,a,b),roof=engine.units(bet)*spinX*HIGH,piece=s=>(engine.CASH.indexOf(s)+.5)/engine.CASH.length;
 // Quanto a rodada foge da faixa. Escudo sem prêmio em moeda é rodada boa.
 const off=({units:u})=>u&&u<floor?roof+floor-u:Math.max(0,u-roof);
 let round=null;
 for(let i=0;i<TRIES;i++){
  // As peças que caem são sorteadas até o total devolver a aposta. Se demorar, três iguais caem juntas e fecham outra trinca.
  const again=i<TRIES/2?0:rng(),queue=i?again?[again,again,again]:[]:refill.map(piece),next=()=>queue.shift()??rng();
  const one=cascade(start,bet,next,spinX,refill.length?null:undefined,marks);
  if(!round||off(one)<off(round))round=one;
  if(refill.length||!off(round))break;
 }
 return {grid:start,round,cedarLines:shieldLines(start)};
}
