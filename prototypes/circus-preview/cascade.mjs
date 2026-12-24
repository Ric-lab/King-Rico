import engine from '../../cloud/engine.cjs';

const lines=engine.ALL_LINES,cash=engine.CASH;
// Peças iguais ligadas: trincas da mesma peça que se CRUZAM, com pelo menos uma casa em comum (X, T, L, cruz, U, H...).
// 5 ou 6 peças: SUPER, paga ×2. 7 ou 8: MEGA, paga ×5. As 9: MAX, paga ×10 (nomes e valores do dono).
// Duas linhas ou colunas iguais lado a lado não se cruzam: são duas trincas comuns (regra do dono).
// Devolve as peças ligadas, a casa onde elas se juntam e quantas vezes o prêmio vale.
export const SUPER=2,MEGA=5,MAX=10;
export function blastOf(grid,won){
 for(const symbol of new Set(won.map(i=>grid[lines[i][0]]))){
  const all=won.filter(i=>grid[lines[i][0]]===symbol).flatMap(i=>lines[i]),cells=[...new Set(all)].sort((a,b)=>a-b);
  if(cells.length===all.length)continue; // Nenhuma casa repetida: nada se cruza.
  const crossed=c=>all.filter(i=>i===c).length,top=Math.max(...cells.map(crossed));
  return {cells,center:crossed(4)===top?4:cells.find(c=>crossed(c)===top),times:cells.length<7?SUPER:cells.length<9?MEGA:MAX};
 }
 return null;
}
// Quanto a casa passa a valer depois de premiar: ×2, ×4, ×8. MEGA deixa a casa em ×5, e dali ela dobra para ×10; MAX deixa em ×10.
export const raise=(mark,times=SUPER)=>times===MAX?10:mark>=8?mark:mark===5?10:times===MEGA?5:mark*2;
// Bis (dono, 24/12): em 70% das vezes, o SUPER, o MEGA ou o MAX é seguido de mais uma trinca, para a rodada não ir da
// explosão ao nada. É um agrado, não outro prêmio máximo: vem uma vez por rodada, começa com uma trinca só e tudo que
// paga depois da explosão vale, no máximo, o mesmo que ela.
export const ENCORE=.7;
const trios=(grid,symbol)=>lines.filter(l=>l.every(c=>grid[c]===symbol));
const draw=rng=>cash[Math.floor(rng()*cash.length)];
// Escudo e joia só contam na grade que caiu do giro, e saem da tela como as outras: caem peças novas e a rodada segue.
// `encore` nulo deixa a queda como vier: é o caso das rodadas com as peças já combinadas.
// `marks` são as casas ×N que a rodada já deixou acesas: a troca com a joia continua delas (swap.mjs).
export function cascade(start,bet,rng,spinX,encore=ENCORE,marks=Array(9).fill(1)){
 const {steps,grid,units}=fall(start.slice(),marks.slice(),0,bet,rng,encore);
 return {steps,grid,spinX,baseUnits:units,units:units*spinX};
}
function fall(grid,marks,n,bet,rng,encore){
 const steps=[];let sum=0;
 for(;n<32;n++){
  const result=engine.evaluate(grid,bet);
  const ammo=n?[]:trios(grid,engine.SHOT),armor=n?[]:trios(grid,engine.SHIELD);
  result.cells=[...new Set([...result.cells,...ammo.flat(),...armor.flat()])];
  if(!result.cells.length)return {steps,grid,units:sum};
  let tenths=0;
  for(const i of result.lines){
   const line=lines[i],pay=engine.SYMBOLS[grid[line[0]]].pay;
   tenths+=Math.round(pay*10)*engine.lineMultiplier(i)*Math.max(...line.map(c=>marks[c]));
  }
  const next=[],from=[],blast=blastOf(grid,result.lines);
  const units=Math.round(engine.units(bet)*tenths*(blast?.times||1)/10);
  sum+=units;
  // Na explosão saem as nove peças e todas as casas ficam marcadas, não só as da trinca.
  const gone=blast?grid.map((_,i)=>i):result.cells;
  const shown=marks.slice();
  for(const i of gone)if(blast||cash.includes(grid[i]))marks[i]=raise(marks[i],blast?.times);
  for(let col=0;col<3;col++){
   let dst=6+col;
   for(let src=dst;src>=0;src-=3){
    if(gone.includes(src))continue;
    next[dst]=grid[src];from[dst]=src;dst-=3;
   }
   for(let src=col-3;dst>=0;dst-=3,src-=3){
    // Only cash in refills. Keep a hostile constant RNG from creating an endless loop.
    const offset=Math.floor(rng()*cash.length);
    next[dst]=cash[offset];from[dst]=src;
    if(n===31)for(let j=1;j<cash.length&&lines.some(l=>l.includes(dst)&&l.every(c=>next[c]===next[dst]));j++)
     next[dst]=cash[(offset+j)%cash.length];
   }
  }
  const step={ammo,armor,cells:result.cells,lines:result.lines,units,marks:shown,blast,from,next};
  steps.push(step);
  if(blast&&encore!=null&&n<31){
   const wanted=rng()<encore?1:0;
   for(let i=0;i<600;i++){
    if(engine.evaluate(step.next,bet).lines.length===wanted){
     const rest=fall(step.next,marks.slice(),n+1,bet,rng,null);
     if(rest.units<=units)return {steps:[...steps,...rest.steps],grid:rest.grid,units:sum+rest.units};
    }
    step.next=Array.from({length:9},()=>draw(rng));
   }
   encore=null; // Sorteio viciado de teste: segue como caiu.
  }
  grid=step.next;
 }
 if(engine.evaluate(grid,bet).win)throw Error('Cascata sem término');
 return {steps,grid,units:sum};
}
// Quanto cada casa vale quando a rodada para. Escudo e joia não marcam casa.
export function marksAfter(round){
 const s=round?.steps.at(-1);if(!s)return Array(9).fill(1);
 const lit=s.blast?null:s.lines.flatMap(i=>lines[i]);
 return s.marks.map((m,i)=>!lit||lit.includes(i)?raise(m,s.blast?.times):m);
}
export function settle(x,round,spinX){
 round.spinX=spinX;round.units=round.baseUnits*spinX;
 x.cascade=round;x.winUnits=round.units;x.res.win=round.units/100;
}

// Desligado a pedido do dono (23/12/2026): as trincas não enchem mais nada. Para religar, true.
export const LUCK_ON=false;
// Só a rodada aceita enche o Good Luck. O que passa da meta fica guardado com a aposta de origem.
export const LUCK_GOAL=50;
export function chargeLuck(park,x,bet,rng,on=LUCK_ON){
 const steps=x.cascade?.steps||[];
 const special=new Set([...(x.cedarLines||[]),...(x.wheelLines||[])]);
 for(const i of steps[0]?.lines||[])special.delete(i);
 const count=steps.reduce((n,s)=>n+s.lines.length,0)+special.size;
 x.triples=count;
 if(!on)return;
 const pending=park.luckCarry||[];
 for(let i=0;i<count;i++)pending.push(engine.units(bet));
 // The existing animation uses 0..10. Count on an integer scale, including saved progress.
 const scale=LUCK_GOAL/10;
 let filled=Math.round(park.spins*scale);
 park.luckGoal=LUCK_GOAL;
 const limit=!count||x.tony||x.tucker||x.ray?LUCK_GOAL-1:LUCK_GOAL;
 while(filled<limit&&pending.length){
  filled++;
  park.cycleWagerUnits+=pending.shift()/scale;
 }
 park.spins=filled/scale;
 park.luckCarry=pending;
 if(filled!==LUCK_GOAL)return;
 const stake=Math.max(1,Math.floor(park.cycleWagerUnits/10))/100;
 x.feature={...engine.feature(stake,rng),bet:stake};
 const bonus=engine.units(x.feature.res.win);
 x.winUnits+=bonus;
 if(park.director)park.director.last+=bonus;
}
