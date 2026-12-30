// Regras dos efeitos (LEIA-ME.md): cada efeito tem um motivo só, e o tamanho da festa segue o do prêmio.
import test from 'node:test';import assert from 'node:assert/strict';import {readFile} from 'node:fs/promises';
const P=new URL('../prototypes/circus-preview/',import.meta.url),le=f=>readFile(new URL(f,P),'utf8'),conta=(t,q)=>t.split(q).length-1;

test('papel picado uma vez em cada trinca e em SUPER, MEGA e MAX, e nada corre sem fim no risco da trinca',async()=>{
 const t=await le('royal-trio.mjs'),[trinca,explosao]=[t.slice(t.indexOf(' function ignite('),t.indexOf('async function explode(')),t.slice(t.indexOf('async function explode('))];
 assert.equal(conta(trinca,'confetti('),1);assert.equal(conta(explosao,'confetti('),3);assert.equal(conta(trinca,'iterations:Infinity'),0);
});
test('feixes de luz de 3 apostas para cima; fogos e chuva de moedas de 10 para cima; um clarão por acerto',async()=>{
 const t=await le('festa.mjs'),total=t.slice(t.indexOf(' function total('),t.indexOf(' function fecha(')),bloco=n=>{const i=total.indexOf(`if(n==='${n}'){`);return total.slice(i,total.indexOf('\n  }',i));};
 assert.equal(conta(total,'sunburst('),2);assert.equal(conta(total,'fest('),1);assert.equal(conta(total,'strike('),1);
 assert.equal(conta(bloco('maior'),'sunburst('),1);assert.equal(conta(bloco('maxima'),'sunburst('),1);assert.equal(conta(bloco('maxima'),'fest('),1);
 for(const sobra of ['lamps(','salva(','fogos(','tr-ceu'])assert.equal(conta(t,sobra),0,sobra);
 assert.equal(conta(total,'onda('),0,'a onda nas peças é o convite da tela parada');
});
test('fogos abrem no céu, acima da roda',async()=>{
 const t=await le('royal-fest.mjs'),lista=JSON.parse(t.match(/BURSTS=(\[.+?\]);/)[1].replace(/(?<![\d])\./g,'0.'));
 assert.equal(lista.length,8);
 // Do meio da máquina, em larguras da tela. A roda, no maior tamanho, tem meia largura de raio. No MAX, os cinco primeiros se repetem um pouco mais baixo.
 for(const [x,y] of [...lista,...lista.slice(0,5).map(([a,b])=>[1-a,b+.12])])assert.ok(-y>Math.sqrt(.25-(x-.5)**2)+.06,x+','+y);
});
test('o toque no SPIN tem um desenho só, e o prêmio grande não treme a slot',async()=>{
 const t=await readFile(new URL('../Fortune Circus.dc.html',import.meta.url),'utf8'),toque=t.slice(t.indexOf('  spinFx(late) {'),t.indexOf('  /* ---------- luzes do cenário'));
 assert.equal(conta(toque,'new Image()'),1);assert.equal(conta(toque,'.animate('),1);assert.equal(conta(t,'coins: big'),0);assert.equal(conta(t,"'fcShake .5s ease-in-out 2'"),0);
});
test('o raio do King para nas peças que vão mudar e acaba nelas',async()=>{
 const caixa=(x,y,w=20,h=20)=>({getBoundingClientRect:()=>({x,y,width:w,height:h})}),feitos=[];
 globalThis.document={body:{append(){}},createElement(){const n={style:{setProperty(k,v){n.k=v;}},setAttribute(){},isConnected:false,remove(){},animate(q){n.q=q;return {finished:Promise.resolve(),effect:{target:n}};}};feitos.push(n);return n;}};globalThis.requestAnimationFrame=()=>{};
 try{
  const {installBeam}=await import(new URL('royal-beam.mjs',P)),stage={offsetWidth:100,...caixa(0,0,100,100),querySelector:()=>caixa(0,0,100,100)},beam=installBeam(stage);
  for(const tom of ['green','blue'])for(const alvos of [[caixa(10,200)],[caixa(140,200),caixa(140,260)]]){
   feitos.length=0;beam.shine(tom,alvos);const [x,y]=beam.spot(tom),r=alvos.map(a=>a.getBoundingClientRect()),X=r.reduce((n,b)=>n+b.x+10,0)/r.length-x,Y=r.reduce((n,b)=>n+b.y+10,0)/r.length-y,q=feitos[1].q;
   // rotate 0 aponta para cima e cresce no sentido do relógio.
   const parado=q.filter(f=>f.opacity===1&&f.offset>=.3),dir=parseFloat(parado[0].rotate)*Math.PI/180;
   assert.ok(parado.length>=2&&parado.every(f=>f.rotate===parado[0].rotate));assert.ok(Math.abs(Math.sin(dir)-X/Math.hypot(X,Y))<1e-6&&Math.abs(-Math.cos(dir)-Y/Math.hypot(X,Y))<1e-6);
   const alcance=feitos[1].k*180;assert.ok(alcance>Math.hypot(X,Y)&&alcance<Math.hypot(X,Y)+90);
  }
 }finally{delete globalThis.document;delete globalThis.requestAnimationFrame;}
});
