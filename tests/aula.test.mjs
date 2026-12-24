// Começo cheio e as duas aulas: uma vez por jogador, na ordem, sem passar na frente do que o jogador escolheu.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {veterano} from './helpers/veterano.mjs';

let seed=11;
const rng=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const act=(action,extra)=>({action,requestId:randomUUID(),...extra});
const giro=(m,extra)=>act('spin',{game:'circus',bet:10,freeSpinId:m.state().cloverFreeSpinId,...extra});
const spin=(m,extra)=>m.run(giro(m,extra));
const reabre=m=>createPreview(JSON.parse(JSON.stringify(m.exportState())),rng);
const guardado=async m=>{const r=await m.run({action:'state'});return [r.park.cedros||0,r.player.peaches,Math.round(r.player.balance*100)];};
const LOSE=[0,2,6,8,10,0,2,6,8];

test('o jogo abre com cinco escudos e cinco joias, uma vez só',async()=>{
 let m=createPreview({initialBalanceUnits:500000},rng);
 assert.deepEqual(await guardado(m),[5,5,500000]);
 assert.deepEqual(m.exportState().records.find(([k])=>k==='players/preview')[1].peachBank,{count:5,units:5000});
 // Quem gastou não ganha de novo ao reabrir.
 await spin(m,{force:{grid:LOSE,shields:0,shots:0}});m=reabre(m);
 assert.deepEqual((await guardado(m)).slice(0,2),[0,0]);
});

test('quem já jogava antes também recebe o começo cheio uma vez, sem mexer no saldo',async()=>{
 const velho=createPreview({initialBalanceUnits:123400,park:{spins:3,wheel:null,cedros:1}},rng);
 assert.deepEqual(await guardado(velho),[5,5,123400]);
 assert.deepEqual(await guardado(createPreview(veterano(123400),rng)),[0,0,123400]);
});

test('1º giro: a troca pronta. 2º giro: o escudo barra o Tony. Depois, só o sorteio',async()=>{
 let m=createPreview({initialBalanceUnits:500000},rng);await m.run({action:'state'});
 const um=await spin(m),x=um.outcome;
 assert.equal(x.aula,1);assert.equal(x.winUnits,0);assert.deepEqual([x.offer.a,x.offer.b],[7,8]);
 assert.equal(Math.round(um.player.balance*100),499000);
 const troca=await m.run(act('swap',{spinId:x.offer.id}));
 assert(troca.outcome.winUnits>=4500);assert.equal(troca.player.peaches,4);assert.equal(troca.outcome.aula,undefined);
 // Fechar o jogo no meio não repete nem pula a aula seguinte.
 m=reabre(m);
 const antes=await guardado(m),pedido=giro(m),dois=await m.run(pedido),y=dois.outcome;
 assert.equal(y.aula,2);assert.equal(y.defense.against,'tony');assert.equal(y.tony.stolenUnits,0);
 assert.equal(dois.park.cedros,antes[0]-1);assert(Math.round(dois.player.balance*100)>=antes[2]);
 const outra=await m.run(pedido);assert(outra.replayed);assert.equal(outra.outcome.aula,2);
 for(let i=0;i<30;i++)assert.equal((await spin(m)).outcome.aula,undefined);
});

test('a aula espera: cena escolhida, Garantido, giro grátis e saldo curto não gastam a lição',async()=>{
 const m=createPreview({initialBalanceUnits:500000},rng),aula=()=>m.state().aula||0;await m.run({action:'state'});
 assert.equal((await spin(m,{force:{grid:LOSE}})).outcome.aula,undefined);assert.equal(aula(),0);
 const sure=await spin(m,{sure:true});assert.equal(sure.outcome.aula,undefined);assert.equal(Math.round((sure.balanceBefore-sure.balanceDebited)*100),5000);assert.equal(aula(),0);
 await spin(m,{force:{grid:[5,5,5,0,2,6,2,8,10],shields:5}});assert(m.state().cloverFreeSpinId);
 const gratis=await spin(m);assert.equal(gratis.outcome.aula,undefined);assert.equal(gratis.balanceDebited,gratis.balanceBefore);assert.equal(aula(),0);
 while(m.state().cloverFreeSpinId)await spin(m);
 await m.run(act('previewBalance',{balanceUnits:500}));
 await assert.rejects(spin(m),/insuficientes/);assert.equal(aula(),0);
 await m.run(act('previewBalance',{balanceUnits:500000}));
 assert.equal((await spin(m)).outcome.aula,1);
});

test('quem chegou à aula sem peças recebe uma, para ela acontecer',async()=>{
 const m=createPreview({initialBalanceUnits:500000,park:{spins:0,wheel:null,comecoCheio:true}},rng);
 assert.deepEqual((await guardado(m)).slice(0,2),[0,0]);
 const um=await spin(m);assert.equal(um.outcome.aula,1);assert.equal(um.player.peaches,1);assert(um.outcome.offer);
 const dois=await spin(m);assert.equal(dois.outcome.aula,2);assert.equal(dois.outcome.defense.against,'tony');assert.equal(dois.park.cedros||0,0);
});
