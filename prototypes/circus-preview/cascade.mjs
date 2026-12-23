import engine from '../../cloud/engine.cjs';

const lines=engine.ALL_LINES,cash=engine.CASH;
// Explosão: duas ou mais trincas da mesma peça ligadas (X, T, L, cruz ou duas linhas coladas) juntam 5 a 8 peças.
// Tela cheia fica de fora, porque ali já sai tudo. Devolve as peças ligadas e a casa onde elas se juntam.
const APART=['0,2','5,7']; // Primeira e última linha, ou coluna: iguais, mas com outra peça no meio.
export function blastOf(grid,won){
 for(const symbol of new Set(won.map(i=>grid[lines[i][0]]))){
  const own=won.filter(i=>grid[lines[i][0]]===symbol),all=own.flatMap(i=>lines[i]),cells=[...new Set(all)].sort((a,b)=>a-b);
  if(own.length<2||cells.length===9||APART.includes(own.join()))continue;
  const crossed=c=>all.filter(i=>i===c).length,top=Math.max(...cells.map(crossed));
  return {cells,center:crossed(4)===top?4:cells.find(c=>crossed(c)===top)};
 }
 return null;
}
export function cascade(start,bet,rng,spinX){
 const hits=Array(9).fill(0),steps=[];
 let grid=start.slice(),baseUnits=0;
 for(let n=0;n<32;n++){
  const result=engine.evaluate(grid,bet);
  const ammo=n===0?lines.filter(l=>l.every(c=>grid[c]===engine.SHOT)):[];
  if(ammo.length)result.cells=[...new Set([...result.cells,...ammo.flat()])];
  if(!result.cells.length)return {steps,grid,spinX,baseUnits,units:baseUnits*spinX};
  const marks=hits.map(h=>h?2**Math.min(h,3):1);
  let tenths=0;
  for(const i of result.lines){
   const line=lines[i],pay=engine.SYMBOLS[grid[line[0]]].pay;
   tenths+=Math.round(pay*10)*engine.lineMultiplier(i)*Math.max(...line.map(c=>marks[c]));
  }
  const units=Math.round(engine.units(bet)*tenths*(result.full?10:1)/10);
  baseUnits+=units;
  const next=[],from=[],blast=blastOf(grid,result.lines);
  // Na explosão saem as nove peças e todas as casas ficam marcadas, não só as da trinca.
  const gone=blast?grid.map((_,i)=>i):result.cells;
  for(const i of gone)if(blast||grid[i]!==engine.SHOT)hits[i]++;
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
  steps.push({ammo,cells:result.cells,lines:result.lines,units,marks,blast,from,next});
  grid=next;
 }
 if(engine.evaluate(grid,bet).win)throw Error('Cascata sem término');
 return {steps,grid,spinX,baseUnits,units:baseUnits*spinX};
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
 // The coffer and Good Luck each need the stage to themselves.
 // The existing animation uses 0..10. Count on an integer scale, including saved progress.
 const scale=LUCK_GOAL/10;
 let filled=Math.round(park.spins*scale);
 park.luckGoal=LUCK_GOAL;
 const limit=!count||park.wheel||x.tony||x.tucker||x.ray?LUCK_GOAL-1:LUCK_GOAL;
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
