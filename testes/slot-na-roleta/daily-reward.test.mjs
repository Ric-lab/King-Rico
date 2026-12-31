// TESTE · presente do dia que cresce, no lugar do teste da base.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import {dailyGift,scratchGrid} from '../ui/park/daily-reward.js';
import {faixa,valor} from '../prototypes/circus-preview/presente.mjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';

const DIA=86400000,MEIO=Date.parse('2026-12-20T15:00:00Z');
const data=n=>new Date(MEIO+n*DIA).toISOString().slice(0,10),chave=n=>Number(data(n).replaceAll('-',''));

test('amanhã é sempre mais que hoje, em qualquer data, e o valor não se repete na volta seguinte',()=>{
 for(let dia=1;dia<60;dia++){
  assert.ok(faixa(dia+1)[0]>faixa(dia)[1],'dia '+dia);
  for(let n=0;n<40;n++){const v=valor(dia,data(n)),[de,ate]=faixa(dia);assert.ok(v>=de&&v<=ate&&v%50===0);assert.equal(v,valor(dia,data(n)));}
 }
 for(let dia=1;dia<8;dia++)assert.ok(new Set([...Array(40)].map((_,n)=>valor(dia,data(n)))).size>2,'dia '+dia+' previsível');
});

test('o presente sobe em média 250 moedas por dia',()=>{
 const media=dia=>[...Array(400)].reduce((s,_,n)=>s+valor(dia,data(n)),0)/400;
 for(let dia=1;dia<30;dia++){const [de,ate]=faixa(dia);assert.equal((de+ate)/2,500+250*(dia-1));assert.ok(Math.abs(media(dia)-(de+ate)/2)<20,'dia '+dia);}
});

test('a tela oferece o dia certo: segue, recomeça se faltar um, e nada em dia já pago ou com o relógio atrasado',()=>{
 assert.equal(dailyGift(null,chave(0)),null);
 assert.equal(dailyGift({bonus:{day:data(0),streak:1}},chave(0)),null);
 assert.equal(dailyGift({bonus:{day:data(1),streak:1}},chave(0)),null);
 assert.deepEqual(dailyGift({bonus:{day:null,streak:0}},chave(0)),{today:data(0),day:1,amount:valor(1,data(0))});
 for(let s=1;s<12;s++)assert.deepEqual(dailyGift({bonus:{day:data(-1),streak:s}},chave(0)),{today:data(0),day:s+1,amount:valor(s+1,data(0))});
 for(const falta of [2,3,40])assert.deepEqual(dailyGift({bonus:{day:data(-falta),streak:6}},chave(0)),{today:data(0),day:1,amount:valor(1,data(0))});
 assert.equal(dailyGift({bonus:{day:'2026-12-31',streak:3}},20270101).day,4);
});

test('a raspadinha tem nove casas e três prêmios iguais',()=>{
 let seed=701;const random=()=>((seed=(Math.imul(seed,1664525)+1013904223)>>>0)/2**32),layouts=new Set();
 for(let i=0;i<100;i++){const grid=scratchGrid(random);assert.equal(grid.length,9);assert.equal(grid.filter(Boolean).length,3);layouts.add(JSON.stringify(grid));}
 assert.ok(layouts.size>1);
});

test('a carteira guarda a sequência entre aberturas e paga o que a tela mostrou, uma vez por dia',async()=>{
 let n=0,m=createPreview({},Math.random,()=>MEIO+n*DIA),antes=0;
 const abre=async()=>{m=createPreview(m.exportState(),Math.random,()=>MEIO+n*DIA);return m.run({action:'state'});},pega=()=>m.run({action:'bonus',requestId:randomUUID()});
 for(let dia=1;dia<=9;dia++,n++){
  const aberto=await abre(),x=dailyGift(aberto.player,chave(n));
  assert.equal(x.day,dia);assert.ok(x.amount>antes);antes=x.amount;
  const pago=await pega();assert.equal(pago.amount,x.amount);assert.equal(pago.player.balance,aberto.player.balance+x.amount);
  assert.equal((await pega()).amount,0);assert.equal(dailyGift((await abre()).player,chave(n)),null);
  assert.equal(pago.player.peaches,aberto.player.peaches);assert.equal(pago.park.viagem.carimbos,aberto.park.viagem.carimbos);
 }
 n++; // faltou um dia
 const x=dailyGift((await abre()).player,chave(n));assert.equal(x.day,1);assert.equal((await pega()).amount,x.amount);
 n-=5; // relógio do aparelho voltou: recomeça, sem travar
 assert.equal(dailyGift((await abre()).player,chave(n)).day,1);
});

test('a aba Escolhas prepara o dia pedido sem dar moeda',async()=>{
 const m=createPreview({},Math.random,()=>MEIO),saldo=(await m.run({action:'state'})).player.balance;
 for(const [dia,mostra] of [[1,1],[3,3],[7,7],[0,1]]){
  const r=await m.run({action:'presente',dia,requestId:randomUUID()}),x=dailyGift(r.player,chave(0));
  assert.equal(r.player.balance,saldo);assert.equal(x.day,mostra);
 }
 await assert.rejects(m.run({action:'presente',dia:-1,requestId:randomUUID()}));
});
