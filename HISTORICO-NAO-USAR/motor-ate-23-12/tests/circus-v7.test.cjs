const test=require('node:test'),assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const e=require('../cloud/engine.cjs'),park=require('../cloud/park.cjs'),control=require('../cloud/circus-control-v6.cjs');
const source=fs.readFileSync(path.join(__dirname,'../Fortune Circus.dc.html'),'utf8');
const methods=source.slice(source.indexOf('  lineSymbol(g, line) {'),source.indexOf('  countUp(total, title, modal) {'))+source.slice(source.indexOf('  lineLabels(res, bet, grid) {'),source.indexOf('  barPrize(amount, bet, then, lbls) {'));
const uiRef=vm.runInNewContext(`new (class {money(v){return v.toFixed(2);}${methods}})()`,{
 SYMBOLS:e.SYMBOLS,WILD:9,PEACH:11,PEACH_PAY:25,LINES:e.ALL_LINES,
 globalThis:{KingRicoCloud:{slotVersion:7},KingRicoCircusEconomy:{symbols:e.slotSymbols,pick:e.pick,lineMultiplier:e.lineMultiplier,cashIds:e.cashIds}}
});
const player=()=>({balanceUnits:1000000,peaches:3,peachBank:{count:3,units:751}});

test('v7 five cash symbols, inactive King Rico symbol 7, and directional multipliers (col *1, row *2, diag *3)',()=>{
 assert.deepEqual([10,2,0,6,8].map(i=>e.slotSymbols(7)[i].pay),[.2,.5,1.5,2.5,5]);
 assert.equal(e.slotSymbols(7)[7].pay,0);assert.equal(e.slotSymbols(7)[7].w,0);assert.equal(e.slotSymbols(7)[7].active,false);
 const dirMults=[2,2,2,3,3,1,1,1];
 for(const sym of[10,2,0,6,8]){
  const pay=e.slotSymbols(7)[sym].pay;
  e.ALL_LINES.forEach((line,li)=>{
   const g=[5,11,5,11,5,11,5,11,5];line.forEach(i=>g[i]=sym);
   const expected=Math.round(10*pay*dirMults[li]*100)/100;
   assert.equal(e.evaluate(g,10,7).win,expected);
   assert.equal(uiRef.evaluate(g,10).win,expected);
  });
  assert.equal(e.evaluate(Array(9).fill(sym),10,7).win,Math.round(10*pay*150*100)/100);
 }
 for(const sym of[1,3,4,5,7,9,11,12,13,14,15])assert.equal(e.evaluate(Array(9).fill(sym),10,7).win,0);
});

test('v7 pick and feature never draw inactive symbol 7',()=>{
 let seed=918273;const rng=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32);
 for(let i=0;i<50000;i++)assert.notEqual(e.pick(rng,7),7);
 for(let i=0;i<2000;i++){
  const f=e.feature(10,rng,7);
  assert.ok([0,2,6,8,10].includes(f.sym));
  assert.ok(!f.grid.includes(7));
 }
});

test('v7 Firestore CEL formulas match engine and UI evaluation across 100,000 grids and stakes',()=>{
 let seed=44119;const rand=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32),pool=[-1,0,2,5,6,7,8,10,11,15];
 for(let i=0;i<100000;i++){
  const g=Array.from({length:9},()=>pool[Math.floor(rand()*pool.length)]);
  const bet=e.BETS[i%e.BETS.length],stake=e.units(bet);
  const m=e.ALL_LINES.map(l=>l.every(n=>g[n]===g[l[0]])?g[l[0]]:-1);
  const w=m.concat([m[0],m[1],m[2],m[3],m[3],m[4],m[4]]);
  const v7Sum=(15-w.filter(x=>x!==10).length)*2+(15-w.filter(x=>x!==2).length)*5+(15-w.filter(x=>x!==0).length)*15+(15-w.filter(x=>x!==6).length)*25+(15-w.filter(x=>x!==8).length)*50;
  const celUnits=Math.floor(stake*v7Sum*(new Set(g).size===1?10:1)/10+0.5);
  const eng=e.evaluate(g,bet,7),ui=uiRef.evaluate(g,bet);
  assert.equal(e.units(eng.win),celUnits);
  assert.deepEqual(JSON.parse(JSON.stringify(ui)),eng);
 }
});

test('v7 single-symbol feature CEL formula equals engine evaluation on sparse and full grids',()=>{
 let seed=55201;const rng=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32);
 const v7Pay=s=>s===10?2:s===2?5:s===0?15:s===6?25:s===8?50:0;
 for(const sym of[0,2,6,8,10])for(let n=0;n<10000;n++){
  const g=n===0?Array(9).fill(sym):Array.from({length:9},()=>rng()<.5?sym:-1),stake=[100,250,403,751,1000,10001][n%6];
  const m=e.ALL_LINES.map(l=>l.every(i=>g[i]===g[l[0]])?g[l[0]]:-1);
  const w=m.concat([m[0],m[1],m[2],m[3],m[3],m[4],m[4]]);
  const lines=15-w.filter(x=>x!==sym).length;
  const actual=Math.floor(stake*v7Pay(sym)*lines*(new Set(g).size===1?10:1)/10+0.5);
  assert.equal(actual,e.units(e.evaluate(g,stake/100,7).win));
 }
});

test('v7 controller targets 98% and villains/defenses never introduce symbol 7',()=>{
 const p=player(),s={...park.fresh(),economyV6:{version:1,rounds:10,wageredUnits:100000,paidUnits:98000,tigerUnits:0}};
 assert.equal(control.control(p,s,10,7).budget,0);
 s.economyV6.paidUnits=97500;
 assert.equal(control.control(p,s,10,7).budget,0);
 s.economyV6.paidUnits=100000;
 assert.equal(control.control(p,s,10,7).budget,100000-Math.floor(((100000+1000)*980+999)/1000));
 for(const [kind,r]of[['tony',0],['tucker',.51],['ray',.54]]){
  const s1={...park.fresh(),cedros:kind==='ray'?2:0,economyV6:{...control.freshEconomy(),paidUnits:1000000}};
  const x1=park.spin(player(),s1,10,'v7-'+kind,()=>r,7);
  assert.ok(x1[kind]);assert.ok(!x1.grid.includes(7));
 }
 for(const [kind,r]of[['tony',0],['tucker',.51]]){
  const s2={...park.fresh(),cedros:2,economyV6:{...control.freshEconomy(),paidUnits:1000000}};
  const x2=park.spin(player(),s2,10,'v7-def-'+kind,()=>r,7);
  assert.equal(x2.defense.against,kind);assert.ok(!x2.defense.beforeGrid.includes(7));assert.ok(!x2.grid.includes(7));
 }
});
