const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const engine = require('../cloud/engine.cjs');
const source=fs.readFileSync(path.join(__dirname,'../Fortune Circus.dc.html'),'utf8');
const methods=source.slice(source.indexOf('  lineSymbol(g, line) {'),source.indexOf('  countUp(total, title, modal) {'));
const symbols=vm.runInNewContext('('+source.match(/const SYMBOLS = (\[[\s\S]*?\]);/)[1]+')');
const reference=vm.runInNewContext(`new (class {${methods}})()`,{
  SYMBOLS:symbols,WILD:9,PEACH:11,PEACH_PAY:25,LINES:engine.LINES
});
const plain=value=>JSON.parse(JSON.stringify(value));
function seeded(seed=17843){ return ()=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/2**32;}; }
test('Fingo pays 98% with 10 attainable prize bands when every ball is dropped on a golden pipe',()=>{
  const C=(n,k)=>{let r=1;for(let i=0;i<k;i++)r=r*(n-i)/(i+1);return r;},h=engine.FINGO_HIT;let rtp=0;
  for(let n=5;n<=engine.FINGO_BALLS;n++)rtp+=C(n-1,4)*h**5*(1-h)**(n-5)*engine.fingoMultiplier(n);
  assert.equal(engine.FINGO_MULTIPLIERS.length*3,engine.FINGO_BALLS);assert.ok(Math.abs(rtp-.98)<.0005,String(rtp));
});
test('Fingo always offers a golden target and ends an incomplete round at 30 balls',()=>{
  let previous=null;
  for(let used=0;used<30;used++) {
    const rolled=engine.fingoLegacy(10,previous,'roll','round',undefined,()=>.99);
    assert.ok(rolled.slots.some((n,c)=>!rolled.marks[c] && n===rolled.targets[c]));
    for(let c=0;c<5;c++) assert.ok(rolled.slots[c]>=c*15+1 && rolled.slots[c]<=c*15+15);
    const drop=engine.fingoLegacy(10,rolled,'drop','round',4,()=>.99);
    assert.equal(drop.winUnits,0);assert.equal(drop.ended,used===29);
    previous={...drop,slots:null};
  }
});
test('shared evaluation matches the actual game on 20,000 generated grids',()=>{
  assert.deepEqual(plain(symbols),engine.SYMBOLS);
  const rng=seeded();
  for(let i=0;i<20000;i++) {
    const grid=Array.from({length:9},()=>[0,1,2,3,4,5,6,7,8,9,11,-1][Math.floor(rng()*12)]);
    const bet=engine.BETS[i%engine.BETS.length];
    assert.deepEqual(engine.evaluate(grid,bet),plain(reference.evaluate(grid,bet)));
  }
});
test('wild substitutes normal symbols, but Happeach never pays a line',()=>{
  const normal=[1,9,1,2,3,4,5,6,7];
  assert.equal(engine.evaluate(normal,10).win,12);
  assert.equal(engine.evaluate([11,11,11,2,3,4,5,6,7],10).win,0);
  assert.equal(engine.evaluate(Array(9).fill(1),10).win,600);
});
test('slot caps Happeach per spin and settles the whole special round',()=>{
  const rng=seeded(); let triggered=0;
  for(let i=0;i<2000;i++) {
    const result=engine.slot(2.5,4,rng);
    assert.ok(result.res.peach.length<=2);
    assert.ok(Number.isInteger(result.winUnits));
    if(result.feature){
      triggered++; assert.ok(result.feature.rounds.length>=1 && result.feature.rounds.length<=5);
      assert.ok(result.feature.res.win>=25); assert.ok(result.peaches<5);
      assert.equal(result.winUnits,engine.units(result.res.win)+engine.units(result.feature.res.win));
    }
  }
  assert.ok(triggered>0,'Special rounds must actually execute');
});
test('13-pocket wheel pays the displayed exact, color and Fortune prizes',()=>{
  for(let selected=0;selected<13;selected++) {
    assert.deepEqual(engine.wheel(2.5,selected,()=>0),{target:selected,winUnits:selected===0?6250:2500});
    const miss=engine.wheel(2.5,selected,()=>.99);assert.notEqual(miss.target,selected);assert.equal(miss.winUnits,0);
    if(selected>0) {const color=engine.wheel(2.5,selected,()=>.1);assert.notEqual(color.target,selected);assert.equal(color.winUnits,500);assert.equal(color.target%2,selected%2);}
  }
});
test('coin arithmetic retains cents from fractional slot rewards',()=>{
  assert.equal(engine.units(83.25),8325); assert.equal(engine.coins(8325),83.25);
});
test('daily bonus uses the São Paulo calendar day, prevents duplicates and resets gaps',()=>{
  const now=Date.parse('2026-10-12T01:00:00Z');
  assert.equal(engine.dayKey(now),'2026-10-11');
  assert.deepEqual(engine.bonusFor(null,0,now),{day:'2026-10-11',streak:1,amount:50});
  assert.equal(engine.bonusFor('2026-10-11',1,now).amount,0);
  assert.equal(engine.bonusFor('2026-10-10',6,now).amount,1000);
  assert.equal(engine.bonusFor('2026-10-10',7,now).amount,50);
  assert.equal(engine.bonusFor('2026-10-08',5,now).amount,50);
});
