import test from 'node:test';
import assert from 'node:assert/strict';
import {solve} from '../prototypes/circus-preview/royal-grid.mjs';

test('three equal whole-pixel columns, two equal dividers, leftovers on the frame, for any screen and zoom',()=>{
 for(const dpr of [1,1.5,2,2.625,3,3.5])for(let width=300;width<=1100;width+=7)for(const zoom of [1,1.007,1.023,1.035,1.052]){
  const center=width*dpr/2,outer=width*dpr*.87*zoom,g=solve({center,outer,rail:4.7*dpr,divider:4.2*dpr});
  const edges=[g.left,g.left+g.column,g.dividers[0]+g.divider,g.dividers[1],g.dividers[1]+g.divider,g.left+g.span];
  for(const x of [g.column,g.divider,g.rail,...edges])assert.ok(Number.isInteger(x),`${width}@${dpr} ×${zoom}: ${x}`);
  assert.equal(g.span,3*g.column+2*g.divider);
  assert.ok(Math.abs(g.left+g.span/2-center)<=.25,'machine centred on the screen');
  for(const [i,left] of [edges[0],edges[2],edges[4]].entries())assert.equal(g.centers[i],left+g.column/2,'art centre is the area centre');
  assert.ok(Math.abs(g.span+2*g.rail-outer)<=6,'frame keeps its size');
 }
});
