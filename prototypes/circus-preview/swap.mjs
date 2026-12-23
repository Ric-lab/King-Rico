// Troca de peças: a trinca de esmeraldas guarda uma joia (até 5). Quando o giro para sem prêmio, uma joia faz
// o King trocar duas peças de lugar e completar uma trinca. Uma troca por giro (regra do dono).
import engine from '../../cloud/engine.cjs';
import {blastOf,cascade} from './cascade.mjs';

export const STOCK=5;
// A cascata depois da troca pode crescer, mas a joia não vale prêmio de festa.
const HIGH=20,TRIES=60;
const swapped=(grid,a,b)=>{const next=grid.slice();[next[a],next[b]]=[next[b],next[a]];return next;};
function worth(grid,bet){
 const lines=engine.evaluate(grid,bet).lines;
 const tenths=lines.reduce((sum,i)=>sum+Math.round(engine.SYMBOLS[grid[engine.ALL_LINES[i][0]]].pay*10)*engine.lineMultiplier(i),0);
 return Math.round(engine.units(bet)*tenths*(blastOf(grid,lines)?.times||1)/10);
}
// Três escudos, joias ou vilões alinhados pela troca não fariam nada, então esse par não serve.
const idle=grid=>engine.ALL_LINES.some(([a,b,c])=>grid[a]===grid[b]&&grid[b]===grid[c]&&!engine.CASH.includes(grid[a]));
// A troca que paga mais. No empate, as duas peças mais próximas, que é a mais fácil de ver.
export function bestSwap(grid,bet){
 let best=null;
 for(let a=0;a<9;a++)for(let b=a+1;b<9;b++){
  if(grid[a]===grid[b])continue;
  const next=swapped(grid,a,b);if(idle(next))continue;
  const units=worth(next,bet),far=Math.hypot(a%3-b%3,Math.floor(a/3)-Math.floor(b/3));
  if(!best||units>best.units||units===best.units&&far<best.far)best={a,b,units,far};
 }
 return best;
}
// Só oferece em giro comum sem prêmio, com joia guardada e quando a troca devolve pelo menos a aposta.
export function offerFor(x,bet,id){
 if(!x.peaches||x.winUnits||x.cascade?.steps.length||x.feature||x.tony||x.tucker||x.ray||x.cedarLines?.length||x.res.peach.length)return null;
 const best=bestSwap(x.grid,bet);
 return best?.units>=engine.units(bet)?{id,bet,a:best.a,b:best.b,grid:x.grid.slice(),spinX:x.cascade?.spinX||1}:null;
}
export function playSwap({grid,a,b,bet,spinX,refill=[]},rng){
 const start=swapped(grid,a,b),queue=refill.map(s=>(engine.CASH.indexOf(s)+.5)/engine.CASH.length),next=()=>queue.shift()??rng();
 let round=null;
 for(let i=0;i<TRIES;i++){
  const one=cascade(start,bet,next,spinX);
  if(!round||one.units<round.units)round=one;
  if(round.units<=engine.units(bet)*spinX*HIGH)break;
 }
 return {grid:start,round};
}
