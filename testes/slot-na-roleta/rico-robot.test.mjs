// Rico Robot: sabe tudo o que o jogo pede, não sai do quadro, e a cor do cristal só muda depois que o resultado está na tela. O que depende de tela está em conferir.cjs.
import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
import {criaRico,CARAS,CORES,ATRASO,VISTA} from '../prototypes/circus-preview/rico-robot.mjs';import dados from '../prototypes/circus-preview/rico-pecas.mjs';import {LUZ} from '../prototypes/circus-preview/rico-luz.mjs';
import {FOLGA,MAOS,maos,ate,puxou,larga,solta,percurso,freada,freando} from '../prototypes/circus-preview/vaivem.mjs';import {POCKETS,nearest} from '../prototypes/circus-preview/royal-wheel.mjs';
const le=f=>readFile(new URL('../'+f,import.meta.url));
let pontos=[];const gl=new Proxy({},{get:(_,k)=>/^[A-Z_0-9]+$/.test(String(k))?1:k==='bufferSubData'?(a,b,v)=>{if(v.some(q=>Math.abs(q)>2))pontos.push(v.slice());}:k==='isContextLost'?()=>false:()=>1});
const papel=new Proxy({},{get:()=>()=>{},set:()=>true});globalThis.document={createElement:()=>({getContext:()=>papel})};
const novo=o=>criaRico({width:10,height:9,getContext:()=>gl},{width:10,height:9,getContext:()=>gl},{dados,img:null,cristal:null},o),roda=(k,s)=>{for(let i=0;i<Math.round(s*60);i++){k.avanca(1/60);k.desenha();}};
const FAT=44,COL=14,meio=(v,f)=>{const i=Math.round(f*FAT)*(COL+1)*2+COL;return [v[i],v[i+1]];}; // o meio do braço: 0 é o ombro, 1 é a mão
const HUMORES=['root','happy','wave','tap','sad','surprise','cheer','dance','espera','torce','pisca','assente','olha','ombro','nega','anima','quase','unha'];

test('todo humor do jogo tem pose, e nenhum braço sai do quadro nem perde a conta',async()=>{
 const t=String(await le('KingRico.dc.html')),pede=new Set([...t.matchAll(/\bm === '(\w+)'/g)].map(x=>x[1]));pede.delete('idle');for(const n of pede)assert.ok(HUMORES.includes(n),n);
 const fonte=String(await le('prototypes/circus-preview/rico-robot.mjs'));for(const n of HUMORES)assert.ok(fonte.includes(`'${n}'`),n);
 // Com o corpo inclinado e tudo: o que sai do quadro aparece cortado reto na tela. A última coluna de cada lado é transparente.
 let fundo=0;const [x,y,w,h]=VISTA.frente,cabe=(k,s,n)=>{for(let q=0;q<s*60;q++){k.avanca(1/60);pontos=[];k.desenha();const m=k.corpo;for(const v of pontos)for(let i=0;i<v.length;i+=2){const c=i/2%(COL+1);if(c<1||c>=COL)continue;const a=m[0]*v[i]+m[3]*v[i+1]+m[6],b=m[1]*v[i]+m[4]*v[i+1]+m[7];assert.ok(Number.isFinite(a+b),n);fundo=Math.max(fundo,b);assert.ok(a>x&&a<x+w&&b>y&&b<y+h,`${n} sai em ${a.toFixed()},${b.toFixed()}`);}}};
 for(const n of HUMORES){const k=novo();roda(k,.3);k.play(n);cabe(k,2.6,n);}
 for(const pronta of [false,true]){const k=novo();roda(k,.3);k.empurra();cabe(k,pronta?.02:.4,'puxa');puxou(pronta?0:k.torta);larga(true,0);k.play('root');k.larga();cabe(k,1.4,'arremesso');}
});
test('parado, cada braço é a pintura como ela é',()=>{
 const k=novo();roda(k,.2);const [a]=pontos.slice(-2),P=dados.braco;let perto=1e9;for(let i=COL;i<a.length;i+=2*COL+2)perto=Math.min(perto,Math.hypot(a[i]-P.at(-1)[0],a[i+1]-P.at(-1)[1]));assert.ok(perto<1,perto);
});
test('com as mãos no alto quem mexe é a mão: o braço fica como no desenho',()=>{
 for(const h of ['happy','cheer','dance','tap','torce','wave','quase','root']){const k=novo();roda(k,.3);const a=pontos.at(-1);k.play(h);pontos=[];roda(k,h==='wave'?.7:.8);
  let sobe=0;for(let n=1;n<pontos.length;n+=2){const v=pontos[n],braco=[0,.2,.38,.55].map(f=>{const p=meio(v,f),q=meio(a,f);return Math.hypot(p[0]-q[0],p[1]-q[1]);});assert.ok(Math.max(...braco)<(h==='cheer'?110:75),`${h}: braço andou ${Math.max(...braco).toFixed()}`);sobe=Math.max(sobe,meio(a,1)[1]-meio(v,1)[1]);}
  assert.ok(sobe>220,`${h}: a mão subiu ${sobe.toFixed()}`);}
});
test('a cor espera o resultado aparecer, e o suspense não mexe nela',()=>{
 const k=novo();roda(k,.5);k.play('root');roda(k,1);assert.equal(k.cor,'rosa');k.suspense(false,900);roda(k,.6);assert.equal(k.cor,'rosa');k.suspense(true,900);roda(k,.6);assert.equal(k.cor,'rosa');
 k.pinta('dourado');roda(k,ATRASO/1e3-.05);assert.equal(k.cor,'rosa');roda(k,.1);assert.equal(k.cor,'dourado');
 k.play('root');roda(k,.1);assert.equal(k.cor,'rosa');k.play('surprise');roda(k,.1);assert.equal(k.cor,'rosa');roda(k,.3);assert.equal(k.cor,'vermelho');k.play('idle');roda(k,.6);assert.equal(k.cor,'rosa');
 // Aviso no meio de um quadro comprido: a espera conta do aviso.
 {const l=novo();roda(l,.5);l.passou=()=>90;l.pinta('verde');l.avanca(.09);l.passou=()=>0;roda(l,ATRASO/1e3-.04);assert.equal(l.cor,'rosa');roda(l,.08);assert.equal(l.cor,'verde');}
 // Em celular lento, com cinco quadros por segundo, a espera é a mesma.
 k.pinta('verde');k.avanca(.2);assert.equal(k.cor,'rosa');k.avanca(.2);assert.equal(k.cor,'verde');
 for(const c of ['rosa','dourado','verde','azul','vermelho','branco'])assert.equal(CORES[c].length,4,c);
});
test('o normal tem olho redondo e boca longe dele; óculos só nas caras de malandro; nariz, nenhuma tem',()=>{
 const n=CARAS.normal;assert.deepEqual([n.E,n.D,n.r,n.o],[[0,0],[0,0],[0,0],0]);assert.ok(n.b[1]-(-14+40)>=34,'boca a '+(n.b[1]-26)+' do olho');
 assert.deepEqual(Object.keys(CARAS).filter(c=>CARAS[c].o),['oculos','festa']);for(const c of Object.values(CARAS))assert.ok(!('nariz' in c));
});
// Onde a mão está em volta da roda, em graus a partir de onde ela pousa parada.
const RODA=[703.9,1756.6],volta=(k,v,a)=>{const g=p=>Math.atan2(p[1]-RODA[1],p[0]-RODA[0])*180/Math.PI;return g(meio(v,1))-g(meio(a,1));};
test('SPIN: ele agarra o aro, puxa a roda para trás, segura até o jogo responder e arremessa sem a mão escorregar',()=>{
 const k=novo();roda(k,.4);const a=pontos.at(-2);k.empurra();assert.ok(k.segura);roda(k,.3);assert.ok(Math.abs(k.torta-MAOS.puxa)<.6,'puxou '+k.torta);roda(k,.9);assert.ok(k.segura,'solta antes da resposta');
 const antes=k.torta;puxou(k.torta);larga(true,0);assert.equal(ate(),MAOS.ms);k.play('root');k.larga();let n=0;while(k.segura&&n<60){n++;roda(k,1/60);if(k.segura)assert.ok(Math.abs(k.mao-(k.torta+maos(n*1e3/60)))<.01,'a mão e a roda andam juntas');}
 assert.ok(Math.abs(n/60*1e3-MAOS.ms)<20,'soltou em '+n+' quadros');assert.ok(k.mao>antes+20);roda(k,.3);assert.equal(k.torta,0);pontos=[];roda(k,.4);assert.ok(meio(pontos.at(-2),1)[1]<meio(a,1)[1]-200,'mãos no alto');
 // Sem resposta do jogo ele larga a roda onde ela estava.
 k.empurra();roda(k,3);assert.equal(k.segura,false);assert.equal(k.torta,0);
 // O jogo respondeu na mesma hora (automático): o puxão vai no caminho da própria roda, e a mão vai junto.
 puxou(0);larga(true,0);assert.equal(ate(),MAOS.ms+MAOS.recuo);k.larga(0);roda(k,MAOS.recuo/1e3);assert.equal(k.torta,0);assert.ok(k.mao<MAOS.puxa+1,'puxou '+k.mao);assert.ok(k.segura);roda(k,.25);assert.equal(k.segura,false);
 const c=novo({calmo:true});c.empurra();assert.equal(c.segura,false);c.larga();assert.equal(c.segura,false);
});
test('com a roda girando os braços ficam atrás dela, e só voltam para a frente com ela parada',()=>{
 const k=novo();roda(k,.5);assert.equal(k.atras,false);puxou(0);k.empurra();roda(k,.3);assert.equal(k.atras,false);assert.equal(k.passando,false);
 puxou(k.torta);larga(true,0);k.play('root');k.larga();k.girando=true;roda(k,.12);assert.equal(k.atras,false,'ainda empurrando');roda(k,.13);assert.equal(k.atras,true);
 for(const h of ['root','quase','surprise','idle']){k.play(h);roda(k,.8);assert.equal(k.atras,true,h+' com a roda girando');}
 k.play('happy');k.girando=false;roda(k,1);assert.equal(k.atras,true,'mãos no alto: não há por que trocar');k.play('idle');roda(k,.05);assert.ok(k.passando);roda(k,.2);assert.equal(k.atras,false);assert.equal(k.passando,false);
 // Giro seguinte com os braços ainda atrás: eles vêm para a frente agarrar o aro.
 k.larga();k.girando=true;roda(k,.6);assert.equal(k.atras,true);k.girando=false;k.empurra();roda(k,.12);assert.equal(k.atras,false);assert.equal(k.passando,false);
});
test('a roda sai das mãos sem tranco e para sempre no valor confirmado',()=>{
 for(const mao of [true,false,'pronta']){puxou(mao===true?MAOS.puxa:0);larga(!!mao,0);let p=percurso(0);assert.ok(Math.abs(p)<1e-9);for(let t=1;t<2600;t++){const q=percurso(t);assert.ok(Math.abs(q-p-(solta(t)+solta(t-1))/2)<.02,`${mao} ${t}`);p=q;}
  assert.ok(Math.max(...Array.from({length:500},(_,t)=>solta(t)))>2.05);assert.ok(solta(1000)<-1.9);
  for(const t of [5,120,189,200,260,420,700,1500])for(const x of [1,2,5,10]){let f=freada({angulo:percurso(t),v:solta(t)},t,m=>nearest(m,x,FOLGA)),q,u=t;do{u+=5;q=freando(f,u);}while(!q.parou&&u<t+4e3);assert.ok(q.parou);assert.equal(POCKETS[((Math.round(-q.angulo/30)%12)+12)%12],x);}}
});
test('a comemoração não é cortada no meio',()=>{
 const k=novo();k.play('cheer');roda(k,.3);k.play('idle');assert.equal(k.humor,'cheer');roda(k,1.4);assert.equal(k.humor,'idle');k.play('cheer');roda(k,.2);k.play('root');assert.equal(k.humor,'root');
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
