// A slot atual: grade, prêmios, balas, Good Luck, escudos e vilões.
const test=require('node:test'),assert=require('node:assert/strict');
const e=require('../cloud/engine.cjs'),park=require('../cloud/park.cjs'),{villainRound,tonyLimit}=require('../cloud/villains.cjs');
const {resourceDie}=require('../cloud/villain-dice.cjs');
const seeded=n=>()=>((n=(Math.imul(n,1664525)+1013904223)>>>0)/2**32);
const DULL=[0,2,6,8,10,2,6,0,8]; // nenhuma linha paga
const player=(extra={})=>({balanceUnits:1000000,peaches:0,peachBank:{count:0,units:0},...extra});
const cells=(g,s)=>g.flatMap((v,i)=>v===s?[i]:[]);

test('cinco símbolos pagam a tabela atual: coluna 1×, linha 2×, diagonal 3×, tela cheia 10×',()=>{
 assert.deepEqual(e.CASH.map(i=>e.slotSymbols()[i].pay),[.7,.5,1,1.5,.3]);
 const mult=[2,2,2,3,3,1,1,1];
 for(const bet of e.BETS)for(const s of e.CASH){
  e.ALL_LINES.forEach((line,li)=>{
   const g=[5,11,5,11,5,11,5,11,5];line.forEach(i=>g[i]=s);
   const r=e.evaluate(g,bet);
   assert.equal(e.units(r.win),Math.round(e.units(bet)*Math.round(e.profile.PAYS[s]*10)*mult[li]/10));
   assert.deepEqual(r.lines,[li]);assert.deepEqual(r.cells,[...line].sort((a,b)=>a-b));
  });
  const full=e.evaluate(Array(9).fill(s),bet);assert.ok(full.full);
  assert.equal(e.units(full.win),Math.round(e.units(bet)*Math.round(e.profile.PAYS[s]*10)*15));
 }
 for(const s of [1,3,4,5,7,9,11,12,13,14])assert.equal(e.evaluate(Array(9).fill(s),10).win,0);
});

test('a conta do motor é a mesma das regras do banco em 100 mil grades',()=>{
 // Mesma fórmula de v7Sum(m,true) em firestore.rules.
 const rand=seeded(44119),pool=[-1,0,2,5,6,8,10,11];
 for(let n=0;n<100000;n++){
  const g=Array.from({length:9},()=>pool[Math.floor(rand()*pool.length)]),bet=e.BETS[n%e.BETS.length];
  const m=e.ALL_LINES.map(l=>l.every(i=>g[i]===g[l[0]])?g[l[0]]:-1),w=m.concat([m[0],m[1],m[2],m[3],m[3],m[4],m[4]]);
  const count=s=>15-w.filter(x=>x!==s).length;
  const sum=count(10)*3+count(2)*5+count(0)*7+count(6)*10+count(8)*15;
  assert.equal(e.units(e.evaluate(g,bet).win),Math.floor(e.units(bet)*sum*(new Set(g).size===1?10:1)/10+.5));
 }
});

test('festa, grande e super dependem da aposta, nunca do valor em moedas',()=>{
 for(const bet of e.BETS)for(const [ratio,id]of [[.6,'regular'],[1,'regular'],[19.99,'regular'],[20,'big'],[34.99,'big'],[35,'mega'],[49.99,'mega'],[50,'super'],[200,'super']])
  assert.equal(e.tier(bet*ratio,bet).id,id);
});

test('cada grade usa no máximo três símbolos pagantes; bala só cai em trinca; vilão solto nunca fecha linha',()=>{
 const rng=seeded(99);let one=0,two=0,shots=0;
 for(let n=0;n<30000;n++){
  const x=e.slot(10,0,rng);
  assert.ok(new Set(x.grid.filter(s=>e.CASH.includes(s))).size<=3);
  assert.ok(x.grid.every(s=>s===e.SHIELD||s===e.SHOT||e.CASH.includes(s)||s>=12&&s<=14));
  assert.ok([0,3].includes(cells(x.grid,e.SHOT).length));assert.equal(x.res.peach.length,x.wheelLines.length);shots+=x.wheelLines.length;
  const loose=x.grid.filter(s=>s>=12);assert.ok(loose.length<=2);one+=loose.length===1;two+=loose.length===2;
  assert.ok(!x.tony&&!x.tucker&&!x.ray);assert.deepEqual(x.res,e.evaluate(x.grid,10));
 }
 assert.ok(one>1000&&two>300&&shots>1000,JSON.stringify({one,two,shots}));
});

test('trinca de balas em qualquer linha guarda uma bala; a quinta abre o cofrinho com as apostas guardadas',()=>{
 for(const line of e.ALL_LINES){
  const ready=[...DULL];line.forEach(i=>ready[i]=e.SHOT);
  const third=e.slot(10,3,()=>.5,{count:3,units:7000},{ready});
  assert.equal(third.peaches,4);assert.deepEqual(third.peachBank,{count:4,units:8000});assert.equal(third.wheelUnits,0);
  const p=player({peaches:4,peachBank:{count:4,units:7000}}),s=park.fresh(),x=park.spin(p,s,10,'giro',()=>.5,{ready});
  assert.equal(x.peaches,0);assert.deepEqual(x.peachBank,{count:0,units:0});
  assert.equal(s.wheel.baseUnits,1600);assert.equal(s.wheel.id,'giro');
  assert.throws(()=>park.spin(p,s,10,'outro',()=>.5),{code:'king-rico/round-conflict'});
 }
});

test('o giro que abre o cofrinho sempre paga uma linha, em toda aposta',()=>{
 for(const bet of e.BETS)for(const line of e.ALL_LINES){
  const ready=[...DULL];line.forEach(i=>ready[i]=e.SHOT);
  const x=e.slot(bet,4,()=>0,null,{ready}),shots=cells(ready,e.SHOT);
  const room=e.ALL_LINES.some(l=>l.every(i=>!shots.includes(i)));
  assert.equal(x.res.win>0,room);assert.deepEqual(x.res,e.evaluate(x.grid,bet));assert.deepEqual(cells(x.grid,e.SHOT),shots);
  assert.equal(x.winUnits,e.units(x.res.win));
 }
});

test('prêmio do cofrinho: cinco multiplicadores, pago uma vez só',()=>{
 for(const [draw,mult]of [[0,2],[.4,4],[.7,6],[.9,8],[.99,10]]){
  const s=park.fresh();s.wheel={id:'w',prizeVersion:4,baseUnits:123,pockets:[...park.POCKETS],result:null};
  assert.equal(park.bonus(s,'w',()=>draw),123*mult);assert.equal(s.wheel.result.multiplier,mult);
  assert.equal(park.POCKETS[s.wheel.result.index],mult);assert.equal(park.bonus(s,'w',()=>0),0);
  assert.throws(()=>park.bonus(s,'errado',()=>0),/encerrado/);
 }
});

test('Good Luck usa a mesma tabela, fecha ao menos uma linha e chega a prêmios grandes',()=>{
 const small=e.feature(10,()=>.99);assert.equal(small.rounds.length,5);assert.ok(small.res.win>0&&!small.res.full);
 const rng=seeded(4731),seen={};
 for(let i=0;i<20000;i++){
  const f=e.feature(10,rng);assert.ok(f.res.win>0&&e.CASH.includes(f.sym));assert.ok(f.grid.every(v=>v===f.sym||v===-1));
  assert.deepEqual(f.res,e.evaluate(f.grid,10));const id=e.tier(f.res.win,10).id;seen[id]=(seen[id]||0)+1;
 }
 assert.ok(seen.regular>10000&&seen.mega&&seen.super,JSON.stringify(seen));
});

test('escudos: a trinca guarda um; com cinco, vira um giro grátis preso à mesma aposta',()=>{
 const ready=[5,5,5,0,2,6,2,8,10],p=player(),four={...park.fresh(),cedros:4};
 const x=park.spin(p,four,10,'a',()=>.99,{ready});assert.equal(x.cedarAward,1);assert.equal(four.cedros,5);assert.ok(!x.freeSpinAward);
 const y=park.spin(p,four,10,'b',()=>.99,{ready});assert.ok(y.freeSpinAward);assert.equal(four.cloverFreeSpinId,'b');assert.equal(park.spinCost(four,10),0);
 assert.throws(()=>park.spinCost(four,100),/aposta/);
 const again=park.spin(p,four,10,'c',()=>.99,{ready});assert.ok(again.freeSpin&&again.freeSpinAward);
 const last=park.spin(p,four,10,'d',()=>.99,{ready:DULL});assert.ok(last.freeSpin&&!last.freeSpinAward);assert.equal(park.spinCost(four,10),1000);
});

test('vilões ocupam qualquer uma das oito linhas, sem pagar nem dar bônus',()=>{
 for(const [kind,face]of [['tony',12],['tucker',13],['ray',14]])for(let line=0;line<8;line++){
  let first=true;const s={...park.fresh(),cedros:kind==='ray'?3:0},p=player({peaches:2,peachBank:{count:2,units:751}});
  const x=park.spin(p,s,10,'id',()=>first?(first=false,(line+.5)/8):.5,{villain:()=>({kind})});
  assert.deepEqual(x.res.cells,e.ALL_LINES[line]);assert.deepEqual(cells(x.grid,face),[...e.ALL_LINES[line]].sort((a,b)=>a-b));
  assert.equal(e.evaluate(x.grid,10).win,0);assert.equal(x.winUnits,0);assert.equal(x.feature,null);assert.ok(x[kind]);
  if(kind!=='tucker'){assert.equal(x.peaches,2);assert.equal(x.peachBank.units,751);}
  if(kind!=='ray')assert.equal(s.cedros,0);
 }
});

test('Tony leva o que o dado mostra: múltiplos da aposta, até cinco, nunca mais que o saldo ou o teto',()=>{
 const rng=seeded(5),seen=new Set();
 for(const balanceUnits of [1000,1300,2999,5000,9000,1000000])for(const budget of [undefined,1000,1500,2900,9000])for(let n=0;n<60;n++){
  const p=player({balanceUnits}),{tony}=villainRound(p,park.fresh(),10,'tony',rng,budget);
  assert.ok(tony.stolenUnits<=tonyLimit(p,park.fresh(),10,budget)&&tony.stolenUnits<=balanceUnits-1000&&tony.stolenUnits<=5000);
  assert.equal(tony.stolenUnits,(tony.dice?.value||0)*1000);assert.equal(tony.hits.reduce((a,b)=>a+b),tony.stolenUnits);
  if(balanceUnits===1000000&&!budget)seen.add(tony.dice.value);
 }
 assert.deepEqual([...seen].sort(),[0,1,2,3,4,5]);
});

test('Tucker e Ray levam só do estoque que existe, exatamente o valor do dado',()=>{
 const rng=seeded(8);
 for(const kind of ['tucker','ray'])for(let stock=0;stock<=5;stock++)for(let n=0;n<40;n++){
  const s={...park.fresh(),cedros:kind==='ray'?stock:0},p=player(kind==='tucker'?{peaches:stock,peachBank:{count:stock,units:stock*251}}:{});
  const x=villainRound(p,s,10,kind,rng),ev=x[kind];
  if(!stock){assert.equal(ev.dice,undefined);assert.equal(ev.stolen,0);continue;}
  assert.equal(ev.stolen,ev.dice.value);assert.equal(ev.dice.value,ev.dice.faces[ev.dice.index]);assert.ok(ev.dice.faces.every(v=>v>=0&&v<=stock));
  if(kind==='ray')assert.equal(s.cedros,stock-ev.stolen);
  else{assert.equal(x.peaches,stock-ev.stolen);assert.equal(x.peachBank.units,(stock-ev.stolen)*251);}
 }
});

test('o escudo barra Tony e Tucker, troca só o retrato do meio e pode até fechar uma linha',()=>{
 let wins=0,misses=0;
 for(const kind of ['tony','tucker'])for(let seed=1;seed<=200;seed++){
  const p=player({peaches:3,peachBank:{count:3,units:3000}}),s={...park.fresh(),cedros:2},x=villainRound(p,s,10,kind,seeded(seed)),d=x.defense,face=kind==='tony'?12:13;
  assert.equal(d.against,kind);assert.equal(s.cedros,1);assert.equal(cells(d.beforeGrid,face).length,3);assert.equal(cells(x.grid,face).length,2);
  assert.deepEqual(x.grid.flatMap((v,i)=>v!==d.beforeGrid[i]?[i]:[]),[d.cell]);assert.equal(x.grid[d.cell],d.replacement);
  assert.deepEqual(x.res,e.evaluate(x.grid,10));assert.equal(x.winUnits,e.units(x.res.win));
  assert.equal(x.peaches,3);assert.deepEqual(x.peachBank,p.peachBank);assert.equal(x[kind].dice,undefined);assert.equal(x[kind].stolenUnits||x[kind].stolen||0,0);
  x.winUnits?wins++:misses++;
 }
 assert.ok(wins&&misses);
 const s={...park.fresh(),cedros:3},x=villainRound(player(),s,10,'tucker',()=>.5);
 assert.equal(x.defense,undefined);assert.equal(s.cedros,3,'sem bala guardada não se gasta escudo');
});

test('na prévia o escudo sempre fecha uma trinca: a peça nova iguala a linha que cruza o vilão do meio',()=>{
 const lines=new Set(),rng=seeded(31);
 for(const kind of ['tony','tucker'])for(let n=0;n<200;n++){
  const x=villainRound(player({peaches:3,peachBank:{count:3,units:3000}}),{...park.fresh(),cedros:2},10,kind,rng,undefined,true),d=x.defense;
  assert.equal(cells(x.grid,kind==='tony'?12:13).length,2,'só o do meio sai');assert.equal(x.res.lines.length,1);
  const line=e.ALL_LINES[x.res.lines[0]];assert.ok(line.includes(d.cell)&&line.every(c=>x.grid[c]===d.replacement));assert.ok(x.winUnits>0);lines.add(d.line);
 }
 assert.equal(lines.size,8);
});

test('o dado de recursos tem lados equilibrados e resultado uniforme',()=>{
 assert.equal(resourceDie(0,()=>{throw Error('não sorteia');}),null);
 for(let n=1;n<=5;n++){
  const totals=Array(n+1).fill(0);
  for(let offset=0;offset<=n;offset++)for(let index=0;index<6;index++){
   const draws=[(offset+.01)/(n+1),...Array(5).fill(.999),(index+.01)/6],d=resourceDie(n,()=>draws.shift());
   const counts=Array.from({length:n+1},(_,v)=>d.faces.filter(x=>x===v).length);
   assert.ok(Math.max(...counts)-Math.min(...counts)<=1);totals[d.value]++;
  }
  assert.ok(totals.every(v=>v===6));
 }
});
