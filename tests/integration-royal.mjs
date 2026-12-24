// A slot da prévia na conta Google (versão 10), com as regras do Firestore de verdade, no emulador (npm run test:rules).
import test,{before,after} from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {readFile} from 'node:fs/promises';
import {initializeApp,deleteApp} from 'firebase/app';
import {getAuth,connectAuthEmulator,GoogleAuthProvider,signInWithCredential} from 'firebase/auth';
import {getFirestore,connectFirestoreEmulator,doc,getDoc,setDoc,updateDoc,writeBatch,serverTimestamp} from 'firebase/firestore';
import {initializeTestEnvironment,assertFails} from '@firebase/rules-unit-testing';
import {createGameStore} from '../cloud/store.mjs';
import engine from '../cloud/engine.cjs';
import park from '../cloud/park.cjs';
import lottery from '../cloud/rtp-oficial.cjs';
import * as rounds from '../cloud/rodada.mjs';
import {playSpin} from '../prototypes/circus-preview/round.mjs';
const apps=[];let environment;
// Sorteio fixo por conta: o teste joga sempre as mesmas rodadas. KING_RICO_TEST_SEED experimenta outras.
let seeds=Number(process.env.KING_RICO_TEST_SEED||1)*1000;
const fixed=()=>{let n=++seeds*48271%2147483647;return()=>(n=n*16807%2147483647)/2147483647;};
before(async()=>{environment=await initializeTestEnvironment({projectId:'demo-king-rico',firestore:{host:'127.0.0.1',port:8085,rules:await readFile('firestore.rules','utf8')}});});
after(async()=>{await Promise.all(apps.map(deleteApp));await environment?.cleanup();});
const request=data=>({requestId:randomUUID(),...data});
const spin=(extra={})=>request({action:'spin',game:'circus',park:true,slotVersion:10,bet:10,...extra});
async function client(identity=randomUUID(),dependencies={rounds},rng=fixed()){
  const app=initializeApp({apiKey:'demo-key',projectId:'demo-king-rico',appId:'demo-app'},'royal-'+randomUUID());apps.push(app);
  const auth=getAuth(app);connectAuthEmulator(auth,'http://127.0.0.1:9099',{disableWarnings:true});
  const signed=await signInWithCredential(auth,GoogleAuthProvider.credential(JSON.stringify({sub:identity,email:`${identity}@example.test`,email_verified:true})));
  const db=getFirestore(app);connectFirestoreEmulator(db,'127.0.0.1',8085);
  const c={uid:signed.user.uid,db,call:createGameStore(db,signed.user.uid,{lottery,rng,...dependencies})};
  await c.call(request({action:'bootstrap'}));
  return c;
}
// Arruma a conta por fora das regras, como se o jogador já tivesse chegado a esse ponto.
const seed=(c,player,state)=>environment.withSecurityRulesDisabled(async context=>{
  const db=context.firestore();
  if(player)await updateDoc(doc(db,'players',c.uid),{lastSpinAt:null,...player});
  if(state)await setDoc(doc(db,'players',c.uid,'park','state'),state);
});
const saved=async c=>({p:(await getDoc(doc(c.db,'players',c.uid))).data(),s:(await getDoc(doc(c.db,'players',c.uid,'park','state'))).data()});
const FAR={bala:99,escudo:99,vilao:99,festa:99,super:99,mega:999};
const director=(balance,next={})=>({phase:'desce',anchor:balance,last:balance,dry:0,next:{...FAR,...next}});
const base=(extra={},next)=>({...park.fresh(),revision:1,lastOperationId:randomUUID(),playerRevision:0,cedros:0,director:director(100000,next),...extra});
const loss=r=>(r.outcome.tony?.stolenUnits||0)/100;
const near=(a,b)=>assert.ok(Math.abs(a-b)<1e-6,`${a} ≠ ${b}`);

test('todas as cenas da prévia entram na conta, com o saldo certo e o recibo inteiro',async()=>{
  const scenes=[
    ['nada',{},{}],['bala',{},{bala:0}],['bala com 4',{peaches:4},{bala:0}],['bala cheia',{peaches:5},{bala:0}],
    ['escudo',{},{escudo:0}],['escudo cheio',{},{escudo:0},{cedros:5}],['super',{},{super:0}],['mega',{},{mega:0}],['festa',{},{festa:0},{},'sobe'],
    ['tony',{},{vilao:0}],['vilão com joias',{peaches:3},{vilao:0}],['vilão com escudos',{peaches:2},{vilao:0},{cedros:3}],['ray',{},{vilao:0},{cedros:4}],
  ];
  const seen=new Set();
  await Promise.all(scenes.map(([...scene])=>[...scene,fixed()]).map(async scene=>{
    const rng=scene.pop(),[name,player,next,state={},phase='desce']=scene,c=await client(undefined,undefined,rng);
    for(let i=0;i<('vilao' in next?12:6);i++){
      await seed(c,{balanceUnits:100000,peaches:0,...player},{...base(state,next),director:{...director(100000,next),phase}});
      const data=spin({bet:[10,2.5,50][i%3]}),r=await c.call(data),x=r.outcome;
      seen.add(x.scene);
      near(r.player.balance,1000-data.bet+x.winUnits/100-loss(r));
      const again=await c.call(data);
      assert.equal(again.replayed,true,name);assert.deepEqual(again.outcome,x,name);near(again.player.balance,r.player.balance);
      const {p,s}=await saved(c);
      assert.equal(p.peaches,x.peaches);assert.equal(s.director.last,p.balanceUnits);assert.equal(s.coinLevel,r.park.coinLevel);
      if(r.park.offer){
        const swap=request({action:'swap',spinId:r.outcome.offer.id}),t=await c.call(swap);
        near(t.player.balance,r.player.balance+t.outcome.winUnits/100);assert.equal(t.player.peaches,r.player.peaches-1);
        assert.deepEqual((await c.call(swap)).outcome,t.outcome);
        await assert.rejects(c.call(request({action:'swap',spinId:r.outcome.offer.id})),{code:'king-rico/round-conflict'});
      }
    }
  }));
  for(const name of ['nada','bala','escudo','super','mega','tony','tucker','ray'])assert.ok(seen.has(name),`${name} não apareceu: ${[...seen]}`);
});
test('no mesmo giro a joia ainda troca depois do escudo que barra ou do giro grátis ganho; trinca pequena devolve pelo menos a aposta',async()=>{
  // Procura, em cópias, um sorteio que dê a rodada pedida; quem a aceita ou não é o banco.
  const luck=i=>{let n=(i+1)*48271%2147483647;return()=>(n=n*16807%2147483647)/2147483647;};
  const wanted=ok=>({...rounds,spin(p,s,data){
    for(let i=0;i<4000;i++){const t=structuredClone(s),r=rounds.spin(structuredClone(p),t,data,luck(i));if(ok(r.result.outcome,t))return rounds.spin(p,s,data,luck(i));}
    throw Error('Nenhuma rodada assim');
  }});
  for(const [next,ok]of [[{vilao:0},(x,s)=>x.defense&&s.offer],[{},(x,s)=>s.offer?.floor>0],[{escudo:0},(x,s)=>x.freeSpinAward&&s.offer]]){
    const c=await client(undefined,{rounds:wanted(ok)});
    await seed(c,{balanceUnits:100000,peaches:3},base({cedros:'escudo' in next?5:3},next));
    const r=await c.call(spin()),t=await c.call(request({action:'swap',spinId:r.outcome.offer.id})),paid=r.outcome.winUnits+t.outcome.winUnits;
    near(t.player.balance,990+paid/100);assert.equal(t.player.peaches,2);
    assert.ok(paid>=1000||t.outcome.cedarAward===1&&!paid,String(paid));
    if('vilao' in next)assert.equal((await saved(c)).s.cedros,2+(r.outcome.cedarAward||0)+t.outcome.cedarAward);
    if(!r.outcome.freeSpinAward)continue;
    // A troca não gasta o giro grátis, e ele sai uma vez.
    assert.equal(t.park.cloverFreeSpinId,r.park.cloverFreeSpinId);assert.equal(t.park.cloverFreeBetUnits,1000);
    await seed(c,{});const f=await createGameStore(c.db,c.uid,{lottery,rounds,rng:fixed()})(spin({freeSpinId:r.park.cloverFreeSpinId}));
    assert.equal(f.outcome.freeSpin,true);near(f.balanceDebited,t.player.balance);
  }
});

test('garantido cobra cinco apostas; contador cheio dá um giro grátis, preso à aposta, em qualquer aparelho',async()=>{
  const name=randomUUID(),c=await client(name);
  await seed(c,{balanceUnits:100000},base());
  const sure=await c.call(spin({sure:true}));
  near(sure.balanceDebited,950);assert.ok(sure.outcome.winUnits>=1000);
  await seed(c,{balanceUnits:100000},base({cedros:5},{escudo:0}));
  const full=await c.call(spin());assert.equal(full.outcome.freeSpinAward,true);
  await seed(c,{});
  const other=await client(name);
  await assert.rejects(other.call(spin()),{code:'king-rico/round-conflict'});
  await assert.rejects(other.call(spin({bet:25,freeSpinId:full.park.cloverFreeSpinId})),{code:'king-rico/round-conflict'});
  const before=(await saved(c)).p.balanceUnits,free=await other.call(spin({freeSpinId:full.park.cloverFreeSpinId}));
  assert.equal(free.outcome.freeSpin,true);near(free.player.balance,(before+free.outcome.winUnits)/100-loss(free));
  assert.equal(free.park.cloverFreeSpinId,undefined);
});
test('conta da versão anterior continua: saldo, escudos e joias ficam, e uma aba antiga ainda joga',async()=>{
  const name=randomUUID(),c=await client(name),old=await client(name,{});
  const v9=(extra={})=>request({action:'spin',game:'circus',park:true,slotVersion:9,bet:10,...extra});
  const state={version:1,revision:40,lastOperationId:randomUUID(),playerRevision:9,tickets:2,spins:7,cycleWagerUnits:7000,wheel:null,passes:{},cedros:3,
    economyV6:{version:1,rounds:300,wageredUnits:300000,paidUnits:280000,tigerUnits:5000}};
  await seed(c,{balanceUnits:1234550,peaches:4,peachBank:{count:4,units:4000}},state);
  const first=await c.call(spin()),{p,s}=await saved(c);
  near(first.balanceBefore,12345.5);assert.equal(s.tickets,2);assert.deepEqual(s.economyV6,state.economyV6);assert.equal(s.spins,7);
  assert.ok(p.peaches>=3&&s.cedros>=2);
  await seed(c,{peaches:2,peachBank:{count:2,units:2000}});
  const tab=await old.call(v9());assert.equal(tab.outcome.slotVersion,9);
  const kept=await saved(c);assert.deepEqual(kept.s.director,s.director);assert.equal(kept.s.coinLevel,s.coinLevel);
  await seed(c,{});near((await c.call(spin())).balanceBefore,tab.player.balance);
});
test('roleta aberta em versão anterior paga uma vez e depois a conta gira normalmente',async()=>{
  const c=await client(),id=randomUUID();
  await seed(c,{balanceUnits:100000},{...park.fresh(),revision:3,lastOperationId:id,playerRevision:1,cedros:1,spins:4,cycleWagerUnits:4000,
    economyV6:{version:1,rounds:9,wageredUnits:9000,paidUnits:5000,tigerUnits:0},
    wheel:{id,roundId:id,prizeVersion:4,economyVersion:6,baseUnits:1000,pockets:[...park.POCKETS],result:null}});
  await assert.rejects(c.call(spin()),{code:'king-rico/round-conflict'});
  const paid=await c.call(request({action:'parkBonus',wheelId:id}));
  near(paid.player.balance,1000+paid.wheel.result.extraUnits/100);
  await c.call(request({action:'parkBonusClose',wheelId:id}));
  near((await c.call(spin())).balanceBefore,paid.player.balance);
});
test('recarga e presente do dia continuam com cinco joias guardadas',async()=>{
  const c=await client();await seed(c,{balanceUnits:0,peaches:5,peachBank:{count:5,units:5000}},base());
  near((await c.call(request({action:'recharge'}))).player.balance,1000);
  near((await c.call(request({action:'recharge',source:'home'}))).player.balance,2000);
  near((await c.call(request({action:'bonus'}))).player.balance,2050);
  await c.call(request({action:'settings',settings:{sfxLvl:1}}));
  assert.equal((await saved(c)).p.peaches,5);
});
const forge=fixed();
// Grava uma rodada fora do jogo, mexida por `change`. Sem mexer, as regras têm de aceitar.
async function commit(c,change=()=>{},{next,sure,player={},state={}}={}){
  await seed(c,{balanceUnits:100000,peaches:1,...player},base(state,next));
  const {p:old,s}=await saved(c),id=randomUUID(),p=structuredClone({...old,createdAt:null,updatedAt:null}),revision=s.revision;
  const {cost,result}=rounds.spin(p,s,{bet:10,requestId:id,...(sure?{sure}:{})},forge);
  Object.assign(p,{createdAt:old.createdAt,updatedAt:serverTimestamp(),lastSpinAt:serverTimestamp(),firstSpinAt:old.firstSpinAt||serverTimestamp(),revision:old.revision+1,lastOperationId:id});
  Object.assign(s,{lastOperationId:id,revision:revision+1,playerRevision:p.revision});
  const op={action:'spin',game:'circus',selected:-1,fingerprint:'rodada-de-teste',betUnits:cost,winUnits:result.outcome.winUnits,result:{...result,outcome:{...result.outcome,cascade:JSON.stringify(result.outcome.cascade||null)}},createdAt:serverTimestamp(),rulesVersion:engine.RULES_VERSION};
  change({x:op.result.outcome,p,s,op});
  op.result.baseBalance=p.balanceUnits/100;
  const batch=writeBatch(c.db);batch.set(doc(c.db,'players',c.uid),p);batch.set(doc(c.db,'players',c.uid,'park','state'),s);batch.set(doc(c.db,'players',c.uid,'operations',id),op);
  return batch.commit();
}
test('rodada forjada é recusada',async()=>{
  const c=await client();
  await commit(c);
  const pay=(o,units)=>{o.op.winUnits+=units;o.x.winUnits+=units;o.p.balanceUnits+=units;};
  const forged={
    'prêmio acima do teto':o=>pay(o,2000001),
    'saldo que não bate com o recibo':o=>{o.p.balanceUnits+=100;},
    'aposta sem débito':o=>{o.op.betUnits=0;o.p.balanceUnits+=1000;o.op.result.balanceDebited=1000;},
    'joia do nada':o=>{o.p.peaches=o.x.peaches=3;o.p.peachBank={count:3,units:3000};},
    'seis joias':o=>{o.p.peaches=o.x.peaches=6;o.p.peachBank={count:6,units:6000};},
    'escudo do nada':o=>{o.s.cedros=2;},
    'giro grátis sem contador cheio':o=>{o.s.cloverFreeBetUnits=1000;o.s.cloverFreeSpinId=o.p.lastOperationId;},
    'histórico antigo apagado':o=>{o.s.tickets=5;},
    'roleta antiga reaberta':o=>{o.s.wheel={id:o.p.lastOperationId,result:null};},
    'nível que desce':o=>{o.s.coinLevel=0;},
    'troca de outra rodada':o=>{o.s.offer={id:randomUUID(),bet:10,a:0,b:1,grid:[0,2,6,8,10,0,2,6,8],spinX:1};},
    'presente do dia mexido':o=>{o.p.bonus={day:null,dayIndex:-1,streak:5};},
    'campo desconhecido':o=>{o.s.extra=1;},
    'ladrão que leva demais':o=>{o.x.tony={stolenUnits:6000};o.p.balanceUnits-=6000;},
  };
  for(const [name,change] of Object.entries(forged))await assert.doesNotReject(assertFails(commit(c,change)),name);
  // Dois giros em menos de 700 ms.
  const quick=await client();await seed(quick,{balanceUnits:100000},base());
  await quick.call(spin());
  const again=createGameStore(quick.db,quick.uid,{lottery,rounds,rng:fixed(),now:()=>Date.now()+5000});
  await assert.rejects(again(spin()),{code:'permission-denied'});
  // Outra pessoa não grava aqui.
  const other=await client();
  await assertFails(updateDoc(doc(other.db,'players',c.uid),{balanceUnits:1}));
});
test('troca forjada é recusada: sem joia, sem oferta ou repetida',async()=>{
  const c=await client(),offer={id:randomUUID(),bet:10,a:3,b:4,grid:[8,2,0,10,8,6,2,8,10],spinX:1};
  // Sem conferência no navegador: só as regras seguram.
  const loose={...rounds,swap:(p,s,data)=>{const real=s.offer;s.offer=offer;p.peaches=Math.max(1,p.peaches);const r=rounds.swap(p,s,{...data,spinId:offer.id});s.offer=real;delete s.offer;return r;}};
  const raw=createGameStore(c.db,c.uid,{rounds:loose,rng:fixed()}),ask=()=>request({action:'swap',spinId:offer.id});
  await seed(c,{peaches:0},base({offer}));await assert.rejects(raw(ask()),{code:'permission-denied'});
  await seed(c,{peaches:2},base());await assert.rejects(raw(ask()),{code:'permission-denied'});
  await seed(c,{peaches:2,peachBank:{count:2,units:2000}},base({offer}));
  const ok=await raw(ask());assert.equal(ok.player.peaches,1);
  await assert.rejects(raw(ask()),{code:'permission-denied'});
  // Nem cria, nem apaga, nem aumenta um giro grátis.
  const gift={cloverFreeBetUnits:1000,cloverFreeSpinId:randomUUID()};
  for(const [had,change]of [[{},s=>Object.assign(s,gift)],[gift,s=>{delete s.cloverFreeBetUnits;delete s.cloverFreeSpinId;}],[gift,s=>{s.cloverFreeBetUnits=100000;}]]){
    const bent=createGameStore(c.db,c.uid,{rounds:{...rounds,swap:(p,s,data)=>{const r=rounds.swap(p,s,data);change(s);return r;}},rng:fixed()});
    await seed(c,{peaches:2,peachBank:{count:2,units:2000}},base({offer,...had}));await assert.rejects(bent(ask()),{code:'permission-denied'});
  }
});
test('a rodada da conta é a mesma da prévia',()=>{
  const seq=()=>{let n=7;return()=>(n=n*16807%2147483647)/2147483647;},wallet=()=>({balanceUnits:500000,peaches:2,settings:{}});
  const a=wallet(),b=wallet(),pa=park.fresh(),pb=park.fresh(),ra=seq(),rb=seq();
  for(let i=0;i<200;i++){
    const id=randomUUID(),free=pa.cloverFreeSpinId?{freeSpinId:pa.cloverFreeSpinId}:{};
    const {result:x}=playSpin(a,pa,{bet:10,requestId:id,...free},ra),{result:y}=rounds.spin(b,pb,{bet:10,requestId:id,...free},rb);
    assert.deepEqual(y.outcome.grid,x.outcome.grid);assert.equal(y.outcome.winUnits,x.outcome.winUnits);assert.equal(b.balanceUnits,a.balanceUnits);
  }
});
