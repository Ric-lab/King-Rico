import test from 'node:test';
import assert from 'node:assert/strict';
import {POCKETS,landing,nearest} from '../prototypes/circus-preview/royal-wheel.mjs';

test('a roleta sempre para com o valor confirmado no ponteiro, girando para a frente',()=>{
 for(const x of [1,2,5,10])for(let from=0;from<360;from+=7.3)for(const lead of [0,170]){
  const {index,to}=nearest(from,x,lead);
  assert.equal(POCKETS[index],x);
  assert(to>=from+lead-1e-9&&to<=from+lead+360);
  const n=POCKETS.length,top=((-to*n/360)%n+n)%n;
  assert(Math.abs(top-index)<1e-6||Math.abs(top-index-n)<1e-6||Math.abs(top-index+n)<1e-6);
  assert.equal(landing(from,index,lead),to);
 }
});
