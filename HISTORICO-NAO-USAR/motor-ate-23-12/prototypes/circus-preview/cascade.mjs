import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';

const lines=engine.ALL_LINES, cash=engine.cashIds(9);
export function cascade(start,bet,version,rng,spinX){
 const hits=Array(9).fill(0),steps=[];
 let grid=start.slice(),baseUnits=0;
 for(let n=0;n<32;n++){
  const result=engine.evaluate(grid,bet,version);
  const ammo=n===0?lines.filter(l=>l.every(c=>grid[c]===11)):[];
  if(ammo.length)result.cells=[...new Set([...result.cells,...ammo.flat()])];
  if(!result.cells.length)return {steps,grid,spinX,baseUnits,units:baseUnits*spinX};
  const marks=hits.map(h=>h?2**Math.min(h,3):1);
  let tenths=0;
  for(const i of result.lines){
   const line=lines[i],pay=engine.slotSymbols(version)[grid[line[0]]].pay;
   tenths+=Math.round(pay*10)*engine.lineMultiplier(i,version)*Math.max(...line.map(c=>marks[c]));
  }
  const units=Math.round(engine.units(bet)*tenths*(result.full?10:1)/10);
  baseUnits+=units;
  const next=[],from=[];
  for(const i of result.cells)if(grid[i]!==11)hits[i]++;
  for(let col=0;col<3;col++){
   let dst=6+col;
   for(let src=dst;src>=0;src-=3){
    if(result.cells.includes(src))continue;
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
  steps.push({ammo,cells:result.cells,lines:result.lines,units,marks,from,next});
  grid=next;
 }
 if(engine.evaluate(grid,bet,version).win)throw Error('Cascata sem término');
 return {steps,grid,spinX,baseUnits,units:baseUnits*spinX};
}

// Run each candidate on a private copy. Rejected spins cannot grant shields,
// ammunition, meter progress or a debit. The accepted receipt is saved once.
export function drawRound(p,park,data,rng,guaranteed,cost){
 for(let attempt=0;attempt<128;attempt++){
  const state=structuredClone(park);
  Object.defineProperty(state,'_barSpins',{value:park._barSpins,writable:true,configurable:true});
  const x=parkRules.spin(p,state,data.bet,data.requestId,rng,data.slotVersion,!data.previewForced);
  if(guaranteed&&(!x.res.win||x.tony||x.ray||x.tucker))continue;
  const draw=rng(),spinX=draw<.01?10:draw<.04?5:draw<.16?2:1;
  if(!x.feature&&!x.tony&&!x.ray&&!x.tucker){
   const round=cascade(x.grid,data.bet,data.slotVersion,rng,spinX);
   x.cascade=round;
   state.economyV6.paidUnits+=round.units-x.winUnits;
   x.winUnits=round.units;x.res.win=round.units/100;
  }
  if(guaranteed)state.economyV6.wageredUnits+=cost-engine.units(data.bet);
  if(state.wheel)state.wheel.shots=0;
  for(const key of Object.keys(park))if(!(key in state))delete park[key];
  Object.assign(park,state);park._barSpins=state._barSpins;
  return x;
 }
 throw Error('Giro garantido indisponível. Nenhuma moeda foi debitada.');
}

// Only the accepted round advances Good Luck. Store overflow at the original bet.
export const LUCK_GOAL=50;
export function chargeLuck(park,x,bet,rng){
 const steps=x.cascade?.steps||[];
 const special=new Set([...(x.cedarLines||[]),...(x.controllerLines||[]),...(x.wheelLines||[])]);
 for(const i of steps[0]?.lines||[])special.delete(i);
 const count=steps.reduce((n,s)=>n+s.lines.length,0)+special.size;
 x.triples=count;
 const pending=park.luckCarry||[];
 for(let i=0;i<count;i++)pending.push(engine.units(bet));
 // The coffer and Good Luck each need the stage to themselves.
 // The existing animation uses 0..10. Count on an integer scale, including saved progress.
 const scale=LUCK_GOAL/10;
 let filled=Math.round(park.spins*scale);
 park.luckGoal=LUCK_GOAL;
 const limit=!count||park.wheel||x.royal||x.tony||x.tucker||x.ray?LUCK_GOAL-1:LUCK_GOAL;
 while(filled<limit&&pending.length){
  filled++;
  park.cycleWagerUnits+=pending.shift()/scale;
 }
 park.spins=filled/scale;
 park.luckCarry=pending;
 if(filled!==LUCK_GOAL)return;
 const stake=Math.max(1,Math.floor(park.cycleWagerUnits/10))/100;
 x.feature={...engine.feature(stake,rng,x.slotVersion),bet:stake};
 const bonus=engine.units(x.feature.res.win);
 x.winUnits+=bonus;
 park.economyV6.paidUnits+=bonus;
 if(park.director)park.director.last+=bonus;
}
