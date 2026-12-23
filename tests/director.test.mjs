import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {SETIMA} from '../prototypes/circus-preview/cascade.mjs';
import {EVERY,MOOD,PRIZE,mood} from '../prototypes/circus-preview/director.mjs';

let seed=77;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const act=(action,extra)=>({action,requestId:randomUUID(),...extra});
const spin=(m,extra)=>m.run(act('spin',{game:'circus',bet:10,freeSpinId:m.state().cloverFreeSpinId,...extra}));
async function pig(m){
 const w=m.state().wheel;if(!w)return;
 const before=m.state().director.last;let prize;
 for(let shot=1;shot<=5;shot++)prize=(await m.run(act('fire',{shot,wheelId:w.id}))).prizeUnits;
 assert.equal(m.state().director.last,before+prize);
 await m.run(act('wheel-close',{wheelId:w.id}));
}

test('cada giro entrega a cena escolhida, com saldo certo',async()=>{
 const seen=new Set(),stake=1000;
 for(let game=0;game<4;game++){
  let m=createPreview({initialBalanceUnits:500000},rng),dry=0,sinceVillain=99,calm=0,calm7=0;
  for(let i=0;i<250;i++){
   await pig(m);
   const r=await spin(m),x=r.outcome,scene=x.scene,villain=x.tony||x.tucker||x.ray;
   seen.add(scene);
   assert.equal(Math.round(r.player.balance*100),Math.round(r.balanceDebited*100)+x.winUnits-(x.tony?.stolenUnits||0));
   assert.equal(m.state().director.last,Math.round(r.player.balance*100));
   if(scene==='nada')assert.equal(x.winUnits,0);
   // Ganhar sempre devolve pelo menos a aposta (a defesa do escudo é um bônus à parte).
   if(PRIZE[scene]&&!x.feature)assert(x.winUnits>=stake*PRIZE[scene][0]&&x.winUnits<stake*PRIZE[scene][1]);
   if(['tony','tucker','ray'].includes(scene)){assert(x[scene]);assert(sinceVillain>=5);sinceVillain=0;}
   else{assert(!villain);sinceVillain++;}
   if(scene==='bala')assert(x.res.peach.length);
   if(scene==='escudo')assert(x.cedarLines.length);
   const blast=!!x.cascade?.steps.some(s=>s.blast);
   if(scene==='explosao')assert(blast);
   calm=blast?0:calm+1;
   assert(calm<=EVERY.explosao[1]+12,'explosão sumida');
   const septet=!!x.cascade?.steps.some(s=>s.blast?.times===SETIMA);
   if(scene==='setima')assert(septet);
   calm7=septet?0:calm7+1;
   assert(calm7<=EVERY.setima[1]+15,'sétima sumida');
   if(x.cascade)assert.equal(engine.evaluate(x.cascade.grid,10).win,0);
   dry=x.winUnits>=stake||x.freeSpin?0:dry+1;
   assert(dry<=MOOD.livre.seca,'seca longa demais');
   if(i%60===0)m=createPreview(structuredClone(m.exportState()),rng);
  }
 }
 for(const scene of ['nada','pequeno','medio','grande','festa','bala','escudo','tony','explosao','setima'])assert(seen.has(scene),scene);
});

test('garantido sempre paga, sem vilão, e cobra cinco apostas',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng);
 for(let i=0;i<40;i++){
  await pig(m);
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
