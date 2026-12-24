import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,statSync} from 'node:fs';
import {PLACES,placeAt} from '../prototypes/circus-preview/places.mjs';

test('cada nível abre o próximo lugar e a viagem recomeça no circo',()=>{
 assert.deepEqual([1,2,3].map(n=>placeAt(n).id),['circus','egypt','paris']);
 assert.equal(placeAt(PLACES.length).id,PLACES.at(-1).id);
 assert.equal(placeAt(PLACES.length+1).id,'circus');
 for(const odd of [0,-3,NaN,undefined])assert.equal(placeAt(odd).id,'circus');
});

test('todo lugar tem nome próprio e imagem leve no projeto',()=>{
 assert.equal(new Set(PLACES.map(p=>p.id)).size,PLACES.length);
 for(const {name,art} of PLACES){
  assert.ok(name);
  assert.ok(existsSync('.'+art),art);
  assert.ok(statSync('.'+art).size<260_000,art+' pesada demais para celular');
 }
});
