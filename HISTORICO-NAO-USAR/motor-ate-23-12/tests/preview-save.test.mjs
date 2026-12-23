import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {createPreview,KEEP} from '../prototypes/circus-preview/model.mjs';

const copy=x=>JSON.parse(JSON.stringify(x));
const spin=()=>({action:'spin',game:'circus',bet:10,slotVersion:9,cascade:true,director:true,requestId:randomUUID()});
const play=async(m,req)=>{
 const w=m.state().wheel;
 if(w){
  for(let shot=(w.shots||0)+1;shot<=5;shot++)await m.run({action:'fire',wheelId:w.id,shot,requestId:randomUUID()});
  await m.run({action:'wheel-close',wheelId:w.id,requestId:randomUUID()});
 }
 const free=m.state().cloverFreeSpinId;if(free)req.freeSpinId=free;
 return m.run(req);
};
test('the phone save stays small after hundreds of spins and still replays a recent one',async()=>{
 let m=createPreview({initialBalanceUnits:1e8}),last,reply;await m.run({action:'state'});
 for(let i=0;i<300;i++){last=spin();reply=await play(m,last);m=createPreview(copy(m.exportState()));}
 const size=JSON.stringify(m.exportState()).length;
 assert.ok(size<80000,`save has ${size} bytes`);
 assert.equal(m.exportState().once.length,KEEP);
 const again=await m.run(last);
 assert.equal(again.replayed,true);assert.equal(again.player.balance,reply.player.balance);
});
test('an old oversized save shrinks without losing progress',async()=>{
 const m=createPreview({initialBalanceUnits:1e8});await m.run({action:'state'});
 for(let i=0;i<5;i++)await play(m,spin());
 const big=copy(m.exportState()),once=big.once[0];
 for(let i=0;i<3000;i++){
  big.once.unshift([randomUUID(),once[1]]);
  if(i<200)big.records.push(['players/preview/operations/'+randomUUID(),{action:'recharge'}]);
 }
 const before=big.records.find(r=>r[0]==='players/preview')[1],after=createPreview(copy(big)).exportState();
 assert.deepEqual(after.records.find(r=>r[0]==='players/preview')[1],before);
 assert.deepEqual(after.park,big.park);
 assert.equal(after.records.length,1+KEEP);
 assert.ok(JSON.stringify(after).length<80000);
});
