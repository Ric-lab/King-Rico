import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {Timestamp} from 'firebase/firestore';
import {createGameStore,dayIndex} from '../cloud/store.mjs';
import park from '../cloud/park.cjs';
import lottery from '../cloud/rtp-oficial.cjs';
import * as rounds from '../cloud/rodada.mjs';

// Runs the real transaction callback, serialized like successful Firestore commits.
// These tests do not execute Security Rules; integration.mjs does that separately.
function memory(rng=()=>.99,extra={lottery}) {
  const records=new Map();let time=Date.parse('2026-10-12T12:00:00Z'),tail=Promise.resolve();
  const dependencies={reference:path=>path.join('/'),now:()=>time,stamp:()=>Timestamp.fromMillis(time),rng:()=>rng(),...extra,
    transact:fn=>{
      const operation=tail.then(async()=>{
        const writes=new Map();
        const result=await fn({get:async path=>({exists:()=>records.has(path),data:()=>structuredClone(records.get(path))}),
          set:(path,value)=>writes.set(path,value)});
        for (const [path,value] of writes) records.set(path,value);
        return result;
      });tail=operation.catch(()=>{});return operation;
    }};
  // structuredClone drops SDK Timestamp methods, so reconstruct snapshot timestamps.
  const transact=dependencies.transact;
  dependencies.transact=fn=>transact(tx=>fn({...tx,get:async path=>{
    const snapshot=await tx.get(path), value=snapshot.data();
    if (value && path.split('/').length===2) for (const key of ['createdAt','updatedAt','lastSpinAt','firstSpinAt'])
      if(value[key]) value[key]=new Timestamp(value[key].seconds,value[key].nanoseconds);
    return {...snapshot,data:()=>value};
  }}));
  return {records,client:uid=>createGameStore(null,uid,dependencies),advance:ms=>time+=ms,setRng:next=>rng=next};
}
const request=data=>({requestId:randomUUID(),...data});
const spinRequest=(extra={})=>request({action:'spin',game:'circus',park:true,slotVersion:9,bet:10,...extra});
test('an exhausted wallet recharges after the daily gift, keeps cents and only credits once',async()=>{
  const m=memory(),call=m.client('recharge');await call(request({action:'bootstrap'}));
  await call(request({action:'bonus'}));
  const original=m.records.get('players/recharge');original.balanceUnits=25;original.peaches=3;
  const bonus=structuredClone(original.bonus),settings=structuredClone(original.settings);
  const recharge=request({action:'recharge'});
  const [paid,replayed]=await Promise.all([call(recharge),call(recharge)]);
  assert.equal(paid.amount,1000);assert.equal(paid.player.balance,1000.25);assert.equal(replayed.replayed,true);
  assert.deepEqual(paid.player.bonus,bonus);assert.deepEqual(paid.player.settings,settings);assert.equal(paid.player.peaches,3);
  const before=m.records.size,revision=m.records.get('players/recharge').revision;
  assert.equal((await call(request({action:'recharge'}))).amount,0);
  assert.equal(m.records.size,before);assert.equal(m.records.get('players/recharge').revision,revision);
  assert.equal((await call(request({action:'bonus'}))).amount,0);
  m.records.get('players/recharge').balanceUnits=0;
  const [a,b]=await Promise.all([call(request({action:'recharge'})),call(request({action:'recharge'}))]);
  assert.equal(a.amount+b.amount,1000);assert.equal(m.records.get('players/recharge').balanceUnits,100000);
});
test('recharge rejects client-selected amounts and leaves an unfinished Neck round untouched',async()=>{
  const m=memory(),call=m.client('recharge-guard');await call(request({action:'bootstrap'}));
  const p=m.records.get('players/recharge-guard');p.balanceUnits=0;
  await assert.rejects(call(request({action:'recharge',amount:999999})),{code:'king-rico/invalid-argument'});
  const round=p.neckRound={id:randomUUID(),betUnits:100000,floor:1,peachAt:0,savedUnits:0};
  const paid=await call(request({action:'recharge'}));
  assert.equal(paid.amount,1000);assert.equal(paid.player.balance,1000);
  assert.equal(paid.player.neckRound,undefined,'Jogo antigo não chega à tela');
  assert.deepEqual(m.records.get('players/recharge-guard').neckRound,round);
});
test('Spark creates a fixed wallet, preserves consent and deduplicates concurrent spins',async()=>{
  const m=memory(),call=m.client('one');
  assert.equal((await call(request({action:'bootstrap',analyticsConsent:false}))).player.balance,1000);
  const spin=spinRequest();
  const [a,b]=await Promise.all([call(spin),call(spin)]);
  assert.equal(a.player.balance,990+a.outcome.winUnits/100);assert.deepEqual(a.outcome,b.outcome);assert.equal(b.replayed,true);
  assert.equal(m.records.size,3);
  await assert.rejects(call({...spin,bet:25}),{code:'king-rico/already-exists'});
  assert.equal((await call(request({action:'bootstrap',analyticsConsent:true}))).player.analyticsConsent,false);
  assert.equal((await m.client('two')(request({action:'bootstrap'}))).player.balance,1000);
});
test('daily credit advances seven-day cycle once per São Paulo day',async()=>{
  const m=memory(),call=m.client('one');await call(request({action:'bootstrap'}));
  for(const amount of [50,100,150,200,250,500,1000,50]){
    const claim=request({action:'bonus'}),r=await call(claim);assert.equal(r.amount,amount);
    assert.equal((await call(claim)).replayed,true);
    assert.equal((await call(request({action:'bonus'}))).amount,0);m.advance(86400000);
  }
  m.advance(86400000);assert.equal((await call(request({action:'bonus'}))).amount,50);
  assert.equal(dayIndex(Date.parse('2026-10-12T02:59:59Z'))+1,dayIndex(Date.parse('2026-10-12T03:00:00Z')));
});
test('invalid settings, insufficient funds, fast spins and client balance fields do not write',async()=>{
  const m=memory(),call=m.client('one');await call(request({action:'bootstrap'}));
  await assert.rejects(call(spinRequest({balance:999999})),{code:'king-rico/invalid-argument'});
  await assert.rejects(call(request({action:'settings',settings:{sfxLvl:3}})),{code:'king-rico/invalid-argument'});
  await assert.rejects(call(spinRequest({bet:13})),{code:'king-rico/invalid-argument'});
  await call(request({action:'settings',settings:{sfxLvl:0},analyticsConsent:true}));
  assert.equal(m.records.get('players/one').analyticsConsent,true);
  assert.equal(m.records.size,1,'Settings do not create operation/event documents');
  const spent=await call(spinRequest({bet:1000}));assert.equal(spent.player.balance,spent.outcome.winUnits/100);
  m.records.get('players/one').balanceUnits=0;
  await assert.rejects(call(spinRequest()),{code:'king-rico/resource-exhausted'});
  m.advance(1000);
  await assert.rejects(call(spinRequest()),{code:'king-rico/failed-precondition'});
  assert.equal(m.records.get('players/one').balanceUnits,0);
});
test('Home recharge adds 1000 at any balance and counts each confirmed click once',async()=>{
 const m=memory(),call=m.client('home-refill');await call(request({action:'bootstrap'}));await call(request({action:'bonus'}));
 const original=m.records.get('players/home-refill'),bonus=structuredClone(original.bonus);
 original.balanceUnits=105025;original.flyingRound={id:randomUUID(),betUnits:1000,step:1,popped:[2]};
 const round=structuredClone(original.flyingRound),first=request({action:'recharge',source:'home'});
 const [paid,replay]=await Promise.all([call(first),call(first)]);
 assert.equal(paid.player.balance,2050.25);assert.equal(paid.player.rechargeCount,1);assert.equal(replay.replayed,true);
 const next=await call(request({action:'recharge',source:'home'}));assert.equal(next.player.balance,3050.25);assert.equal(next.player.rechargeCount,2);
 assert.deepEqual(next.player.bonus,bonus);assert.deepEqual(m.records.get('players/home-refill').flyingRound,round);
 assert.equal((await call(first)).player.rechargeCount,2);assert.equal((await call(request({action:'bonus'}))).amount,0);
 assert.equal((await call(request({action:'recharge'}))).amount,0);
 await assert.rejects(call(request({action:'recharge',source:'elsewhere'})),{code:'king-rico/invalid-argument'});
 await assert.rejects(call(request({action:'recharge',source:'home',count:99})),{code:'king-rico/invalid-argument'});
});
test('Home rewards continue past five, deduplicate repeats and reset only the daily counter at midnight',async()=>{
 const m=memory(),call=m.client('daily-refill'),other=m.client('daily-refill');await call(request({action:'bootstrap'}));
 const first=request({action:'recharge',source:'home'});await call(first);
 for(let n=2;n<=4;n++)await call(request({action:'recharge',source:'home'}));
 const sixth=request({action:'recharge',source:'home'});
 const last=await Promise.all([call(request({action:'recharge',source:'home'})),other(sixth)]);
 assert.equal(last[0].amount+last[1].amount,2000);
 let p=m.records.get('players/daily-refill');assert.equal(p.balanceUnits,700000);assert.equal(p.rechargeDaily.count,6);
 const replay=await Promise.all([call(first),other(sixth)]);assert.ok(replay.every(x=>x.replayed));
 assert.equal(m.records.get('players/daily-refill').rechargeDaily.count,6);assert.equal(m.records.get('players/daily-refill').balanceUnits,700000);
 m.advance(Date.parse('2026-10-13T02:59:59Z')-Date.parse('2026-10-12T12:00:00Z'));
 assert.equal((await call(request({action:'recharge',source:'home'}))).player.rechargeDaily.count,7);
 m.advance(1000);const renewed=await call(request({action:'recharge',source:'home'}));
 assert.equal(renewed.player.rechargeDaily.count,1);assert.equal(renewed.player.rechargeCount,8);assert.equal(renewed.player.balance,9000);
 assert.equal(renewed.player.rechargeDaily.dayIndex,dayIndex(Date.parse('2026-10-13T03:00:00Z')));
});
test('rodada guardada de jogo antigo não trava a recarga nem o giro, e nunca é apagada',async()=>{
 for(const field of ['neckRound','fingoRound','penaltyRound','clownRound','bounceRound','flyingRound','twentyOneRound']){
  const m=memory(),call=m.client(field),saved=()=>m.records.get('players/'+field);await call(request({action:'bootstrap'}));
  const round={id:randomUUID(),betUnits:100000,step:1,phase:'player',popped:[2]};
  saved().balanceUnits=25;saved()[field]=round;
  const recharge=request({action:'recharge'}),paid=await call(recharge);
  assert.equal(paid.amount,1000);assert.equal(paid.player.balance,1000.25);
  assert.equal((await call(recharge)).replayed,true);assert.equal((await call(request({action:'recharge'}))).amount,0);
  assert.equal(saved().balanceUnits,100025);await call(spinRequest());assert.deepEqual(saved()[field],round);
 }
});
test('resposta perdida recupera o resultado original mesmo depois de outro aparelho girar',async()=>{
 const m=memory(),call=m.client('one');await call(request({action:'bootstrap'}));
 const original=spinRequest({bet:2.5}),first=await call(original);
 m.advance(1000);await m.client('one')(spinRequest());
 const retry=await call(original);assert.equal(retry.replayed,true);assert.deepEqual(retry.outcome,first.outcome);
 assert.equal(m.records.get('players/one').revision,2);
});
test('giro grátis dos escudos passa entre aparelhos, não cobra e só vale uma vez',async()=>{
 let queue=[.99,.1,.1,.1,...Array(9).fill(.1)];const m=memory(()=>queue.shift()??.99),call=m.client('gratis');await call(request({action:'bootstrap'}));
 m.records.set('players/gratis/park/state',{...park.fresh(),cedros:5});
 const paidRequest=spinRequest(),paid=await call(paidRequest),token=paid.park.cloverFreeSpinId;assert.ok(paid.outcome.freeSpinAward);
 m.advance(1000);m.records.get('players/gratis').balanceUnits=0;
 const other=m.client('gratis'),free=spinRequest({freeSpinId:token}),[a,b]=await Promise.all([call(free),other(free)]);
 assert.ok(a.outcome.freeSpin);assert.equal(a.balanceDebited,0);assert.equal(a.player.balance,a.outcome.winUnits/100);assert.ok(b.replayed);
 m.advance(1000);await assert.rejects(other({...free,requestId:randomUUID()}),{code:'king-rico/round-conflict'});
 const before=(await other(request({action:'bootstrap'}))).player.balance;await call(paidRequest);
 assert.equal((await other(request({action:'bootstrap'}))).player.balance,before);
});
test('dado do vilão salvo sobrevive a repetição e aparelho novo sem novo sorteio',async()=>{
 const draws=[0,.5,.5,.5],m=memory(()=>draws.shift()??.5),call=m.client('dado');await call(request({action:'bootstrap'}));
 m.records.get('players/dado').balanceUnits=1000000;
 m.records.set('players/dado/park/state',{...park.fresh(),economyV6:{version:1,rounds:0,wageredUnits:0,paidUnits:1000000,tigerUnits:0}});
 const spin=spinRequest(),[a,b]=await Promise.all([call(spin),call(spin)]);
 assert.ok(a.outcome.tony.dice);assert.deepEqual(a.outcome,b.outcome);
 m.setRng(()=>{throw Error('Repetir nunca sorteia de novo');});
 const again=await m.client('dado')(spin);assert.deepEqual(again.outcome,a.outcome);assert.equal(again.player.balance,a.player.balance);assert.equal(again.replayed,true);
});
test('versão oficial: Tony só entra com folga acima de 98% de retorno',()=>{
 const p={balanceUnits:1000000},state=paidUnits=>({...park.fresh(),economyV6:{version:1,rounds:100,wageredUnits:100000,paidUnits,tigerUnits:0}});
 assert.equal(lottery.budget(state(98980),10),0);assert.equal(lottery.budget(state(99980),10),1000);
 assert.equal(lottery.plan(p,state(99979),10).villain(()=>0)?.kind,'tucker');
 assert.deepEqual(lottery.plan(p,state(99980),10).villain(()=>0),{kind:'tony',budget:1000});
});
test('Royal Rico aberto em versão antiga paga o que já estava decidido, uma vez só',async()=>{
 const m=memory(),call=m.client('royal'),id=randomUUID();await call(request({action:'bootstrap'}));
 m.records.set('players/royal/park/state',{...park.fresh(),economyV6:{version:1,rounds:1,wageredUnits:1000,paidUnits:0,tigerUnits:0},royal:{id,betUnits:1000,won:true,moves:20,endAt:20}});
 await assert.rejects(call(spinRequest()),{code:'king-rico/round-conflict'});
 const claim=request({action:'royalComplete',roundId:id,quit:false}),[a,b]=await Promise.all([call(claim),m.client('royal')(claim)]);
 assert.equal(a.royal.winUnits,10000);assert.equal(a.player.balance,1100);assert.equal(b.player.balance,1100);assert.ok(b.replayed);
 assert.equal(a.park.royal,undefined);assert.equal(a.park.economyV6.paidUnits,10000);
 await assert.rejects(call({...claim,requestId:randomUUID()}),{code:'king-rico/round-conflict'});
 await assert.rejects(call({...claim,requestId:randomUUID(),winUnits:999999}),{code:'king-rico/invalid-argument'});
});
test('sem o sorteio da versão oficial, a carteira não gira nem abre prêmio; jogo antigo não existe',async()=>{
 const m=memory(()=>.99,{}),call=m.client('sem');await call(request({action:'bootstrap'}));
 const id=randomUUID();
 for(const action of [spinRequest(),request({action:'royalComplete',roundId:id,quit:false}),request({action:'parkBonus',wheelId:id}),request({action:'parkBonusClose',wheelId:id})])await assert.rejects(call(action),/indisponível/);
 const full=memory().client('velho');await full(request({action:'bootstrap'}));
 for(const action of ['fingo','neck','race','claw','parkEntry'])await assert.rejects(full(request({action,game:action,bet:10})),{code:'king-rico/invalid-argument'});
 await assert.rejects(full(spinRequest({game:'wheel'})),{code:'king-rico/invalid-argument'});await assert.rejects(full(spinRequest({slotVersion:7})),{code:'king-rico/invalid-argument'});
});

// Versão 10: a slot da prévia na conta Google (cloud/rodada.mjs). As regras do banco são conferidas em integration-royal.mjs.
test('versão 10 guarda a cascata como texto, devolve inteira e a troca vale uma vez',async()=>{
  let seed=11;const m=memory(()=>(seed=seed*16807%2147483647)/2147483647,{lottery,rounds}),call=m.client('atual');
  await call(request({action:'bootstrap'}));
  const player=()=>m.records.get('players/atual'),state=()=>m.records.get('players/atual/park/state');
  player().balanceUnits=1000000;let swaps=0;
  for(let i=0;i<120;i++){
    m.advance(800);
    const free=state()?.cloverFreeSpinId,data=spinRequest({slotVersion:10,...(free?{freeSpinId:free}:{})}),before=player().balanceUnits,r=await call(data);
    const saved=m.records.get('players/atual/operations/'+data.requestId);
    if(saved.result.outcome.cascade)assert.equal(typeof saved.result.outcome.cascade,'string');
    assert.deepEqual((await call(data)).outcome,r.outcome);
    assert.equal(player().balanceUnits,before-(free?0:1000)+r.outcome.winUnits-(r.outcome.tony?.stolenUnits||0));
    assert.ok(player().peaches<=5&&state().cedros<=5);
    if(!r.park.offer)continue;
    const swap=request({action:'swap',spinId:r.park.offer.id}),t=await call(swap);swaps++;
    assert.equal(t.player.peaches,r.player.peaches-1);assert.equal((await call(swap)).replayed,true);
    await assert.rejects(call(request({action:'swap',spinId:r.park.offer.id})),{code:'king-rico/round-conflict'});
  }
  assert.ok(swaps>0,'nenhuma troca apareceu');
  // O que é só de teste na prévia não passa: giro montado, versão velha nesta carteira, pedido solto.
  for(const bad of [{force:{villain:'tony'}},{slotVersion:9},{sure:1}])await assert.rejects(call(spinRequest({slotVersion:10,...bad})),{code:'king-rico/invalid-argument'});
  await assert.rejects(m.client('atual')(request({action:'swap',spinId:'x'})),{code:'king-rico/invalid-argument'});
});
test('a conta mostra o nível do saldo antes do primeiro giro, sem baixar depois nem mostrar o Good Luck',()=>{
  const state={...park.fresh(),cedros:2,spins:7},shown=rounds.view(state,{balance:12345.5});
  assert.deepEqual([shown.coinLevel,shown.nextLevelCoins,shown.cedros,shown.spins],[8,13000,2,0]);
  assert.equal(rounds.view({...state,coinLevel:8},{balance:10}).coinLevel,8);
  assert.equal(state.spins,7);
});
