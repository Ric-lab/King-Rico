// Reproduce the same session on the two builds. No remote calls or player data.
const assert=require('node:assert/strict');
const vm=require('node:vm'),fs=require('node:fs');
const park=require('../cloud/park.cjs');
function source(seed){
  return function(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};
}
const random=source(912), mirror=source(912);
const ctx={window:{},crypto:{getRandomValues(a){a[0]=mirror()*4294967296;return a}}};
vm.runInNewContext(fs.readFileSync(__dirname+'/round.js','utf8'),ctx);
const p={balanceUnits:505000,peaches:0},s=park.fresh();
let count=0;
for(let i=1;i<=25000;i++){
 const stake=s.cloverFreeBetUnits||[100,250,500][i%3];
 const cost=park.spinCost(s,stake/100,9);
 if(cost>p.balanceUnits)break;
 const x=park.spin(p,s,stake/100,String(i),random,9);
 p.peaches=x.peaches;p.peachBank=x.peachBank;
 const bonus=s.wheel?park.bonus(s,String(i),random):0;
 s.wheel=null;
 const net=x.winUnits+bonus-(x.tony?.stolenUnits||0);
 p.balanceUnits+=net-cost;
 assert.deepEqual(ctx.window.ricoRound(stake).split(',').map(Number),
   [...x.grid,cost,net,s.cedros,p.peaches,s.cloverFreeBetUnits||0,s.spins], 'round '+i);
 assert.ok(p.balanceUnits>=0&&s.cedros>=0&&s.cedros<=5&&p.peaches>=0&&p.peaches<5);
 count++;
}
assert.ok(count>1000);
console.log('Matched V9 rounds',count);
