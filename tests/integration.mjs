// Regras do Firestore com a conta e a slot atuais, no emulador (npm run test:rules).
// firestore.rules ainda aceita operações de versões antigas porque há contas reais nelas; aqui só entra o jogo atual.
import test,{before,after} from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {initializeApp,deleteApp} from 'firebase/app';
import {getAuth,connectAuthEmulator,GoogleAuthProvider,signInWithCredential,signOut} from 'firebase/auth';
import {getFirestore,connectFirestoreEmulator,doc,getDoc,setDoc,updateDoc,deleteDoc,writeBatch,serverTimestamp} from 'firebase/firestore';
import {initializeTestEnvironment,assertFails,assertSucceeds} from '@firebase/rules-unit-testing';
import {createGameStore,publicPlayer} from '../cloud/store.mjs';
import engine from '../cloud/engine.cjs';
import park from '../cloud/park.cjs';
import lottery from '../cloud/rtp-oficial.cjs';
const apps=[];let environment;
before(async()=>{
  environment=await initializeTestEnvironment({projectId:'demo-king-rico',firestore:{host:'127.0.0.1',port:8085,rules:await readFile('firestore.rules','utf8')}});
});
after(async()=>{await Promise.all(apps.map(deleteApp));await environment?.cleanup();});
const request=data=>({requestId:randomUUID(),...data});
async function client(name,identity=name,dependencies={}){
  const app=initializeApp({apiKey:'demo-key',projectId:'demo-king-rico',appId:'demo-app'},name);apps.push(app);
  const auth=getAuth(app);connectAuthEmulator(auth,'http://127.0.0.1:9099',{disableWarnings:true});
  const credential=GoogleAuthProvider.credential(JSON.stringify({sub:identity,email:`${identity}@example.test`,email_verified:true}));
  const signed=await signInWithCredential(auth,credential);
  const db=getFirestore(app);connectFirestoreEmulator(db,'127.0.0.1',8085);
  const store=createGameStore(db,signed.user.uid,{lottery,...dependencies});
  return {auth,db,uid:signed.user.uid,call:async data=>{
    try {return await store(data);}
    catch(error) {error.message=`${data.action}/${data.game || 'home'}: ${error.message}`;throw error;}
  }};
}
const spinRequest=(extra={})=>request({action:'spin',game:'circus',park:true,slotVersion:9,bet:10,...extra});
// Escreve direto no banco, sem passar pelas regras: monta a situação inicial de um teste.
const seed=(c,player,state)=>environment.withSecurityRulesDisabled(async context=>{
  if(player)await updateDoc(doc(context.firestore(),'players',c.uid),player);
  if(state)await setDoc(doc(context.firestore(),'players',c.uid,'park','state'),state);
});
const history=(paidUnits,wageredUnits=100000)=>({version:1,rounds:100,wageredUnits,paidUnits,tigerUnits:0});
const pause=()=>new Promise(resolve=>setTimeout(resolve,750));
// Sorteios de um giro sem vilão. Depois da lista, .99: sem enfeite de vilão solto.
const shots=li=>[.99,.1,.1,.1,0,...Array(8).fill([.99,.5]).flat(),.5,(li+.5)/8];
const shields=[.99,.1,.1,.1,...Array(9).fill(.1)];
const queue=list=>{const left=[...list];return()=>left.shift()??.99;};
// Grava um giro feito fora do jogo, mexido por `change`. Sem mexer, as regras têm de aceitar.
async function commitSpin(c,change=()=>{},{rng=()=>.99,plan}={}){
  const ref=doc(c.db,'players',c.uid),parkRef=doc(c.db,'players',c.uid,'park','state'),old=(await getDoc(ref)).data(),saved=await getDoc(parkRef);
  const s=saved.exists()?saved.data():park.fresh(),id=randomUUID(),revision=s.revision;
  const x=park.spin(old,s,10,id,rng,plan||lottery.plan(old,s,10));lottery.recordSpin(s,x,10);
  const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits-(x.tony?.stolenUnits||0),peaches:x.peaches,peachBank:x.peachBank,revision:old.revision+1,lastOperationId:id,
    updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:old.firstSpinAt||serverTimestamp()};
  s.lastOperationId=id;change(x,p,s);s.revision=revision+1;s.playerRevision=p.revision;
  const batch=writeBatch(c.db);batch.set(ref,p);batch.set(parkRef,s);
  batch.set(doc(c.db,'players',c.uid,'operations',id),{action:'spin',game:'circus',selected:-1,fingerprint:'giro-de-teste',betUnits:1000,winUnits:x.winUnits,
    result:{game:'circus',bet:10,balanceBefore:old.balanceUnits/100,balanceDebited:(old.balanceUnits-1000)/100,baseBalance:p.balanceUnits/100,outcome:x},
    createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION});
  return batch.commit();
}
test('a carteira sobrevive a novo login; ninguém lê a de outro nem cria moeda',async()=>{
  const name='wallet-'+randomUUID(),c=await client(name,name,{rng:()=>.99});
  let r=await c.call(request({action:'bootstrap',analyticsConsent:false}));assert.equal(r.player.balance,1000);
  const ref=doc(c.db,'players',c.uid);
  await assertFails(updateDoc(ref,{balanceUnits:9999999,revision:1,updatedAt:serverTimestamp()}));
  await assertSucceeds(getDoc(ref));await assertFails(getDoc(doc(c.db,'players','someone-else')));
  await assertFails(deleteDoc(ref));
  const gifts=await Promise.all([c.call(request({action:'bonus'})),c.call(request({action:'bonus'}))]);
  assert.deepEqual(gifts.map(r=>r.amount).sort((a,b)=>a-b),[0,50],'Two tabs collect the daily gift only once');
  assert.equal((await c.call(request({action:'bonus'}))).amount,0);
  const operation=spinRequest();
  const [a,b]=await Promise.all([c.call(operation),c.call(operation)]);
  assert.deepEqual(a.outcome,b.outcome);assert.equal(a.player.balance,a.balanceBefore-10+a.outcome.winUnits/100-(a.outcome.tony?.stolenUnits||0)/100);
  assert.ok(a.replayed || b.replayed,'One concurrent request must recover the existing operation');
  await assert.rejects(c.call({...operation,bet:25}));
  await assertFails(updateDoc(doc(c.db,'players',c.uid,'operations',operation.requestId),{winUnits:9999999}));
  await new Promise(r=>setTimeout(r,800));
  const slot=await c.call(spinRequest({bet:2.5}));
  assert.equal(slot.player.balance,a.player.balance-2.5+slot.outcome.winUnits/100);
  await signOut(c.auth);await assertFails(getDoc(ref));
  const again=await client(name+'-device',name);
  assert.equal((await again.call(request({action:'bootstrap'}))).player.balance,slot.player.balance);
});
test('a recarga paga uma vez a carteira vazia e recusa crédito forjado',async()=>{
  const identity='recharge-'+randomUUID(),c=await client(identity);
  await c.call(request({action:'bootstrap'}));await c.call(request({action:'bonus'}));
  const ref=doc(c.db,'players',c.uid);
  await seed(c,{balanceUnits:25,peaches:3});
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
  await seed(c,{balanceUnits:0});
  await forged(999999);await forged(100000,{peaches:4});
  await forged(100000,{bonus:{day:null,dayIndex:-1,streak:0}});
  await seed(c,{neckRound:{id:randomUUID(),betUnits:100000,floor:1,peachAt:0,savedUnits:0}});
  const paid=await c.call(request({action:'recharge'}));
  assert.equal(paid.amount,1000);assert.equal((await getDoc(ref)).data().neckRound.floor,1);
  await forged();
  await seed(c,{neckRound:null,balanceUnits:0});
  const [x,y]=await Promise.all([c.call(request({action:'recharge'})),other.call(request({action:'recharge'}))]);
  assert.equal((await getDoc(ref)).data().balanceUnits,100000);
  assert.equal(x.amount+y.amount,1000);
});
test('criação, ajustes, datas, saldo, presente do dia e tipo de login são conferidos',async()=>{
  const c=await client('rules-'+randomUUID());await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),p=(await getDoc(ref)).data();
  await assertFails(setDoc(ref,{...p,email:'extra@example.test',updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{settings:{...p.settings,sfxLvl:9},updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{createdAt:serverTimestamp(),updatedAt:serverTimestamp(),revision:1}));
  await assertFails(updateDoc(ref,{balanceUnits:-1,updatedAt:serverTimestamp(),revision:1}));
  await assertSucceeds(c.call(request({action:'settings',settings:{sfxLvl:0},analyticsConsent:true})));
  await assertFails(updateDoc(ref,{lastOperationId:randomUUID(),updatedAt:serverTimestamp(),revision:2}));
  await environment.withSecurityRulesDisabled(async context=>updateDoc(doc(context.firestore(),'players',c.uid),{balanceUnits:100}));
  await assert.rejects(c.call(spinRequest()),{code:'king-rico/failed-precondition'});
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
test('a recarga não mexe em rodada guardada de jogo antigo nem paga duas vezes',async()=>{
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
test('o +1.000 conta cada clique uma vez e não mexe no presente do dia',async()=>{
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
test('cada giro só entra com seu recibo, completo, novo e imutável',async()=>{
  const c=await client('envelope-'+randomUUID());await c.call(request({action:'bootstrap'}));
  const ref=doc(c.db,'players',c.uid),old=(await getDoc(ref)).data();
  async function attempt(change=()=>{},{operation=true,player=true}={}){
    const id=randomUUID(),s=park.fresh(),x=park.spin(old,s,10,id,()=>.99,lottery.plan(old,s,10));lottery.recordSpin(s,x,10);
    const p={...old,balanceUnits:old.balanceUnits-1000+x.winUnits,peaches:x.peaches,peachBank:x.peachBank,revision:1,lastOperationId:id,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:serverTimestamp()};
    s.revision=1;s.playerRevision=1;s.lastOperationId=id;
    const o={action:'spin',game:'circus',selected:-1,fingerprint:'envelope',betUnits:1000,winUnits:x.winUnits,createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION,
      result:{game:'circus',bet:10,balanceBefore:1000,balanceDebited:990,baseBalance:p.balanceUnits/100,outcome:x}};
    change(o);const batch=writeBatch(c.db);
    if(player){batch.set(ref,p);batch.set(doc(c.db,'players',c.uid,'park','state'),s);}
    if(operation)batch.set(doc(c.db,'players',c.uid,'operations',id),o);
    await batch.commit();return id;
  }
  await assertFails(attempt(undefined,{operation:false}));await assertFails(attempt(undefined,{player:false}));
  for(const change of [o=>delete o.fingerprint,o=>o.fingerprint=7,o=>o.fingerprint='x'.repeat(501),o=>o.rulesVersion='desconhecida',o=>o.createdAt=0,o=>o.winUnits=.5,o=>o.betUnits='1000',o=>o.extra='injetado'])
    await assertFails(attempt(change));
  const id=await assertSucceeds(attempt()),paid=(await getDoc(ref)).data();
  await assertFails(updateDoc(ref,{revision:paid.revision+1,lastOperationId:id,updatedAt:serverTimestamp(),balanceUnits:paid.balanceUnits+1000}));
  await assertFails(updateDoc(doc(c.db,'players',c.uid,'operations',id),{winUnits:1000}));
});
test('dezesseis giros seguidos são aceitos, com as linhas pagas, uma vez cada',async()=>{
 let seed=42;
 const c=await client('v9-'+randomUUID(),undefined,{rng:()=>((seed=Math.imul(1664525,seed)+1013904223)>>>0)/4294967296});
 await c.call(request({action:'bootstrap'}));
 let wins=0;
 for(let i=0;i<16;i++){
  if(i)await new Promise(resolve=>setTimeout(resolve,800));
  const req=spinRequest();
  const r=await c.call(req);
  assert.equal(r.outcome.slotVersion,9);
  if(r.outcome.res.win>0)wins++;
  assert.equal((await c.call(req)).player.balance,r.player.balance);
  if(r.park.wheel){for(const action of ['parkBonus','parkBonusClose'])await c.call(request({action,wheelId:r.park.wheel.id}));}
 }
 assert.ok(wins>0);
});
test('trinca de balas em qualquer linha guarda uma bala; a quinta abre o prêmio, pago uma vez em duas abas',async()=>{
  await Promise.all([0,4].flatMap(stock=>engine.ALL_LINES.map(async(line,li)=>{
    const c=await client('balas-'+randomUUID(),undefined,{rng:queue(shots(li))});await c.call(request({action:'bootstrap'}));
    await seed(c,{peaches:stock,peachBank:{count:stock,units:stock*700}},park.fresh());
    const spin=spinRequest(),r=await c.call(spin);
    assert.deepEqual(r.outcome.wheelLines,[li]);assert.deepEqual(r.outcome.res.peach,[line[1]]);
    assert.equal(r.player.peaches,stock?0:1);assert.equal((await c.call(spin)).player.balance,r.player.balance);
    if(!stock)return assert.deepEqual(r.player.peachBank,{count:1,units:1000});
    assert.equal(r.park.wheel.baseUnits,760);
    await pause();await assert.rejects(c.call(spinRequest()),{code:'king-rico/round-conflict'});
    const claim=request({action:'parkBonus',wheelId:r.park.wheel.id}),[a,b]=await Promise.all([c.call(claim),c.call(claim)]);
    assert.equal(a.player.balance,b.player.balance);assert.equal(a.player.balance,r.player.balance+a.wheel.result.extraUnits/100);
    assert.equal((await c.call(request({action:'parkBonusClose',wheelId:r.park.wheel.id}))).park.wheel,null);
  })));
});
test('giro forjado é recusado: prêmio, escudo, bala solta, símbolo aposentado, histórico e giro grátis',async()=>{
  const c=await client('forja-'+randomUUID());await c.call(request({action:'bootstrap'}));
  for(const change of [
    (x,p,s)=>{x.winUnits++;x.res.win+=.01;p.balanceUnits++;s.economyV6.paidUnits++;},
    (x,p,s)=>{x.cedarAward=1;s.cedros=1;},
    (x,p,s)=>{s.cedros=6;},
    (x,p,s)=>{s.tickets=1;s.cedros=1;},
    (x,p,s)=>{s.economyV6.paidUnits++;},
    x=>{x.defense={against:'tony'};},
    x=>{x.freeSpin=true;},
    (x,p,s)=>{x.freeSpinAward=true;s.cloverFreeBetUnits=1000;s.cloverFreeSpinId=s.lastOperationId;},
    (x,p)=>{x.grid[0]=11;x.res.peach=[0];p.peaches=x.peaches=1;p.peachBank=x.peachBank={count:1,units:1000};},
    x=>{x.grid[0]=15;},x=>{x.grid[0]=7;}
  ])await assertFails(commitSpin(c,change));
  await assert.rejects(c.call(request({action:'previewBalance',balanceUnits:100000})),{code:'king-rico/invalid-argument'});
  await assertSucceeds(commitSpin(c));
});
test('escudos cheios dão um giro grátis só, preso à aposta, entre aparelhos e repetições',async()=>{
  const identity='gratis-'+randomUUID();let draws=[...shields];const rng=()=>draws.shift()??.99;
  const c=await client(identity,identity,{rng});await c.call(request({action:'bootstrap'}));await seed(c,null,{...park.fresh(),cedros:5});
  const paid=await c.call(spinRequest()),token=paid.park.cloverFreeSpinId;
  assert.equal(paid.outcome.freeSpinAward,true);assert.equal(paid.park.cloverFreeBetUnits,1000);
  const other=await client(identity+'-outro',identity,{rng});
  assert.equal((await other.call(request({action:'bootstrap'}))).park.cloverFreeSpinId,token);
  await seed(c,{balanceUnits:0,lastSpinAt:null});
  await assert.rejects(other.call(spinRequest({bet:100,freeSpinId:token})),/aposta/);
  const free=spinRequest({freeSpinId:token}),[a,b]=await Promise.all([c.call(free),other.call(free)]);
  assert.equal(a.outcome.freeSpin,true);assert.equal(a.balanceDebited,0);assert.equal(a.player.balance,a.outcome.winUnits/100);assert.equal(b.player.balance,a.player.balance);
  assert.equal(a.park.cloverFreeSpinId,undefined);assert.equal(a.park.economyV6.wageredUnits,1000);
  assert.equal((await getDoc(doc(c.db,'players',c.uid,'operations',free.requestId))).data().betUnits,0);
  await pause();await assert.rejects(other.call({...free,requestId:randomUUID()}),/outro aparelho/);
});
// Com folga máxima, Tony ocupa até .302 do sorteio; Tucker e Ray, .008 cada, em seguida.
const VISIT={tony:0,tucker:.306,ray:.314};
for(const kind of ['tony','tucker','ray'])test('dado do vilão '+kind+': as seis faces entram uma vez; face trocada é recusada',async()=>{
  const state={...park.fresh(),cycleWagerUnits:0,cedros:kind==='ray'?5:0,economyV6:history(100000000)};
  await Promise.all([0,1,2,3,4,5].map(async index=>{
    const c=await client('dado-'+randomUUID(),undefined,{rng:queue([VISIT[kind],.5,0,...Array(5).fill(.999),(index+.01)/6])});await c.call(request({action:'bootstrap'}));
    await seed(c,{balanceUnits:1000000,peaches:4,peachBank:{count:4,units:999}},state);
    const spin=spinRequest(),a=await c.call(spin),event=a.outcome[kind];
    assert.equal(event.version,5);assert.equal(event.dice.value,event.dice.faces[event.dice.index]);
    assert.equal(kind==='tony'?event.stolenUnits/1000:event.stolen,event.dice.value);
    assert.equal(a.player.balance,9990-(event.stolenUnits||0)/100);
    const again=await c.call(spin);assert.deepEqual(again.outcome,a.outcome);assert.equal(again.player.balance,a.player.balance);
  }));
  const c=await client('dado-forjado-'+randomUUID());await c.call(request({action:'bootstrap'}));await seed(c,{balanceUnits:1000000,peaches:4,peachBank:{count:4,units:999}},state);
  const rng=()=>queue([VISIT[kind],.5,0,...Array(5).fill(.999),.5]);
  for(const face of [-1,6,2.5,0])await assertFails(commitSpin(c,x=>{assert.notEqual(x[kind].dice.value,face);x[kind].dice.value=face;},{rng:rng()}));
  await assertSucceeds(commitSpin(c,undefined,{rng:rng()}));
});
test('o escudo salvo barra o Tony e a troca do símbolo é aceita',async()=>{
  const c=await client('defesa-'+randomUUID(),undefined,{rng:queue([0,.5,.5,.5])});await c.call(request({action:'bootstrap'}));
  await seed(c,{balanceUnits:1000000},{...park.fresh(),cedros:2,economyV6:history(1000000,10000)});
  const r=await c.call(spinRequest());assert.equal(r.outcome.defense.against,'tony');assert.equal(r.park.cedros,1);assert.equal(r.outcome.tony.stolenUnits,0);
});
test('Tony só leva acima da meta de retorno; roubo abaixo dela é recusado',async()=>{
  for(const paidUnits of [97500,100000]){
    const c=await client('meta-'+randomUUID(),undefined,{rng:queue([0,...Array(20).fill(.5)])});await c.call(request({action:'bootstrap'}));
    await seed(c,null,{...park.fresh(),economyV6:history(paidUnits)});
    const r=await c.call(spinRequest());
    if(paidUnits===97500)assert.equal(r.outcome.tony,undefined);
    else{assert.equal(r.outcome.tony.dice.value,1);assert.equal(r.outcome.tony.stolenUnits,1000);assert.equal(r.park.economyV6.tigerUnits,1000);}
  }
  const c=await client('meta-forjada-'+randomUUID());await c.call(request({action:'bootstrap'}));await seed(c,null,{...park.fresh(),economyV6:history(97000)});
  await assertFails(commitSpin(c,x=>assert.ok(x.tony.stolenUnits>0),{rng:queue([0,...Array(20).fill(.5)]),plan:{villain:()=>({kind:'tony',budget:100000})}}));
});
test('Royal Rico aberto em versão antiga recebe 10× uma vez só',async()=>{
  const name='royal-'+randomUUID(),c=await client(name),id=randomUUID();await c.call(request({action:'bootstrap'}));
  await seed(c,null,{...park.fresh(),economyV6:history(97000),royal:{id,betUnits:1000,won:true,moves:20,endAt:20}});
  await assert.rejects(c.call(spinRequest()),{code:'king-rico/round-conflict'});
  const claim=request({action:'royalComplete',roundId:id,quit:false}),paid=await c.call(claim);
  assert.equal(paid.royal.winUnits,10000);assert.equal(paid.player.balance,1100);assert.equal(paid.park.royal,undefined);
  const other=await client(name+'-outro',name);assert.equal((await other.call(claim)).player.balance,1100);
  await assert.rejects(other.call({...claim,requestId:randomUUID()}),{code:'king-rico/round-conflict'});
});
