import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const css=await readFile('prototypes/circus-preview/royal.css','utf8');
const trio=await readFile('prototypes/circus-preview/royal-trio.mjs','utf8');
const ui=await readFile('prototypes/circus-preview/royal-ui.mjs','utf8');

test('a trinca não escurece as outras casas',()=>{
 assert.match(css,/\.park-grid-shade\{visibility:hidden\}/);
 assert.match(css,/\[data-dimmed=true\]>\[data-sym\]\{filter:none\}/);
});
test('clarão e anel somem sozinhos e a casa não herda a escala da peça',()=>{
 assert.match(css,/\.kr-flash\{opacity:0/);
 assert.match(css,/\.kr-ring\{opacity:0/);
 // Só a cópia da frente anima; a peça da casa apenas se esconde e volta com a próxima.
 assert.doesNotMatch(trio,/run\(symbol/);
 assert.match(trio,/if\(!gone\)cell\.classList\.add\('kr-out'\)/);
 assert.match(ui,/cells\.forEach\(c=>c\.classList\.remove\('kr-out'\)\)/);
 assert.match(trio,/if\(still\)\{back\(\);return;\}/);
 assert.match(trio,/const back=\(\)=>solta\(layer\)/);
});
test('a luz da trinca fica na frente da moldura, sem recorte',()=>{
 assert.match(trio,/querySelector\('\.park-reel-frame'\)\.after\(front\)/);
 assert.doesNotMatch(trio,/clipPath/);
 assert.match(css,/\.kr-front\{position:absolute;pointer-events:none\}/);
});
test('medalhão grande, inteiro na janela e sem encostar no vizinho nem no pico',()=>{
 const orb=Number(css.match(/\.kr-orb,\.kr-ring,\.kr-flash\{width:(\d+)px/)[1]);
 const peak=node=>Math.max(...[...trio.matchAll(new RegExp('run\\((?:part\\.)?'+node+',\\[(.*?)\\]','g'))].flatMap(m=>[...m[1].matchAll(/scale:([\d.]+)/g)].map(x=>Number(x[1]))));
 const room=Number(css.match(/--kr-room:(\d+)px/)[1]);
 assert.ok(orb>=124,'o dono pediu o medalhão grande: quem cresce é a máquina');
 assert.ok(orb+2*8<=126+2*room,'borda parada com folga da moldura');
 assert.doesNotMatch(css,/\.kr-flash\{opacity:0;width/,'o clarão usa a medida do medalhão');
 for(const node of ['orb','ring','flash'])assert.ok(orb*peak(node)<=128,node+' invade a casa de cima ou de baixo');
});
test('a arte com altura automática (joia) é desenhada no medalhão',()=>{
 assert.match(trio,/Number\.isNaN\(tall\)\?wide\*image\.naturalHeight\/image\.naturalWidth/);
});
test('escudo e joia usam o mesmo ritual e o mesmo voo',()=>{
 // Os dois são um passo da rodada: saem dos rolos com as outras peças e voam para o contador.
 assert.match(ui,/kept=\[\.\.\.s\.ammo,\.\.\.armor\]/);
 assert.match(ui,/send\(gem,s\.ammo\[0\],'wheel'\)/);
 assert.match(ui,/send\(shield,armor\[0\],'shield'\)/);
 assert.doesNotMatch(trio,/stay/);
});
test('cena que sai da tela encerra as animações sem fim e não fica na memória',async()=>{
 const {solta}=await import('../prototypes/circus-preview/royal-trio.mjs');
 const fim=iterations=>({parada:false,effect:{getTiming:()=>({iterations})},cancel(){this.parada=true;}}),raio=fim(Infinity),salto=fim(1);let fora=false;
 solta({getAnimations:o=>(assert.equal(o.subtree,true),[raio,salto]),remove(){fora=true;}});
 assert.ok(raio.parada&&!salto.parada&&fora);
 // Toda cena com animação sem fim sai por aqui: nenhuma volta a ser só retirada da página.
 for(const nome of ['royal-trio','royal-power','place-life']){
  const fonte=await readFile('prototypes/circus-preview/'+nome+'.mjs','utf8');
  assert.match(fonte,nome==='royal-trio'?/export function solta\(/:/import \{solta[^}]*\} from '\.\/royal-trio\.mjs'/,nome);assert.doesNotMatch(fonte,/\b(layer|old)\??\.remove\(\)/,nome);
 }
});
