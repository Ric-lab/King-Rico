// Saldo de teste e seletor 🎯 da prévia.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
test('preview balance is exact, persists and replays without resetting other game progress',async()=>{
 let model=createPreview();await model.run({action:'state'});
 for(const coins of [1000,100000,0]){
  const req={action:'previewBalance',balanceUnits:coins*100,requestId:randomUUID()};
  const before=model.state(),reply=await model.run(req);assert.equal(reply.player.balance,coins);
  // A fase só sobe com o saldo; todo o resto fica igual.
  assert.ok(reply.park.coinLevel>=before.coinLevel);
  assert.deepEqual({...reply.park,coinLevel:before.coinLevel,nextLevelCoins:before.nextLevelCoins},before);
  assert.equal((await model.run(req)).player.balance,coins);
  model=createPreview(JSON.parse(JSON.stringify(model.exportState())));assert.equal((await model.run({action:'state'})).player.balance,coins);
 }
 for(const balanceUnits of [-1,1.5,1e12+1,NaN])await assert.rejects(model.run({action:'previewBalance',balanceUnits,requestId:randomUUID()}),/inválido/);
});
const spin=(force,bet=10)=>({action:'spin',game:'circus',bet,requestId:randomUUID(),force});
const restore=model=>createPreview(JSON.parse(JSON.stringify(model.exportState())));
for(const [kind,face,stock] of [['tony',12,{}],['tucker',13,{shots:3}],['ray',14,{shields:4}]])test('seletor traz '+kind+': leva o que o dado mostra, uma vez só, mesmo depois de recarregar',async()=>{
 let model=createPreview();const before=(await model.run({action:'state'})).player.balance;
 const request=spin({villain:kind,shields:0,shots:0,...stock}),r=await model.run(request),x=r.outcome,event=x[kind];
 assert.equal(x.grid.filter(v=>v===face).length,3);assert.equal(x.winUnits,0);assert.equal(event.dice.value,event.dice.faces[event.dice.index]);
 assert.equal(r.player.balance,before-10-(event.stolenUnits||0)/100);
 if(kind==='tony')assert.equal(event.stolenUnits,event.dice.value*1000);
 else assert.equal(event.stolen,event.dice.value);
 if(kind==='tucker')assert.deepEqual(r.player.peachBank,{count:3-event.stolen,units:(3-event.stolen)*1000});
 if(kind==='ray')assert.equal(r.park.cedros,4-event.stolen);
 model=restore(model);const again=await model.run(request);
 assert.ok(again.replayed);assert.deepEqual(again.outcome,x);assert.deepEqual(again.player,r.player);assert.deepEqual(again.park,r.park);
});
test('escudo contra Tony e Tucker: fecha trinca, segue na cascata, paga pelo menos a aposta e não abre troca',async()=>{
 for(const villain of ['tony','tucker'])for(let i=0;i<60;i++){
  const {outcome:x,player,park}=await createPreview().run(spin({villain,shields:2,shots:3})),first=x.cascade.steps[0];
  assert.equal(first.lines.length,1);assert.ok(engine.ALL_LINES[first.lines[0]].includes(x.defense.cell));
  assert.ok(x.winUnits>=1000);assert.equal(x.winUnits,x.cascade.baseUnits*x.cascade.spinX);assert.equal(x.res.win,x.winUnits/100);
  assert.equal(player.balance,4990+x.winUnits/100);assert.equal(player.peaches,3);assert.equal(park.cedros,1);assert.equal(x.offer,undefined);
  assert.equal(engine.evaluate(x.cascade.grid,10).win,0);
 }
});
test('seletor traz Tony contra escudo: gasta um, salva as moedas',async()=>{
 const model=createPreview(),r=await model.run(spin({villain:'tony',shields:2}));
 assert.equal(r.outcome.defense.against,'tony');assert.equal(r.park.cedros,1);assert.equal(r.player.balance,4990+r.outcome.winUnits/100);
});
test('seletor traz a grade pedida, com o multiplicador do King e as peças novas da cascata',async()=>{
 const grid=[0,2,6,10,10,10,8,6,2],refill=[8,6,2],model=createPreview();
 const {outcome:x}=await model.run(spin({grid,spinX:3,refill}));
 assert.deepEqual(x.grid,grid);assert.equal(x.cascade.spinX,3);assert.deepEqual(x.cascade.steps[0].lines,[1]);
 assert.equal(x.cascade.steps[0].units,engine.units(engine.evaluate(grid,10).win));assert.equal(x.winUnits,x.cascade.baseUnits*3);
});
test('escudos cheios dão um giro grátis na mesma aposta, sem cobrar de novo',async()=>{
 let model=createPreview();const paid=await model.run(spin({grid:[5,5,5,0,2,6,2,8,10],shields:5}));
 assert.ok(paid.outcome.freeSpinAward);assert.equal(paid.park.cloverFreeSpinId.length,36);
 await assert.rejects(model.run({action:'previewBalance',balanceUnits:100000,requestId:randomUUID()}),/Conclua/);
 model=restore(model);const token=paid.park.cloverFreeSpinId,free={action:'spin',game:'circus',bet:10,requestId:randomUUID(),freeSpinId:token};
 await assert.rejects(model.run({...free,requestId:randomUUID(),freeSpinId:undefined}),/outro aparelho/);
 await assert.rejects(model.run({...free,requestId:randomUUID(),bet:25}),/aposta/);
 const r=await model.run(free);assert.ok(r.outcome.freeSpin);assert.equal(r.balanceDebited,paid.player.balance);assert.ok(r.outcome.winUnits>=1000);
 assert.ok((await model.run(free)).replayed);
});
test('pedidos que a prévia não conhece são recusados sem mexer no saldo',async()=>{
 const model=createPreview();await model.run({action:'state'});
 for(const action of ['royalComplete','parkBonus','fingo','previewFactory'])await assert.rejects(model.run({action,requestId:randomUUID()}),/indisponível/);
 await assert.rejects(model.run(spin(undefined,7)),/Aposta/);
 assert.equal((await model.run({action:'state'})).player.balance,5000);
});
