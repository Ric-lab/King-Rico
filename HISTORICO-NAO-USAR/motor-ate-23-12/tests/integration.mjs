import test,{before,after} from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {readFile,writeFile} from 'node:fs/promises';
import {initializeApp,deleteApp} from 'firebase/app';
import {getAuth,connectAuthEmulator,GoogleAuthProvider,signInWithCredential,signOut} from 'firebase/auth';
import {getFirestore,connectFirestoreEmulator,doc,getDoc,setDoc,updateDoc,deleteDoc,writeBatch,serverTimestamp} from 'firebase/firestore';
import {initializeTestEnvironment,assertFails,assertSucceeds} from '@firebase/rules-unit-testing';
import {createGameStore,publicPlayer} from '../cloud/store.mjs';
import engine from '../cloud/engine.cjs';
import {rollDraws,dropDraws} from './helpers/fingo.cjs';
const apps=[];let environment;
before(async()=>{
  environment=await initializeTestEnvironment({projectId:'demo-king-rico',firestore:{host:'127.0.0.1',port:8085,rules:await readFile('firestore.rules','utf8')}});
});
after(async()=>{if(process.env.KR_RULE_COVERAGE)try{await writeFile('work/v6-rule-coverage.json',await (await fetch('http://127.0.0.1:8085/emulator/v1/projects/demo-king-rico:ruleCoverage')).text());}catch{}await Promise.all(apps.map(deleteApp));await environment?.cleanup();});
const request=data=>({requestId:randomUUID(),...data});
test('Circus v5 banks contributing stakes, rejects inflation, and replays a bonus across devices once',async()=>{
  const name='circus-bank-'+randomUUID();let draws=[];
  const c=await client(name,name,{rng:()=>draws.length?draws.shift():.99});
  await c.call(request({action:'bootstrap'}));const ref=doc(c.db,'players',c.uid);
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{
    peaches:4,peachBank:{count:4,units:400}}));
  const old=(await getDoc(ref)).data();
  const queue=()=>[0,0,...Array.from({length:7},()=>[.99,.2]).flat()];
  async function forge(change){
    let samples=queue();const outcome=engine.slot(1000,old.peaches,()=>samples.length?samples.shift():.99,old.peachBank);
    const id=randomUUID(),next={...old,balanceUnits:old.balanceUnits-100000+outcome.winUnits,
      peaches:outcome.peaches,peachBank:outcome.peachBank,settings:{...old.settings,slotBetIdx:9},
      revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
    change(next,outcome);
    const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{
      action:'spin',game:'circus',selected:-1,fingerprint:'forged-bank',betUnits:100000,winUnits:outcome.winUnits,
      rulesVersion:engine.RULES_VERSION,createdAt:serverTimestamp(),result:{game:'circus',bet:1000,
        balanceBefore:1000,balanceDebited:0,baseBalance:next.balanceUnits/100,outcome}});
    await assertFails(batch.commit());
  }
  await forge((p,x)=>{p.peachBank={count:1,units:200000};x.peachBank=p.peachBank;});
  await forge((p,x)=>{x.feature.bet=1000;});
  await forge((p,x)=>{x.res.peach=[0];});
  draws=queue();const spin=request({action:'spin',game:'circus',bet:1000});
  const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);
  assert.ok(a.replayed||b.replayed);assert.equal(a.outcome.feature.bet,200.8);
  assert.equal(a.outcome.feature.res.win,2008);assert.deepEqual(a.player.peachBank,{count:1,units:100000});
  const other=await client(name+'-other',name,{rng:()=>{throw Error('Replay cannot redraw or bank twice');}});
  assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.peachBank,a.player.peachBank);
  assert.equal((await other.call(spin)).player.balance,a.player.balance);
  assert.equal((await getDoc(ref)).data().peachBank.units,100000);
});
test('Wheel v5 rejects a color x5 payout while a saved v4 client still uses its x5 table',async()=>{
  for(const [version,pay,allowed]of[[engine.RULES_VERSION,5,false],[engine.RULES_VERSION,2,true],['2026-10-20-spark-v4',5,true]]){
    const name='wheel-version-'+randomUUID(),c=await client(name);await c.call(request({action:'bootstrap'}));
    const ref=doc(c.db,'players',c.uid),old=(await getDoc(ref)).data(),id=randomUUID();
    const outcome={target:3,winUnits:1000*pay};
    const next={...old,balanceUnits:old.balanceUnits-1000+outcome.winUnits,revision:1,lastOperationId:id,
      updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
    const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{
      action:'spin',game:'wheel',selected:1,fingerprint:'version-table',betUnits:1000,winUnits:outcome.winUnits,
      rulesVersion:version,createdAt:serverTimestamp(),result:{game:'wheel',bet:10,balanceBefore:1000,
        balanceDebited:990,baseBalance:next.balanceUnits/100,outcome}});
    await (allowed?assertSucceeds(batch.commit()):assertFails(batch.commit()));
  }
});
test('A saved legacy 33 hand settles at its original 2x after the v5 update',async()=>{
  const {rngFor}=await import('./helpers/twenty-one.cjs');const name='33-old-hand-'+randomUUID(),c=await client(name);
  await c.call(request({action:'bootstrap'}));const roundId=randomUUID();
  const opening=engine.twentyOne(10,null,'start',roundId,rngFor([12,25,11,10,7,3],{guided33:true}),33).round;
  delete opening.winFactor;delete opening.dealVersion;
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{
    balanceUnits:99000,twentyOneRound:opening}));
  const base={action:'twentyOne',game:'twentyOne',bet:10,roundId,target:33};
  await c.call(request({...base,move:'hit',turn:1}));await new Promise(r=>setTimeout(r,350));
  const paid=await c.call(request({...base,move:'dealer',turn:2}));
  assert.equal(paid.outcome.winUnits,2000);assert.equal(paid.player.balance,1010);
});
test('Penalty Rules persist shots, prevent duplicate debits/collection and share a legacy wallet',async()=>{
  const identity='penalty-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));await c.call(request({action:'bonus'}));
  const ref=doc(c.db,'players',c.uid);
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:100025,peaches:2}));
  const roundId=randomUUID(),base={action:'penalty',game:'penalty',bet:2.5,roundId};
  const shot={...base,requestId:roundId,move:'shoot',step:0,quality:1000};
  const [a,b]=await Promise.all([c.call(shot),c.call(shot)]);
  assert.ok(a.replayed || b.replayed);assert.equal(a.player.balance,997.75);assert.equal(a.player.penaltyRound.step,1);
  const other=await client(identity+'-device',identity,{rng:()=>{throw Error('Collection/replay cannot draw');}});
  assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.penaltyRound,a.player.penaltyRound);
  await new Promise(resolve=>setTimeout(resolve,350));
  const collect=request({...base,move:'collect',step:1,quality:0});
  const [paid,replay]=await Promise.all([other.call(collect),c.call(collect)]);
  assert.ok(paid.replayed || replay.replayed);assert.equal(paid.player.balance,1001.5);assert.equal(paid.player.penaltyRound,null);
  assert.equal((await c.call(shot)).replayed,true);
  assert.equal((await getDoc(ref)).data().balanceUnits,100150);
  await assert.rejects(c.call(request({...base,move:'collect',step:1,quality:0})),{code:'king-rico/round-conflict'});
  await assertFails(updateDoc(doc(c.db,'players',c.uid,'operations',collect.requestId),{winUnits:99999}));
  assert.equal((await other.call(request({action:'bootstrap'}))).player.peaches,2);
});
test('Penalty Rules validate losses, all ten steps, automatic prize and round preservation',async()=>{
  const identity='penalty-final-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),roundId=randomUUID();
  const base={action:'penalty',game:'penalty',bet:1000,roundId,move:'shoot',quality:1000};
  for(let step=0;step<10;step++) {
    const shot={...base,step,requestId:step===0?roundId:randomUUID()},result=await c.call(shot);
    assert.equal(result.player.balance,step===9?100000:0);assert.equal((await c.call(shot)).replayed,true);
    if(step===0) assert.ok((await c.call(request({action:'bootstrap'}))).player.penaltyRound);
    await new Promise(resolve=>setTimeout(resolve,350));
  }
  const id=randomUUID(),miss={...base,requestId:id,roundId:id,step:0,quality:0};
  const loss=await c.call(miss);assert.equal(loss.player.balance,99000);assert.equal(loss.player.penaltyRound,null);
  assert.equal((await c.call(miss)).replayed,true);
  assert.equal((await getDoc(ref)).data().balanceUnits,9900000);
});
test('Penalty Rules finish a legacy five-goal round at its original prize, then start the new table',async()=>{
 const c=await client('penalty-legacy-'+randomUUID(),undefined,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),roundId=randomUUID();
 await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{
  balanceUnits:99000,penaltyRound:{id:roundId,betUnits:1000,step:4}}));
 const last=request({action:'penalty',game:'penalty',bet:10,roundId,step:4,move:'shoot',quality:1000});
 const paid=await c.call(last);assert.equal(paid.outcome.ended,true);assert.equal(paid.outcome.step,5);
 assert.equal(paid.outcome.winUnits,10000);assert.equal(paid.player.balance,1090);
 assert.equal((await c.call(last)).replayed,true);assert.equal((await getDoc(ref)).data().balanceUnits,109000);
 await new Promise(resolve=>setTimeout(resolve,350));
 const next=randomUUID(),fresh=await c.call({action:'penalty',game:'penalty',bet:10,roundId:next,requestId:next,step:0,move:'shoot',quality:1000});
 assert.equal(fresh.player.penaltyRound.ladderVersion,2);assert.equal(fresh.player.balance,1080);
 await new Promise(resolve=>setTimeout(resolve,350));
 const collected=await c.call(request({action:'penalty',game:'penalty',bet:10,roundId:next,step:1,move:'collect',quality:0}));
 assert.equal(collected.player.balance,1095);
});
test('Penalty Rules reject free progress, skipped steps, changed bets and forged credits',async()=>{
  const identity='penalty-forged-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));const ref=doc(c.db,'players',c.uid),roundId=randomUUID();
  await c.call({action:'penalty',game:'penalty',bet:2.5,roundId,requestId:roundId,step:0,move:'shoot',quality:1000});
  await new Promise(resolve=>setTimeout(resolve,350));
  await assertFails(updateDoc(ref,{penaltyRound:null,revision:2,updatedAt:serverTimestamp()}));
  async function forged(changes={},profileChanges={}) {
    const old=(await getDoc(ref)).data(),id=randomUUID();
    const x={...engine.penalty(2.5,old.penaltyRound,'shoot',roundId,1000,()=>0),...changes};
    const next={...old,balanceUnits:old.balanceUnits+x.winUnits,revision:old.revision+1,lastOperationId:id,
      updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),
      penaltyRound:x.ended?null:{id:x.roundId,betUnits:x.betUnits,step:x.step,...(x.ladderVersion===2?{ladderVersion:2}:{})},...profileChanges};
    const batch=writeBatch(c.db);batch.set(ref,next);
    batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'penalty',game:'penalty',selected:-1,fingerprint:'forged',betUnits:0,
      winUnits:x.winUnits,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
      result:{game:'penalty',bet:x.betUnits/100,balanceBefore:old.balanceUnits/100,balanceDebited:old.balanceUnits/100,
        baseBalance:next.balanceUnits/100,player:publicPlayer(next),outcome:x}});
    await assertFails(batch.commit());
  }
  await forged({step:4});await forged({betUnits:1000});await forged({quality:0});
  await forged({winUnits:99999,ended:true});await forged({ladderVersion:1});await forged({}, {peaches:4});
  await assertFails(getDoc(doc(c.db,'players','another-penalty-player')));
});
async function client(name,identity=name,dependencies={}){
  const app=initializeApp({apiKey:'demo-key',projectId:'demo-king-rico',appId:'demo-app'},name);apps.push(app);
  const auth=getAuth(app);connectAuthEmulator(auth,'http://127.0.0.1:9099',{disableWarnings:true});
  const credential=GoogleAuthProvider.credential(JSON.stringify({sub:identity,email:`${identity}@example.test`,email_verified:true}));
  const signed=await signInWithCredential(auth,credential);
  const db=getFirestore(app);connectFirestoreEmulator(db,'127.0.0.1',8085);
  const store=createGameStore(db,signed.user.uid,dependencies);
  return {auth,db,uid:signed.user.uid,call:async data=>{
    try {return await store(data);}
    catch(error) {error.message=`${data.action}/${data.game || 'home'}: ${error.message}`;throw error;}
  }};
}
test('Spark wallet survives relogin and rules forbid unauthorized reads and arbitrary funding',async()=>{
  const name='wallet-'+randomUUID(),c=await client(name);
  let r=await c.call(request({action:'bootstrap',analyticsConsent:false}));assert.equal(r.player.balance,1000);
  const ref=doc(c.db,'players',c.uid);
  await assertFails(updateDoc(ref,{balanceUnits:9999999,revision:1,updatedAt:serverTimestamp()}));
  await assertSucceeds(getDoc(ref));await assertFails(getDoc(doc(c.db,'players','someone-else')));
  await assertFails(deleteDoc(ref));
  const gifts=await Promise.all([c.call(request({action:'bonus'})),c.call(request({action:'bonus'}))]);
  assert.deepEqual(gifts.map(r=>r.amount).sort((a,b)=>a-b),[0,50],'Two tabs collect the daily gift only once');
  assert.equal((await c.call(request({action:'bonus'}))).amount,0);
  const operation=request({action:'spin',game:'wheel',bet:10,selected:0});
  const [a,b]=await Promise.all([c.call(operation),c.call(operation)]);
  assert.deepEqual(a.outcome,b.outcome);assert.equal(a.player.balance,1050-10+a.outcome.winUnits/100);
  assert.ok(a.replayed || b.replayed,'One concurrent request must recover the existing operation');
  await assert.rejects(c.call({...operation,selected:1}));
  await assertFails(updateDoc(doc(c.db,'players',c.uid,'operations',operation.requestId),{winUnits:9999999}));
  await new Promise(r=>setTimeout(r,800));
  const slot=await c.call(request({action:'spin',game:'circus',bet:2.5}));
  assert.equal(slot.player.balance,a.player.balance-2.5+slot.outcome.winUnits/100);
  await signOut(c.auth);await assertFails(getDoc(ref));
  const again=await client(name+'-device',name);
  assert.equal((await again.call(request({action:'bootstrap'}))).player.balance,slot.player.balance);
});
test('Neck Rules preserve an early loss after reentry and replay without another draw',async()=>{
  const identity='neck-early-miss-'+randomUUID();
  const first=await client('neck-early-miss-first',identity,{rng:()=>.99});
  await first.call(request({action:'bootstrap'}));
  const start=request({action:'neck',game:'neck',move:'start',bet:10,roundId:randomUUID(),floor:0});
  const missed=await first.call(start);
  assert.equal(missed.outcome.ok,false);assert.equal(missed.player.balance,990);
  assert.equal(missed.player.neckRound,null);
  await signOut(first.auth);
  const returned=await client('neck-early-miss-returned',identity,{rng:()=>{throw Error('No redraw on replay');}});
  assert.equal((await returned.call(request({action:'bootstrap'}))).player.balance,990);
  const replay=await returned.call(start);
  assert.equal(replay.replayed,true);assert.deepEqual(replay.outcome,missed.outcome);
  assert.equal(replay.player.balance,990);
  await assert.rejects(returned.call(request({action:'neck',game:'neck',move:'collect',bet:10,
    roundId:start.roundId,floor:1})),{code:'king-rico/round-conflict'});
});
test('Fingo Rules debit once, preserve a pending roll across devices and settle one prize before animation',async()=>{
  let drawA=[],drawB=[];
  const identity='fingo-'+randomUUID(),c=await client(identity,identity,{rng:()=>drawA.shift()??0});
  await c.call(request({action:'bootstrap'}));
  // Existing players arrive with a daily gift, previous spins and legacy fields.
  await c.call(request({action:'bonus'}));
  await c.call(request({action:'spin',game:'wheel',bet:1,selected:0}));
  const ref=doc(c.db,'players',c.uid);
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:100025,peaches:2,neckRound:null}));
  await new Promise(resolve=>setTimeout(resolve,350));
  const other=await client(identity+'-device',identity,{rng:()=>drawB.shift()??0});
  const base={action:'fingo',game:'fingo',bet:2.5,roundId:randomUUID()};
  for(let used=0;used<5;used++) {
    drawA=rollDraws(used);drawB=rollDraws(used);
    const id=request({...base,move:'roll',used}),[a,b]=await Promise.all([c.call(id),other.call(id)]).catch(error=>{error.message='Fingo roll '+used+': '+error.message;throw error;});
    assert.equal(a.player.balance,997.75);assert.ok(a.replayed || b.replayed);
    assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.fingoRound.slots,a.outcome.slots);
    await assert.rejects(c.call(request({...base,move:'roll',used})),{code:'king-rico/round-conflict'});
    await new Promise(resolve=>setTimeout(resolve,350));
    drawA=[];drawB=[];
    const drop=request({...base,move:'drop',used,selected:used});
    const [paid,replay]=await Promise.all([other.call(drop),c.call(drop)]).catch(error=>{error.message='Fingo drop '+used+': '+error.message;throw error;});
    assert.ok(paid.replayed || replay.replayed);assert.equal(paid.outcome.marks.includes(used),true);
    assert.equal((await getDoc(ref)).data().balanceUnits,used===4?100275:99775);
    assert.equal(paid.player.fingoRound===null,used===4);
    await new Promise(resolve=>setTimeout(resolve,350));
  }
  assert.equal((await other.call(request({action:'bootstrap'}))).player.balance,1002.75);
});
test('Fingo Rules reject rerolls, invented marks, skipped balls, bet changes and arbitrary credits',async()=>{
  const name='fingo-forged-'+randomUUID(),c=await client(name,name,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const base={action:'fingo',game:'fingo',bet:2.5,roundId:randomUUID()};
  await c.call(request({...base,move:'roll',used:0}));
  const ref=doc(c.db,'players',c.uid);
  await assertFails(updateDoc(ref,{fingoRound:null,updatedAt:serverTimestamp(),revision:2}));
  async function forged(changes={},profileChanges={},valid=false) {
    const old=(await getDoc(ref)).data(),id=randomUUID();
    const x={...engine.fingo(2.5,old.fingoRound,'drop',base.roundId,0,()=>0),...changes};
    const next={...old,balanceUnits:old.balanceUnits+x.winUnits,revision:old.revision+1,lastOperationId:id,
      updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),
      fingoRound:x.ended?null:{id:x.roundId,betUnits:x.betUnits,targets:x.targets,marks:x.marks,used:x.used,slots:x.move==='roll'?x.slots:null,...(x.payoutVersion>=2?{payoutVersion:x.payoutVersion}:{}),...(x.cardVersion>=1?{cardVersion:x.cardVersion}:{})},...profileChanges};
    const batch=writeBatch(c.db);batch.set(ref,next);
    batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'fingo',game:'fingo',selected:x.move==='roll'?-1:0,
      fingerprint:'forged',betUnits:0,winUnits:x.winUnits,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
      result:{game:'fingo',bet:x.betUnits/100,balanceBefore:old.balanceUnits/100,balanceDebited:old.balanceUnits/100,
        baseBalance:next.balanceUnits/100,outcome:x}});
    await (valid?assertSucceeds(batch.commit()):assertFails(batch.commit()));
  }
  await new Promise(resolve=>setTimeout(resolve,350));
  await forged({move:'roll',bin:-1,used:0,marks:[false,false,false,false,false]});
  await forged({marks:[true,true,true,true,true],ended:true,winUnits:6250});
  await forged({used:21,ended:true});await forged({betUnits:1000});
  await forged({payoutVersion:0});await forged({payoutVersion:2});await forged({cardVersion:0});await forged({cardVersion:1});await forged({}, {fingoRound:{}});
  await forged({targets:[2,17,32,47,62]});await forged({winUnits:999999});await forged({}, {peaches:4});
  await assertFails(getDoc(doc(c.db,'players','another-fingo-player')));
  await forged({}, {},true); // Same batch shape must accept the unmodified transition.
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
    lastSpinAt:null,fingoRound:{id:base.roundId,betUnits:250,targets:[1,16,31,46,61],marks:[1,7,13,24],used:4,
      slots:[3,21,36,51,64],payoutVersion:2,cardVersion:1}}));
  await forged({ended:true,winUnits:12500}); // Five unrelated cells are not a quina.
  await forged({}, {},true);

});

test('Fingo Rules accept a first roll with the only golden pipe in any column',async()=>{
  const name='fingo-columns-'+randomUUID();let draws=[];
  const c=await client(name,name,{rng:()=>draws.shift()??.5});
  await c.call(request({action:'bootstrap'}));
  for(let column=0;column<5;column++){
    await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
      fingoRound:null,balanceUnits:100000,lastSpinAt:null}));
    draws=[...Array(5).fill(.5),...Array.from({length:5},(_,i)=>i===column?[0,.5]:[.99,.5]).flat()];
    const rolled=await c.call(request({action:'fingo',game:'fingo',bet:10,roundId:randomUUID(),move:'roll',used:0}));
    assert.deepEqual(rolled.outcome.slots.flatMap((n,c)=>engine.fingoCard.expandCard(rolled.outcome.targets,rolled.outcome.cardVersion).includes(n)?[c]:[]),[column]);
    assert.equal(rolled.player.balance,990);
  }
});
test('Fingo Rules pay every modern completion band at the saved multiplier',async()=>{
  const name='fingo-bands-'+randomUUID(),c=await client(name,name,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),targets=engine.fingoCard.newCard(()=>0);
  for(const payoutVersion of [2,3])for(let used=5;used<=30;used++){
    const roundId=randomUUID();
    await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
      balanceUnits:99000,lastSpinAt:null,fingoRound:{id:roundId,betUnits:1000,targets,
        marks:[0,1,2,3],used:used-1,slots:[6,21,36,51,61],payoutVersion,cardVersion:1}}));
    const move=request({action:'fingo',game:'fingo',bet:10,roundId,move:'drop',used:used-1,selected:4});
    const paid=await c.call(move);
    assert.equal(paid.outcome.winUnits,Math.round(1000*(payoutVersion===3?2:engine.fingoMultiplier(used,2))),'ball '+used+' v'+payoutVersion);
    assert.equal(paid.player.fingoRound,null);
    assert.equal((await c.call(move)).replayed,true);
  }
});
test('Fingo card Rules accept all rows, columns and diagonals with a single final credit',async()=>{
  const name='fingo-lines-'+randomUUID(),c=await client(name,name,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),targets=[1,16,31,46,61],card=engine.fingoCard.expandCard(targets);
  for(const line of engine.fingoCard.CARD_LINES){
    const roundId=randomUUID(),i=line[4],column=i%5,slots=[6,21,36,51,64];slots[column]=card[i];
    await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
      balanceUnits:0,lastSpinAt:null,fingoRound:{id:roundId,betUnits:1000,targets,marks:line.slice(0,4),used:4,slots,payoutVersion:3,cardVersion:1}}));
    const move=request({action:'fingo',game:'fingo',bet:10,roundId,move:'drop',used:4,selected:column});
    const paid=await c.call(move);assert.equal(paid.outcome.mark,i);assert.equal(paid.player.balance,20);
    assert.equal(paid.player.fingoRound,null);assert.equal((await c.call(move)).replayed,true);
  }
});
test('Fingo resumes paid legacy cards on v8 without changing odds or prizes',async()=>{
  const name='fingo-legacy-'+randomUUID(),c=await client(name,name,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),roundId=randomUUID(),targets=[1,16,31,46,61];
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
    balanceUnits:99000,lastSpinAt:null,fingoRound:{id:roundId,betUnits:1000,targets,marks:[true,true,true,true,false],used:4,slots:targets}}));
  const move=request({action:'fingo',game:'fingo',bet:10,roundId,move:'drop',used:4,selected:4});
  const paid=await c.call(move);assert.equal(paid.outcome.winUnits,25000);
  assert.equal(paid.outcome.payoutVersion,undefined);assert.equal(paid.player.balance,1240);
  assert.equal((await c.call(move)).replayed,true);
  assert.equal((await getDoc(ref)).data().fingoRound,null);
});
test('Fingo Rules settle the final ball while preserving an exhausted wallet',async()=>{
  const name='fingo-last-'+randomUUID(),c=await client(name,name,{rng:()=>0});
  await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),targets=[1,16,31,46,61],roundId=randomUUID();
  async function seed(marks) {
    await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{
      balanceUnits:0,lastSpinAt:null,fingoRound:{id:roundId,betUnits:250,targets,marks,used:29,slots:targets}}));
  }
  await seed([true,true,true,true,false]);
  assert.ok((await c.call(request({action:'bootstrap'}))).player.fingoRound);
  const last=request({action:'fingo',game:'fingo',bet:2.5,roundId,move:'drop',used:29,selected:4});
  const paid=await c.call(last);assert.equal(paid.outcome.winUnits,250);assert.equal(paid.player.balance,2.5);assert.equal(paid.player.fingoRound,null);
  assert.equal((await c.call(last)).replayed,true);
  await seed([false,false,false,false,false]);
  const missed=await c.call({...last,requestId:randomUUID()});
  assert.equal(missed.outcome.winUnits,0);assert.equal(missed.player.fingoRound,null);
  assert.equal((await c.call(request({action:'recharge'}))).player.balance,1000);
});
test('recharge Rules credit an exhausted wallet once after the daily gift and reject forged credits',async()=>{
  const identity='recharge-'+randomUUID(),c=await client(identity);
  await c.call(request({action:'bootstrap'}));await c.call(request({action:'bonus'}));
  const ref=doc(c.db,'players',c.uid);
  async function seed(changes) {
    await environment.withSecurityRulesDisabled(async context=>updateDoc(doc(context.firestore(),'players',c.uid),changes));
  }
  await seed({balanceUnits:25,peaches:3});
  const original=(await getDoc(ref)).data(),id=request({action:'recharge'});
  const [a,b]=await Promise.all([c.call(id),c.call(id)]);
  assert.equal(a.player.balance,1000.25);assert.equal(b.player.balance,1000.25);assert.ok(a.replayed || b.replayed);
  assert.deepEqual(a.player.bonus,original.bonus);assert.equal(a.player.peaches,3);
  assert.equal((await c.call(request({action:'bonus'}))).amount,0);
  assert.equal((await c.call(request({action:'recharge'}))).amount,0);
  const other=await client(identity+'-device',identity);
  assert.equal((await other.call(request({action:'bootstrap'}))).player.balance,1000.25);
  async function forged(credit=100000,changes={}) {
    const old=(await getDoc(ref)).data(),operationId=randomUUID(),batch=writeBatch(c.db);
    const next={...old,balanceUnits:old.balanceUnits+credit,revision:old.revision+1,lastOperationId:operationId,
      updatedAt:serverTimestamp(),...changes};
    const player={balance:next.balanceUnits/100,peaches:next.peaches,settings:next.settings,bonus:next.bonus,
      neckRound:next.neckRound || null,analyticsConsent:next.analyticsConsent,revision:next.revision};
    batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',operationId),{action:'recharge',game:'home',selected:-1,
      fingerprint:'forged',betUnits:0,winUnits:credit,result:{amount:credit/100,player},createdAt:serverTimestamp(),rulesVersion:'2026-10-13-spark-v2'});
    await assertFails(batch.commit());
  }
  await forged(); // sufficient funds
  await seed({balanceUnits:0});
  await forged(999999);await forged(100000,{peaches:4});
  await forged(100000,{bonus:{day:null,dayIndex:-1,streak:0}});
  await seed({neckRound:{id:randomUUID(),betUnits:100000,floor:1,peachAt:0,savedUnits:0}});
  const paid=await c.call(request({action:'recharge'}));
  assert.equal(paid.amount,1000);assert.equal(paid.player.neckRound.floor,1);
  await forged();
  const collect=request({action:'neck',game:'neck',move:'collect',bet:1000,roundId:paid.player.neckRound.id,floor:1});
  const prize=await c.call(collect);assert.equal(prize.player.balance,2100);assert.equal(prize.player.neckRound,null);
  assert.equal((await other.call(collect)).replayed,true);assert.equal((await getDoc(ref)).data().balanceUnits,210000);
  await seed({neckRound:null,balanceUnits:0});
  const [x,y]=await Promise.all([c.call(request({action:'recharge'})),other.call(request({action:'recharge'}))]);
  assert.equal((await getDoc(ref)).data().balanceUnits,100000);
  assert.equal(x.amount+y.amount,1000);
});
test('Neck Rules preserve a legacy account, resume another device and pay collection once',async()=>{
  const identity='neck-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid);
  await environment.withSecurityRulesDisabled(async context=>{
    const legacy=doc(context.firestore(),'players',c.uid),p=(await getDoc(legacy)).data();
    delete p.settings.neckBetIdx;delete p.neckRound;await setDoc(legacy,{...p,balanceUnits:100025});
  });
  const roundId=randomUUID(),start=request({action:'neck',game:'neck',move:'start',bet:2.5,roundId,floor:0});
  const [a,b]=await Promise.all([c.call(start),c.call(start)]);
  assert.equal(a.player.balance,997.75);assert.equal(a.player.neckRound.floor,1);assert.ok(a.replayed || b.replayed);
  const other=await client(identity+'-device',identity,{rng:()=>0});
  assert.equal((await other.call(request({action:'bootstrap'}))).player.neckRound.id,roundId);
  await new Promise(r=>setTimeout(r,350));
  const step=await other.call(request({action:'neck',game:'neck',move:'climb',bet:2.5,roundId,floor:1}));assert.equal(step.player.neckRound.floor,2);
  await new Promise(r=>setTimeout(r,350));
  const collect=request({action:'neck',game:'neck',move:'collect',bet:2.5,roundId,floor:2});
  const [paid,replay]=await Promise.all([c.call(collect),other.call(collect)]);
  assert.equal(paid.player.balance,1000.75);assert.equal(replay.player.balance,1000.75);assert.equal(paid.player.neckRound,null);
  await assert.rejects(other.call(request({action:'neck',game:'neck',move:'climb',bet:2.5,roundId,floor:1})),{code:'king-rico/round-conflict'});
});
test('Neck Rules reject arbitrary guarantees, free progression and unbound credits',async()=>{
  const c=await client('neck-forgery-'+randomUUID());await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),p=(await getDoc(ref)).data();
  await assertFails(updateDoc(ref,{neckRound:{id:randomUUID(),betUnits:1000,floor:10,peachAt:6,savedUnits:999999},updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{neckRound:{id:randomUUID(),betUnits:1000,floor:1,peachAt:0,savedUnits:0},updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{settings:{...p.settings,neckBetIdx:13},updatedAt:serverTimestamp(),revision:1}));
  const id=randomUUID(),roundId=randomUUID(),b=writeBatch(c.db);
  const next={...p,neckRound:null,balanceUnits:p.balanceUnits+50000,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp(),revision:1,lastOperationId:id};
  const outcome={move:'collect',roundId,betUnits:1000,peachAt:0,floor:33,savedUnits:0,ok:true,ended:true,winUnits:50000};
  b.set(ref,next);b.set(doc(c.db,'players',c.uid,'operations',id),{action:'neck',game:'neck',selected:-1,fingerprint:'forged',betUnits:0,winUnits:50000,
    result:{player:{balance:1500,peaches:0,bonus:p.bonus,settings:p.settings,analyticsConsent:false,revision:1,neckRound:null},
      game:'neck',bet:10,balanceBefore:1000,balanceDebited:1000,outcome,baseBalance:1500},createdAt:serverTimestamp(),rulesVersion:'2026-10-13-spark-v2'});
  await assertFails(b.commit());
});
test('Neck Rules validate Happeach guarantee, misses and automatic final-floor settlement',async()=>{
  const identity='neck-guarantee-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});await c.call(request({action:'bootstrap'}));
  const roundId=randomUUID();let r;
  for(let floor=1;floor<=6;floor++) {
    r=await c.call(request({action:'neck',game:'neck',move:floor===1?'start':'climb',bet:10,roundId,floor:floor-1}));
    assert.equal(r.player.neckRound.floor,floor);await new Promise(resolve=>setTimeout(resolve,320));
  }
  assert.equal(r.player.neckRound.savedUnits,1550);
  const failing=await client(identity+'-fail',identity,{rng:()=>.99});
  r=await failing.call(request({action:'neck',game:'neck',move:'climb',bet:10,roundId,floor:6}));
  assert.equal(r.player.balance,1005.5);assert.equal(r.player.neckRound,null);
  await environment.withSecurityRulesDisabled(async context=>{
    const ref=doc(context.firestore(),'players',c.uid),p=(await getDoc(ref)).data();
    await setDoc(ref,{...p,lastSpinAt:null,neckRound:{id:roundId,betUnits:1000,floor:32,peachAt:6,savedUnits:1550}});
  });
  r=await c.call(request({action:'neck',game:'neck',move:'climb',bet:10,roundId,floor:32}));
  assert.equal(r.outcome.floor,33);assert.equal(r.outcome.winUnits,50000);assert.equal(r.player.balance,1505.5);assert.equal(r.player.neckRound,null);
});
test('Spark rules validate creation, settings, timestamps, balances, operation binding and providers',async()=>{
  const c=await client('rules-'+randomUUID());await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),p=(await getDoc(ref)).data();
  await assertFails(setDoc(ref,{...p,email:'extra@example.test',updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{settings:{...p.settings,sfxLvl:9},updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{createdAt:serverTimestamp(),updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{balanceUnits:-1,updatedAt:serverTimestamp(),revision:1}));
  await assertSucceeds(c.call(request({action:'settings',settings:{sfxLvl:0},analyticsConsent:true})));
  await assertFails(updateDoc(ref,{lastOperationId:randomUUID(),updatedAt:serverTimestamp(),revision:2}));
  await environment.withSecurityRulesDisabled(async context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:100}));
  await assert.rejects(c.call(request({action:'spin',game:'wheel',bet:10,selected:0})),{code:'king-rico/failed-precondition'});
  const anonymous=environment.unauthenticatedContext().firestore();await assertFails(getDoc(doc(anonymous,'players',c.uid)));
  const otherProvider=environment.authenticatedContext('password-user',{firebase:{sign_in_provider:'password'}}).firestore();
  await assertFails(setDoc(doc(otherProvider,'players','password-user'),p));
  // Forged but bounded lottery outcomes remain possible in Spark. Rules can
  // independently validate the server-clock bonus limit tested below.
  const today=await c.call(request({action:'bonus'}));
  const current=(await getDoc(ref)).data(),id=randomUUID(),b=writeBatch(c.db);
  const next={...current,balanceUnits:current.balanceUnits+5000,revision:current.revision+1,lastOperationId:id,updatedAt:serverTimestamp()};
  const publicP={...today.player,balance:next.balanceUnits/100,revision:next.revision};
  b.set(ref,next);b.set(doc(c.db,'players',c.uid,'operations',id),{action:'bonus',game:'home',selected:-1,
    fingerprint:'forged',betUnits:0,winUnits:5000,result:{amount:50,player:publicP},createdAt:serverTimestamp(),rulesVersion:'2026-10-12-spark-v1'});
  await assertFails(b.commit());
});
test('Clown Rules persist ten throws, reject forged progress and settle across devices once',async()=>{
 const identity='clown-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),roundId=randomUUID(),base={action:'clown',game:'clown',bet:2.5,roundId,selected:0};
 const first={...base,requestId:roundId,used:0};const [a,b]=await Promise.all([c.call(first),c.call(first)]);
 assert.ok(a.replayed || b.replayed);assert.equal(a.player.balance,997.5);
 const other=await client(identity+'other',identity,{rng:()=>0});assert.equal((await other.call(request({action:'bootstrap'}))).player.clownRound.used,1);
 await assertFails(updateDoc(ref,{clownRound:null,updatedAt:serverTimestamp(),revision:2}));
 for(let used=1;used<10;used++) {
  await new Promise(r=>setTimeout(r,350));const shot=request({...base,used});const result=await other.call(shot);
  assert.equal((await c.call(shot)).replayed,true);assert.equal(result.player.balance,used===9?1001.3:997.5);
 }
 assert.equal((await getDoc(ref)).data().clownStats.winUnits,380);
 assert.equal((await c.call(first)).replayed,true);
 await assert.rejects(c.call(request({...base,used:9})),{code:'king-rico/round-conflict'});
});
test('Bounce Rules validate gold, saved checkpoint, loss, replay and restore',async()=>{
 const identity='bounce-'+randomUUID(),c=await client(identity,identity);await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID(),base={action:'bounce',game:'bounce',bet:1000,roundId,gold:false};
 const start={...base,move:'start',n:0,requestId:roundId};await c.call(start);assert.equal((await c.call(start)).replayed,true);
 assert.ok((await c.call(request({action:'bootstrap'}))).player.bounceRound);
 for(let n=0;n<10;n++) {await new Promise(r=>setTimeout(r,350));const step=request({...base,move:'land',n,gold:n===2});await c.call(step);assert.equal((await c.call(step)).replayed,true);}
 const other=await client(identity+'other',identity);assert.equal((await other.call(request({action:'bootstrap'}))).player.bounceRound.n,10);
 await new Promise(r=>setTimeout(r,350));const fall=request({...base,move:'fall',n:10});const r=await c.call(fall);
 assert.equal(r.player.balance,4500);assert.equal(r.player.bounceRound,null);assert.equal((await other.call(fall)).replayed,true);
 await assertFails(updateDoc(doc(c.db,'players',c.uid),{balanceUnits:99999999,revision:r.player.revision+1,updatedAt:serverTimestamp()}));
});
test('Wheel Rules match all 13 targets and displayed color/Fortune prizes',async()=>{
 const identity='wheel13-'+randomUUID();let rng=0;
 const c=await client(identity,identity,{rng:()=>rng});await c.call(request({action:'bootstrap'}));
 for(const [selected,value,win] of [[0,0,25000],[12,0,10000],[12,.1,2000],[12,.99,0]]) {
  rng=value;await new Promise(r=>setTimeout(r,750));const result=await c.call(request({action:'spin',game:'wheel',bet:10,selected}));assert.equal(result.outcome.winUnits,win);
 }
});
test('Clown Rules persist misses and whole-number multipliers, without numeric type mismatches',async()=>{
 const identity='clown-targets-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID(),base={action:'clown',game:'clown',bet:1,roundId};
 let sum=0;
 for(const [used,selected] of [4,-1,2,1,0,5,-1,3,0,-1].entries()) {
  if(used) await new Promise(r=>setTimeout(r,350));
  const r=await c.call({...base,used,selected,requestId:used===0?roundId:randomUUID()});
  sum+=Math.round(100*(selected<0?0:engine.CLOWN_MULTIPLIERS[selected])/10);
  assert.equal(r.outcome.sumUnits,sum);assert.equal(r.player.balance,used===9?999+sum/100:999);
 }
});

test('Flying Rules preserve the real wallet, balloon order, cross-device collection and all ten prizes',async()=>{
 const name='flying-'+randomUUID(),c=await client(name,name,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID(),base={action:'flying',game:'flying',bet:2.5,roundId};
 const first={...base,requestId:roundId,move:'pop',step:0,selected:4};
 const [a,b]=await Promise.all([c.call(first),c.call(first)]);assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,997.5);
 const second=await client(name+'-other',name,{rng:()=>{throw Error('No redraw on collect');}});
 assert.deepEqual((await second.call(request({action:'bootstrap'}))).player.flyingRound.popped,[4]);
 await assertFails(updateDoc(doc(c.db,'players',c.uid),{flyingRound:null,revision:2,updatedAt:serverTimestamp()}));
 await new Promise(r=>setTimeout(r,350));
 const take=request({...base,move:'collect',step:1,selected:-1});const paid=await second.call(take);
 assert.equal(paid.player.balance,1000.5);assert.equal((await c.call(take)).replayed,true);
 await assert.rejects(c.call(request({...base,move:'pop',step:1,selected:3})),{code:'king-rico/round-conflict'});
 await new Promise(r=>setTimeout(r,350));
 const finalId=randomUUID();
 for(let step=0;step<10;step++){
  const x=await c.call({...base,roundId:finalId,requestId:step===0?finalId:randomUUID(),move:'pop',step,selected:step});
  assert.equal(x.player.balance,step===9?1048:998);assert.equal(x.outcome.step,step+1);
  await new Promise(r=>setTimeout(r,350));
 }
});
test('21 Rules persist natural, tie, bust and bank turns without allowing extra credits or forged cards',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');let rng=rngFor([9,5,7,6,22]);
 const name='twentyOne-'+randomUUID(),c=await client(name,name,{rng:()=>rng()});await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID(),base={action:'twentyOne',game:'twentyOne',bet:2.5,roundId};
 const first={...base,requestId:roundId,move:'start',turn:0};const [a,b]=await Promise.all([c.call(first),c.call(first)]);
 assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,997.5);assert.equal(a.outcome.round.turn,1);
 const second=await client(name+'-other',name,{rng:()=>{throw Error('Resume must not shuffle');}});
 assert.deepEqual((await second.call(request({action:'bootstrap'}))).player.twentyOneRound,a.outcome.round);
 await new Promise(r=>setTimeout(r,350));await second.call(request({...base,move:'stand',turn:1}));
 await new Promise(r=>setTimeout(r,350));const final=request({...base,move:'dealer',turn:2});const win=await c.call(final);
 assert.equal(win.outcome.round.result.reason,'dealer-bust');assert.equal(win.player.balance,1002.5);
 assert.equal((await second.call(final)).replayed,true);
 await assert.rejects(c.call(request({...base,move:'hit',turn:2})),{code:'king-rico/round-conflict'});
 await assertFails(updateDoc(doc(c.db,'players',c.uid),{'twentyOneRound.player':[0,9],balanceUnits:999999,revision:4,updatedAt:serverTimestamp()}));
 await new Promise(r=>setTimeout(r,350));rng=rngFor([0,8,9,7]);const id=randomUUID();
 await c.call({...base,roundId:id,requestId:id,move:'start',turn:0});await new Promise(r=>setTimeout(r,350));
 const natural=await c.call(request({...base,roundId:id,move:'dealer',turn:1}));
 assert.equal(natural.player.balance,1006.25);assert.equal(natural.outcome.round.result.reason,'natural');
 await new Promise(r=>setTimeout(r,350));rng=rngFor([9,8,7,6,22]);const id2=randomUUID();
 await c.call({...base,roundId:id2,requestId:id2,move:'start',turn:0});await new Promise(r=>setTimeout(r,350));
 const busted=await c.call(request({...base,roundId:id2,move:'hit',turn:1}));assert.equal(busted.outcome.round.result.reason,'player-bust');assert.equal(busted.player.balance,1003.75);
});

test('21 Rules reject modified decks, skipped cards, fake totals and forged payout during a hand',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');const name='21-forged-'+randomUUID(),c=await client(name,name,{rng:rngFor([9,5,7,6,22])});
 await c.call(request({action:'bootstrap'}));const roundId=randomUUID();
 await c.call({action:'twentyOne',game:'twentyOne',bet:1000,roundId,requestId:roundId,move:'start',turn:0});
 assert.ok((await c.call(request({action:'bootstrap'}))).player.twentyOneRound);
 const ref=doc(c.db,'players',c.uid);await new Promise(r=>setTimeout(r,350));
 async function forge(change,credit=0){
  const old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.twentyOne(1000,old.twentyOneRound,'hit',roundId);
  change(outcome);const next={...old,twentyOneRound:outcome.round,balanceUnits:old.balanceUnits+credit,revision:old.revision+1,
   lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'twentyOne',game:'twentyOne',selected:-1,fingerprint:'forged',betUnits:0,winUnits:credit,
   createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{game:'twentyOne',bet:1000,balanceBefore:0,balanceDebited:0,baseBalance:credit/100,outcome}});
  await assertFails(batch.commit());
 }
 await forge(x=>{[x.round.deck[4],x.round.deck[5]]=[x.round.deck[5],x.round.deck[4]];});
 await forge(x=>{x.round.cursor++;});await forge(x=>{x.round.playerHard=21;});
 await forge(x=>{x.winUnits=99999;},99999);
});

test('21 Rules validate both naturals, bank natural, ties and soft-ace adjustment',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');let draw;const name='21-aces-'+randomUUID(),c=await client(name,name,{rng:()=>draw()});await c.call(request({action:'bootstrap'}));
 for(const [prefix,moves,reason] of [
  [[0,13,9,22],['dealer'],'both-21'],[[8,0,7,9],['dealer'],'dealer-21'],
  [[9,8,7,21],['stand','dealer'],'equal'],[[0,13,5,18],['stand','dealer'],'equal'],
  [[0,8,5,7,22],['hit','stand','dealer'],'equal']]){
  draw=rngFor(prefix);const roundId=randomUUID(),base={action:'twentyOne',game:'twentyOne',bet:2.5,roundId};
  let result=await c.call({...base,requestId:roundId,move:'start',turn:0});
  for(const move of moves){await new Promise(r=>setTimeout(r,350));result=await c.call(request({...base,move,turn:result.outcome.round.turn}));}
  assert.equal(result.outcome.round.result.reason,reason);assert.equal(result.player.balance,reason==='dealer-21'?997.5:reason==='both-21'?1000:997.5);
  await new Promise(r=>setTimeout(r,350));
 }
});

test('Cached v3 clients can play another game without erasing a saved 21 hand',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');const name='21-legacy-'+randomUUID(),c=await client(name,name,{rng:rngFor([9,5,7,6])});
 await c.call(request({action:'bootstrap'}));const roundId=randomUUID();
 await c.call({action:'twentyOne',game:'twentyOne',move:'start',bet:10,turn:0,roundId,requestId:roundId});
 await new Promise(r=>setTimeout(r,750));const ref=doc(c.db,'players',c.uid),old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.wheel(1,1,()=>.99);
 const next={...old,balanceUnits:old.balanceUnits-100+outcome.winUnits,settings:{...old.settings,wheelBetIdx:0},revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
 // Reproduce the v3 public snapshot, which predates Flying, 21 and Bridge.
 const player=publicPlayer(next);delete player.flyingRound;delete player.twentyOneRound;delete player.bridgeRound;
 const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'wheel',selected:1,fingerprint:'legacy-v3',betUnits:100,winUnits:outcome.winUnits,
  createdAt:serverTimestamp(),rulesVersion:'2026-10-19-spark-v3',result:{game:'wheel',bet:1,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-100)/100,baseBalance:next.balanceUnits/100,outcome,player}});
 await assertSucceeds(batch.commit());assert.equal((await getDoc(ref)).data().twentyOneRound.id,roundId);
});

test('33 Rules preserve literal ranks, exact 33, shared balance, replay and cross-device bank turns',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');const name='33-'+randomUUID(),c=await client(name,name,{rng:rngFor([12,25,11,10,7,38],{guided33:true})});
 await c.call(request({action:'bootstrap'}));const roundId=randomUUID(),base={action:'twentyOne',game:'twentyOne',bet:1000,roundId,target:33};
 const opening={...base,requestId:roundId,move:'start',turn:0};const [a,b]=await Promise.all([c.call(opening),c.call(opening)]);
 assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,0);assert.equal(a.outcome.round.target,33);assert.equal(a.outcome.round.playerHard,25);
 assert.ok((await c.call(request({action:'bootstrap'}))).player.twentyOneRound);
 const other=await client(name+'-other',name,{rng:()=>{throw Error('Resume cannot shuffle');}});assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.twentyOneRound,a.outcome.round);
 await new Promise(r=>setTimeout(r,350));const hit=await other.call(request({...base,move:'hit',turn:1}));assert.equal(hit.outcome.round.playerHard,33);assert.equal(hit.outcome.round.phase,'dealer');
 await new Promise(r=>setTimeout(r,350));const final=request({...base,move:'dealer',turn:2});const win=await c.call(final);assert.equal(win.player.balance,2080);assert.equal(win.outcome.round.dealerHard,37);
 assert.equal((await other.call(final)).replayed,true);await assert.rejects(c.call(request({...base,move:'hit',turn:2})),{code:'king-rico/round-conflict'});
});
test('33 Rules enforce bank 27, ties, both busts, and the literal value of one',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');let draw;const name='33-outcomes-'+randomUUID(),c=await client(name,name,{rng:()=>draw()});await c.call(request({action:'bootstrap'}));
 for(const [prefix,moves,reason,total] of [
  [[12,25,11,38,0],['stand','dealer'],'lower',25],
  [[12,25,11,24,7,20],['hit','dealer'],'equal',33],
  [[12,0,25,1,11],['hit'],'player-bust',38],
  [[12,11,25,26,38,51],['stand','dealer','dealer'],'dealer-bust',26],
  [[0,11,10,12,1],['stand','dealer'],'lower',12]]){
  draw=rngFor(prefix,{guided33:true});const roundId=randomUUID(),base={action:'twentyOne',game:'twentyOne',bet:2.5,roundId,target:33};
  let x=await c.call({...base,requestId:roundId,move:'start',turn:0});
  for(const move of moves){await new Promise(r=>setTimeout(r,350));x=await c.call(request({...base,move,turn:x.outcome.round.turn}));}
  assert.equal(x.outcome.round.result.reason,reason);assert.equal(x.outcome.round.playerHard,total);assert.equal(x.outcome.round.playerAces,0);
  await new Promise(r=>setTimeout(r,350));
 }
});
test('33 Rules reject changed targets, capped face-card values, forged totals/decks/prizes',async()=>{
 const {rngFor}=await import('./helpers/twenty-one.cjs');const name='33-forged-'+randomUUID(),c=await client(name,name,{rng:rngFor([12,25,11,10,7,38],{guided33:true})});
 await c.call(request({action:'bootstrap'}));const roundId=randomUUID();await c.call({action:'twentyOne',game:'twentyOne',bet:10,roundId,requestId:roundId,move:'start',turn:0,target:33});
 const ref=doc(c.db,'players',c.uid);await new Promise(r=>setTimeout(r,350));
 async function forge(change,credit=0){
  const old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.twentyOne(10,old.twentyOneRound,'hit',roundId);change(outcome);
  const next={...old,twentyOneRound:outcome.round,balanceUnits:old.balanceUnits+credit,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'twentyOne',game:'twentyOne',selected:-1,fingerprint:'forged',betUnits:0,winUnits:credit,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
   result:{game:'twentyOne',bet:10,balanceBefore:old.balanceUnits/100,balanceDebited:old.balanceUnits/100,baseBalance:next.balanceUnits/100,outcome}});await assertFails(batch.commit());
 }
 await forge(x=>{x.round.dealVersion=1;});await forge(x=>{x.round.winFactor=300;});await forge(x=>{x.round.target=21;});await forge(x=>{x.round.playerHard=28;});await forge(x=>{x.round.playerAces=1;});await forge(x=>{x.round.deck.reverse();});await forge(x=>{x.round.cursor++;});await forge(x=>{x.winUnits=99999;},99999);
});

test('Claw Rules persist one deterministic grab, exact cents, immutable result and cross-device replay',async()=>{
 const name='claw-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID(),grab={action:'claw',game:'claw',bet:2.5,selected:4,aimX:500,aimZ:500,seed:0,roundId,requestId:roundId};
 const [a,b]=await Promise.all([c.call(grab),c.call(grab)]);assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,1005);assert.equal(a.outcome.quality,1000);assert.equal(a.outcome.winUnits,750);
 const other=await client(name+'-other',name);assert.equal((await other.call(grab)).replayed,true);assert.equal((await other.call(request({action:'bootstrap'}))).player.balance,1005);
 const op=doc(other.db,'players',c.uid,'operations',roundId);assert.equal((await getDoc(op)).data().result.outcome.winUnits,750);await assertFails(updateDoc(op,{'result.outcome.winUnits':99999}));
 const stranger=await client(name+'-stranger',name+'-stranger');await stranger.call(request({action:'bootstrap'}));await assertFails(getDoc(doc(stranger.db,'players',c.uid,'operations',roundId)));
 for(const [aimX,expected]of[[548,1010],[549,1010],[596,1010],[597,1007.5]]){
  await new Promise(r=>setTimeout(r,750));const id=randomUUID(),x=await c.call({...grab,aimX,roundId:id,requestId:id});assert.equal(x.player.balance,expected);
 }
});
test('Claw Rules reject fake accuracy, invented payouts, changed positions, wrong prize and mismatched operation IDs',async()=>{
 const name='claw-forged-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid);
 async function forge(change,credit=0){
  const old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.claw(10,4,700,500,0,id);change(outcome);
  const next={...old,settings:{...old.settings,clawBetIdx:3},balanceUnits:old.balanceUnits-1000+credit,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'claw',game:'claw',selected:4,fingerprint:'forged',betUnits:1000,winUnits:credit,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
   result:{game:'claw',bet:10,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-1000)/100,baseBalance:next.balanceUnits/100,outcome}});await assertFails(batch.commit());
 }
 await forge(x=>{x.quality=1000;x.winUnits=3000;},3000);await forge(x=>{x.winUnits=999999;},999999);await forge(x=>{x.aimX=-1;});await forge(x=>{x.selected=9;});await forge(x=>{x.seed=9;});await forge(x=>{x.betUnits=100;});await forge(x=>{x.roundId=randomUUID();});
});

test('Race Rules settle once, resume the same result, preserve exact cents and private immutable operations',async()=>{
 const name='race-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const id=randomUUID(),bet={action:'race',game:'race',bet:2.5,selected:1,seed:21,roundId:id,requestId:id};
 const [a,b]=await Promise.all([c.call(bet),c.call(bet)]);assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,1007);assert.equal(a.outcome.winUnits,950);
 const other=await client(name+'-other',name);assert.equal((await other.call(bet)).replayed,true);
 const op=doc(other.db,'players',c.uid,'operations',id);assert.equal((await getDoc(op)).data().result.outcome.seed,21);await assertFails(updateDoc(op,{'result.outcome.winner':3}));
 const stranger=await client(name+'-stranger',name+'-stranger');await stranger.call(request({action:'bootstrap'}));await assertFails(getDoc(doc(stranger.db,'players',c.uid,'operations',id)));
 await new Promise(r=>setTimeout(r,750));const loss=randomUUID();assert.equal((await c.call({...bet,selected:0,requestId:loss,roundId:loss})).player.balance,1004.5);
});
test('Race Rules reject invented winners, overpayments, invalid marbles/seeds and mismatched IDs',async()=>{
 const name='race-forged-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));const ref=doc(c.db,'players',c.uid);
 async function forge(change,credit=0){const old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.race(10,0,1,id);change(outcome);
  const next={...old,settings:{...old.settings,raceBetIdx:3},balanceUnits:old.balanceUnits-1000+credit,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'race',game:'race',selected:0,fingerprint:'forged',betUnits:1000,winUnits:credit,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{game:'race',bet:10,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-1000)/100,baseBalance:next.balanceUnits/100,outcome}});await assertFails(batch.commit());
 }
 await forge(x=>{x.winner=0;x.winUnits=3800;},3800);await forge(x=>{x.winUnits=99999;},99999);await forge(x=>{x.selected=4;});await forge(x=>{x.seed=65536;});await forge(x=>{x.seed=-1;});await forge(x=>{x.roundId=randomUUID();});await forge(x=>{x.betUnits=250;});await forge(x=>{x.version=2;x.seed=65535;});await forge(x=>{x.version=4;});await forge(x=>{x.version=2;x.seed=0;x.winner=0;x.winUnits=3800;},3800);await forge(x=>{x.version=2;x.seed=0;x.winner=0;x.winUnits=5000;},5000);
});

test('Five-marble Race Rules pay the fifth participant 4.8x, deduplicate it and still honor old four-marble rounds',async()=>{
 const name='race-five-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const id=randomUUID(),bet={action:'race',game:'race',bet:2.5,selected:4,seed:24,version:2,roundId:id,requestId:id};
 const a=await c.call(bet);assert.equal(a.player.balance,1009.5);assert.equal(a.outcome.winUnits,1200);assert.equal(a.outcome.winner,4);assert.equal((await c.call(bet)).replayed,true);
 const op=doc(c.db,'players',c.uid,'operations',id);await assertFails(updateDoc(op,{'result.outcome.version':1}));
 await new Promise(r=>setTimeout(r,750));const old=randomUUID();const legacy=await c.call({action:'race',game:'race',bet:2.5,selected:1,seed:21,roundId:old,requestId:old});assert.equal(legacy.outcome.winUnits,950);assert.equal(legacy.player.balance,1016.5);
});

test('Circus v4 Race Rules pay 4.8x winner and 19.2x exact pair, and reject forged pairs',async()=>{
 const name='race-v4-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const pair=engine.race(2.5,0,22,'probe',4,1),w=pair.winner,s=pair.second;
 const id=randomUUID(),bet={action:'race',game:'race',bet:2.5,selected:w,selected2:s,seed:22,version:4,roundId:id,requestId:id};
 const a=await c.call(bet);assert.equal(a.outcome.winUnits,4800);assert.equal(a.player.balance,1000-2.5+48);assert.equal((await c.call(bet)).replayed,true);
 await new Promise(r=>setTimeout(r,750));const id2=randomUUID();const b=await c.call({...bet,selected2:-1,roundId:id2,requestId:id2});assert.equal(b.outcome.winUnits,1200);
 const ref=doc(c.db,'players',c.uid);
 for(const change of[x=>{x.second=(s+1)%5===w?(s+2)%5:(s+1)%5;x.selected2=x.second;},x=>{x.seed=640;},x=>{x.selected2=x.selected;},x=>{delete x.second;}]){
  await new Promise(r=>setTimeout(r,750));
  const old=(await getDoc(ref)).data(),roundId=randomUUID(),outcome=engine.race(2.5,w,22,roundId,4,s);change(outcome);
  const next={...old,settings:{...old.settings,raceBetIdx:1},balanceUnits:old.balanceUnits-250+4800,revision:old.revision+1,lastOperationId:roundId,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:old.firstSpinAt??serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',roundId),{action:'race',game:'race',selected:outcome.selected,fingerprint:'forged',betUnits:250,winUnits:4800,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{game:'race',bet:2.5,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-250)/100,outcome,baseBalance:next.balanceUnits/100}});await assertFails(batch.commit());
 }
});

 test('Gravity Race Rules validate physical finish tables, replay and reject invented winners',async()=>{
 const name='race-physics-'+randomUUID(),c=await client(name,name);await c.call(request({action:'bootstrap'}));
 const id=randomUUID(),winner=engine.race(2.5,0,21,id,3).winner,bet={action:'race',game:'race',bet:2.5,selected:winner,seed:21,version:3,roundId:id,requestId:id};
 const [a,b]=await Promise.all([c.call(bet),c.call(bet)]);assert.equal(a.outcome.version,3);assert.equal(a.outcome.winUnits,1200);assert.equal(a.player.balance,1009.5);assert.ok(a.replayed||b.replayed);
 const other=await client(name+'-second',name);assert.equal((await other.call(bet)).replayed,true);
 const ref=doc(c.db,'players',c.uid);await new Promise(r=>setTimeout(r,750));
 for(const change of[x=>{x.winner=(winner+1)%5;x.selected=x.winner;},x=>{x.seed=160;}]){
  const old=(await getDoc(ref)).data(),roundId=randomUUID(),outcome=engine.race(2.5,winner,21,roundId,3);change(outcome);
  const next={...old,settings:{...old.settings,raceBetIdx:1},balanceUnits:old.balanceUnits-250+1200,revision:old.revision+1,lastOperationId:roundId,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',roundId),{action:'race',game:'race',selected:outcome.selected,fingerprint:'forged',betUnits:250,winUnits:1200,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{game:'race',bet:2.5,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-250)/100,baseBalance:next.balanceUnits/100,outcome}});await assertFails(batch.commit());
 }
 });

test('recharge Rules preserve every paused game and prevent concurrent or replayed extra credit',async()=>{
 const name='recharge-paused-'+randomUUID(),c=await client(name),other=await client(name+'-other',name);
 await c.call(request({action:'bootstrap'}));const ref=doc(c.db,'players',c.uid);
 const fields=['neckRound','fingoRound','penaltyRound','clownRound','bounceRound','flyingRound','twentyOneRound'];
 for(const field of fields){
  // Legacy rounds are opaque to recharge: no progress may be rewritten or lost.
  const round={id:randomUUID(),betUnits:100000,step:1,phase:'player',popped:[2]};
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:25,[field]:round}));
  const recharge=request({action:'recharge'});
  const [a,b]=await Promise.all([c.call(recharge),other.call(request({action:'recharge'}))]);
  assert.equal(a.amount+b.amount,1000);assert.equal((await getDoc(ref)).data().balanceUnits,100025);
  assert.equal((await c.call(recharge)).player.balance,1000.25);
  assert.deepEqual((await getDoc(ref)).data()[field],round);
  assert.equal((await other.call(request({action:'recharge'}))).amount,0);
  await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:0}));
  const before=(await getDoc(ref)).data(),id=randomUUID(),batch=writeBatch(c.db);
  const next={...before,balanceUnits:before.balanceUnits+100000,[field]:null,revision:before.revision+1,lastOperationId:id,updatedAt:serverTimestamp()};
  batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'recharge',game:'home',selected:-1,fingerprint:'forged-clear-round',betUnits:0,winUnits:100000,result:{amount:1000,player:publicPlayer(next)},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  await assertFails(batch.commit());
 }
});

test('Home recharge Rules count daily confirmed clicks without duplicating replays or changing the daily gift',async()=>{
 const name='home-refill-'+randomUUID(),c=await client(name),other=await client(name+'-other',name);
 await c.call(request({action:'bootstrap'}));await c.call(request({action:'bonus'}));const ref=doc(c.db,'players',c.uid);
 const original=(await getDoc(ref)).data(),first=request({action:'recharge',source:'home'});
 const [a,b]=await Promise.all([c.call(first),other.call(first)]);
 assert.ok(a.replayed||b.replayed);assert.equal((await getDoc(ref)).data().balanceUnits,205000);assert.equal((await getDoc(ref)).data().rechargeCount,1);
 const [second,third]=await Promise.all([c.call(request({action:'recharge',source:'home'})),other.call(request({action:'recharge',source:'home'}))]);
 const current=(await getDoc(ref)).data();assert.equal(current.balanceUnits,405000);assert.equal(current.rechargeCount,3);
 assert.deepEqual(current.bonus,original.bonus);assert.equal(second.amount+third.amount,2000);
 assert.equal((await c.call(first)).player.rechargeCount,3);assert.equal((await c.call(request({action:'bonus'}))).amount,0);
 await assertFails(updateDoc(ref,{rechargeCount:0}));
 async function forge(changes,credit=100000){
  const old=(await getDoc(ref)).data(),id=randomUUID(),next={...old,balanceUnits:old.balanceUnits+credit,rechargeCount:old.rechargeCount+1,rechargeDaily:{...old.rechargeDaily,count:old.rechargeDaily.count+1},
   revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),...changes};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'recharge',game:'home',selected:-1,
   fingerprint:'forged-home-click',betUnits:0,winUnits:credit,result:{source:'home',amount:credit/100,count:next.rechargeCount},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  await assertFails(batch.commit());
 }
 await forge({rechargeCount:99});await forge({},200000);await forge({bonus:{day:null,dayIndex:-1,streak:0}});
 await assertFails(updateDoc(ref,{rechargeDaily:{...current.rechargeDaily,count:0}}));
 await c.call(request({action:'recharge',source:'home'}));
 const sixth=request({action:'recharge',source:'home'});
 const last=await Promise.all([c.call(request({action:'recharge',source:'home'})),other.call(sixth)]);
 assert.equal(last[0].amount+last[1].amount,2000);
 const uncapped=(await getDoc(ref)).data();assert.equal(uncapped.rechargeDaily.count,6);assert.equal(uncapped.balanceUnits,705000);
 assert.equal((await other.call(sixth)).replayed,true);assert.equal((await getDoc(ref)).data().balanceUnits,705000);
 await forge({rechargeDaily:{...uncapped.rechargeDaily,count:1}});
 await forge({rechargeDaily:{dayIndex:uncapped.rechargeDaily.dayIndex+1,count:1}});
 assert.equal((await c.call(first)).player.rechargeDaily.count,6);
 await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid),{rechargeDaily:{dayIndex:uncapped.rechargeDaily.dayIndex-1,count:6}}));
 const renewed=await c.call(request({action:'recharge',source:'home'}));
 assert.equal(renewed.player.rechargeDaily.count,1);assert.equal(renewed.player.rechargeCount,7);
});

test('Flying Happeach v7 persists protection, rejects forged saves and pays a protected fall exactly once',async()=>{
 let roll=0;const name='flying-protected-'+randomUUID(),c=await client(name,name,{rng:()=>roll});
 await c.call(request({action:'bootstrap'}));const ref=doc(c.db,'players',c.uid),roundId=randomUUID();
 const base={action:'flying',game:'flying',bet:10,roundId};
 await c.call({...base,requestId:roundId,move:'pop',step:0,selected:0});
 await new Promise(r=>setTimeout(r,350));
 async function forge(change){
  const old=(await getDoc(ref)).data(),id=randomUUID(),outcome=engine.flying(10,old.flyingRound,'pop',roundId,1,()=>0);
  change(outcome);const round={id:roundId,betUnits:1000,step:outcome.step,popped:outcome.popped,
   ladderVersion:outcome.ladderVersion,peachAt:outcome.peachAt,savedUnits:outcome.savedUnits};
  const next={...old,flyingRound:round,balanceUnits:old.balanceUnits+outcome.winUnits,revision:old.revision+1,
   lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const batch=writeBatch(c.db);batch.set(ref,next);batch.set(doc(c.db,'players',c.uid,'operations',id),{
   action:'flying',game:'flying',selected:1,fingerprint:'forged-guarantee',betUnits:0,winUnits:outcome.winUnits,
   createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{game:'flying',bet:10,
    balanceBefore:990,balanceDebited:990,baseBalance:next.balanceUnits/100,outcome}});
  await assertFails(batch.commit());
 }
 await forge(x=>x.savedUnits=999999);await forge(x=>x.peachAt=3);await forge(x=>x.ladderVersion=1);
 const x=await c.call(request({...base,move:'pop',step:1,selected:1}));
 assert.equal(x.player.flyingRound.savedUnits,1500);assert.equal(x.player.balance,990);
 const second=await client(name+'-other',name,{rng:()=>.99});
 assert.deepEqual((await second.call(request({action:'bootstrap'}))).player.flyingRound,x.player.flyingRound);
 await new Promise(r=>setTimeout(r,350));roll=.99;const loss=request({...base,move:'pop',step:2,selected:2});
 const [a,b]=await Promise.all([c.call(loss),second.call(loss)]);
 assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,1005);assert.equal(b.player.balance,1005);
 assert.equal(a.outcome.ok,false);assert.equal(a.outcome.winUnits,1500);assert.equal(a.player.flyingRound,null);
 assert.equal((await second.call(loss)).replayed,true);
 await assert.rejects(c.call(request({...base,move:'collect',step:2,selected:-1})),{code:'king-rico/round-conflict'});
});
test('Flying v7 can finish an already-paid legacy round without changing its payout schema',async()=>{
 const name='flying-legacy-'+randomUUID(),c=await client(name);await c.call(request({action:'bootstrap'}));
 const roundId=randomUUID();await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
  balanceUnits:99000,flyingRound:{id:roundId,betUnits:1000,step:2,popped:[4,8]}}));
 const x=await c.call(request({action:'flying',game:'flying',bet:10,roundId,move:'collect',step:2,selected:-1}));
 assert.equal(x.player.balance,1005);assert.equal('savedUnits' in x.outcome,false);
});

test('Bridge Rules save the path, resume, deduplicate payments, reject tampered panes and forged awards',async()=>{
  const name='bridge-'+randomUUID(),c=await client(name,name,{rng:()=>0});await c.call(request({action:'bootstrap'}));
  const roundId=randomUUID(),base={action:'bridge',game:'bridge',bet:10,roundId};
  const start={...base,requestId:roundId,move:'start',step:0,selected:-1};
  const [a,b]=await Promise.all([c.call(start),c.call(start)]);assert.ok(a.replayed||b.replayed);assert.equal(a.player.balance,990);
  assert.deepEqual(a.player.bridgeRound.safeSides,[0,0,0,0,0,0]);
  const other=await client(name+'-other',name,{rng:()=>{throw Error('No redraw');}});
  assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.bridgeRound,a.player.bridgeRound);
  await new Promise(r=>setTimeout(r,350));
  const old=(await getDoc(doc(c.db,'players',c.uid))).data();
  for(const kind of ['path','award','debit']){
    const id=randomUUID(),outcome=engine.bridge(10,old.bridgeRound,'jump',roundId,0);
    if(kind==='path')outcome.safeSides=[1,0,0,0,0,0];
    if(kind==='award')outcome.winUnits=99999;
    const next={...old,settings:{...old.settings,bridgeBetIdx:3},balanceUnits:old.balanceUnits+outcome.winUnits+(kind==='debit'?1000:0),
      bridgeRound:{id:roundId,betUnits:1000,step:1,choices:outcome.choices,safeSides:outcome.safeSides},revision:old.revision+1,lastOperationId:id,
      updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:old.firstSpinAt};
    const batch=writeBatch(c.db);batch.set(doc(c.db,'players',c.uid),next);batch.set(doc(c.db,'players',c.uid,'operations',id),{
      action:'bridge',game:'bridge',selected:0,fingerprint:'forged-'+kind,betUnits:0,winUnits:outcome.winUnits,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
      result:{game:'bridge',bet:10,balanceBefore:990,balanceDebited:990,baseBalance:next.balanceUnits/100,outcome}});
    await assertFails(batch.commit());
  }
  const jump=request({...base,move:'jump',step:0,selected:0});await c.call(jump);assert.equal((await other.call(jump)).replayed,true);
  await new Promise(r=>setTimeout(r,350));const collect=request({...base,move:'collect',step:1,selected:-1});
  const [paid,replay]=await Promise.all([c.call(collect),other.call(collect)]);assert.ok(paid.replayed||replay.replayed);assert.equal(paid.player.balance,1009);
  assert.equal(paid.player.bridgeRound,null);assert.equal((await other.call(start)).player.balance,1009);
  await assert.rejects(other.call(request({...base,move:'collect',step:1,selected:-1})),{code:'king-rico/round-conflict'});
});
test('Bridge Rules settle a broken pane and all six safe jumps, with replay after completion',async()=>{
  const name='bridge-end-'+randomUUID(),c=await client(name,name,{rng:()=>0});await c.call(request({action:'bootstrap'}));
  for(const lose of [true,false]){
    await new Promise(r=>setTimeout(r,350));const roundId=randomUUID(),base={action:'bridge',game:'bridge',bet:10,roundId};
    await c.call({...base,requestId:roundId,move:'start',step:0,selected:-1});
    for(let step=0;step<(lose?1:6);step++){
      await new Promise(r=>setTimeout(r,350));const jump=request({...base,move:'jump',step,selected:lose?1:0});
      const result=await c.call(jump);assert.equal((await c.call(jump)).replayed,true);
      assert.equal(result.player.balance,lose?990:step===5?1580:980);
    }
    assert.equal((await c.call(request({action:'bootstrap'}))).player.bridgeRound,null);
  }
});

test('Fingo cancellation ends only the current card with no refund or prize and replay preserves a newer card',async()=>{
 const identity='fingo-cancel-'+randomUUID(),c=await client(identity,identity,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),base={action:'fingo',game:'fingo',bet:10};
 for(const card of [null,{payoutVersion:2,cardVersion:1},{payoutVersion:3,cardVersion:1},{payoutVersion:3,cardVersion:2}])for(const slots of [null,[1,16,31,46,61]]){
  const roundId=randomUUID();
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
   balanceUnits:99000,fingoRound:{id:roundId,betUnits:1000,targets:[1,16,31,46,61],marks:card?.cardVersion===2?[12]:card?[]:[false,false,false,false,false],used:0,slots,...card}}));
  const before=(await getDoc(ref)).data(),id=randomUUID(),outcome={move:'cancel',roundId,betUnits:1000,used:0,bin:-1,ended:true,winUnits:0};
  // Clearing progress cannot credit a refund or a made-up reward.
  for(const extra of [1000,2000]){
   const batch=writeBatch(c.db);batch.set(ref,{...before,fingoRound:null,balanceUnits:99000+extra,revision:before.revision+1,lastOperationId:id,updatedAt:serverTimestamp()});
   batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'fingo',game:'fingo',selected:-1,fingerprint:'forged-cancel',betUnits:0,winUnits:extra,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
    result:{game:'fingo',bet:10,balanceBefore:990,balanceDebited:990,baseBalance:990+extra/100,outcome:{...outcome,winUnits:extra}}});await assertFails(batch.commit());
  }
  await assert.rejects(c.call(request({...base,move:'cancel',roundId:randomUUID(),used:0})),{code:'king-rico/round-conflict'});
  const cancel=request({...base,move:'cancel',roundId,used:0}),ended=await c.call(cancel).catch(e=>{e.message='CANCEL '+JSON.stringify(card)+' '+(slots?'pending':'idle')+': '+e.message;throw e;});
  assert.equal(ended.player.fingoRound,null);assert.equal(ended.player.balance,990);assert.equal(ended.outcome.winUnits,0);
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{lastSpinAt:null}));
  const next=request({...base,move:'roll',roundId:randomUUID(),used:0});await c.call(next).catch(e=>{e.message='NEXT: '+e.message;throw e;});
  const replay=await c.call(cancel);assert.equal(replay.replayed,true);assert.equal(replay.player.fingoRound.id,next.roundId);assert.equal(replay.player.balance,980);
 }
});

test('Fingo free-center cards persist another golden bucket and replay it without another mark or debit',async()=>{
 const name='fingo-other-gold-'+randomUUID();let draws=rollDraws(0);
 const c=await client(name,name,{rng:()=>draws.shift()??0});await c.call(request({action:'bootstrap'}));
 const base={action:'fingo',game:'fingo',bet:10,roundId:randomUUID()};
 const rolled=await c.call(request({...base,move:'roll',used:0}));
 assert.equal(rolled.outcome.cardVersion,2);assert.deepEqual(rolled.outcome.marks,[12]);
 await new Promise(resolve=>setTimeout(resolve,350));draws=dropDraws(0,2);
 const move=request({...base,move:'drop',used:0,selected:0}),hit=await c.call(move);
 assert.equal(hit.outcome.bin,2);assert.equal(hit.outcome.mark,2);
 assert.deepEqual(hit.player.fingoRound.marks,[12,2]);assert.equal(hit.player.balance,990);
 const other=await client(name+'-device',name,{rng:()=>{throw Error('A replay cannot redraw');}});
 const replay=await other.call(move);assert.ok(replay.replayed);assert.deepEqual(replay.outcome,hit.outcome);
 assert.equal((await other.call(request({action:'bootstrap'}))).player.fingoRound.cardVersion,2);
 assert.equal((await getDoc(doc(c.db,'players',c.uid))).data().balanceUnits,99000);
});

test('Fingo free-center rules accept all twelve quinas and credit fixed 2x once',async()=>{
 const name='fingo-free-lines-'+randomUUID(),c=await client(name,name,{rng:()=>0});
 await c.call(request({action:'bootstrap'}));const targets=[1,16,31,46,61],card=engine.fingoCard.expandCard(targets,2);
 for(const line of engine.fingoCard.CARD_LINES){
  const i=line.filter(j=>j!==12).at(-1),marks=[...new Set([12,...line.filter(j=>j!==i)])],used=marks.length-1;
  const slots=[6,21,36,51,64];slots[i%5]=card[i];const roundId=randomUUID();
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{
   balanceUnits:0,lastSpinAt:null,fingoRound:{id:roundId,betUnits:1000,targets,marks,used,slots,payoutVersion:3,cardVersion:2}}));
  const move=request({action:'fingo',game:'fingo',bet:10,roundId,move:'drop',used,selected:i%5});
  const won=await c.call(move);assert.equal(won.outcome.mark,i);assert.equal(won.player.balance,20);assert.equal(won.player.fingoRound,null);
  assert.ok((await c.call(move)).replayed);
 }
});

test('Park tickets are awarded once and pay an attraction without a second coin debit',async()=>{
 const name='park-tickets-'+randomUUID();let draws=[];const c=await client(name,name,{rng:()=>draws.shift()??.99});
 const start=await c.call(request({action:'bootstrap'}));assert.equal(start.player.balance,1000);assert.equal(start.park.tickets,0);
 draws=[...Array.from({length:9},()=>[.99,.4]).flat(),0];
 const spin=request({action:'spin',game:'circus',bet:1,park:true});const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);
 assert.ok(a.replayed||b.replayed);assert.equal(a.park.tickets,3);assert.equal(a.outcome.ticketAward,3);
 const other=await client(name+'-other',name);assert.equal((await other.call(request({action:'bootstrap'}))).park.tickets,3);
 const before=a.player.balance;await c.call(request({action:'parkEntry',game:'clown',method:'ticket'}));await new Promise(r=>setTimeout(r,350));
 const roundId=randomUUID(),play={action:'clown',requestId:roundId,roundId,game:'clown',bet:25,used:0,selected:0,park:true};
 const [paid,replay]=await Promise.all([c.call(play),c.call(play)]);assert.ok(paid.replayed||replay.replayed);
 assert.equal(paid.player.balance,before);assert.equal(paid.park.tickets,2);assert.equal(paid.player.clownRound.betUnits,2500);
 assert.equal((await other.call(request({action:'bootstrap'}))).park.tickets,2);
 await assertFails(updateDoc(doc(c.db,'players',c.uid,'park','state'),{tickets:999}));
});
test('Park rules accept each horizontal and diagonal ticket line without double credit',async()=>{
 for(let row=0;row<engine.LINES.length;row++){
  const name='park-ticket-row-'+row+'-'+randomUUID();let draws=[];
  const c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
  draws=[...Array.from({length:9},()=>[.99,.4]).flat(),0,(row+.5)/engine.LINES.length];
  const spin=request({action:'spin',game:'circus',bet:1,park:true});
  const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);
  assert.ok(a.replayed||b.replayed);assert.equal(a.park.tickets,3);
  assert.deepEqual(a.outcome.grid.flatMap((v,i)=>v===10?[i]:[]),engine.LINES[row]);
  assert.equal(a.outcome.winUnits,engine.units(engine.evaluate(a.outcome.grid.map(v=>v===10?-1:v),1).win));
  const replay=await c.call(spin);assert.equal(replay.park.tickets,3);assert.equal(replay.player.balance,a.player.balance);
 }
});
test('Park charges ten real spins and credits only the wheel extra, once across reloads',async()=>{
 const name='park-wheel-'+randomUUID(),c=await client(name,name,{rng:()=>.99});await c.call(request({action:'bootstrap'}));let s;
 for(let n=0;n<10;n++){if(n)await new Promise(r=>setTimeout(r,730));s=await c.call(request({action:'spin',game:'circus',bet:1,park:true}));assert.equal(s.park.spins,n+1);}
 assert.ok(s.park.wheel.baseUnits>0);assert.equal(s.park.wheel.baseUnits,engine.units(s.outcome.res.win));
 const before=s.player.balance,wheelId=s.park.wheel.id,operation=request({action:'parkBonus',wheelId});
 // All three records must agree; neither an inflated wheel nor unrelated state
 // changes can hitchhike on an otherwise well-formed monetary operation.
 const playerRef=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state');
 const previous=(await getDoc(playerRef)).data(),savedPark=(await getDoc(parkRef)).data();
 for(const alter of [w=>w.result.multiplier=100,w=>w.result.extraUnits++,w=>w.result.index=13,w=>w.baseUnits++,(_w,p)=>p.tickets+=3]){
  const id=randomUUID(),p=structuredClone(savedPark),w=p.wheel;
  w.result={index:0,multiplier:10,winUnits:w.baseUnits*10,extraUnits:w.baseUnits*9};alter(w,p);
  const extra=w.result.extraUnits,next={...previous,balanceUnits:previous.balanceUnits+extra,revision:previous.revision+1,lastOperationId:id,updatedAt:serverTimestamp()};
  Object.assign(p,{revision:savedPark.revision+1,playerRevision:next.revision,lastOperationId:id});
  const batch=writeBatch(c.db);batch.set(playerRef,next);batch.set(parkRef,p);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'parkBonus',game:'home',selected:-1,fingerprint:'forged-park',betUnits:0,winUnits:extra,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,result:{wheel:w}});await assertFails(batch.commit());
 }

 const [a,b]=await Promise.all([c.call(operation),c.call(operation)]);assert.ok(a.replayed||b.replayed);assert.equal(a.wheel.result.multiplier,10);
 assert.equal(a.player.balance,before+a.wheel.result.extraUnits/100);
 const other=await client(name+'-device',name);assert.equal((await other.call(request({action:'bootstrap'}))).park.wheel.result.winUnits,a.wheel.result.winUnits);
 const again=await other.call(request({action:'parkBonus',wheelId}));assert.equal(again.player.balance,a.player.balance);
 const close=request({action:'parkBonusClose',wheelId});const [closed,replayed]=await Promise.all([c.call(close),other.call(close)]);assert.ok(closed.replayed||replayed.replayed);
 assert.equal(closed.park.wheel,null);assert.equal(closed.park.spins,0);assert.equal(closed.player.balance,a.player.balance);
});
test('Park Fingo persists a ten-ball card and a coin entry is charged once',async()=>{
 const name='park-fingo-'+randomUUID(),c=await client(name,name,{rng:()=>.99});await c.call(request({action:'bootstrap'}));
 const slot=await c.call(request({action:'spin',game:'circus',bet:1,park:true})),balance=slot.player.balance-25;await new Promise(r=>setTimeout(r,320));
 await c.call(request({action:'parkEntry',game:'fingo',method:'coins'}));const roundId=randomUUID();
 let r=await c.call(request({action:'fingo',game:'fingo',move:'roll',bet:25,roundId,used:0,park:true}));
 assert.equal(r.player.balance,balance);assert.equal(r.player.fingoRound.ballLimit,10);assert.equal(r.park.passes.fingo.started,true);
 const restored=await c.call(request({action:'bootstrap'}));assert.equal(restored.player.fingoRound.ballLimit,10);
 while(r.player.fingoRound){let hand=r.player.fingoRound;await new Promise(resolve=>setTimeout(resolve,320));
  r=await c.call(request({action:'fingo',game:'fingo',move:'drop',bet:25,roundId,used:hand.used,selected:0,park:true}));
  if(r.outcome.ended){assert.ok(r.outcome.used<=10);assert.equal(r.player.fingoRound,null);assert.equal(r.park.passes.fingo,undefined);break;}
  await new Promise(resolve=>setTimeout(resolve,320));r=await c.call(request({action:'fingo',game:'fingo',move:'roll',bet:25,roundId,used:r.outcome.used,park:true}));
 }
 assert.equal(r.player.balance,balance+r.outcome.winUnits/100);
});
test('Park Penalty and Flying charge one coin entry, restore and collect their native prize once',async()=>{
 for(const game of ['penalty','flying']){
  const name='park-'+game+'-'+randomUUID(),c=await client(name,name,{rng:()=>0});await c.call(request({action:'bootstrap'}));
  await c.call(request({action:'parkEntry',game,method:'coins'}));const roundId=randomUUID();
  const data=game==='penalty'?{move:'shoot',quality:1000}:{move:'pop',selected:0};
  const first={requestId:roundId,roundId,action:game,game,bet:25,step:0,park:true,...data};
  const play=await c.call(first);assert.equal(play.player.balance,975);assert.equal(play.park.passes[game].roundId,roundId);
  const other=await client(name+'-device',name),restored=await other.call(request({action:'bootstrap'}));assert.deepEqual(restored.player[game+'Round'],play.player[game+'Round']);
  await new Promise(r=>setTimeout(r,320));const collect=request({action:game,game,move:'collect',roundId,bet:25,step:1,park:true,...(game==='penalty'?{quality:0}:{selected:-1})});
  const [a,b]=await Promise.all([c.call(collect),other.call(collect)]);assert.ok(a.replayed||b.replayed);assert.equal(a.player[game+'Round'],null);assert.equal(a.park.passes[game],undefined);assert.equal(a.player.balance,975+a.outcome.winUnits/100);assert.ok(a.outcome.winUnits>0);
 }
});
test('Atomic operation envelope rejects missing, reused and malformed ledger records',async()=>{
 const name='operation-envelope-'+randomUUID(),c=await client(name);await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),old=(await getDoc(ref)).data();
 async function attempt(change=()=>{},writeOperation=true,writePlayer=true,allowed=false){
  const id=randomUUID(),outcome=engine.wheel(1,0,()=>.99);
  const p={...old,balanceUnits:old.balanceUnits-100+outcome.winUnits,settings:{...old.settings,wheelBetIdx:0},revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),firstSpinAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const o={action:'spin',game:'wheel',selected:0,fingerprint:'envelope',betUnits:100,winUnits:outcome.winUnits,rulesVersion:engine.RULES_VERSION,createdAt:serverTimestamp(),result:{game:'wheel',bet:1,balanceBefore:1000,balanceDebited:999,baseBalance:p.balanceUnits/100,outcome}};
  change(o,p);const batch=writeBatch(c.db);if(writePlayer)batch.set(ref,p);if(writeOperation)batch.set(doc(c.db,'players',c.uid,'operations',id),o);
  await (allowed?assertSucceeds(batch.commit()):assertFails(batch.commit()));return id;
 }
 await attempt(()=>{},false,true);await attempt(()=>{},true,false);
 for(const change of [o=>delete o.fingerprint,o=>o.fingerprint=7,o=>o.fingerprint='x'.repeat(501),o=>o.rulesVersion='unknown',o=>o.createdAt=0,o=>o.winUnits=0.5,o=>o.betUnits='100',o=>o.extra='injected'])await attempt(change);
 const id=await attempt(()=>{},true,true,true),paid=(await getDoc(ref)).data();
 await assertFails(updateDoc(ref,{revision:paid.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),balanceUnits:paid.balanceUnits+1000}));
 await assertFails(updateDoc(doc(c.db,'players',c.uid,'operations',id),{winUnits:1000}));
});

test('Park Flying uses a ticket with zero coin debit and repeats completed rounds for coins exactly once',async()=>{
 const name='park-flying-repeat-'+randomUUID();let draws=[];
 const c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
 draws=[...Array.from({length:9},()=>[.99,.4]).flat(),0];
 const awarded=await c.call(request({action:'spin',game:'circus',bet:1,park:true}));assert.equal(awarded.park.tickets,3);
 await new Promise(r=>setTimeout(r,350));
 let balance=awarded.player.balance;
 for(const method of ['ticket','coins']){
  const authorized=await c.call(request({action:'parkEntry',game:'flying',method}));
  assert.equal(authorized.player.balance,balance);
  const roundId=randomUUID(),play={action:'flying',game:'flying',move:'pop',bet:25,roundId,requestId:roundId,step:0,selected:0,park:true};
  const [a,b]=await Promise.all([c.call(play),c.call(play)]);assert.ok(a.replayed||b.replayed);
  // RNG .99 makes the first balloon fail, closing the native round immediately.
  assert.equal(a.outcome.ended,true);assert.equal(a.player.flyingRound,null);
  assert.equal(a.park.passes.flying,undefined);assert.equal(a.park.tickets,2);
  assert.equal(a.player.balance,balance-(method==='coins'?25:0));
  assert.equal(a.balanceDebited,a.player.balance);
  balance=a.player.balance;
  const replay=await c.call(play);assert.equal(replay.player.balance,balance);assert.equal(replay.park.tickets,2);
  await new Promise(r=>setTimeout(r,350));
 }
});

test('Park Bounce resumes a ticket round, pays once, then starts another for coins',async()=>{
 const name='park-bounce-'+randomUUID();let draws=[];
 const c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
 draws=[...Array.from({length:9},()=>[.99,.4]).flat(),0];
 const slot=await c.call(request({action:'spin',game:'circus',bet:1,park:true}));let balance=slot.player.balance;
 await new Promise(r=>setTimeout(r,350));
 for(const method of ['ticket','coins']){
  const auth=await c.call(request({action:'parkEntry',game:'bounce',method}));assert.equal(auth.player.balance,balance);
  const roundId=randomUUID(),base={action:'bounce',game:'bounce',bet:25,roundId,gold:false,park:true};
  const start={...base,move:'start',n:0,requestId:roundId};
  const [a,b]=await Promise.all([c.call(start),c.call(start)]);assert.ok(a.replayed||b.replayed);
  balance-=method==='coins'?25:0;assert.equal(a.player.balance,balance);assert.equal(a.park.tickets,2);
  assert.equal(a.player.bounceRound.betUnits,2500);
  const other=await client(name+'-other-'+method,name);assert.deepEqual((await other.call(request({action:'bootstrap'}))).player.bounceRound,a.player.bounceRound);
  await new Promise(r=>setTimeout(r,350));await c.call(request({...base,move:'land',n:0}));
  await new Promise(r=>setTimeout(r,350));const collect=request({...base,move:'collect',n:1});
  const [paid,replay]=await Promise.all([c.call(collect),other.call(collect)]);assert.ok(paid.replayed||replay.replayed);
  assert.equal(paid.player.bounceRound,null);assert.equal(paid.park.passes.bounce,undefined);
  balance+=26.25;assert.equal(paid.player.balance,balance);assert.equal((await c.call(collect)).player.balance,balance);
  await new Promise(r=>setTimeout(r,350));
 }
});

test('Circus v2 pays all three coin columns and replays their immutable result once',async()=>{
 const total=engine.SYMBOLS.reduce((s,x)=>s+x.w,0),weight=i=>(engine.SYMBOLS.slice(0,i).reduce((s,x)=>s+x.w,0)+engine.SYMBOLS[i].w/2)/total;
 for(let col=0;col<3;col++){
  const grid=[0,2,3,4,5,6,7,8,0];for(const i of engine.ALL_LINES[5+col])grid[i]=1;
  const draws=grid.flatMap(i=>[.99,weight(i)]).concat([.99,.99]);
  const name='circus-column-'+col+'-'+randomUUID(),c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
  const spin=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:2});
  const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);assert.ok(a.replayed||b.replayed);
  assert.deepEqual(a.outcome.res.lines,[5+col]);assert.equal(a.outcome.res.win,12);assert.equal(a.player.balance,1002);
  assert.equal(a.park.tickets,0);assert.equal((await c.call(spin)).player.balance,1002);
 }
});

test('Circus v2 persists one/two loose tickets without credit and accepts ticket columns only in v2',async()=>{
 for(const count of [1,2,3]){
  const draws=count===3?[...Array.from({length:9},()=>[.99,.4]).flat(),0,5.5/8]:[...Array.from({length:9},(_,i)=>[.99,(i+.5)/10]).flat(),.99,count===1?.1:.4,0,0];
  const name='circus-loose-'+count+'-'+randomUUID(),c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
  const spin=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:2});
  const a=await c.call(spin);assert.equal(a.outcome.grid.filter(x=>x===10).length,count);
  assert.equal(a.outcome.ticketAward,count===3?3:0);assert.equal(a.park.tickets,count===3?3:0);
  assert.equal((await c.call(spin)).park.tickets,a.park.tickets);
  if(count===3)assert.deepEqual(a.outcome.grid.flatMap((v,i)=>v===10?[i]:[]),[0,3,6]);
 }
});

test('Circus full-screen ceiling is 1665x for five combinations and 2664x for eight',async()=>{
 for(const version of [1,2]){
  const name='circus-max-'+version+'-'+randomUUID(),c=await client(name,name,{rng:()=>.999});await c.call(request({action:'bootstrap'}));
  const a=await c.call(request({action:'spin',game:'circus',bet:1,park:true,...(version===2?{slotVersion:2}:{})}));
  assert.equal(a.outcome.res.full,true);assert.equal(a.outcome.res.lines.length,version===2?8:5);
  assert.equal(a.outcome.res.win,version===2?2664:1665);assert.equal(a.player.balance,999+a.outcome.res.win);
 }
});


test('Circus v3 keeps its reduced common pay and one immutable credit across retries',async()=>{
 const total=engine.SYMBOLS.reduce((n,x)=>n+x.w,0),weight=i=>(engine.SYMBOLS.slice(0,i).reduce((n,x)=>n+x.w,0)+engine.SYMBOLS[i].w/2)/total;
 const draws=[1,1,1,0,2,3,4,5,6].flatMap(i=>[.99,weight(i)]).concat([.99,.99]);
 const name='circus-v3-'+randomUUID(),c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
 const spin=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:3});
 const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);assert.ok(a.replayed||b.replayed);
 assert.equal(a.outcome.slotVersion,3);assert.equal(a.outcome.res.win,4);assert.equal(a.player.balance,994);
 assert.equal((await c.call(spin)).player.balance,994);
});
test('Circus v3 accepts its current paytable ceiling without widening legacy receipts',async()=>{
 const name='circus-v3-max-'+randomUUID(),c=await client(name,name,{rng:()=>.999});await c.call(request({action:'bootstrap'}));
 const a=await c.call(request({action:'spin',game:'circus',bet:1,park:true,slotVersion:3}));
 assert.equal(a.outcome.res.win,engine.circusProfile.PAYS[9]*80);assert.equal(a.player.balance,999+engine.circusProfile.PAYS[9]*80);
});

test('Tony debit is atomic, bounded and immutable across duplicate requests and bootstrap',async()=>{
 const name='tony-'+randomUUID(),c=await client(name,name,{rng:()=>0});await c.call(request({action:'bootstrap'}));
 const spin=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:4});
 const [a,b]=await Promise.all([c.call(spin),c.call(spin)]);
 assert.ok(a.replayed||b.replayed);assert.equal(a.outcome.tony.stolenUnits,1500);
 assert.equal(a.player.balance,975);assert.equal(b.player.balance,975);assert.equal(a.outcome.winUnits,0);
 assert.equal(a.outcome.ticketAward,0);assert.equal(a.park.spins,1);assert.equal(a.baseBalance,975);
 assert.equal((await c.call(spin)).player.balance,975);
 assert.equal((await c.call(request({action:'bootstrap'}))).player.balance,975);
 const ref=doc(c.db,'players',c.uid),p=(await getDoc(ref)).data();
 // A forged replay cannot debit again: receipt is immutable and revision alone cannot charge.
 await assertFails(updateDoc(ref,{balanceUnits:p.balanceUnits-1000,revision:p.revision+1,updatedAt:serverTimestamp()}));
 await new Promise(resolve=>setTimeout(resolve,750));
 const parkRef=doc(c.db,'players',c.uid,'park','state'),oldPark=(await getDoc(parkRef)).data();
 async function forged(change){
  const id=randomUUID(),x=structuredClone(a.outcome);change(x);
  const next={...p,balanceUnits:p.balanceUnits-1000-x.tony.stolenUnits,
   revision:p.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
  const result={game:'circus',bet:10,balanceBefore:p.balanceUnits/100,balanceDebited:(p.balanceUnits-1000)/100,
   baseBalance:next.balanceUnits/100,outcome:x};
  const batch=writeBatch(c.db);
  batch.set(ref,next);batch.set(parkRef,{...oldPark,spins:oldPark.spins+1,
   revision:oldPark.revision+1,playerRevision:next.revision,lastOperationId:id});
  batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,
   fingerprint:'forged',betUnits:1000,winUnits:0,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  await assertFails(batch.commit());
 }
 await forged(x=>{x.tony.stolenUnits=1501;x.tony.hits=[500,500,501];});
 await forged(x=>{x.slotVersion=3;});
 await forged(x=>{x.res.win=1;});
 await forged(x=>{x.tony.hits=[1,1,1];});
 assert.equal((await getDoc(ref)).data().balanceUnits,97500);
});

for(const [kind,draw]of[['tucker',.0625],['ray',.0875]]){
 test(kind+' commits once across devices, rejects forged losses and animates at zero',async()=>{
  const {default:park}=await import('../cloud/park.cjs');
  for(const empty of[false,true]){
   const name=kind+'-'+randomUUID(),c=await client(name,name,{rng:()=>draw});await c.call(request({action:'bootstrap'}));
   const ref=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state');
   await environment.withSecurityRulesDisabled(async context=>{
    await updateDoc(doc(context.firestore(),'players',c.uid),{peaches:empty?0:3,peachBank:{count:empty?0:3,units:empty?0:751}});
    await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),{...park.fresh(),tickets:empty?0:3});
   });
   const spin=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:4});
   const[a,b]=await Promise.all([c.call(spin),c.call(spin)]);assert.ok(a.replayed||b.replayed);
   assert.deepEqual(a.outcome[kind],{version:1,before:empty?0:3,stolen:empty?0:1,remaining:empty?0:2});
   assert.equal(a.player.balance,990);assert.equal(a.park.spins,1);
   assert.equal(a.player.peaches,empty?0:kind==='tucker'?2:3);assert.equal(a.player.peachBank.units,empty?0:kind==='tucker'?501:751);
   assert.equal(a.park.tickets,empty?0:kind==='ray'?2:3);
   const other=await client(name+'-other',name,{rng:()=>{throw Error('Replay must not draw');}});
   assert.equal((await other.call(spin)).player.balance,990);
   const recovered=await other.call(request({action:'bootstrap'}));assert.deepEqual(recovered.player.peachBank,a.player.peachBank);assert.equal(recovered.park.tickets,a.park.tickets);
   const p=(await getDoc(ref)).data(),oldPark=(await getDoc(parkRef)).data();
   await new Promise(resolve=>setTimeout(resolve,750));
   async function forged(change){
    const id=randomUUID(),s=structuredClone(oldPark),x=park.resourceSpin(p,s,10,kind,()=>draw);
    const next={...p,balanceUnits:p.balanceUnits-1000,peaches:x.peaches,peachBank:x.peachBank,
     revision:p.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
    change(x,next,s);
    const result={game:'circus',bet:10,balanceBefore:p.balanceUnits/100,balanceDebited:next.balanceUnits/100,baseBalance:next.balanceUnits/100,outcome:x};
    const batch=writeBatch(c.db);batch.set(ref,next);batch.set(parkRef,{...s,revision:oldPark.revision+1,playerRevision:next.revision,lastOperationId:id});
    batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged',betUnits:1000,winUnits:0,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
    await assertFails(batch.commit());
   }
   await forged(x=>{x[kind].stolen=2;});
   await forged(x=>{x.slotVersion=3;});
   await forged(x=>{x.grid[8]=11;});
   await forged(x=>{x[kind==='ray'?'tucker':'ray']={version:1,before:0,stolen:0,remaining:0};});
   await forged((x,p,s)=>{if(kind==='ray')s.tickets++;else p.peachBank={...p.peachBank,units:p.peachBank.units+1};});
   assert.equal((await getDoc(ref)).data().balanceUnits,99000);
  }
 });
}

test('Circus v5 control persists bounded theft and ledger once across devices; rejects forged history and bounds',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const {default:controller}=await import('../cloud/circus-control-v5.cjs');
 for(const [kind,draw,empty]of[['tony',.1,false],['tucker',.55,false],['ray',.75,false],['tucker',.55,true],['ray',.75,true]]){
  const name='v5-'+kind+'-'+randomUUID(),c=await client(name,name,{rng:()=>draw});await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state');
  await environment.withSecurityRulesDisabled(async context=>{
   await updateDoc(doc(context.firestore(),'players',c.uid),{peaches:empty?0:3,peachBank:{count:empty?0:3,units:empty?0:751}});
   await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),{...park.fresh(),tickets:empty?0:100,economy:{...controller.freshEconomy(),wageredUnits:1000000,paidUnits:1900000}});
  });
  const req=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:5});
  const [a,b]=await Promise.all([c.call(req),c.call(req)]).catch(error=>{error.message=kind+': '+error.message;throw error;});assert.ok(a.replayed||b.replayed);
  const e=a.outcome[kind];assert.ok(e,kind);assert.equal(e.version,2);assert.equal(a.outcome.grid.includes(5),false);
  if(kind==='tony')assert.ok(e.stolenUnits>=1000&&e.stolenUnits<=25000);
  else assert.ok(Number.isInteger(e.stolen)&&e.stolen>=(empty?0:1)&&e.stolen<=(empty?0:kind==='tucker'?4:50));
  assert.equal(a.park.economy.rounds,1);assert.equal(a.park.economy.wageredUnits,1001000);
  const other=await client(name+'-other',name,{rng:()=>{throw Error('Replay cannot redraw');}});
  assert.deepEqual((await other.call(req)).park.economy,a.park.economy);
  assert.equal((await other.call(request({action:'bootstrap'}))).player.balance,a.player.balance);
  const p=(await getDoc(ref)).data(),s=(await getDoc(parkRef)).data();
  await new Promise(resolve=>setTimeout(resolve,750));
  async function forge(change){
   const id=randomUUID(),nextPark=structuredClone(s),x=park.spin(p,nextPark,10,id,()=>draw,5);
   const next={...p,balanceUnits:p.balanceUnits-1000+x.winUnits-(x.tony?.stolenUnits||0),peaches:x.peaches,peachBank:x.peachBank,revision:p.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp()};
   change(x,next,nextPark);nextPark.revision=s.revision+1;nextPark.playerRevision=next.revision;nextPark.lastOperationId=id;
   const result={game:'circus',bet:10,balanceBefore:p.balanceUnits/100,balanceDebited:(p.balanceUnits-1000)/100,baseBalance:next.balanceUnits/100,outcome:x};
   const batch=writeBatch(c.db);batch.set(ref,next);batch.set(parkRef,nextPark);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged-v5',betUnits:1000,winUnits:x.winUnits,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
   await assertFails(batch.commit());
  }
  if(kind==='tony')await forge(x=>{x.tony.maxUnits++;});
  await forge((x,p,s)=>{s.cycleWagerUnits++;});
  await forge((x,p,s)=>{s.economy.paidUnits++;});
  await forge((x,p,s)=>{delete s.economy;});
  await forge((x,p,s)=>{
   if(kind==='tony'){const old=x.tony.stolenUnits,n=25001;x.tony.stolenUnits=n;x.tony.maxUnits=n;x.tony.hits=[8333,8333,8335];p.balanceUnits-=n-old;s.economy.tigerUnits+=n-old;}
   else {const before=x[kind].before,n=before+1,delta=n-x[kind].stolen;x[kind].stolen=n;x[kind].remaining=before-n;if(kind==='ray'){s.tickets-=delta;s.economy.ticketsStolen+=delta;}else{p.peaches=before-n;x.peaches=p.peaches;}}
  });
 }
});

test('Circus v5 normal spin, tenth bonus, replay and old v4 client preserve the new ledger',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const name='v5-bonus-'+randomUUID(),c=await client(name,name,{rng:()=>.999});await c.call(request({action:'bootstrap'}));
 const first=await c.call(request({action:'spin',game:'circus',bet:1,park:true,slotVersion:5}));
 assert.equal(first.outcome.res.win,2000);assert.equal(first.park.economy.paidUnits,200000);
 const parkRef=doc(c.db,'players',c.uid,'park','state');
 await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid,'park','state'),{spins:9}));
 await new Promise(resolve=>setTimeout(resolve,750));
 const tenth=await c.call(request({action:'spin',game:'circus',bet:1,park:true,slotVersion:5}));assert.ok(tenth.park.wheel);
 const req=request({action:'parkBonus',wheelId:tenth.park.wheel.id});
 const [a,b]=await Promise.all([c.call(req),c.call(req)]);assert.ok(a.replayed||b.replayed);
 const earned=a.park.wheel.result.extraUnits;assert.equal(a.park.economy.paidUnits,tenth.park.economy.paidUnits+earned);
 const again=await c.call(request({action:'parkBonus',wheelId:tenth.park.wheel.id}));assert.deepEqual(again.park.economy,a.park.economy);
 await c.call(request({action:'parkBonusClose',wheelId:tenth.park.wheel.id}));
 await new Promise(resolve=>setTimeout(resolve,750));
 const legacy=await c.call(request({action:'spin',game:'circus',bet:1,park:true,slotVersion:4}));assert.equal(legacy.park.economy.rounds,3);
 assert.equal((await getDoc(parkRef)).data().economy.rounds,3);
});
for(const [kind,draw,cedros,peaches]of[['tony',0,2,3],['tucker',.51,2,3],['ray',.54,2,3],['ray',.54,1,3],['ray',.54,3,3],['ray',.54,4,3],['tucker',.01,0,3],['tucker',.01,0,1],['tucker',.01,0,2],['tucker',.01,0,4],['tucker',.51,2,0],['ray',.04,0,0],['normal',.99,0,0],['cedar',.10,0,0],['tony-bare',0,0,3],['feature',0,0,4],['tenth',.99,0,0],['wheel-prize',.99,0,4],['bar-prize',.99,0,0]])test('Circus v6 rules/replay '+kind+' stock '+cedros+' wheels '+peaches,async()=>{
 const {default:park}=await import('../cloud/park.cjs');const {default:controller}=await import('../cloud/circus-control-v6.cjs');
  let sequence=[];const c=await client('v6-'+kind+'-'+randomUUID(),undefined,{rng:()=>sequence.length?sequence.shift():.99});await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state');
  await environment.withSecurityRulesDisabled(async context=>{await updateDoc(doc(context.firestore(),'players',c.uid),{peaches,peachBank:{count:peaches,units:peaches*251}});await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),{...park.fresh(),tickets:100,cedros,economyV6:{...controller.freshEconomy(),paidUnits:kind.startsWith('tony')||draw>.5&&draw<.55?100000:0}});});
  if(kind==='tenth'||kind==='bar-prize')await environment.withSecurityRulesDisabled(context=>updateDoc(doc(context.firestore(),'players',c.uid,'park','state'),{spins:9,cycleWagerUnits:9000}));
  sequence=kind==='feature'?[.99,0,...Array.from({length:8},()=>[.99,.4]).flat()]:kind==='tenth'?Array(30).fill(.99):kind==='cedar'?[.99,...Array(9).fill(.1)]:kind==='normal'?Array(30).fill(.99):Array(30).fill(draw);
  if(kind==='wheel-prize'||kind==='bar-prize'){
   const sy=engine.slotSymbols(6),total=sy.reduce((n,x)=>n+x.w,0),grid=[11,0,2,6,7,8,10,2,6];
   sequence=[.99,...grid.flatMap(i=>i===11?[0]:[.99,(sy.slice(0,i).reduce((n,x)=>n+x.w,0)+sy[i].w/2)/total])];
  }
  const req=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:6});
  const r=await c.call(req).catch(e=>{e.message=kind+': '+e.message;throw e;});assert.equal(r.outcome.slotVersion,6);assert.equal(r.park.tickets,100);
  if(cedros&&kind!=='ray'&&!(kind==='tucker'&&peaches===0)){assert.equal(r.outcome.defense.against,kind);assert.equal(r.park.cedros,cedros-1);assert.equal(r.player.peaches,peaches);assert.equal(r.player.balance,990+r.outcome.winUnits/100);}
  if(kind==='tucker'&&peaches===0){assert.equal(r.outcome.tucker.dice,undefined);assert.equal(r.outcome.tucker.stolen,0);assert.equal(r.park.cedros,cedros);}
  if(kind==='ray'&&cedros){assert.ok(!r.outcome.defense);assert.equal(r.park.cedros,cedros-r.outcome.ray.stolen);assert.equal(r.player.peaches,peaches);}
  if(kind==='cedar'){assert.equal(r.outcome.cedarAward,5);assert.equal(r.park.cedros,5);}
  if(kind==='tenth'){assert.equal(r.outcome.feature.rounds.length,5);assert.equal(r.outcome.feature.res.win,4);}
  if(kind==='wheel-prize'||kind==='bar-prize'){assert.ok(r.outcome.res.win>0);assert.deepEqual(r.outcome.res,engine.evaluate(r.outcome.grid,10,6));assert.ok(kind==='wheel-prize'?r.park.wheel:r.outcome.feature);}
  assert.deepEqual((await c.call(req)).park,r.park);
  // Same client's retry validates the immutable operation; refresh reads persisted stock.
  assert.equal((await getDoc(parkRef)).data().cedros,r.park.cedros);
});
test('Circus v6 rejects forged coin awards, defense stock, conversion of old tickets and economy history',async()=>{
 const {default:park}=await import('../cloud/park.cjs');const name='v6-forgery-'+randomUUID(),c=await client(name);await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data(),before=park.fresh();
 async function forge(change){
  const id=randomUUID(),s=structuredClone(before),x=park.spin(old,s,10,id,()=>.99,6);
  const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits,peaches:x.peaches,peachBank:x.peachBank,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
  change(x,p,s);s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
  const result={game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x};
  const batch=writeBatch(c.db);batch.set(ref,p);batch.set(parkRef,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged-v6',betUnits:1000,winUnits:x.winUnits,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});await assertFails(batch.commit());
 }
 await forge((x,p,s)=>{x.winUnits++;x.res.win+=.01;p.balanceUnits++;s.economyV6.paidUnits++;});
 await forge((x,p,s)=>{x.cedarAward=1;s.cedros=1;});
 await forge((x,p,s)=>{s.cedros=6;});
 await forge((x,p,s)=>{s.tickets=1;s.cedros=1;});
 await forge((x,p,s)=>{s.economyV6.paidUnits++;});
 await forge((x,p,s)=>{x.defense={against:'tony'};});
 await forge((x,p,s)=>{x.freeSpin=true;});
 await forge((x,p,s)=>{x.freeSpinAward=true;s.cloverFreeBetUnits=1000;s.cloverFreeSpinId=s.lastOperationId;});
});

test('Circus v6 full clovers persist a single free spin across refresh and simultaneous replay',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const identity='v6-free-'+randomUUID();let queue=[],fallback=.99;
 const rng=()=>queue.shift()??fallback;
 const c=await client(identity,identity,{rng});await c.call(request({action:'bootstrap'}));
 const playerRef=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state');
 await environment.withSecurityRulesDisabled(async ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),{...park.fresh(),cedros:5}));
 queue=[.99,...Array(9).fill(.1)];
 const paidRequest=request({action:'spin',game:'circus',park:true,slotVersion:6,bet:10});
 const paid=await c.call(paidRequest);assert.equal(paid.player.balance,990);assert.equal(paid.park.cloverFreeSpinId,paidRequest.requestId);
 assert.equal(paid.park.cloverFreeBetUnits,1000);assert.equal(paid.outcome.freeSpinAward,true);
 fallback=.4;
 const other=await client(identity+'-other',identity,{rng});
 const restored=await other.call(request({action:'bootstrap'}));assert.equal(restored.park.cloverFreeSpinId,paid.park.cloverFreeSpinId);
 await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{balanceUnits:0,lastSpinAt:null}));
 await assert.rejects(other.call(request({action:'spin',game:'circus',park:true,slotVersion:6,bet:100,freeSpinId:paid.park.cloverFreeSpinId})),/aposta/);
 const freeRequest=request({action:'spin',game:'circus',park:true,slotVersion:6,bet:10,freeSpinId:paid.park.cloverFreeSpinId});
 const [a,b]=await Promise.all([c.call(freeRequest),other.call(freeRequest)]);
 assert.equal(a.outcome.freeSpin,true);assert.ok(a.outcome.winUnits>0);assert.equal(a.balanceDebited,0);assert.equal(a.player.balance,a.outcome.winUnits/100);assert.equal(a.player.balance,b.player.balance);
 assert.equal(a.park.cloverFreeSpinId,undefined);assert.equal(a.park.economyV6.wageredUnits,1000);
 assert.deepEqual(park.publicState((await getDoc(parkRef)).data()),a.park);
 assert.equal((await getDoc(doc(c.db,'players',c.uid,'operations',freeRequest.requestId))).data().betUnits,0);
 assert.equal((await getDoc(playerRef)).data().balanceUnits,a.player.balance*100);
 assert.equal((await other.call(freeRequest)).replayed,true);
 await new Promise(r=>setTimeout(r,750));
 await assert.rejects(other.call({...freeRequest,requestId:randomUUID()}),/outro aparelho/);
});

for(const kind of ['tony','tucker','ray'])for(const face of [0,5])test('villain dice rules save '+kind+' face '+face+' and replay once',async()=>{
 const {default:park}=await import('../cloud/park.cjs');const {default:ctrl}=await import('../cloud/circus-control-v6.cjs');let draws=[];
 const c=await client('dice-'+randomUUID(),undefined,{rng:()=>draws.shift()??.5});await c.call(request({action:'bootstrap'}));
 await environment.withSecurityRulesDisabled(async context=>{
  await updateDoc(doc(context.firestore(),'players',c.uid),{peaches:4,peachBank:{count:4,units:999}});
  await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),{...park.fresh(),cycleWagerUnits:0,cedros:kind==='ray'?5:0,economyV6:{...ctrl.freshEconomy(),paidUnits:100000}});
 });
 const index=kind==='tucker'&&face===5?4:face;draws=[kind==='tony'?0:kind==='tucker'?.51:.54,.5,0,...Array(5).fill(.999),(index+.01)/6];
 const req=request({action:'spin',game:'circus',bet:10,park:true,slotVersion:6}),a=await c.call(req);
 assert.equal(a.outcome[kind].dice.value,kind==='tucker'?Math.min(4,face):face);assert.equal(a.outcome[kind].version,5);
 if(kind==='tony')assert.equal(a.player.balance,990-face*10);
 else assert.equal(a.outcome[kind].stolen,Math.min(face,kind==='ray'?5:4));
 const b=await c.call(req);assert.deepEqual(b.outcome,a.outcome);assert.equal(b.player.balance,a.player.balance);
});
for(const kind of ['tony','tucker','ray'])test('villain dice rules reject forged '+kind+' face and mismatch',async()=>{
 const {default:park}=await import('../cloud/park.cjs');const {default:ctrl}=await import('../cloud/circus-control-v6.cjs');
 const c=await client('dice-forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),pr=doc(c.db,'players',c.uid,'park','state');
 const before={...park.fresh(),cycleWagerUnits:0,cedros:kind==='ray'?5:0,economyV6:{...ctrl.freshEconomy(),paidUnits:100000}};
 await environment.withSecurityRulesDisabled(async context=>{await updateDoc(doc(context.firestore(),'players',c.uid),{peaches:4,peachBank:{count:4,units:999}});await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),before);});
 const old=(await getDoc(ref)).data();
 for(const face of [-1,6,2.5,0]){
  const id=randomUUID(),s=structuredClone(before);let first=true;
  const x=park.spin(old,s,10,id,()=>first?(first=false,kind==='tony'?0:kind==='tucker'?.51:.54):.5,6);
  x[kind].dice.value=face; // Keep the original loss: valid-looking zero must also fail a mismatch.
  const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits-(x.tony?.stolenUnits||0),peaches:x.peaches,peachBank:x.peachBank,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
  s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
  const result={game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x};
  const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged-dice',betUnits:1000,winUnits:x.winUnits,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});await assertFails(batch.commit());
 }
});

test('Royal Rico pays opening stake x10 through Rules, survives reload and rejects a second collection',async()=>{
 const name='royal-'+randomUUID(),symbols=engine.slotSymbols(6),total=symbols.reduce((a,s)=>a+s.w,0),grid=[15,15,15,0,2,6,7,8,10];
 let draws=[.99,...grid.flatMap(sym=>[.99,(symbols.slice(0,sym).reduce((n,s)=>n+s.w,0)+symbols[sym].w/2)/total]),.99,.99,.1,.1,.1];
 const c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
 const spin=request({action:'spin',game:'circus',park:true,slotVersion:6,bet:10}),opened=await c.call(spin);
 assert.ok(opened.park.royal);assert.equal(opened.park.royal.betUnits,1000);
 const other=await client(name+'-other',name);assert.equal((await other.call(request({action:'bootstrap'}))).park.royal.id,spin.requestId);
 const claim=request({action:'royalComplete',roundId:spin.requestId,quit:false}),paid=await c.call(claim);
 assert.equal(paid.royal.winUnits,10000);assert.equal(paid.player.balance,opened.player.balance+100);
 assert.equal((await other.call(claim)).player.balance,paid.player.balance);
 await assert.rejects(other.call(request({action:'royalComplete',roundId:spin.requestId,quit:false})),{code:'king-rico/round-conflict'});
});

test('Royal Rico Rules reject forged identity, opening stake and a missing controller trinca',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const c=await client('royal-forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),pr=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data();
 for(const field of ['id','bet','trigger']){
  const id=randomUUID(),s=park.fresh(),sy=engine.slotSymbols(6),total=sy.reduce((a,s)=>a+s.w,0),grid=[15,15,15,0,2,6,7,8,10];
  const q=[.99,...grid.flatMap(sym=>[.99,(sy.slice(0,sym).reduce((n,s)=>n+s.w,0)+sy[sym].w/2)/total]),.99,.99,.1,.1,.1];
  const x=park.spin(old,s,10,id,()=>q.shift()??.99,6);assert.ok(x.royal);
  if(field==='id')s.royal.id=x.royal.id=randomUUID();
  if(field==='bet')s.royal.betUnits=x.royal.betUnits=2000;
  if(field==='trigger')x.grid[0]=0;
  const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits,peaches:x.peaches,peachBank:x.peachBank,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
  s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
  const result={game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x};
  const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged-royal-'+field,betUnits:1000,winUnits:x.winUnits,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  await assertFails(batch.commit());
 }
});

test('Royal Rico honors the existing 10000-coin maximum stake and pays its saved 10x',async()=>{
 const name='royal-max-'+randomUUID(),symbols=engine.slotSymbols(6),total=symbols.reduce((a,s)=>a+s.w,0),grid=[15,15,15,0,2,6,7,8,10];
 let draws=[.99,...grid.flatMap(sym=>[.99,(symbols.slice(0,sym).reduce((n,s)=>n+s.w,0)+symbols[sym].w/2)/total]),.99,.99,.1,.1,.1];
 const c=await client(name,name,{rng:()=>draws.shift()??.99});await c.call(request({action:'bootstrap'}));
 await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{balanceUnits:100000000}));
 const bet=engine.BETS.at(-1),opened=await c.call(request({action:'spin',game:'circus',park:true,slotVersion:6,bet}));
 const paid=await c.call(request({action:'royalComplete',roundId:opened.park.royal.id,quit:false}));
 assert.equal(paid.royal.winUnits,bet*1000);assert.equal(paid.player.balance,opened.player.balance+bet*10);
});

test('v7 Rules enforce directional multipliers (col *1, row *2, diag *3, full *150), 5 cash symbols, and 98% Tony budget',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const sy=engine.slotSymbols(7),total=sy.reduce((a,s)=>a+s.w,0);
 const forGrid=(grid,tail=[.1])=>[.99,...grid.flatMap(sym=>sym===5?[.1]:[.99,(sy.slice(0,sym).reduce((n,s)=>n+s.w,0)+sy[sym].w/2)/total]),...tail];
 const cases=[
  [[8,0,2,8,6,10,8,10,2],50],
  [[8,8,8,0,2,6,10,2,0],100],
  [[8,0,2,6,8,10,2,10,8],150],
  [Array(9).fill(8),7500]
 ];
 for(const [grid,expectedCoins] of cases){
  const q=forGrid(grid);
  const c=await client('v7-dir-'+randomUUID(),undefined,{rng:()=>q.shift()??.99});await c.call(request({action:'bootstrap'}));
  await environment.withSecurityRulesDisabled(ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{balanceUnits:1000000}));
  const r=await c.call(request({action:'spin',game:'circus',park:true,slotVersion:7,bet:10}));
  assert.equal(r.outcome.slotVersion,7);assert.equal(r.outcome.res.win,expectedCoins);assert.equal(r.outcome.winUnits,expectedCoins*100);
 }
 // Good Luck feature on 10th bar step in v7
 {
  const q=forGrid([8,0,2,8,6,10,8,10,2],[.99,.1,.1,.99,.99]);
  const c=await client('v7-feat-'+randomUUID(),undefined,{rng:()=>q.shift()??.99});await c.call(request({action:'bootstrap'}));
  await environment.withSecurityRulesDisabled(ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),{...park.fresh(),spins:9,cycleWagerUnits:9000,economyV6:{version:1,rounds:9,wageredUnits:9000,paidUnits:0,tigerUnits:0}}));
  const r=await c.call(request({action:'spin',game:'circus',park:true,slotVersion:7,bet:10}));
  assert.ok(r.outcome.feature);assert.ok([0,2,6,8,10].includes(r.outcome.feature.sym));
 }
 // Shield defense against Tony in v7
 {
  let first=true;
  const c=await client('v7-def-'+randomUUID(),undefined,{rng:()=>first?(first=false,0):.5});await c.call(request({action:'bootstrap'}));
  await environment.withSecurityRulesDisabled(ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),{...park.fresh(),cedros:2,economyV6:{version:1,rounds:10,wageredUnits:10000,paidUnits:1000000,tigerUnits:0}}));
  const r=await c.call(request({action:'spin',game:'circus',park:true,slotVersion:7,bet:10}));
  assert.equal(r.outcome.defense.against,'tony');assert.ok(!r.outcome.grid.includes(7));
 }
 // Forgeries rejected by v7 Rules: symbol 7 in grid, wrong directional multiplier, and Tony theft below 98% target
 {
  const c=await client('v7-forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),pr=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data();
  // 1) Forged inactive symbol 7
  {
   const id=randomUUID(),s=park.fresh(),q=forGrid([10,2,0,6,8,10,2,0,6]);
   const x=park.spin(old,s,10,id,()=>q.shift()??.99,7);x.grid[5]=7;
   const p={...old,balanceUnits:old.balanceUnits-1000,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
   s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
   const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'f7',betUnits:1000,winUnits:0,result:{game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,outcome:x},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
   await assertFails(batch.commit());
  }
  // 2) Forged column payout claiming row *2 multiplier instead of *1
  {
   const id=randomUUID(),s=park.fresh(),q=forGrid([8,0,2,8,6,10,8,10,2]);
   const x=park.spin(old,s,10,id,()=>q.shift()??.99,7);
   x.res.win=100;x.winUnits=10000;s.economyV6.paidUnits=10000;
   const p={...old,balanceUnits:old.balanceUnits-1000+10000,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
   s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
   const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'fmult',betUnits:1000,winUnits:10000,result:{game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,outcome:x},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
   await assertFails(batch.commit());
  }
  // 3) Forged Tony theft when return is 97% (above old v7 96.3%, but below new v7 98% target!)
  {
   await environment.withSecurityRulesDisabled(ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),{...park.fresh(),revision:5,economyV6:{version:1,rounds:100,wageredUnits:100000,paidUnits:97000,tigerUnits:0}}));
   const beforePark=(await getDoc(pr)).data(),id=randomUUID(),s=structuredClone(beforePark);
   let first=true;const x=park.spin(old,{...s,economyV6:{...s.economyV6,paidUnits:200000}},10,id,()=>first?(first=false,0):.5,7);
   assert.ok(x.tony&&x.tony.stolenUnits>0);
   s.economyV6={...beforePark.economyV6,rounds:101,wageredUnits:101000,tigerUnits:x.tony.stolenUnits};
   const p={...old,balanceUnits:old.balanceUnits-1000-x.tony.stolenUnits,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
   s.revision=beforePark.revision+1;s.playerRevision=p.revision;s.lastOperationId=id;
   const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'ftony97',betUnits:1000,winUnits:0,result:{game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
   await assertFails(batch.commit());
  }
 }
});


test('v7 RTP 98% accepts the exact Tony budget, blocks theft at 97%, and replays once',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 for(const paidUnits of [97500,100000]){
  let first=true;
  const c=await client('rtp98-'+randomUUID(),undefined,{rng:()=>first?(first=false,0):.5});
  await c.call(request({action:'bootstrap'}));
  const pr=doc(c.db,'players',c.uid,'park','state');
  await environment.withSecurityRulesDisabled(ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),{...park.fresh(),economyV6:{version:1,rounds:100,wageredUnits:100000,paidUnits,tigerUnits:0}}));
  const spin=request({action:'spin',game:'circus',park:true,slotVersion:7,bet:10});
  const result=await c.call(spin);
  if(paidUnits===97500)assert.equal(result.outcome.tony,undefined);
  else {assert.equal(result.outcome.tony.dice.value,1);assert.equal(result.outcome.tony.stolenUnits,1000);assert.equal(result.park.economyV6.tigerUnits,1000);}
  const replay=await c.call(spin);assert.equal(replay.replayed,true);assert.equal(replay.player.balance,result.player.balance);
 }
 const c=await client('rtp98-forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),pr=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data();
 const before={...park.fresh(),revision:5,economyV6:{version:1,rounds:100,wageredUnits:100000,paidUnits:97000,tigerUnits:0}};
 await environment.withSecurityRulesDisabled(ctx=>setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),before));
 const id=randomUUID(),s=structuredClone(before);let first=true;
 const x=park.spin(old,{...s,economyV6:{...s.economyV6,paidUnits:200000}},10,id,()=>first?(first=false,0):.5,7);
 assert.ok(x.tony.stolenUnits>0);
 s.economyV6={...before.economyV6,rounds:101,wageredUnits:101000,tigerUnits:x.tony.stolenUnits};
 const p={...old,balanceUnits:old.balanceUnits-1000-x.tony.stolenUnits,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
 s.revision=before.revision+1;s.playerRevision=p.revision;s.lastOperationId=id;
 const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'rtp98-forge',betUnits:1000,winUnits:0,result:{game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
 await assertFails(batch.commit());
});

// Current preview economy: genuine wheel trio, single credit, no controller.
test('v8 Rules accept every wheel line, exact bank debit, bonus and concurrent replay',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const sy=engine.slotSymbols(8),total=sy.reduce((a,s)=>a+s.w,0);
 for(const stock of [0,4])for(let li=0;li<8;li++){
  const raw=[11,0,2,6,8,10,2,6,0];
  const q=[.99,...raw.flatMap(s=>s===11?[0]:[.99,(sy.slice(0,s).reduce((a,s)=>a+s.w,0)+sy[s].w/2)/total]),.5,(li+.5)/8];
  const c=await client('v8-wheel-'+randomUUID(),undefined,{rng:()=>q.shift()??.99});await c.call(request({action:'bootstrap'}));
  await environment.withSecurityRulesDisabled(async ctx=>{
   await updateDoc(doc(ctx.firestore(),'players',c.uid),{peaches:stock,peachBank:{count:stock,units:stock*1000}});
   await setDoc(doc(ctx.firestore(),'players',c.uid,'park','state'),park.fresh());
  });
  const req=request({action:'spin',game:'circus',park:true,slotVersion:8,bet:10}),r=await c.call(req);
  assert.deepEqual(r.outcome.wheelLines,[li]);assert.equal(r.player.peaches,stock===4?0:1);
  assert.equal(r.outcome.res.peach.length,1);assert.equal(r.outcome.grid.filter(s=>s===11).length,3);
  assert.equal((await c.call(req)).player.balance,r.player.balance);
  if(stock===4){
   assert.ok(r.park.wheel);const claim=request({action:'parkBonus',wheelId:r.park.wheel.id});
   const [a,b]=await Promise.all([c.call(claim),c.call(claim)]);assert.equal(a.player.balance,b.player.balance);
   assert.equal(a.player.balance,r.player.balance+a.wheel.result.extraUnits/100);
  }
 }
});
test('v9 Rules settle spins once, including actual line payouts',async()=>{
 let seed=42;
 const c=await client('v9-'+randomUUID(),undefined,{rng:()=>((seed=Math.imul(1664525,seed)+1013904223)>>>0)/4294967296});
 await c.call(request({action:'bootstrap'}));
 let wins=0;
 for(let i=0;i<16;i++){
  if(i)await new Promise(resolve=>setTimeout(resolve,800));
  const req=request({action:'spin',game:'circus',park:true,slotVersion:9,bet:10});
  const r=await c.call(req);
  assert.equal(r.outcome.slotVersion,9);
  if(r.outcome.res.win>0)wins++;
  assert.equal((await c.call(req)).player.balance,r.player.balance);
  if(r.park.wheel){for(const action of ['parkBonus','parkBonusClose'])await c.call(request({action,wheelId:r.park.wheel.id}));}
 }
 assert.ok(wins>0);
});
for(const version of [8,9])test('v'+version+' Rules reject singleton wheels, fake credits and removed controller',async()=>{
 const {default:park}=await import('../cloud/park.cjs');
 const c=await client('v8-forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid),pr=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data();
 for(const change of [
  x=>{x.grid[0]=11;x.res.peach=[0];x.peaches=1;x.peachBank={count:1,units:1000};},
  x=>{x.grid[0]=x.grid[1]=x.grid[2]=11;x.wheelLines=[0];x.res.peach=[0];x.peaches=1;x.peachBank={count:1,units:1000};},
  x=>{x.grid[0]=15;}
 ]){
  const id=randomUUID(),s=park.fresh(),x=park.spin(old,s,10,id,()=>.99,version);change(x);
  const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits,peaches:x.peaches,peachBank:x.peachBank,revision:old.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
  s.revision=1;s.playerRevision=p.revision;s.lastOperationId=id;
  const result={game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x};
  const batch=writeBatch(c.db);batch.set(ref,p);batch.set(pr,s);batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'forged-v8',betUnits:1000,winUnits:x.winUnits,result,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  await assertFails(batch.commit());
 }
 await assert.rejects(c.call(request({action:'previewBalance',balanceUnits:100000})),{code:'king-rico/invalid-argument'});
});

test('Circus v7 to v8 preserves four stakes through reload and two tabs claiming the same wheel',async()=>{
 const user='upgrade-'+randomUUID(),q=[];
 const first=await client(user,user,{rng:()=>q.shift()??.99});
 await first.call(request({action:'bootstrap'}));
 for(const [version,bet] of [[7,10],[7,10],[8,25]]){
  const sy=engine.slotSymbols(version),total=sy.reduce((a,s)=>a+s.w,0);
  const grid=[11,0,2,6,8,10,2,6,version===7?11:0];
  q.length=0;
  q.push(.99,...grid.flatMap(s=>s===11?[0]:[.99,(sy.slice(0,s).reduce((a,x)=>a+x.w,0)+sy[s].w/2)/total]),.5,.1);
  const r=await first.call(request({action:'spin',game:'circus',park:true,slotVersion:version,bet}));
  if(version===7){assert.equal(r.outcome.res.peach.length,2);await new Promise(resolve=>setTimeout(resolve,750));continue;}
  assert.deepEqual(r.player.peachBank,{count:0,units:0});
  assert.equal(r.park.wheel.baseUnits,1300);
  const tab=await client(user+'-reload',user);
  const resumed=await tab.call(request({action:'bootstrap'}));
  assert.equal(resumed.park.wheel.id,r.park.wheel.id);
  const claim=()=>request({action:'parkBonus',wheelId:r.park.wheel.id});
  const results=await Promise.allSettled([first.call(claim()),tab.call(claim())]);
  const paid=results.find(x=>x.status==='fulfilled').value;
  const final=await tab.call(request({action:'bootstrap'}));
  assert.equal(final.player.balance,r.player.balance+paid.wheel.result.extraUnits/100);
 }
});

test('Factory paid upgrades debit once, persist on reload and reject forged upgrades',async()=>{
 const {loadForge,saveForge}=await import('../cloud/factory.mjs');
 const c=await client('forge-'+randomUUID());await c.call(request({action:'bootstrap'}));
 const ref=doc(c.db,'players',c.uid);
 await environment.withSecurityRulesDisabled(async ctx=>updateDoc(doc(ctx.firestore(),'players',c.uid),{balanceUnits:500000}));
 const start=await loadForge(c.db,c.uid);
 const base=await saveForge(c.db,c.uid,start,{...start,turn:4,total:1,iron:1});
 const id='forge-'+randomUUID();
 const buy=()=>saveForge(c.db,c.uid,base,base,'power',id);
 await Promise.all([buy(),buy()]);
 const current=await loadForge(c.db,c.uid);
 assert.equal(current.power,1);assert.equal(current.total,1);
 assert.equal((await getDoc(ref)).data().balanceUnits,350000);
 await assertFails(saveForge(c.db,c.uid,current,{...current,power:3}));
 await assertFails(saveForge(c.db,c.uid,current,{...current,iron:99,total:99}));
 await assert.rejects(saveForge(c.db,c.uid,current,current,'auto','forge-'+randomUUID()));
 assert.equal((await getDoc(ref)).data().balanceUnits,350000);
});
