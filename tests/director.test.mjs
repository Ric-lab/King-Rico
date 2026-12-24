import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {veterano} from './helpers/veterano.mjs';
import {MEGA,MAX} from '../prototypes/circus-preview/cascade.mjs';
import {EVERY,MOOD,PRIZE,mood,untilBlast} from '../prototypes/circus-preview/director.mjs';

let seed=77;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const act=(action,extra)=>({action,requestId:randomUUID(),...extra});
const spin=(m,extra)=>m.run(act('spin',{game:'circus',bet:10,freeSpinId:m.state().cloverFreeSpinId,...extra}));
const blasted=x=>x.cascade.steps.some(s=>s.blast);
test('cada giro entrega a cena escolhida, com saldo certo',async()=>{
 const seen=new Set(),stake=1000;
 for(let game=0;game<4;game++){
  let m=createPreview(veterano(),rng),dry=0,sinceVillain=99,calm=0,calm7=0;
  for(let i=0;i<250;i++){
   const r=await spin(m),x=r.outcome,scene=x.scene,villain=x.tony||x.tucker||x.ray;
   seen.add(scene);
   assert.equal(Math.round(r.player.balance*100),Math.round(r.balanceDebited*100)+x.winUnits-(x.tony?.stolenUnits||0));
   assert.equal(m.state().director.last,Math.round(r.player.balance*100));
   if(scene==='nada')assert.equal(x.winUnits,0);
   // Ganhar sempre devolve pelo menos a aposta (a trinca que o escudo fecha também).
   // A faixa da cena vale até a explosão; o bis que vem depois soma, no máximo, outro tanto.
   if(PRIZE[scene]&&!x.feature){
    const main=untilBlast(x.cascade)*x.cascade.spinX;
    assert(main>=stake*PRIZE[scene][0]&&main<stake*PRIZE[scene][1]);
    assert(x.winUnits>=main&&x.winUnits<=main*2);
    if(!blasted(x))assert.equal(x.winUnits,main);
   }
   if(['tony','tucker','ray'].includes(scene)){assert(x[scene]);assert(sinceVillain>=5);sinceVillain=0;}
   else{assert(!villain);sinceVillain++;}
   if(x.defense)assert(x.winUnits>=stake&&x.cascade.steps.length);
   if(scene==='bala')assert(x.res.peach.length);
   if(scene==='escudo')assert(x.cedarLines.length);
   const has=times=>!!x.cascade?.steps.some(s=>s.blast?.times===times),blast=has(2);
   if(scene==='super')assert(blast);
   if(scene==='max')assert(has(MAX));
   calm=blast?0:calm+1;
   assert(calm<=EVERY.super[1]+15,'SUPER sumido');
   if(scene==='mega')assert(has(MEGA));
   calm7=has(MEGA)?0:calm7+1;
   assert(calm7<=EVERY.mega[1]+15,'MEGA sumido');
   if(x.cascade)assert.equal(engine.evaluate(x.cascade.grid,10).win,0);
   dry=x.winUnits>=stake||x.freeSpin?0:dry+1;
   assert(dry<=MOOD.livre.seca,'seca longa demais');
   if(i%60===0)m=createPreview(structuredClone(m.exportState()),rng);
  }
 }
 for(const scene of ['nada','pequeno','medio','grande','festa','bala','escudo','tony','super','mega'])assert(seen.has(scene),scene);
});

test('MAX: nove iguais pagam ×10, em mais ou menos uma de cada quatro festas; salvo com nome antigo continua',async()=>{
 const count={festa:0,max:0},old=createPreview(veterano(),rng);
 await spin(old);
 const save=structuredClone(old.exportState());Object.assign(save.park.director.next,{explosao:-3,setima:-3});delete save.park.director.next.super;delete save.park.director.next.mega;
 let m=createPreview(save,rng);
 for(let i=0;i<400;i++){
  const s=m.exportState();s.park.director.phase='sobe';s.park.director.anchor=s.park.director.last;s.park.director.next.festa=0;for(const k of ['bala','escudo','vilao','super','mega'])s.park.director.next[k]=9;s.park.director.dry=0;
  m=createPreview(s,rng);
  const x=(await spin(m)).outcome;
  if(x.scene in count)count[x.scene]++;
  if(x.scene==='max'){const first=x.cascade.steps[0];assert.equal(first.blast.times,MAX);assert.equal(first.units,x.grid[0]===10?45000:75000);assert(x.winUnits>=first.units&&x.winUnits<=first.units*2);}
 }
 assert(count.max>50&&count.max<150&&count.festa>200,JSON.stringify(count));
 assert.deepEqual(Object.keys(m.state().director.next).sort(),Object.keys(EVERY).sort());
});

test('garantido sempre paga, sem vilão, e cobra cinco apostas',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);
 for(let i=0;i<40;i++){
  const r=await spin(m,{sure:true}),x=r.outcome;
  if(x.freeSpin)continue;
  assert.equal(Math.round((r.balanceBefore-r.balanceDebited)*100),5000);
  assert(x.winUnits>=2000&&!x.tony&&!x.tucker&&!x.ray);
 }
});

test('a onda sobe, desce e recomeça; aposta alta joga sem rede',()=>{
 const d={phase:'sobe',anchor:500000};
 assert.equal(mood(d,500000,1000),'sobe');
 assert.equal(mood(d,480000,1000),'ajuda');
 assert.equal(mood(d,541000,1000),'desce');
 assert.equal(mood(d,520000,1000),'desce');
 assert.equal(mood(d,503000,1000),'sobe');
 assert.equal(d.anchor,503000);
 assert.equal(mood(d,503000,100000),'livre');
});

test('a cena do seletor não passa pelo diretor; repetir o pedido não sorteia de novo',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);
 await spin(m,{force:{villain:'tony'}});assert.equal(m.state().director,undefined);
 const pedido=act('spin',{game:'circus',bet:10});
 const a=await m.run(pedido),b=await m.run(pedido);
 assert(b.replayed);assert.deepEqual(a.outcome,b.outcome);
});
