// Contexto da sessão no teste da roleta: festa, suspense, humor do King, embalo e ritmo. Tudo é apresentação.
import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {randomUUID} from 'node:crypto';
import {criaSessao,nivel,humor,vigor,pares,ESTILOS,PARCIAIS,RITMOS,DEGRAUS,ESPERA,CHEGADA,SUSPIROS,ACOLHE,FORCA_MAX} from '../prototypes/circus-preview/sessao.mjs';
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
 // Nos três momentos: logo depois de um suspense, com a espera cumprida e recém-chegado.
 const momentos=[y=>y.s.poe(0),y=>{y.s.poe(0);for(let i=0;i<ESPERA;i++)y.s.gira(NENHUM);},()=>{}];
 for(const base of [DOIS,UM,NENHUM])for(const momento of momentos)for(let a=0;a<15;a++)for(let b=0;b<15;b++){
  const g=base.slice();g[2]=a;g[5]=b;g[8]=(a+b)%15;
  const x=nova(),y=nova();momento(x);momento(y);
  assert.equal(!!x.s.gira(g),!!y.s.gira(base));
 }
 const {s}=nova();s.poe(0);
 assert.ok(s.gira(DOIS));assert.equal(s.gira(UM),null);assert.equal(s.gira(NENHUM),null);
 assert.equal(pares([11,11,0,2,6,8,10,0,2]).length,0,'esmeralda não é par');
});
test('nos quatro primeiros giros depois de voltar um par já liga o suspense, perto da duração máxima; depois ele espera dois giros',()=>{
 const joga=(x,g)=>{const c=x.s.gira(g);x.t+=3000;x.s.acaba({});x.t+=1500;return c;},chega=x=>{for(let i=0;i<CHEGADA;i++){const c=joga(x,UM);assert.ok(c,'giro '+(i+1));assert.ok(c.extra>=420&&c.extra<=500);}};
 const x=nova();assert.equal(CHEGADA,4);chega(x);
 assert.deepEqual(Array.from({length:7},()=>!!joga(x,UM)),[false,false,true,false,false,true,false]);
 assert.equal(x.s.volta(30e3),false);assert.equal(!!joga(x,NENHUM),false);
 assert.equal(x.s.volta(61e3),true);chega(x);
 x.t+=181e3;chega(x);
});
test('no jogo de verdade, perto de 35% dos giros sem prêmio têm suspense, espalhados',async()=>{
 const m=createPreview(veterano(),dado(11)),x=nova();x.s.poe(0);let secos=0,com=0,todos=0,longe=0,maior=0;
 for(let i=0;i<1400;i++){
  let r;try{r=await m.run({action:'spin',requestId:randomUUID(),game:'circus',bet:10,freeSpinId:m.state().cloverFreeSpinId});}catch{break;}
  const o=r.outcome,c=x.s.gira(o.grid),ganho=(o.winUnits||0)/100;x.t+=3000;x.s.acaba({ganho,custo:10});x.t+=1500;todos++;
  longe=c?0:longe+1;maior=Math.max(maior,longe);if(!ganho){secos++;if(c)com++;}
 }
 assert.ok(todos>1000,'giros '+todos);const parte=com/secos;
 assert.ok(parte>.31&&parte<.40,`suspense em ${(parte*100).toFixed(1)}% dos ${secos} giros sem prêmio`);
 assert.ok(maior<=9,'ficou '+maior+' giros sem suspense');
});
test('o jeito do suspense nunca repete em seguida, nenhum some, e os dez últimos giros pesam na escolha; 300 a 500 ms',()=>{
 const conta=ganho=>{
  const x=nova(),lista=[],ms=new Set();
  for(let i=0;i<600;i++){const c=x.s.gira(DOIS);lista.push(c.estilo);ms.add(c.extra);assert.ok(c.extra>=300&&c.extra<=500);x.t+=3000;x.s.acaba({ganho:ganho(i),custo:10});x.t+=1500;}
  for(let i=1;i<600;i++)assert.notEqual(lista[i],lista[i-1]);
  for(let i=0;i+8<=600;i++)assert.equal(new Set(lista.slice(i,i+8)).size,4,'algum jeito sumiu por mais de sete suspenses');
  assert.ok(ms.size>40);
  return lista.filter(e=>e==='lupa'||e==='pulsa').length/600;
 };
 const seco=conta(()=>0),bom=conta(i=>i%2?10:0);
 assert.ok(seco>.54&&bom<.46,`seco ${seco} bom ${bom}`);
});
test('quando volta só parte, o King nunca responde igual duas vezes seguidas, e só com as três respostas calmas',()=>{
 for(const ganho of [()=>6,i=>i%2?6:10,i=>i%3?0:6]){
  const x=nova();let antes='',vistos=new Set();
  for(let i=0;i<120;i++){x.s.gira(NENHUM);x.t+=3000;const g=ganho(i),r=x.s.acaba({ganho:g,custo:10});x.t+=1500;if(g!==6)continue;assert.ok(PARCIAIS[r.humor],r.humor);assert.notEqual(r.humor,antes);antes=r.humor;vistos.add(r.humor);}
  assert.equal(vistos.size,3);
 }
});
test('giro sem prêmio: o King tem mais de um jeito de reagir, nunca repete em seguida, e quem ganhou continua recebendo a festa',()=>{
 const x=nova();x.s.poe(0);let antes='';const vistos={};
 for(let i=0;i<300;i++){x.s.gira(NENHUM);x.t+=3000;const g=i%4===3?10:0,r=x.s.acaba({ganho:g,custo:10});x.t+=1500;
  if(g){assert.ok(['happy','cheer'].includes(r.humor));continue;}
  assert.ok([...SUSPIROS.sad,...SUSPIROS.espera].includes(r.humor),r.humor);assert.notEqual(r.humor,antes);antes=r.humor;vistos[r.humor]=(vistos[r.humor]||0)+1;}
 assert.deepEqual(Object.keys(vistos).sort(),['anima','espera','nega','ombro','sad']);
 assert.ok(vistos.sad<300*.14,`suspiro em ${vistos.sad} de 300`);
});
test('quem chega é bem recebido por quatro giros: sem suspiro, embalo mais rápido e quase sem cair',()=>{
 const x=nova(),velho=nova();velho.s.poe(0);
 assert.equal(x.s.chegando(),true);assert.equal(velho.s.chegando(),false);
 const joga=(y,ganho)=>{y.s.gira(NENHUM);y.t+=3000;const r=y.s.acaba({ganho,custo:10});y.t+=1500;return r;};
 const humores=[0,10,0,10].map(g=>[joga(x,g).humor,joga(velho,g).humor]);
 assert.deepEqual(humores.map(h=>h[0]),['anima','cheer','pisca','cheer']);
 assert.deepEqual(ACOLHE.filter(h=>SUSPIROS.sad.includes(h)),[],'nenhum suspiro para quem chega');
 for(const i of [0,2])assert.ok(SUSPIROS.sad.includes(humores[i][1]),humores[i][1]);
 for(const i of [1,3])assert.equal(humores[i][1],'happy');
 assert.ok(x.s.calor()>velho.s.calor()*1.5);assert.equal(x.s.chegando(),false);assert.equal(CHEGADA,4);
 assert.ok(SUSPIROS.sad.includes(joga(x,0).humor),'no quinto giro tudo volta ao normal');
 x.s.volta(61e3);assert.equal(x.s.chegando(),true);
});
test('o embalo só aumenta a festa: frio é a de sempre, e a força do King tem teto',()=>{
 assert.equal(vigor(0),0);assert.equal(vigor(.2),0);assert.ok(Math.abs(vigor(.5)-.5)<1e-9);assert.equal(vigor(1),1);
 assert.equal(humor('normal',false,0,1,{v:0}),'happy');assert.equal(humor('normal',false,0,1,{v:1}),'cheer');assert.equal(humor('maior',false,0,1,{v:0}),'cheer');assert.equal(humor('maior',false,0,1,{v:1}),'dance');
 const frio=nova(),quente=nova();frio.s.poe(0);quente.s.poe(1);
 const f=[frio,quente].map(y=>{y.s.gira(NENHUM);y.t+=3000;return y.s.acaba({ganho:10,custo:10}).forca;});
 assert.equal(f[0],1);assert.ok(f[1]>1.5,'no topo o King pula bem mais alto: '+f[1]);
 for(let i=0;i<40;i++){quente.s.gira(NENHUM);quente.t+=500;assert.ok(quente.s.acaba({ganho:100,custo:10}).forca<=FORCA_MAX);quente.t+=500;}
});
test('o King muda aos poucos com a sequência',()=>{
 assert.deepEqual([1,2,3,4,9].map(n=>humor('nada',false,n,0)),['sad','espera','espera','torce','olha']);
 assert.deepEqual([1,2,3].map(n=>humor('normal',false,0,n)),['happy','happy','cheer']);
 assert.equal(humor('maxima',false,0,1),'dance');assert.equal(humor('parte',false,0,0),'pisca');assert.equal(humor('nada',true,0,0),'happy');
 const x=nova(),forcas=[];x.s.poe(0);for(let i=0;i<12;i++){x.s.gira(NENHUM);x.t+=3000;forcas.push(x.s.acaba({}).forca);x.t+=5000;}
 for(let i=1;i<12;i++)assert.ok(forcas[i]>=forcas[i-1]&&forcas[i]-forcas[i-1]<=.08,'salto de força');
 assert.ok(forcas[11]>1.2&&forcas[11]<1.5);
});
test('o embalo sobe com prêmio e giros seguidos, desce devagar e volta salvo',()=>{
 let salvo;const x=nova({guarda:v=>{salvo=v;}});x.s.poe(0);const joga=(ganho)=>{x.s.gira(NENHUM);x.t+=3000;x.s.acaba({ganho,custo:10});x.t+=1500;};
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
