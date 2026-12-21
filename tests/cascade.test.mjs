import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {cascade} from '../prototypes/circus-preview/cascade.mjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
let seed=123;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
for(const [li,line] of engine.ALL_LINES.entries()){
 const grid=[0,2,6,8,0,2,6,8,0];
 line.forEach(c=>grid[c]=10);
 const round=cascade(grid,10,9,rng,2);
 assert(round.steps[0].lines.includes(li));
 assert.equal(round.steps[0].units,engine.units(engine.evaluate(grid,10,9).win));
 assert.equal(round.units,round.steps.reduce((n,s)=>n+s.units,0)*2);
 for(const s of round.steps){
  s.from.forEach((src,i)=>{assert.equal((i-src)%3,0);assert(src<=i);if(src>=0)assert(!s.cells.includes(src));});
 }
 assert.equal(engine.evaluate(round.grid,10,9).win,0);
}
const cross=cascade([0,2,0,2,2,2,6,2,8],10,9,()=>0,1);
assert.deepEqual(cross.steps[0].lines,[1,6]);
assert.equal(cross.steps[0].cells.length,5);
assert.equal(cross.steps[1].marks[4],2);
assert.equal(engine.evaluate(cross.grid,10,9).win,0);
let model=createPreview({initialBalanceUnits:10000000},rng);
const action=(action,extra)=>({action,requestId:randomUUID(),...extra});
let pigs=0,chains=0;
for(let i=0;i<300;i++){
 const d=action('spin',{game:'circus',bet:10,slotVersion:9,cascade:true,sure:i%2===0,freeSpinId:model.state().cloverFreeSpinId});
 const r=await model.run(d),x=r.outcome;
 if(d.sure&&!x.freeSpin)assert(x.res.win>0);
 assert.equal(Math.round((r.balanceBefore-r.balanceDebited)*100),x.freeSpin?0:d.sure?5000:1000);
 assert.equal(Math.round((r.baseBalance-r.balanceDebited)*100),x.winUnits-(x.tony?.stolenUnits||0));
 if(x.cascade?.steps.length>1)chains++;
 assert((await model.run(d)).replayed);
 if(r.park.wheel){
  pigs++;
  const wheelId=r.park.wheel.id;
  for(let shot=1;shot<=5;shot++){
   const f=action('fire',{shot,wheelId}),hit=await model.run(f);
   assert.equal(hit.shots,shot);
   assert.equal(!!hit.prizeUnits,shot===5);
   if(shot===3)model=createPreview(model.exportState(),rng);
   assert((await model.run(f)).replayed);
   await assert.rejects(model.run(action('fire',{shot,wheelId})));
  }
  await model.run(action('wheel-close',{wheelId}));
 }
}
assert(pigs&&chains);
console.log({pigs,chains});
const ammo=cascade([11,11,11,0,6,8,6,2,10],10,9,rng,1);
assert.equal(ammo.steps[0].ammo.length,1);
assert.equal(ammo.steps[0].units,0);
assert(!ammo.grid.includes(11));
const poor=createPreview({initialBalanceUnits:4999},rng);
await assert.rejects(poor.run(action('spin',{game:'circus',bet:10,slotVersion:9,cascade:true,sure:true})),/insuficientes/);
