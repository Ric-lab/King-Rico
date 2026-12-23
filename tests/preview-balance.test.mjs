import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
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
test('preview balance cannot replace the wallet of an unfinished bonus',async()=>{
 const model=createPreview({park:{tickets:3,spins:0,bankUnits:0,wheel:{id:'pending'},passes:{}}});
 await assert.rejects(model.run({action:'previewBalance',balanceUnits:100000,requestId:randomUUID()}),/Conclua/);
 assert.equal((await model.run({action:'state'})).player.balance,5000);
});

test('Preview ride survives offline, caps income and pays once',async()=>{
 let now=Date.now();
 const open=saved=>createPreview(saved,Math.random,()=>now);
 let m=open(),start=await m.run({action:'state'});
 const req=command=>({action:'previewRide',command,requestId:randomUUID()});
 const buy=req('buy'),bought=await m.run(buy);
 assert.equal(bought.player.balance,start.player.balance-1000);
 assert.equal((await m.run(buy)).player.balance,bought.player.balance);
 await assert.rejects(m.run(req('buy')));
 now+=86400000;m=open(JSON.parse(JSON.stringify(m.exportState())));
 const claim=req('collect'),r=await m.run(claim);
 assert.equal(r.collected,120);
 assert.equal(r.player.balance,bought.player.balance+120);
 assert.equal((await m.run(claim)).player.balance,r.player.balance);
 await assert.rejects(m.run(req('collect')));
 now+=90000;assert.equal((await m.run(req('collect'))).collected,1);
 now+=30000;assert.equal((await m.run(req('collect'))).collected,1);
});

test('Factory pushes rows, persists upgrades and spends iron once',async()=>{
 let m=createPreview({initialBalanceUnits:150000});
 const request=(command,mask)=>({action:'previewFactory',command,mask,requestId:randomUUID()});
 const build=()=>({action:'previewRide',command:'build',requestId:randomUUID()});
 await assert.rejects(m.run(build()));
 await assert.rejects(m.run(request('press',32)));
 const upgrade=request('power');
 assert.equal((await m.run(upgrade)).player.balance,0);
 assert.equal((await m.run(upgrade)).park.forge.power,1);
 await assert.rejects(m.run(request('speed')));
 for(let i=0;i<3;i++)assert.equal((await m.run(request('press',31))).produced,0);
 const press=request('press',0);
 assert.equal((await m.run(press)).produced,10);
 assert.equal((await m.run(press)).park.forge.iron,10);
 m=createPreview(JSON.parse(JSON.stringify(m.exportState())));
 await m.run(request('press',0));
 await m.run(request('press',0));
 assert.equal((await m.run(request('press',31))).produced,0);
 const result=await m.run(build());
 assert.equal(result.player.balance,0);
 assert.equal(result.park.forge.iron,0);
 await assert.rejects(m.run(build()));
});

test('Factory stages follow lifetime production even after iron is spent',async()=>{
 const {stageOf,stages}=await import('../prototypes/circus-preview/forge.mjs');
 assert.equal(stages.length,36);
 for(const [index,{start,goal}] of stages.entries()){
  assert.equal(stageOf({total:start,iron:0}),index+1);
  assert.equal(stageOf({total:start+goal-1,iron:500}),index+1);
  if(index)assert.equal(stageOf({total:start-1,iron:500}),index);
 }
 assert.equal(stageOf({iron:0}),1);
 assert.equal(stageOf({total:1e9}),36);
});

test('Factory needs taps and ignores preview phase overrides for purchases',async()=>{
 const {runForge,freshForge,stages}=await import('../prototypes/circus-preview/forge.mjs');
 const park={forge:freshForge()},player={balanceUnits:2500000};
 for(let i=0;i<30;i++)runForge(park,player,'press',0);
 assert.equal(park.forge.iron,0);
 park.forge.phase=36;
 assert.throws(()=>runForge(park,player,'auto'),/fase 6/);
 assert.equal(player.balanceUnits,2500000);
 park.forge.total=stages[5].start;
 runForge(park,player,'auto');
 assert.equal(player.balanceUnits,0);
 for(let i=0;i<23;i++)runForge(park,player,'press',0);
 assert.equal(park.forge.iron,2);
 assert.throws(()=>runForge(park,player,'auto'),/fase 14/);
});

test('forced selector spins (Tony demo included) leave the Tony history untouched',async()=>{
 const queue=[];const model=createPreview({},()=>queue.length?queue.shift():.5);await model.run({action:'state'});
 await model.run({action:'spin',requestId:randomUUID(),game:'circus',bet:10,slotVersion:9});
 queue.push(0,.5);
 const before=structuredClone(model.exportState().park.economyV6);
 const r=await model.run({action:'spin',requestId:randomUUID(),game:'circus',bet:10,slotVersion:8,previewForced:true,previewTony:true});
 assert.ok(r.outcome.tony);
 assert.deepEqual(model.exportState().park.economyV6,before);
});
