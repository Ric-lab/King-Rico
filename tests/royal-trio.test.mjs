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
 assert.match(trio,/if\(still\)\{layer\.remove\(\);return;\}/);
});
test('a luz da trinca fica na frente da moldura, sem recorte',()=>{
 assert.match(trio,/querySelector\('\.park-reel-frame'\)\.after\(front\)/);
 assert.doesNotMatch(trio,/clipPath/);
 assert.match(css,/\.kr-front\{position:absolute;pointer-events:none\}/);
});
