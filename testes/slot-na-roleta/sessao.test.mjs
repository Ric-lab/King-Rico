// Contexto da sessão no teste da roleta: festa, suspense, humor do King, embalo e ritmo. Tudo é apresentação.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {criaSessao,nivel,humor,pares,ESTILOS,RITMOS,DEGRAUS,VOLTA} from '../prototypes/circus-preview/sessao.mjs';
import {createPreview} from '../prototypes/circus-preview/model.mjs';
import {veterano} from './helpers/veterano.mjs';
const dado=seed=>()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296);
const nova=(mais={})=>{const s={t:1e12};s.s=criaSessao({agora:()=>s.t,sorte:dado(7),...mais});return s;};
const DOIS=[6,6,2,8,8,0,10,2,6],UM=[6,6,2,8,0,10,10,2,6],NENHUM=[0,2,6,8,10,0,2,6,8];

test('a festa tem o tamanho do que voltou sobre o que foi pago',()=>{
 assert.deepEqual([0,20,49,50,99,100,299,300,999,1000,9000].map(g=>nivel(g,100)),['nada','minima','minima','parte','parte','normal','normal','maior','maior','maxima','maxima']);
 for(const ruim of [NaN,-5,undefined])assert.equal(nivel(ruim,100),'nada');
 assert.equal(nivel(50,0),'nada');
});
test('no giro comum todo prêmio cobre a aposta; devolver parte acontece no Garantido, que custa cinco',async()=>{
 const conta=async sure=>{const n={};const m=createPreview(veterano(),dado(5));for(let i=0;i<150;i++){let r;try{r=await m.run({action:'spin',requestId:randomUUID(),game:'circus',bet:10,...(sure?{sure:true}:{}),freeSpinId:m.state().cloverFreeSpinId});}catch{break;}
  const pago=r.balanceBefore-r.balanceDebited;if(pago>0){const k=nivel(r.outcome.winUnits/100,pago);n[k]=(n[k]||0)+1;}}return n;};
 const comum=await conta(false),garantido=await conta(true);
 assert.equal((comum.parte||0)+(comum.minima||0),0);assert.ok(comum.normal>10);
 assert.ok(garantido.parte>20,JSON.stringify(garantido));
});
test('o suspense depende só das duas primeiras fitas: a última pode ser qualquer uma',()=>{
 for(const base of [DOIS,UM,NENHUM])for(let a=0;a<15;a++)for(let b=0;b<15;b++){
  const g=base.slice();g[2]=a;g[5]=b;g[8]=(a+b)%15;
  const x=nova(),y=nova();for(let i=0;i<VOLTA;i++){x.s.gira(NENHUM);y.s.gira(NENHUM);}
  assert.equal(!!x.s.gira(g),!!y.s.gira(base));
 }
 const {s}=nova();for(let i=0;i<VOLTA;i++)s.gira(NENHUM);
 assert.ok(s.gira(DOIS));assert.equal(s.gira(UM),null);assert.equal(s.gira(NENHUM),null);
 assert.equal(pares([11,11,0,2,6,8,10,0,2]).length,0,'esmeralda não é par');
});
test('na volta ao jogo, um par já basta por dois giros; depois, só dois pares',()=>{
 const x=nova();assert.ok(x.s.gira(UM));assert.ok(x.s.gira(UM));assert.equal(x.s.gira(UM),null);
 assert.equal(x.s.volta(30e3),false);assert.equal(x.s.gira(UM),null);
 assert.equal(x.s.volta(61e3),true);assert.ok(x.s.gira(UM));assert.ok(x.s.gira(UM));assert.equal(x.s.gira(UM),null);
 x.s.acaba({});x.t+=181e3;assert.ok(x.s.gira(UM));
});
test('os quatro jeitos passam antes de algum repetir, nunca dois iguais seguidos, com 300 a 500 ms',()=>{
 const {s}=nova(),lista=[],ms=new Set();
 for(let i=0;i<200;i++){const c=s.gira(DOIS);lista.push(c.estilo);ms.add(c.extra);assert.ok(c.extra>=300&&c.extra<=500);}
 for(let i=0;i<200;i+=4)assert.deepEqual(lista.slice(i,i+4).sort(),ESTILOS.slice().sort());
 for(let i=1;i<200;i++)assert.notEqual(lista[i],lista[i-1]);
 assert.ok(ms.size>40);
});
test('o King muda aos poucos com a sequência',()=>{
 assert.deepEqual([1,2,3,4,9].map(n=>humor('nada',false,n,0)),['sad','espera','espera','torce','torce']);
 assert.deepEqual([1,2,3].map(n=>humor('normal',false,0,n)),['happy','happy','cheer']);
 assert.equal(humor('maxima',false,0,1),'dance');assert.equal(humor('parte',false,0,0),'pisca');assert.equal(humor('nada',true,0,0),'happy');
 const x=nova(),forcas=[];for(let i=0;i<12;i++){x.s.gira(NENHUM);x.t+=3000;forcas.push(x.s.acaba({}).forca);x.t+=5000;}
 for(let i=1;i<12;i++)assert.ok(forcas[i]>=forcas[i-1]&&forcas[i]-forcas[i-1]<=.08,'salto de força');
 assert.ok(forcas[11]>1.2&&forcas[11]<1.5);
});
test('o embalo sobe com prêmio e giros seguidos, desce devagar e volta salvo',()=>{
 let salvo;const x=nova({guarda:v=>{salvo=v;}});const joga=(ganho)=>{x.s.gira(NENHUM);x.t+=3000;x.s.acaba({ganho,custo:10});x.t+=1500;};
 joga(10);const um=x.s.calor();assert.ok(um>0);joga(100);assert.ok(x.s.calor()>um+.3);
 x.s.poe(1);assert.equal(x.s.degrau(),3);joga(0);assert.ok(x.s.calor()>.88&&x.s.degrau()===3,'um giro ruim não apaga');
 x.t+=60e3;assert.ok(x.s.calor()>.85,'um minuto parado quase não muda');x.t+=20*60e3;assert.ok(Math.abs(x.s.calor()-.43)<.03);
 x.s.poe(.8);const outro=criaSessao({agora:()=>x.t+20*60e3,salvo});assert.ok(Math.abs(outro.calor()-.4)<.001);
 // Relógio do aparelho atrasado: não esquenta nem quebra.
 assert.ok(criaSessao({agora:()=>x.t-1e9,salvo}).calor()<=.8);
 // Na divisa ele não fica trocando de degrau.
 x.s.poe(DEGRAUS[1]+.01);assert.equal(x.s.degrau(),2);joga(0);assert.equal(x.s.degrau(),2);
});
test('o ritmo rápido tem os tempos de sempre e é o padrão; nenhum ritmo muda o resultado',async()=>{
 const {s}=nova();assert.equal(s.nomeRitmo(),'rapido');
 assert.deepEqual([RITMOS.rapido.giro,RITMOS.rapido.v,RITMOS.rapido.A,RITMOS.rapido.primeira,RITMOS.rapido.passo,RITMOS.rapido.vao,RITMOS.rapido.minimo,RITMOS.rapido.cena],[.6,1.35,115,1190,305,600,0,.58]);
 const ordem=['calmo','normal','rapido'].map(n=>RITMOS[n]);for(const k of ['giro','primeira','vao','minimo','cena'])assert.ok(ordem[0][k]>ordem[1][k]&&ordem[1][k]>ordem[2][k],k);
 const x=nova();x.s.troca('calmo');x.s.acaba({});assert.equal(x.s.falta(),RITMOS.calmo.minimo);x.t+=5000;assert.equal(x.s.falta(),0);x.s.troca('turbo-mil');assert.equal(x.s.nomeRitmo(),'calmo');
});
test('a apresentação não alcança o sorteio, a carteira nem o acaso do jogo',()=>{
 for(const f of ['sessao.mjs','festa.mjs']){
  const t=readFileSync('prototypes/circus-preview/'+f,'utf8');
  assert.doesNotMatch(t,/director|engine\.cjs|round\.mjs|model\.mjs|cloud\.(spin|bonus|recharge|previewBalance)|balanceUnits/,f);
 }
 for(const f of ['director.mjs','round.mjs','model.mjs','cascade.mjs','browser-wallet.mjs'])assert.doesNotMatch(readFileSync('prototypes/circus-preview/'+f,'utf8'),/sessao\.mjs|festa\.mjs|KingRicoRitmo/,f);
});
