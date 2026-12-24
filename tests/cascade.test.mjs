import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {ENCORE,blastOf,cascade,raise,SUPER,MEGA,MAX,chargeLuck,LUCK_ON} from '../prototypes/circus-preview/cascade.mjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
let seed=123;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
for(const [li,line] of engine.ALL_LINES.entries()){
 const grid=[0,2,6,8,0,2,6,8,0];
 line.forEach(c=>grid[c]=10);
 const round=cascade(grid,10,rng,2);
 assert(round.steps[0].lines.includes(li));
 assert.equal(round.steps[0].units,engine.units(engine.evaluate(grid,10).win));
 assert.equal(round.units,round.steps.reduce((n,s)=>n+s.units,0)*2);
 for(const s of round.steps){
  s.from.forEach((src,i)=>{assert.equal((i-src)%3,0);assert(src<=i);if(src>=0)assert(!s.cells.includes(src));});
 }
 assert.equal(engine.evaluate(round.grid,10).win,0);
}
const cross=cascade([0,2,0,2,2,2,6,2,8],10,()=>0,1);
assert.deepEqual(cross.steps[0].lines,[1,6]);
assert.equal(cross.steps[0].cells.length,5);
assert.equal(cross.steps[1].marks[4],2);
// SUPER, MEGA e MAX: só trincas que se cruzam. As nove saem, e na queda seguinte toda casa vale ×2, ×5 ou ×10.
const shape=(cells,rest=[0,2,8,10])=>Array.from({length:9},(_,i)=>cells.includes(i)?6:rest[(i+Math.floor(i/3))%4]);
const blast=cells=>{const g=shape(cells);return blastOf(g,engine.evaluate(g,10).lines);};
for(const [cells,center] of [[[0,2,4,6,8],4],[[1,3,4,5,7],4],[[0,1,2,4,7],1],[[1,4,6,7,8],7],[[0,3,6,7,8],6],[[0,1,2,3,6],0],[[0,1,2,4,8],0]])
 assert.deepEqual(blast(cells),{cells,center,times:SUPER},String(cells));
for(const [cells,center] of [[[0,1,2,4,6,7,8],4],[[0,2,3,4,5,6,8],4],[[0,1,2,3,5,6,8],0],[[1,2,3,4,5,6,7,8],4],[[0,1,2,3,5,6,7,8],0]])
 assert.deepEqual(blast(cells),{cells,center,times:MEGA},String(cells));
// Uma trinca só, duas linhas ou colunas cheias (vizinhas ou não) ficam de fora.
for(const cells of [[0,1,2],[0,4,8],[0,1,2,3,4,5],[3,4,5,6,7,8],[0,1,3,4,6,7],[1,2,4,5,7,8],[0,1,2,6,7,8],[0,2,3,5,6,8]])assert.equal(blast(cells),null,String(cells));
assert.equal(blastOf([6,6,6,2,2,2,0,8,10],[0,1]),null); // Duas trincas de peças diferentes não se juntam.
// As 512 figuras possíveis: combo é ter uma casa em duas linhas; de 7 casas para cima é MEGA, e as 9 são MAX.
const count={[SUPER]:0,[MEGA]:0,[MAX]:0};
for(let bits=0;bits<512;bits++){
 const cells=[...Array(9).keys()].filter(i=>bits>>i&1),g=shape(cells,[0,2,8,10,0,2,8,10]),won=engine.evaluate(g,10).lines.filter(li=>engine.ALL_LINES[li].every(c=>cells.includes(c)));
 const uses=cells.map(c=>won.filter(li=>engine.ALL_LINES[li].includes(c)).length),found=blastOf(g,won),used=uses.filter(Boolean).length;
 if(!uses.some(n=>n>1)){assert.equal(found,null,String(cells));continue;}
 assert.equal(found.times,used<7?SUPER:used<9?MEGA:MAX,String(cells));assert.equal(found.cells.length,used);
 count[found.times]++;
}
assert(count[SUPER]>38&&count[MEGA]===33&&count[MAX]===1);
assert.deepEqual(blast([0,1,2,3,4,5,6,7,8]),{cells:[0,1,2,3,4,5,6,7,8],center:4,times:MAX});
assert.deepEqual([[1,2],[2,2],[5,2],[10,2],[1,5],[2,5],[5,5],[10,5],[1,10],[8,10]].map(([m,t])=>raise(m,t)),[2,4,10,10,5,5,10,10,10,10]);
for(const [cells,times] of [[[0,2,4,6,8],SUPER],[[0,2,3,4,5,6,8],MEGA],[[0,1,2,3,4,5,6,7,8],MAX]])for(let n=0;n<200;n++){
 const round=cascade(shape(cells),10,rng,1),[first,second]=round.steps;
 assert.deepEqual(first.blast.cells,cells);
 assert(first.from.every(src=>src<0));
 assert.equal(first.units,(times===MAX?1:times)*engine.units(engine.evaluate(shape(cells),10).win)); // Multiplica uma vez só; as nove iguais já vêm ×10 do motor.
 if(second)assert(second.marks.every(m=>m===times));
}
// Bis: em 70% das explosões vem mais uma trinca, uma só; o que paga depois nunca passa do valor da explosão.
for(const cells of [[0,2,4,6,8],[0,2,3,4,5,6,8],[0,1,2,3,4,5,6,7,8]]){
 let more=0;const N=1500;
 for(let n=0;n<N;n++){
  const {steps,grid,baseUnits}=cascade(shape(cells),10,rng,1),tail=steps.slice(1).reduce((s,x)=>s+x.units,0);
  assert.equal(baseUnits,steps[0].units+tail);assert(tail<=steps[0].units);assert.equal(engine.evaluate(grid,10).win,0);
  steps[0].next.forEach(s=>assert(engine.CASH.includes(s)));
  if(steps[1]){more++;assert.equal(steps[1].lines.length,1);}
 }
 assert(Math.abs(more/N-ENCORE)<.045,String(more/N));
 assert.equal(cascade(shape(cells),10,rng,1,0).steps.length,1);
 assert(cascade(shape(cells),10,rng,1,1).steps.length>1);
}
// Peças combinadas (seletor e testes) caem como foram escritas, sem o sorteio do bis.
{const fall=[2,2,2,0,8,10,6,8,0],q=fall.slice(),set=cascade(shape([0,2,4,6,8]),10,()=>((engine.CASH.indexOf(q.shift()??0)+.5)/engine.CASH.length),1,null);
assert.equal(set.steps[0].next.filter(s=>s===2).length,3);}
assert.equal(engine.evaluate(cross.grid,10).win,0);
let model=createPreview({initialBalanceUnits:10000000},rng);
const action=(action,extra)=>({action,requestId:randomUUID(),...extra});
let swaps=0,chains=0;
for(let i=0;i<300;i++){
 const d=action('spin',{game:'circus',bet:10,sure:i%2===0,freeSpinId:model.state().cloverFreeSpinId});
 const r=await model.run(d),x=r.outcome;
 if(d.sure&&!x.freeSpin)assert(x.res.win>0);
 assert.equal(Math.round((r.balanceBefore-r.balanceDebited)*100),x.freeSpin?0:d.sure?5000:1000);
 assert.equal(Math.round((r.baseBalance-r.balanceDebited)*100),x.winUnits-(x.tony?.stolenUnits||0));
 if(x.cascade?.steps.length>1)chains++;
 assert((await model.run(d)).replayed);
 assert.equal(r.park.wheel,null);
 if(x.offer){
  swaps++;
  const back=action('swap',{spinId:x.offer.id});
  if(swaps===3)model=createPreview(model.exportState(),rng);
  const won=await model.run(back);
  assert(won.outcome.winUnits>=1000||won.outcome.cedarAward===1); // Moeda ou um escudo.
  assert((await model.run(back)).replayed);
  await assert.rejects(model.run(action('swap',{spinId:x.offer.id})),/já passou/);
 }
}
assert(swaps&&chains);
console.log({swaps,chains});
const ammo=cascade([11,11,11,0,6,8,6,2,10],10,rng,1);
assert.equal(ammo.steps[0].ammo.length,1);
assert.equal(ammo.steps[0].units,0);
assert(!ammo.grid.includes(11));
// O escudo também sai dos rolos, caem peças novas e a rodada segue. A casa dele não ganha marca.
{const fall=[2,2,2,0,8,10],armor=cascade([5,5,5,0,6,8,6,2,10],10,()=>((engine.CASH.indexOf(fall.shift()??0)+.5)/engine.CASH.length),1);
assert.equal(armor.steps[0].armor.length,1);assert.equal(armor.steps[0].units,0);assert.equal(armor.steps[1].units,1000);
assert.deepEqual(armor.steps[1].marks,Array(9).fill(1));assert(!armor.grid.includes(5));}
const poor=createPreview({initialBalanceUnits:4999},rng);
await assert.rejects(poor.run(action('spin',{game:'circus',bet:10,sure:true})),/insuficientes/);

// Crossing lines, cascades and special lines count once each, regardless of payout.
const meter={spins:0,cycleWagerUnits:0};
function charge(steps,extra={}){
 const x={cascade:{steps},winUnits:0,...extra};
 chargeLuck(meter,x,10,rng,true);
 return x;
}
assert.equal(charge([]).triples,0);
assert.equal(meter.spins,0);
assert.equal(charge([cross.steps[0],{lines:[0]}]).triples,3);
assert.equal(meter.spins,.6);
assert.equal(charge([],{cedarLines:[0],wheelLines:[2]}).triples,2);
assert.equal(meter.spins,1);
for(let i=0;i<40;i++)charge([{lines:[0]}]);
assert.equal(meter.spins,9);
assert.equal(meter.luckGoal,50);
charge([{lines:[0,1,2,3]}]);
assert.equal(meter.spins,9.8);
assert(!charge([]).feature);
const full=charge([{lines:[0,1]}]);
assert.equal(full.feature.bet,10);
assert.equal(meter.spins,10);
assert.deepEqual(meter.luckCarry,[1000]);
assert.equal(engine.units(full.feature.res.win),full.winUnits);

const exact={spins:0,cycleWagerUnits:0};
for(let i=1;i<=50;i++){
 const x={cascade:{steps:[{lines:[0]}]},winUnits:0};
 chargeLuck(exact,x,10,rng,true);
 assert.equal(exact.spins,i/5);
 assert.equal(!!x.feature,i===50);
}

// Desligado pelo dono em 23/12: a trinca é contada, mas não enche nem dispara nada.
assert.equal(LUCK_ON,false);
const off={spins:9.8,cycleWagerUnits:9800},offSpin={cascade:{steps:[{lines:[0,1,2]}]},winUnits:0};
chargeLuck(off,offSpin,10,rng);
assert.deepEqual(off,{spins:9.8,cycleWagerUnits:9800});
assert.equal(offSpin.triples,3);assert(!offSpin.feature);

// A save with an almost full bar plays on normally, and a mounted Good Luck alone does not unlock a scene.
const phaseSave=createPreview({initialBalanceUnits:500000},rng).exportState();
phaseSave.park.spins=9.8;
phaseSave.park.cycleWagerUnits=9800;
const tour=createPreview(phaseSave,rng);
assert(!(await tour.run(action('spin',{game:'circus',bet:10,sure:true}))).outcome.feature);
assert.equal(tour.state().spins,9.8);
const finalSpin=action('spin',{game:'circus',bet:10,force:{grid:[10,10,10,0,2,6,8,0,2],luck:true}});
const receipt=await tour.run(finalSpin);
assert(receipt.outcome.feature);
assert.equal(receipt.park.coinLevel,Math.max(1,Math.floor(receipt.player.balance/1000)-4)); // Só o saldo abre fase.
assert((await tour.run(finalSpin)).replayed);
const levels=createPreview({initialBalanceUnits:599999},rng);
const setBalance=balanceUnits=>levels.run(action('previewBalance',{balanceUnits}));
assert.equal((await levels.run({action:'state'})).park.coinLevel,1);
const unlock=await setBalance(600000);
assert.equal(unlock.park.coinLevel,2);
assert.equal(unlock.player.balance,6000);
assert.equal(unlock.park.nextLevelCoins,7000);
assert.equal((await setBalance(400000)).park.coinLevel,2);
assert.equal(createPreview(structuredClone(levels.exportState()),rng).state().coinLevel,2);
assert.equal((await setBalance(800000)).park.coinLevel,4);
