import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile} from 'node:fs/promises';
const css=await readFile('prototypes/circus-preview/royal.css','utf8');
const trio=await readFile('prototypes/circus-preview/royal-trio.mjs','utf8');

test('a trinca não escurece as outras casas',()=>{
 assert.match(css,/\.park-grid-shade\{visibility:hidden\}/);
 assert.match(css,/\[data-dimmed=true\]>\[data-sym\]\{filter:none\}/);
});
test('clarão e anel somem sozinhos e a casa não herda a escala da peça',()=>{
 assert.match(css,/\.kr-flash\{opacity:0/);
 assert.match(css,/\.kr-ring\{opacity:0/);
 assert.match(trio,/pop\.cancel\(\)/);
 assert.match(trio,/if\(still\)\{layer\.remove\(\);return;\}/);
});
