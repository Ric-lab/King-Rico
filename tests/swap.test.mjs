// Troca de peças com a joia: o King troca duas peças de lugar e completa uma trinca.
// Se dá para trocar, ele troca; e a jogada toda devolve pelo menos a aposta.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {bestSwap,offerFor,playSwap,PAIRS,STOCK} from '../prototypes/circus-preview/swap.mjs';
import {cascade,marksAfter} from '../prototypes/circus-preview/cascade.mjs';

let seed=5;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const act=(action,extra)=>({action,requestId:randomUUID(),...extra});
const spin=(m,force,bet=10)=>m.run(act('spin',{game:'circus',bet,...(force?{force}:{}),freeSpinId:m.state().cloverFreeSpinId}));
const restore=m=>createPreview(JSON.parse(JSON.stringify(m.exportState())),rng);
const LOSE=[8,2,0,10,8,6,2,8,10],GEMS=[11,11,11,0,2,6,8,10,0];

test('a troca é só com a peça ao lado, na horizontal ou na vertical, como num swipe',()=>{
 assert.equal(PAIRS.length,12);
 for(const [a,b] of PAIRS){const dx=Math.abs(a%3-b%3),dy=Math.abs(Math.floor(a/3)-Math.floor(b/3));assert.equal(dx+dy,1,`${a} ${b}`);}
 // Só fecharia pulando uma casa ou na diagonal: não há troca.
 assert.equal(bestSwap([8,8,0,2,6,10,8,2,6],10),null);
 assert.equal(bestSwap([8,8,2,6,0,10,2,8,6],10)?.units>=1000||null,null);
});

test('a melhor troca é a que mais vale',()=>{
 assert.deepEqual((({a,b,units})=>({a,b,units}))(bestSwap(LOSE,10)),{a:7,b:8,units:4500}); // Baús na diagonal: 1,5 × 3 × aposta.
 const near=bestSwap([6,6,0,2,8,6,10,2,8],10);assert.deepEqual([near.a,near.b],[2,5]); // Coroa ao lado.
 const cross=bestSwap([6,6,2,0,6,2,10,6,6],10);assert(cross.units>=6000,String(cross.units)); // Trincas que se cruzam contam como SUPER.
});

// Há troca entre vizinhas que fecha trinca de dinheiro, ou de escudo com lugar, sem alinhar joia ou vilão à toa?
const possible=(grid,room)=>PAIRS.some(([a,b])=>{
 const n=grid.slice();[n[a],n[b]]=[n[b],n[a]];
 const made=engine.ALL_LINES.filter(l=>n[l[0]]===n[l[1]]&&n[l[1]]===n[l[2]]).map(l=>n[l[0]]);
 return grid[a]!==grid[b]&&made.length>0&&made.every(s=>engine.CASH.includes(s)||s===engine.SHIELD&&room);
});
test('mil grades sem prêmio: havendo troca possível, ela acontece, e a jogada devolve pelo menos a aposta ou rende um escudo',()=>{
 let seen=0,none=0,shields=0,small=0;
 for(let i=0;i<5000&&seen<1000;i++){
  const grid=engine.roll(rng),res=engine.evaluate(grid,10);
  if(res.win||res.peach.length)continue;
  const x={grid,peaches:1,winUnits:0,res},offer=offerFor(x,10,'x',2);
  assert.equal(!!offer,possible(grid,true),grid.join());
  if(!offer){none++;continue;}
  seen++;assert.notEqual(grid[offer.a],grid[offer.b]);assert(PAIRS.some(([a,b])=>a===offer.a&&b===offer.b));
  const {grid:next,round,cedarLines}=playSwap(offer,rng);
  assert.deepEqual([next[offer.a],next[offer.b]],[grid[offer.b],grid[offer.a]]);
  assert.equal(next.filter((v,k)=>v!==grid[k]).length,2);
  if(cedarLines.length)shields++;
  if(cedarLines.length)assert.equal(round.steps[0].armor.length,cedarLines.length);
  else assert(round.steps[0].lines.length);
  if(!cedarLines.length&&round.steps[0].units<1000)small++; // Trinca pequena: a cascata completa o resto.
  assert(round.units>=1000&&round.units<=20000||cedarLines.length&&!round.units,String(round.units));
  assert.equal(engine.evaluate(round.grid,10).win,0);
  // Nunca alinha três joias ou vilões que não fariam nada.
  assert(engine.ALL_LINES.every(([p,q,r])=>next[p]!==next[q]||next[q]!==next[r]||[engine.SHIELD,...engine.CASH].includes(next[p])));
 }
 assert(seen>=1000&&none<seen&&shields>20&&small>100,JSON.stringify({seen,none,shields,small}));
});

const SHIELDS=[5,5,2,10,6,5,0,8,10]; // O escudo da direita sobe uma casa e fecha a linha de cima.
test('a troca pode render um escudo; com cinco guardados, não',async()=>{
 const best=bestSwap(SHIELDS,10,{room:3});assert.deepEqual([best.a,best.b,best.units,best.shield],[2,5,0,true]);
 assert.equal(bestSwap(SHIELDS,10,{room:0}),null);
 // Entre um escudo e um prêmio bom, o prêmio.
 const both=[8,8,5,5,5,8,2,0,10];assert.equal(bestSwap(both,10,{room:0}),null);assert.equal(bestSwap(both,10,{room:1}).shield,true);
 const m=createPreview({initialBalanceUnits:500000},rng),r=await spin(m,{grid:SHIELDS,shots:2,shields:2,refill:[8,10,0]});
 assert.deepEqual([r.outcome.offer.a,r.outcome.offer.b,r.park.cedros],[2,5,2]);
 const won=await m.run(act('swap',{spinId:r.outcome.offer.id})),x=won.outcome;
 assert.deepEqual([won.park.cedros,won.player.peaches,x.cedarAward,x.winUnits],[3,1,1,0]);assert.deepEqual(x.cedarLines,[0]);assert.equal(x.res.win,0);
 assert.equal(won.player.balance,r.player.balance);
 assert(!x.cascade.grid.includes(5)); // O escudo sai dos rolos como as outras peças.
 // Caíram três moedas no lugar dele: a rodada segue e paga.
 const s=await spin(m,{grid:SHIELDS,shots:2,shields:2,refill:[2,2,2]}),paid=await m.run(act('swap',{spinId:s.outcome.offer.id}));
 assert.deepEqual([paid.park.cedros,paid.outcome.cascade.steps[0].units,paid.outcome.cascade.steps[1].units],[3,0,1000]);
 assert.equal(Math.round(paid.player.balance*100),Math.round(s.player.balance*100)+paid.outcome.winUnits);
 assert.equal((await spin(m,{grid:SHIELDS,shots:2,shields:5})).outcome.offer,undefined);
});

test('uma joia, uma troca por giro: paga certo, uma vez só, mesmo repetindo o pedido ou recarregando',async()=>{
 let m=createPreview({initialBalanceUnits:500000},rng);
 const r=await spin(m,{grid:LOSE,shots:2});
 assert.deepEqual(r.outcome.offer,{id:r.park.offer.id,a:7,b:8});assert.equal(r.player.peaches,2);assert.equal(r.outcome.winUnits,0);
 m=restore(m);
 const ask=act('swap',{spinId:r.outcome.offer.id}),won=await m.run(ask),x=won.outcome;
 assert.equal(won.player.peaches,1);assert.equal(x.peaches,1);assert(x.winUnits>=4500);assert.deepEqual(x.swap,{a:7,b:8});
 assert.equal(Math.round(won.player.balance*100),Math.round(r.player.balance*100)+x.winUnits);
 assert.equal(won.balanceDebited,r.player.balance);assert.equal(won.park.offer,undefined);
 const again=await m.run(ask);assert(again.replayed);assert.deepEqual(again.outcome,x);assert.equal(again.player.balance,won.player.balance);
 await assert.rejects(m.run(act('swap',{spinId:r.outcome.offer.id})),/já passou/);
 assert.equal((await m.run({action:'state'})).player.peaches,1);
});

test('girar de novo guarda a joia e encerra a troca anterior',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng),r=await spin(m,{grid:LOSE,shots:1});
 await spin(m,{grid:[10,10,10,0,2,6,8,0,2],refill:[0,2,6]});
 assert.notEqual(m.state().offer?.id,r.outcome.offer.id);assert.equal((await m.run({action:'state'})).player.peaches,1);
 await assert.rejects(m.run(act('swap',{spinId:r.outcome.offer.id})),/já passou/);
});

// Três peças saem de cima e caem as de LOSE: a rodada termina na mesma grade, depois de já ter pago ou rendido algo.
const AFTER=s=>[s,s,s,...LOSE.slice(3)],FALL=LOSE.slice(0,3);
test('a troca vale depois de trinca, cascata, escudo ou joia, sobre a grade em que a rodada terminou, e só uma vez por giro',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);
 for(const [symbol,wins]of [[0,true],[5,false],[11,false]]){
  const r=await spin(m,{grid:AFTER(symbol),refill:[...FALL,8,10,0],shots:2,shields:0,spinX:2}),x=r.outcome;
  assert.equal(x.winUnits>0,wins);assert.deepEqual(x.cascade.grid,LOSE);assert.deepEqual([x.offer.a,x.offer.b],[7,8]);
  assert.equal(r.player.peaches,symbol===11?3:2);assert.equal(r.park.cedros,symbol===5?1:0);
  const w=await m.run(act('swap',{spinId:x.offer.id}));
  // Baús na diagonal, ainda com o ×2 da roleta. A trinca de antes deixou a casa de cima em ×2, e ela vale na troca: é a mesma jogada.
  assert.equal(w.player.peaches,r.player.peaches-1);assert.equal(w.outcome.cascade.steps[0].units,wins?9000:4500);assert(w.outcome.winUnits>=2*w.outcome.cascade.steps[0].units);
  assert.equal(Math.round(w.player.balance*100),Math.round(r.player.balance*100)+w.outcome.winUnits);
  // Ainda há joia guardada, mas a deste giro já foi.
  assert(w.player.peaches>0);assert.equal(w.outcome.offer,undefined);assert.equal(w.park.offer,undefined);
  await assert.rejects(m.run(act('swap',{spinId:x.offer.id})),/já passou/);
 }
 // Cascata de dois passos: a oferta olha para a última grade, não para a que caiu do giro.
 const r=await spin(m,{grid:[0,0,0,10,8,6,2,8,10],refill:[6,6,6,8,2,0],shots:1}),x=r.outcome;
 assert.equal(x.cascade.steps.length,2);assert.deepEqual(x.cascade.grid,LOSE);assert.deepEqual([x.offer.a,x.offer.b],[7,8]);
});

test('as casas ×N que a rodada acendeu continuam valendo na troca, até o ×10, sem a joia virar prêmio de festa',()=>{
 // Do SUPER em diante as nove casas ficam marcadas. Sorteio comum, muitas rodadas.
 let marked=0;
 for(let i=0;i<4000;i++){
  const grid=engine.roll(rng),round0=cascade(grid,10,rng,1),x={grid,peaches:1,cascade:round0,winUnits:round0.units},offer=offerFor(x,10,'x',5),marks=marksAfter(x.cascade);
  if(!offer)continue;
  assert.deepEqual(offer.marks,marks.some(m=>m>1)?marks:undefined);
  const {round,cedarLines}=playSwap(offer,rng);assert.deepEqual(round.steps[0].marks,marks);
  assert(round.units+x.winUnits>=1000||cedarLines.length&&!round.units); // A jogada toda.
  if(offer.marks)marked++;
 }
 assert(marked>300,String(marked));
 assert.deepEqual(marksAfter({steps:[{blast:{times:10},lines:[],marks:Array(9).fill(2)}]}),Array(9).fill(10));
 // Oferta guardada antes desta regra, sem as casas: paga o valor simples.
 assert.equal(playSwap({grid:LOSE,a:7,b:8,bet:10,spinX:1,refill:[8,10,0]},rng).round.steps[0].units,4500);
 const teto=Array(9).fill(10);let best=0;
 for(let i=0;i<4000;i++){const o=bestSwap(Array.from({length:9},()=>engine.CASH[Math.floor(rng()*2)+3]),10,{spinX:10,marks:teto});best=Math.max(best,o?.units||0);}
 assert(best>100000,String(best)); // Escolhe até vinte apostas, com o ×10 da roleta.
 // Se só existir troca acima disso, vale a menor delas, em vez de a joia ficar parada.
 const lit=[8,8,0,2,6,8,10,0,2],high=bestSwap(lit,10,{marks:teto});assert.deepEqual([high.a,high.b,high.units],[2,5,30000]);
 assert.equal(playSwap({grid:lit,...high,bet:10,spinX:1,marks:teto},rng).round.steps[0].units,30000);
});

test('depois do escudo que barra um vilão a joia também troca, na mesma jogada',async()=>{
 const m=createPreview({initialBalanceUnits:5000000},rng);let used=0;
 for(let i=0;i<200;i++){
  const villain=i%2?'tony':'tucker',r=await spin(m,{villain,shots:3,shields:2}),x=r.outcome;
  assert.equal(x.defense.against,villain);assert.equal(r.park.cedros,1+(x.cedarAward||0));assert(x.winUnits>=1000);
  assert.equal(!!x.offer,possible(x.cascade.grid,true),x.cascade.grid.join());
  if(!x.offer)continue;
  used++;const w=await m.run(act('swap',{spinId:x.offer.id}));assert.equal(w.player.peaches,2);
  assert.equal(Math.round(w.player.balance*100),Math.round(r.player.balance*100)+w.outcome.winUnits);
 }
 assert(used>5,String(used));
});

test('sem joia ou com vilão que ataca não há troca',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng),none=async force=>assert.equal((await spin(m,force)).outcome.offer,undefined,JSON.stringify(force));
 await none({grid:LOSE,shots:0});
 await none({grid:AFTER(0),refill:FALL,shots:0});
 for(const villain of ['tony','tucker','ray'])await none({villain,shots:3,shields:0});
 await assert.rejects(m.run(act('swap',{spinId:randomUUID()})),/já passou/);
});

test('giro que ganha outro grátis também troca, e o grátis continua guardado, com a mesma aposta',async()=>{
 // Pelo escudo cheio e pela joia cheia.
 for(const [symbol,force]of [[5,{shields:5,shots:2}],[11,{shots:5}]]){
  let m=createPreview({initialBalanceUnits:500000},rng);
  const r=await spin(m,{grid:AFTER(symbol),refill:FALL,...force}),x=r.outcome,token=r.park.cloverFreeSpinId;
  assert(x.freeSpinAward&&token);assert.deepEqual([x.offer.a,x.offer.b],[7,8]);
  const w=await m.run(act('swap',{spinId:x.offer.id}));
  assert.equal(w.player.peaches,r.player.peaches-1);assert(w.outcome.winUnits+x.winUnits>=1000);
  assert.equal(Math.round(w.player.balance*100),Math.round(r.player.balance*100)+w.outcome.winUnits);
  assert.equal(w.park.cloverFreeSpinId,token);assert.equal(w.park.cloverFreeBetUnits,1000);
  m=restore(m);const free=await spin(m);
  assert(free.outcome.freeSpin);assert.equal(free.balanceDebited,w.player.balance);assert.notEqual(free.park.cloverFreeSpinId,token);
 }
 // No sorteio comum, com os dois contadores cheios, sempre que dá.
 const m=createPreview({initialBalanceUnits:50000000},rng);let ganhos=0,trocas=0;
 for(let i=0;i<600;i++){
  const x=(await spin(m,{grid:i%2?AFTER(5):GEMS,shields:5,shots:5})).outcome;if(!x.freeSpinAward)continue;
  ganhos++;assert.equal(!!x.offer,possible(x.cascade.grid,false),x.cascade.grid.join());if(x.offer){trocas++;await m.run(act('swap',{spinId:x.offer.id}));}
 }
 assert(ganhos===600&&trocas>200,JSON.stringify({ganhos,trocas}));
});

test('a trinca de joias guarda uma, até cinco; cheio, ela dá um giro grátis, como o escudo',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);let r=await spin(m,{grid:GEMS,shots:0});
 assert.equal(r.player.peaches,1);
 for(let n=2;n<=STOCK;n++){r=await spin(m,{grid:GEMS});assert.equal(r.player.peaches,n);assert.equal(r.park.wheel,null);assert.equal(r.park.cloverFreeSpinId,undefined);}
 r=await spin(m,{grid:GEMS,refill:[2,2,2]});
 assert.equal(r.player.peaches,STOCK);assert(r.outcome.freeSpinAward);assert(r.park.cloverFreeSpinId);assert.equal(r.park.cloverFreeBetUnits,1000);
 assert.equal(r.outcome.cascade.steps[1].units,1000);assert(!r.outcome.cascade.grid.includes(11)); // Não impede o resto da rodada.
 const antes=r.player.balance,gratis=await spin(m);
 assert.equal(gratis.balanceDebited,antes);assert(gratis.outcome.winUnits>=1000);assert.equal(gratis.park.cloverFreeSpinId,undefined);
 // Cheio, o diretor traz a trinca de joias no ritmo do escudo, sempre com giro grátis.
 let cheios=0,balas=0;
 for(let i=0;i<400;i++){r=await spin(m,null,1);if(r.player.peaches<STOCK)continue;cheios++;if(r.outcome.scene==='bala'&&r.outcome.freeSpinAward)balas++;}
 assert(cheios>5&&balas>0&&balas<cheios/12,JSON.stringify({cheios,balas}));
});

test('quem tinha um cofrinho aberto recebe o prêmio dele uma vez só; já pago não paga de novo',async()=>{
 const base=createPreview({initialBalanceUnits:500000},rng);await base.run({action:'state'});
 const save=base.exportState(),wheel={id:'velho',baseUnits:1000,prizeVersion:4,pockets:[10,2,4,2,6,4,2,8,4,2,6,4,2],shots:3,result:null};
 const open=structuredClone(save);open.park.wheel=wheel;
 let m=createPreview(open,rng);const paid=(await m.run({action:'state'})).player.balance;
 assert([5020,5040,5060,5080,5100].includes(paid),String(paid));assert.equal(m.state().wheel,null);
 m=restore(m);assert.equal((await m.run({action:'state'})).player.balance,paid);await spin(m);
 const done=structuredClone(save);done.park.wheel={...wheel,shots:5,result:{extraUnits:4000}};
 assert.equal((await createPreview(done,rng).run({action:'state'})).player.balance,5000);
});
