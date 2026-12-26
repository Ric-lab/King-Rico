// Passaporte do teste da roleta: carimbos, prêmio da página, viagem paga e maior aposta de cada lugar.
import test from 'node:test';
import assert from 'node:assert/strict';
import {randomUUID} from 'node:crypto';
import passe from '../cloud/passaporte.cjs';
import engine from '../cloud/engine.cjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {PLACES} from '../prototypes/circus-preview/places.mjs';
import {DESENHOS,TINTAS,carimbo} from '../prototypes/circus-preview/carimbos.mjs';
import {veterano} from './helpers/veterano.mjs';
const id=()=>randomUUID(),gira=(force,bet=10)=>({action:'spin',game:'circus',bet,requestId:id(),force}),pede=(action,bet=10,mais={})=>({action,bet,requestId:id(),...mais});
const TRIO=[9,9,9,0,2,6,2,8,10],reabre=m=>createPreview(JSON.parse(JSON.stringify(m.exportState())));
// Um jogador já em certo lugar da volta, com tantos carimbos.
const em=(lugar,carimbos,moedas=500000,mais={})=>{const s=veterano(moedas);s.park.viagem={lugar,carimbos,banco:0,...mais};return createPreview(s);};

test('a volta tem 15 lugares, e cada visto pede mais que o anterior',()=>{
 assert.equal(passe.VOLTA.length,15);
 passe.VOLTA.slice(1).forEach(([de,ate,carimbos,preco],i)=>{
  assert.ok(de<ate&&carimbos>passe.VOLTA[i][2]);
  assert.ok(i===13?preco===0:preco>passe.VOLTA[i][3]);
  if(i>=1)assert.equal(carimbos%passe.PAGINA,0,'página pela metade no visto do lugar '+(i+2));
 });
 assert.equal(passe.VOLTA.length,PLACES.length);
});
test('cada carimbo tem a sua vaga; depois do visto as páginas são só de prêmio',()=>{
 assert.deepEqual(passe.vaga(2,3),{pagina:0,vaga:2,vagas:3,fora:false});
 assert.deepEqual(passe.vaga(19,20),{pagina:1,vaga:9,vagas:10,fora:false});
 assert.deepEqual(passe.vaga(20,20),{pagina:0,vaga:0,vagas:10,fora:true});
 assert.deepEqual(passe.vaga(34,20),{pagina:1,vaga:4,vagas:10,fora:true});
});
test('todo destino tem o seu carimbo desenhado, e a página de prêmio tem a coroa',()=>{
 for(const nome of [...PLACES.slice(1).map(p=>p.id),'coroa']){assert.ok(DESENHOS[nome],nome);assert.match(TINTAS[nome],/^#[\da-f]{6}$/);assert.match(carimbo(nome),/^<svg[^]*<\/svg>$/);assert.doesNotMatch(carimbo(nome),/undefined|NaN/);}
});
test('três passaportes em linha valem um carimbo, saem dos rolos e não pagam moeda por si',async()=>{
 const m=em(2,0),r=await m.run(gira({grid:TRIO})),x=r.outcome;
 assert.deepEqual(x.passaporte,{carimbos:1,pede:6,lugar:2,cheia:false});
 assert.equal(x.cascade.steps[0].passes.length,1);assert.deepEqual(x.cascade.steps[0].passes[0].map(c=>x.grid[c]),[9,9,9]);
 assert.equal(x.cascade.steps[0].lines.length,0);assert.equal(x.cascade.steps[0].units,0);
 assert.ok(x.cascade.steps.slice(1).every(s=>!s.passes?.length));assert.ok(!x.cascade.grid.some((v,i)=>v===9&&i<3&&x.cascade.grid.slice(0,3).every(k=>k===9)));
 assert.equal(m.state().viagem.carimbos,1);
});
test('a primeira trinca fecha a primeira página, e o prêmio dela paga a passagem',async()=>{
 let m=createPreview(veterano());const r=await m.run(gira({grid:TRIO}));
 assert.deepEqual(r.outcome.passaporte,{carimbos:3,pede:3,lugar:1,cheia:true});assert.equal(m.state().viagem.premio,passe.etapa(1).preco*100);
 m=reabre(m);const antes=(await m.run({action:'state'})).player.balance,pedido=pede('pagina'),p=await m.run(pedido);
 assert.equal(p.player.balance,antes+100);assert.equal(p.premio.moedas,10000);assert.equal(p.player.peaches,5);assert.equal(p.park.cedros,5);assert.equal(p.park.viagem.premio,undefined);
 assert.equal((await m.run(pedido)).player.balance,antes+100,'repetir o pedido não paga de novo');
 assert.equal((await m.run(pede('pagina'))).premio,null);
 const v=await m.run(pede('viagem'));assert.deepEqual(v.viagem,{de:1,para:2,preco:100});assert.equal(v.player.balance,antes);assert.deepEqual(v.park.viagem,{lugar:2,carimbos:0,banco:0});
});
test('o prêmio da página soma a aposta de cada carimbo: subir a aposta só no último não multiplica',()=>{
 const park={viagem:{lugar:3,carimbos:0,banco:0}};
 for(let i=0;i<9;i++)assert.equal(passe.carimba(park,1000).cheia,false);
 assert.equal(passe.carimba(park,10000).cheia,true);
 assert.equal(park.viagem.premio,(9*1000+10000)*passe.POR_CARIMBO);assert.equal(park.viagem.banco,0);
});
test('nenhum vilão mexe no passaporte: carimbos e moedas guardadas na página ficam inteiros',async()=>{
 for(const villain of ['tony','tucker','ray'])for(const shields of [0,2])for(const joias of [0,3])for(let i=0;i<12;i++){
  const s=veterano(500000);s.park.viagem={lugar:3,carimbos:5,banco:9000};const m=createPreview(s);
  if(joias)await m.run(gira({grid:[11,11,11,0,2,6,2,8,10]}));
  const antes=m.state().viagem,r=await m.run(gira({villain,shields,shots:0}));
  assert.deepEqual(r.park.viagem,antes,villain);
 }
});
test('a maior aposta sobe com os lugares, e a carteira recusa o que passar dela',async()=>{
 const teto=passe.VOLTA.map((_,i)=>passe.etapa(i+1).aposta);
 assert.ok(teto.every((v,i)=>engine.BETS.includes(v)&&(!i||v>=teto[i-1])));
 assert.ok(teto[0]>=10,'a aposta com que todo mundo começa cabe no primeiro lugar');
 assert.ok(teto[1]>teto[0],'a primeira viagem já abre uma aposta maior');
 assert.equal(teto.at(-1),engine.BETS.at(-1),'o último lugar libera a maior de todas');
 for(const lugar of [1,2,4,9]){
  const m=em(lugar,0,99999999),max=passe.etapa(lugar).aposta;
  assert.equal(passe.limite(m.state()),max);
  await m.run(gira(undefined,max));
  await assert.rejects(m.run(gira(undefined,engine.BETS[engine.BETS.indexOf(max)+1])),/Aposta inválida/);
  await assert.rejects(m.run(pede('pagina',engine.BETS[engine.BETS.indexOf(max)+1])),/Aposta inválida/);
 }
});
test('carteira guardada pela versão com roubo abre sem perder nada, e a viagem limpa o que sobrou dela',async()=>{
 const m=em(3,20,900000,{levado:true,alvo:true});assert.equal(m.state().viagem.carimbos,20);
 assert.deepEqual((await m.run(pede('viagem'))).park.viagem,{lugar:4,carimbos:0,banco:0});
});
test('só embarca com visto, moeda que sobre para jogar e sem giro grátis esperando',async()=>{
 await assert.rejects(em(3,19).run(pede('viagem')),/carimbos/);
 await assert.rejects(em(3,20,99999).run(pede('viagem')),/moedas/);
 await assert.rejects(em(3,20,100000).run(pede('viagem',25)),/moedas/,'a sobra acompanha a aposta');
 const g=em(3,20,900000);await g.run(gira({grid:[5,5,5,0,2,6,2,8,10],shields:5}));assert.ok(g.state().cloverFreeSpinId);await assert.rejects(g.run(pede('viagem')),/giro grátis/);
 const m=em(3,20,100000),pedido=pede('viagem'),r=await m.run(pedido);assert.equal(r.player.balance,200);assert.equal(r.park.viagem.lugar,4);assert.equal(r.park.coinLevel,4);
 assert.equal((await reabre(m).run(pedido)).player.balance,200,'repetir o pedido não cobra de novo');
});
test('a penúltima parada é a Lua, a última é o Espaço, e a volta termina ali',async()=>{
 assert.deepEqual(PLACES.slice(-2).map(p=>p.name),['Lua','Espaço']);
 assert.equal((await em(14,140,9999999).run(pede('viagem'))).park.viagem.lugar,15);
 const m=em(15,149,9999999);assert.equal(passe.embarque(m.state(),9999999,1000).visto,false);
 assert.deepEqual((await m.run(gira({grid:TRIO}))).outcome.passaporte,{carimbos:150,pede:150,lugar:15,cheia:true});
 const e=passe.embarque(m.state(),9999999,1000);assert.ok(e.visto&&e.fim);assert.ok((await m.run(pede('pagina'))).premio.moedas>0);
 await assert.rejects(m.run(pede('viagem')),/última parada/);
 assert.deepEqual((await m.run(gira({grid:TRIO}))).outcome.passaporte,{carimbos:151,pede:150,lugar:15,cheia:false},'depois da volta as páginas de prêmio continuam');
});
test('viajar com prêmio esperando paga o prêmio antes, e a página incompleta devolve o que guardou',async()=>{
 const m=em(3,24,100000,{banco:8000,premio:20000}),r=await m.run(pede('viagem'));
 assert.equal(r.viagem.premio.moedas,20000);assert.equal(r.player.balance,1000+200+80-800);assert.deepEqual(r.park.viagem,{lugar:4,carimbos:0,banco:0});
});
test('os atalhos de Escolhas deixam a viagem pronta ou recomeçam a volta',async()=>{
 const m=em(5,7,20000),r=await m.run(pede('volta',10,{do:'pronta'}));
 assert.equal(r.park.viagem.carimbos,50);assert.equal(r.player.balance,3200);assert.equal((await m.run(pede('viagem'))).park.viagem.lugar,6);
 assert.deepEqual((await m.run(pede('volta',10,{do:'zero'}))).park.viagem,{lugar:1,carimbos:2,banco:0});
});
