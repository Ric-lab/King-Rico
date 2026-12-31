// King animado: sabe fazer tudo o que o jogo pede ao King, cabe no lugar dele e volta sempre ao parado. O que depende de tela (troca pela aba Escolhas, canvas no lugar) está em conferir.cjs.
import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {criaKing,REACOES,VISTA} from '../prototypes/circus-preview/king-camadas.mjs';import dados from '../prototypes/circus-preview/king-pecas.mjs';import {reacao} from '../prototypes/circus-preview/king-animado.mjs';
const le=f=>readFile(new URL('../'+f,import.meta.url));
let pontos;const gl=new Proxy({},{get:(_,k)=>/^[A-Z_0-9]+$/.test(String(k))?1:k==='bufferSubData'?(a,b,v)=>{pontos=v;}:()=>1});
const novo=()=>criaKing({width:10,height:11,getContext:()=>gl,addEventListener(){}},{dados,img:null},{semente:7}),roda=(k,s)=>{for(let i=0;i<s*30;i++){k.avanca(1/30);k.desenha();}};

test('toda reação que o jogo pede ao King de antes existe no animado',async()=>{
 const t=String(await le('KingRico.dc.html')),nomes=new Set([...t.matchAll(/\bm === '(\w+)'/g),...t.match(/const MOODS = .*/)[0].matchAll(/\['(\w+)',/g)].map(x=>x[1]));
 for(const n of ['happy','cheer','dance','sad','surprise','wave','torce','ombro','nega','anima','pisca','olha'])assert.ok(nomes.has(n),n+' sumiu da lista do jogo');
 for(const n of nomes)if(n!=='idle'){const k=novo();k.play(n);assert.notEqual(k.humor,'idle',n);}
});
// Para baixo não importa: ali é a roda que cobre.
test('as que têm fim voltam sozinhas ao parado, e nenhuma sai do enquadramento nem perde a conta',()=>{
 const [x,y,l]=VISTA;
 for(const n of Object.keys(REACOES)){
  const k=novo();k.play(n);for(let i=0;i<150;i++){k.avanca(1/30);k.desenha();
   for(let j=0;j<pontos.length;j+=3){if(!(pontos[j+2]>.02))continue;const px=pontos[j],py=pontos[j+1];assert.ok(Number.isFinite(px+py),n);assert.ok(px>x-1&&px<x+l+1&&py>y-1,`${n} sai da vista em ${px.toFixed()},${py.toFixed()}`);}}
  if(isFinite(REACOES[n].dur)){roda(k,1);assert.equal(k.humor,'idle',n);}
 }
});
test('a folha de peças tem o tamanho que o King espera',async()=>{
 const b=await le('assets/scenes/roda-king.webp');assert.equal(String(b.subarray(12,16)),'VP8X');
 assert.deepEqual([b.readUIntLE(24,3)+1,b.readUIntLE(27,3)+1],[dados.largura,dados.altura]);assert.ok(b.length<200_000,b.length+' bytes');
});
test('voltar ao parado espera a reação acabar; a unha se corta, e a pressa dura uma reação só',()=>{
 const k=novo();k.play('happy');roda(k,.2);k.play('idle');assert.equal(k.humor,'happy');k.play('idle',true);assert.equal(k.humor,'idle');
 k.play('unha');k.pressa=1.6;roda(k,.5);k.play('happy');let q=0;while(k.humor==='happy'&&q++<300)k.avanca(1/30);assert.ok(Math.abs(q/30-REACOES.happy.dur)<.1,q/30+' s');
});
// Dono, 31/12: "as vezes fica meio vesgo e a piscada com 1 olho só é mt estranha".
test('em nenhuma reação ele fecha um olho só nem fica vesgo',()=>{
 for(const n of [...Object.keys(REACOES),'cena:amigo','cena:peso','cena:bracos','cena:coroa','cena:fareja','cena:abana','cena:suspira']){
  const k=novo();n.startsWith('cena:')?k.cena(n.slice(5)):k.play(n);
  for(let i=0;i<150;i++){k.avanca(1/30);const {pE,pD}=k.estado,[e,d]=k.iris;assert.ok(Math.abs(pE-pD)<.02,`${n} fecha um olho só aos ${(i/30).toFixed(1)} s`);assert.ok(Math.abs(e-d)<5,`${n}: um olho vai para um lado e o outro não`);if(Math.max(Math.abs(k.estado.ox),Math.abs(k.estado.oy))>.7)assert.ok(Math.abs(e-d)<1.6,`${n} vesgo aos ${(i/30).toFixed(1)} s`);}
 }
});
test('cada momento tem a reação dele, uma vez só por giro',()=>{
 const joia={nome:'item'},outra={nome:'item'};
 assert.equal(reacao('happy',joia,null),'punho');assert.equal(reacao('happy',joia,joia),'');assert.equal(reacao('cheer',outra,joia),'punho');
 assert.equal(reacao('cheer',{nome:'sequencia'},joia),'plateia');assert.equal(reacao('dance',{nome:'maxima'},null),'danca');
 assert.equal(reacao('dance',null,joia),'dance');assert.equal(reacao('sad',joia,null),'sad');assert.equal(reacao('idle',joia,joia),'idle');
 for(const n of ['punho','plateia','danca','esconde','boceja','unha','quase'])assert.ok(REACOES[n],n);
});
// Dono, 30/12: "Sim faz animações boas". Ele some atrás da roda e espia por cima dela; quem joga tem de ver os dois olhos inteiros, e a coroa o tempo todo.
test('ele se esconde atrás da roda e espia com os dois olhos inteiros acima dela',()=>{
 const ARO=398,k=novo();let agora=0;k.play('esconde');
 const em=t=>{while(agora<t-1e-6){k.avanca(1/60);agora+=1/60;}k.forma();const y=Array.from({length:k.conta('branco')},(_,i)=>k.onde('branco',i)[1]);return {alto:Math.min(...y),baixo:Math.max(...y),coroa:k.ponto('coroa',321,103)[1],fecha:k.estado.pE};};
 const some=em(.46),espia=em(1.15),alto=em(2.2);
 assert.ok(some.alto>ARO-12&&some.fecha>.9&&some.coroa<ARO-20,`some: ${JSON.stringify(some)}`);
 assert.ok(espia.baixo<ARO+4&&espia.fecha<.1,`espia: ${JSON.stringify(espia)}`);assert.ok(alto.baixo<ARO-20,`espia mais alto: ${JSON.stringify(alto)}`);
 // o prêmio chega com ele escondido: volta para cima e festeja
 const f=novo();f.play('esconde');for(let i=0;i<27;i++)f.avanca(1/60);f.play('happy');for(let i=0;i<24;i++)f.avanca(1/60);assert.ok(Math.abs(f.estado.desce)<25,'volta em 0,4 s: '+f.estado.desce.toFixed());
});
