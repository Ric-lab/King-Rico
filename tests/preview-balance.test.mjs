import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
test('preview balance is exact, persists and replays without resetting other game progress',async()=>{
 let model=createPreview();await model.run({action:'state'});
 for(const coins of [1000,100000,0]){
  const req={action:'previewBalance',balanceUnits:coins*100,requestId:randomUUID()};
  const before=model.state(),reply=await model.run(req);assert.equal(reply.player.balance,coins);assert.deepEqual(reply.park,before);
  assert.equal((await model.run(req)).player.balance,coins);
  model=createPreview(JSON.parse(JSON.stringify(model.exportState())));assert.equal((await model.run({action:'state'})).player.balance,coins);
 }
 for(const balanceUnits of [-1,1.5,1e12+1,NaN])await assert.rejects(model.run({action:'previewBalance',balanceUnits,requestId:randomUUID()}),/inválido/);
});
test('preview balance cannot replace the wallet of an unfinished bonus',async()=>{
 const model=createPreview({park:{tickets:3,spins:0,bankUnits:0,wheel:{id:'pending'},passes:{}}});
 await assert.rejects(model.run({action:'previewBalance',balanceUnits:100000,requestId:randomUUID()}),/Conclua/);
 assert.equal((await model.run({action:'state'})).player.balance,5000);
});
