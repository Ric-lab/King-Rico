const test=require('node:test'),assert=require('node:assert/strict');
const e=require('../cloud/engine.cjs'),park=require('../cloud/park.cjs');
const seeded=n=>()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/2**32);
const drawsFor=g=>g.flatMap(s=>s===11?[0]:[.99,(e.circusProfile.WEIGHTS_V8.slice(0,s).reduce((a,b)=>a+b,0)+e.circusProfile.WEIGHTS_V8[s]/2)/e.circusProfile.WEIGHTS_V8.reduce((a,b)=>a+b,0)]);
test('v8 each of eight wheel trios deposits one credit; no singleton or controller is drawn',()=>{
 for(let li=0;li<8;li++){
  const draws=[...drawsFor([11,0,2,6,8,10,2,6,0]),.5,(li+.5)/8];
  const x=e.slot(10,3,()=>draws.shift()??.99,{count:3,units:3000},8);
  assert.deepEqual(x.wheelLines,[li]);assert.deepEqual(x.res.peach,[e.ALL_LINES[li][1]]);
  assert.equal(x.grid.filter(s=>s===11).length,3);assert.ok(e.ALL_LINES[li].every(i=>x.grid[i]===11));
  assert.equal(x.peaches,4);assert.deepEqual(x.peachBank,{count:4,units:4000});
  const d=[...drawsFor([11,0,2,6,8,10,2,6,0]),.5,(li+.5)/8];
  const fifth=e.slot(10,4,()=>d.shift()??.99,{count:4,units:7000},8);
  assert.equal(fifth.wheelUnits,8000);assert.equal(fifth.peaches,0);assert.equal(fifth.grid.filter(s=>s===11).length,3);
 }
 const rng=seeded(8891);
 for(let n=0;n<30000;n++){
  const x=e.slot(10,0,rng,null,8);assert.ok(!x.grid.includes(15));
  assert.ok([0,3].includes(x.grid.filter(v=>v===11).length));assert.equal(x.res.peach.length,x.wheelLines.length);
 }
 assert.equal(e.slotSymbols(8)[15].active,false);assert.ok(e.slotSymbols(7)[15].w>0,'Legacy controller receipts remain supported');
});
test('v8 simulation keeps balances/bank consistent through villains, wheel awards and free spins',()=>{
 const rng=seeded(803),s=park.fresh(),p={balanceUnits:1e9,peaches:0,peachBank:{count:0,units:0}};let trios=0;
 for(let n=0;n<10000;n++){
  const cost=park.spinCost(s,10,8),x=park.spin(p,s,10,String(n),rng,8);
  assert.ok(!x.grid.includes(15));assert.ok(!s.royal);assert.ok(!x.controllerLines?.length);
  if(x.wheelLines?.length){trios++;assert.equal(x.res.peach.length,1);}
  p.balanceUnits+=x.winUnits-cost-(x.tony?.stolenUnits||0);p.peaches=x.peaches;p.peachBank=x.peachBank;
  assert.equal(p.peachBank.count,p.peaches);
  if(s.wheel){p.balanceUnits+=park.bonus(s,s.wheel.id,rng);s.wheel=null;}
 }
 assert.ok(trios>100);
});

test('v9 grid holds at most three paying symbols and pays the v9 table',()=>{
 const engine=e,rng=seeded(99),cash=engine.cashIds(9);
 for(let i=0;i<20000;i++){const x=engine.slot(10,0,rng,null,9);assert.ok(new Set(x.grid.filter(s=>cash.includes(s))).size<=3,JSON.stringify(x.grid));}
 assert.deepEqual(engine.slotSymbols(9).filter((s,i)=>cash.includes(i)).map(s=>s.pay),[.7,.5,1,1.5,.3]);
 assert.equal(engine.evaluate([6,6,6,2,8,10,0,2,8],10,9).win,20);
});
