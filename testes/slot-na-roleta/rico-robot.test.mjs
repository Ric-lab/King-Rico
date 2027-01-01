// Rico Robot: sabe tudo o que o jogo pede, não sai do quadro, e a cor do cristal só muda depois que o resultado está na tela. O que depende de tela está em conferir.cjs.
import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {criaRico,CARAS,CORES,ATRASO,VISTA} from '../prototypes/circus-preview/rico-robot.mjs';import dados from '../prototypes/circus-preview/rico-pecas.mjs';import {LUZ} from '../prototypes/circus-preview/rico-luz.mjs';
const le=f=>readFile(new URL('../'+f,import.meta.url));
let pontos=[];const gl=new Proxy({},{get:(_,k)=>/^[A-Z_0-9]+$/.test(String(k))?1:k==='bufferSubData'?(a,b,v)=>{if(v.some(q=>Math.abs(q)>2))pontos.push(v.slice());}:k==='isContextLost'?()=>false:()=>1});
const papel=new Proxy({},{get:()=>()=>{},set:()=>true});globalThis.document={createElement:()=>({getContext:()=>papel})};
const novo=o=>criaRico({width:10,height:9,getContext:()=>gl},{width:10,height:9,getContext:()=>gl},{dados,img:null,cristal:null},o),roda=(k,s)=>{for(let i=0;i<Math.round(s*60);i++){k.avanca(1/60);k.desenha();}};
const FAT=44,COL=14,meio=(v,f)=>{const i=Math.round(f*FAT)*(COL+1)*2+COL;return [v[i],v[i+1]];}; // o meio do braço: 0 é o ombro, 1 é a mão
const HUMORES=['root','happy','wave','tap','sad','surprise','cheer','dance','espera','torce','pisca','assente','olha','ombro','nega','anima','quase','unha'];

test('todo humor do jogo tem pose, e nenhum braço sai do quadro nem perde a conta',async()=>{
 const t=String(await le('KingRico.dc.html')),pede=new Set([...t.matchAll(/\bm === '(\w+)'/g)].map(x=>x[1]));pede.delete('idle');for(const n of pede)assert.ok(HUMORES.includes(n),n);
 const fonte=String(await le('prototypes/circus-preview/rico-robot.mjs'));for(const n of HUMORES)assert.ok(fonte.includes(`'${n}'`),n);
 const [x,y,w]=VISTA.frente;for(const n of HUMORES){const k=novo();roda(k,.3);pontos=[];k.play(n);roda(k,2.6);for(const v of pontos)for(let i=0;i<v.length;i+=2){assert.ok(Number.isFinite(v[i]+v[i+1]),n);assert.ok(v[i]>x-60&&v[i]<x+w+60&&v[i+1]>y-60,`${n} sai em ${v[i].toFixed()},${v[i+1].toFixed()}`);}}
});
test('parado, cada braço é a pintura como ela é',()=>{
 const k=novo();roda(k,.2);const [a]=pontos.slice(-2),P=dados.braco;let perto=1e9;for(let i=COL;i<a.length;i+=2*COL+2)perto=Math.min(perto,Math.hypot(a[i]-P.at(-1)[0],a[i+1]-P.at(-1)[1]));assert.ok(perto<1,perto);
});
test('com as mãos no alto quem dobra é o cotovelo: o ombro fica no lugar e a mão sobe',()=>{
 for(const h of ['happy','cheer','dance','tap','torce','wave','quase','root']){const k=novo();roda(k,.3);const a=pontos.at(-1);k.play(h);pontos=[];roda(k,h==='wave'?.7:h==='root'?1.2:.8);
  let sobe=0;for(let n=1;n<pontos.length;n+=2){const v=pontos[n],ombro=[0,.2,.38].map(f=>{const p=meio(v,f),q=meio(a,f);return Math.hypot(p[0]-q[0],p[1]-q[1]);});assert.ok(Math.max(...ombro)<30,`${h}: ombro andou ${Math.max(...ombro).toFixed()}`);sobe=Math.max(sobe,meio(a,1)[1]-meio(v,1)[1]);}
  assert.ok(sobe>300,`${h}: a mão subiu ${sobe.toFixed()}`);}
});
test('a cor espera o resultado aparecer, e o suspense não mexe nela',()=>{
 const k=novo();roda(k,.5);k.play('root');roda(k,1);assert.equal(k.cor,'rosa');k.suspense(false,900);roda(k,.6);assert.equal(k.cor,'rosa');k.suspense(true,900);roda(k,.6);assert.equal(k.cor,'rosa');
 k.pinta('dourado');roda(k,ATRASO/1e3-.05);assert.equal(k.cor,'rosa');roda(k,.1);assert.equal(k.cor,'dourado');
 k.play('root');roda(k,.1);assert.equal(k.cor,'rosa');k.play('surprise');roda(k,.1);assert.equal(k.cor,'rosa');roda(k,.3);assert.equal(k.cor,'vermelho');k.play('idle');roda(k,.6);assert.equal(k.cor,'rosa');
 // Em celular lento, com cinco quadros por segundo, a espera é a mesma.
 k.pinta('verde');k.avanca(.2);assert.equal(k.cor,'rosa');k.avanca(.2);assert.equal(k.cor,'verde');
 for(const c of ['rosa','dourado','verde','azul','vermelho','branco'])assert.equal(CORES[c].length,4,c);
});
test('o normal tem olho redondo e boca longe dele; óculos só nas caras de malandro; nariz, nenhuma tem',()=>{
 const n=CARAS.normal;assert.deepEqual([n.E,n.D,n.r,n.o],[[0,0],[0,0],[0,0],0]);assert.ok(n.b[1]-(-14+40)>=34,'boca a '+(n.b[1]-26)+' do olho');
 assert.deepEqual(Object.keys(CARAS).filter(c=>CARAS[c].o),['oculos','festa']);for(const c of Object.values(CARAS))assert.ok(!('nariz' in c));
});
test('no giro ele empurra a roda e só depois levanta os braços; a comemoração não é cortada no meio',()=>{
 const k=novo();roda(k,.4);k.play('root');pontos=[];roda(k,.35);const mao=v=>v[v.length-COL-1],baixo=mao(pontos.at(-2));roda(k,.6);const alto=mao(pontos.at(-2));assert.ok(baixo>700,'mão no aro: '+baixo.toFixed());assert.ok(alto<560,'mão no alto: '+alto.toFixed());
 k.play('cheer');roda(k,.3);k.play('idle');assert.equal(k.humor,'cheer');roda(k,1.4);assert.equal(k.humor,'idle');k.play('cheer');roda(k,.2);k.play('root');assert.equal(k.humor,'root');
});
test('com menos movimento no aparelho ele só muda de cara e de cor',()=>{
 const k=novo({calmo:true});pontos=[];k.play('root');roda(k,1);const a=pontos[0],b=pontos.at(-2);assert.ok(a.every((v,i)=>Math.abs(v-b[i])<.01));
});
test('todo lugar do jogo tem a luz dele, em todas as horas que ele mostra, e nenhuma deixa o boneco no escuro nem estourado',async()=>{
 const lugares=[...String(await le('prototypes/circus-preview/places.mjs')).matchAll(/\{id:'([\w-]+)'/g)].map(m=>m[1]);assert.equal(lugares.length,15);assert.deepEqual(Object.keys(LUZ).sort(),[...lugares].sort());
 for(const id of lugares)for(const h of ['sol',...(['egypt','paris','new-york','london'].includes(id)?['noon','dusk','night','dawn']:[]),...(['paris','new-york','london'].includes(id)?['storm']:[])])assert.ok(LUZ[id][h],id+' '+h);
 for(const [id,horas] of Object.entries(LUZ))for(const [h,l] of Object.entries(horas)){const d=Math.max(0,(l.dir[2]+.22)/1.22),frente=[0,1,2].map(i=>(l.ceu[i]+l.chao[i])/2+l.luz[i]*d*1.22),claro=frente.reduce((a,b)=>a+b)/3;assert.ok(claro>.4&&claro<1.25,`${id} ${h}: ${claro.toFixed(2)}`);assert.ok(Math.abs(Math.hypot(...l.dir)-1)<.01);}
 const soma=l=>l.luz[0]+l.ceu[0];for(const id of ['egypt','paris','new-york','london'])assert.ok(soma(LUZ[id].noon)>1.25*soma(LUZ[id].night),id);
});
test('as peças são leves e têm o tamanho que ele espera',async()=>{
 const b=await le('assets/scenes/roda-rico-robot.webp');assert.equal(String(b.subarray(12,16)),'VP8X');assert.deepEqual([b.readUIntLE(24,3)+1,b.readUIntLE(27,3)+1],dados.folha);assert.ok(b.length<90_000,b.length+' bytes');
});
