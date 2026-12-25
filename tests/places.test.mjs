import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,statSync} from 'node:fs';
import {PLACES,placeAt} from '../prototypes/circus-preview/places.mjs';
import {LIFE,BURSTS} from '../prototypes/circus-preview/place-life.mjs';
import {LIGHTS} from '../prototypes/circus-preview/place-lights.mjs';

test('cada nível abre o próximo lugar e a viagem recomeça no circo',()=>{
 assert.deepEqual([1,2,3].map(n=>placeAt(n).id),['circus','egypt','paris']);
 assert.equal(placeAt(PLACES.length).id,PLACES.at(-1).id);
 assert.equal(placeAt(PLACES.length+1).id,'circus');
 for(const odd of [0,-3,NaN,undefined])assert.equal(placeAt(odd).id,'circus');
});

test('todo lugar tem nome próprio e imagem leve no projeto',()=>{
 assert.equal(new Set(PLACES.map(p=>p.id)).size,PLACES.length);
 for(const {name,art,mini} of PLACES){
  assert.ok(name);
  assert.equal(mini,art.replace('royal-','mini-'),'cenário novo pede miniatura nova: art-source/scenes/minis.py');
  assert.ok(statSync('.'+mini).size<15_000,mini+' pesada demais para o botão');
  assert.ok(existsSync('.'+art),art);
  assert.ok(statSync('.'+art).size<260_000,art+' pesada demais para celular');
 }
});

test('todo lugar tem o seu movimento, com peças leves',()=>{
 assert.deepEqual(Object.keys(LIFE).sort(),PLACES.map(p=>p.id).sort());
 for(const [id,{build,art}] of Object.entries(LIFE)){
  assert.equal(typeof build,'function',id);
  for(const file of art)assert.ok(statSync('.'+file).size<100_000,file+' pesada demais para celular');
 }
});

test('fogo nenhum estoura em cima da Estátua da Liberdade',()=>{
 for(const [x,,r] of BURSTS)assert.ok(x+r*1.05<575||x-r*1.05>655,'fogo em '+x);
});

test('cada janela que acende cabe na folha de luzes e no quadro',()=>{
 assert.deepEqual(Object.keys(LIGHTS).sort(),['fuji','moscow','new-york','paris','taj-mahal']);
 for(const [id,{size:[w,h],list}] of Object.entries(LIGHTS)){
  assert.ok(LIFE[id].art.some(file=>file.includes('life-lights-'+id)),id);
  assert.ok(list.length>=7,id+' com poucas luzes');
  for(const [u,v,lw,lh,x,y] of list)assert.ok(u>=0&&v>=0&&u+lw<=w&&v+lh<=h&&x>=0&&y>=0&&x+lw<=863&&y+lh<=1823,id+' '+[u,v,lw,lh,x,y]);
 }
});
