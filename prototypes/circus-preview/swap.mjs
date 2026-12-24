// Troca de peças: a trinca de esmeraldas guarda uma joia (até 5). Quando a rodada termina, com prêmio ou sem, uma joia
// faz o King trocar duas peças vizinhas e completar mais uma trinca. Uma joia por giro (regra do dono, 23/12).
import engine from '../../cloud/engine.cjs';
import {blastOf,cascade} from './cascade.mjs';

export const STOCK=5;
// Regra de swipe (dono, 23/12): só com a peça ao lado, na horizontal ou na vertical. Nunca na diagonal nem pulando casa.
export const PAIRS=[[0,1],[1,2],[3,4],[4,5],[6,7],[7,8],[0,3],[3,6],[1,4],[4,7],[2,5],[5,8]];
// Quanto vale um escudo na hora de escolher, em apostas: entre a trinca comum e a boa.
export const SHIELD_WORTH=2;
// A cascata depois da troca pode crescer, mas a joia não vale prêmio de festa.
const HIGH=20,TRIES=60;
const swapped=(grid,a,b)=>{const next=grid.slice();[next[a],next[b]]=[next[b],next[a]];return next;};
export const shieldLines=grid=>engine.ALL_LINES.flatMap((line,i)=>line.every(c=>grid[c]===engine.SHIELD)?[i]:[]);
function worth(grid,bet){
 const lines=engine.evaluate(grid,bet).lines;
 const tenths=lines.reduce((sum,i)=>sum+Math.round(engine.SYMBOLS[grid[engine.ALL_LINES[i][0]]].pay*10)*engine.lineMultiplier(i),0);
 return Math.round(engine.units(bet)*tenths*(blastOf(grid,lines)?.times||1)/10);
}
// Joia, vilão ou escudo sem lugar no contador alinhados pela troca não fariam nada: esse par não serve.
const idle=(grid,room)=>engine.ALL_LINES.some(([a,b,c])=>grid[a]===grid[b]&&grid[b]===grid[c]&&!engine.CASH.includes(grid[a])&&!(grid[a]===engine.SHIELD&&room));
// A troca que vale mais entre as que devolvem pelo menos a aposta ou rendem um escudo.
export function bestSwap(grid,bet,{spinX=1,room=0}={}){
 const stake=engine.units(bet);let best=null;
 for(const [a,b] of PAIRS){
  if(grid[a]===grid[b])continue;
  const next=swapped(grid,a,b);if(idle(next,room))continue;
  const units=worth(next,bet)*spinX,shield=shieldLines(next).length>0,score=units+(shield?SHIELD_WORTH*stake:0);
  if((units>=stake||shield&&!units)&&score>(best?.score||0))best={a,b,units,shield,score};
 }
 return best;
}
// Vale sobre a grade em que a rodada terminou, depois das trincas e cascatas dela. Vilão, Good Luck e giro grátis ganho
// têm cena própria e seguem sozinhos: ali a joia fica guardada. `shields` são os escudos que o jogador já tem.
export function offerFor(x,bet,id,shields=5){
 if(!x.peaches||x.feature||x.tony||x.tucker||x.ray||x.defense||x.freeSpinAward)return null;
 const grid=x.cascade?.grid||x.grid,spinX=x.cascade?.spinX||1,best=bestSwap(grid,bet,{spinX,room:5-shields});
 return best&&{id,bet,a:best.a,b:best.b,grid:grid.slice(),spinX};
}
export function playSwap({grid,a,b,bet,spinX,refill=[]},rng){
 const start=swapped(grid,a,b),queue=refill.map(s=>(engine.CASH.indexOf(s)+.5)/engine.CASH.length),next=()=>queue.shift()??rng();
 let round=null;
 for(let i=0;i<TRIES;i++){
  const one=cascade(start,bet,next,spinX,refill.length?null:undefined);
  if(!round||one.units<round.units)round=one;
  if(round.units<=engine.units(bet)*spinX*HIGH)break;
 }
 return {grid:start,round,cedarLines:shieldLines(start)};
}
