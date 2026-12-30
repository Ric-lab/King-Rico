// King animado: sabe fazer tudo o que o jogo pede ao King, cabe no lugar dele e volta sempre ao parado. O que depende de tela (troca pela aba Escolhas, canvas no lugar) está em conferir.cjs.
import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {criaKing,REACOES,VISTA} from '../prototypes/circus-preview/king-camadas.mjs';import dados from '../prototypes/circus-preview/king-pecas.mjs';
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
