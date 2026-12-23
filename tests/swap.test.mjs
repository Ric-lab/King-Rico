// Troca de peças com a joia: o King troca duas peças de lugar e completa uma trinca.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {bestSwap,offerFor,playSwap,STOCK} from '../prototypes/circus-preview/swap.mjs';

let seed=5;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const act=(action,extra)=>({action,requestId:randomUUID(),...extra});
const spin=(m,force,bet=10)=>m.run(act('spin',{game:'circus',bet,...(force?{force}:{}),freeSpinId:m.state().cloverFreeSpinId}));
const restore=m=>createPreview(JSON.parse(JSON.stringify(m.exportState())),rng);
const LOSE=[8,2,0,10,8,6,2,8,10],GEMS=[11,11,11,0,2,6,8,10,0];

test('a melhor troca é a que mais paga; no empate, a mais curta',()=>{
 assert.deepEqual((({a,b,units})=>({a,b,units}))(bestSwap(LOSE,10)),{a:7,b:8,units:4500}); // Baús na diagonal: 1,5 × 3 × aposta.
 const near=bestSwap([6,6,0,2,8,6,10,2,8],10);assert.deepEqual([near.a,near.b],[2,5]); // Coroa ao lado.
 const cross=bestSwap([6,6,2,0,6,2,10,6,6],10);assert(cross.units>=6000,String(cross.units)); // Trincas que se cruzam contam como SUPER.
});

test('mil grades sem prêmio: a troca oferecida sempre completa trinca e devolve pelo menos a aposta',()=>{
 let seen=0,none=0;
 for(let i=0;i<3000&&seen<1000;i++){
  const grid=engine.roll(rng),res=engine.evaluate(grid,10);
  if(res.win||res.peach.length)continue;
  const x={grid,peaches:1,winUnits:0,res},offer=offerFor(x,10,'x');
  if(!offer){none++;continue;}
  seen++;assert.notEqual(grid[offer.a],grid[offer.b]);
  const {grid:next,round}=playSwap(offer,rng);
  assert.deepEqual([next[offer.a],next[offer.b]],[grid[offer.b],grid[offer.a]]);
  assert.equal(next.filter((v,k)=>v!==grid[k]).length,2);
  assert(round.steps[0].lines.length);assert(round.units>=1000&&round.units<=20000,String(round.units));
  assert.equal(engine.evaluate(round.grid,10).win,0);
  // Nunca alinha três escudos, joias ou vilões que não fariam nada.
  assert(engine.ALL_LINES.every(([p,q,r])=>next[p]!==next[q]||next[q]!==next[r]||engine.CASH.includes(next[p])));
 }
 assert(seen>=1000&&none<seen*.4);
});

test('a troca não junta três escudos sem efeito, mesmo que o outro par pague',()=>{
 const grid=[6,6,5,5,5,6,2,8,8],best=bestSwap(grid,10),next=grid.slice();[next[2],next[5]]=[next[5],next[2]];
 assert.deepEqual(next.slice(0,6),[6,6,6,5,5,5]);assert.notDeepEqual([best.a,best.b],[2,5]);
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
 assert.equal(m.state().offer,undefined);assert.equal((await m.run({action:'state'})).player.peaches,1);
 await assert.rejects(m.run(act('swap',{spinId:r.outcome.offer.id})),/já passou/);
});

test('sem joia, com prêmio, vilão, escudo ou joia na tela não há troca',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng),none=async force=>assert.equal((await spin(m,force)).outcome.offer,undefined,JSON.stringify(force));
 await none({grid:LOSE,shots:0});
 await none({grid:[10,10,10,0,2,6,8,0,2],shots:3});
 await none({grid:[5,5,5,0,2,6,2,8,10],shots:3,shields:0});
 await none({grid:GEMS,shots:1,refill:[0,2,6]});
 for(const villain of ['tony','tucker','ray'])await none({villain,shots:3,shields:0});
 await assert.rejects(m.run(act('swap',{spinId:randomUUID()})),/já passou/);
});

test('a trinca de joias guarda uma, até cinco, e nada abre sozinho',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);let r=await spin(m,{grid:GEMS,shots:0});
 assert.equal(r.player.peaches,1);
 for(let n=2;n<=7;n++){r=await spin(m,{grid:GEMS});assert.equal(r.player.peaches,Math.min(STOCK,n));assert.equal(r.park.wheel,null);}
 // Cheio, o diretor não traz outra trinca de joias. Se o Tucker levar alguma, ela pode voltar.
 let cheios=0;
 for(let i=0;i<60;i++){const cheio=r.player.peaches===STOCK;r=await spin(m);if(cheio){cheios++;assert.notEqual(r.outcome.scene,'bala');}}
 assert(cheios>5,String(cheios));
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
