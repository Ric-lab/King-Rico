import test from 'node:test';
import assert from 'node:assert/strict';
import {ping,NOTES} from '../prototypes/circus-preview/royal-coins.mjs';

test('coin sound is clean on common phone rates: no clipping, no click at the end',()=>{
 for(const rate of [44100,48000])for(const hz of NOTES){
  const wave=ping(rate,hz);
  assert.ok(wave.every(Number.isFinite));
  assert.ok(Math.max(...wave.map(Math.abs))<=1);
  assert.ok(Math.abs(wave.at(-1))<.001);
 }
});
