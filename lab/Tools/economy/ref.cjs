// Reference rounds from the web engine (cloud/park.cjs, v9) under the shared LCG of lab/verify.cjs.
// One line per round: grid, cost, net, receipt and the state after it. Usage: node ref.cjs N SEED OUT
const park=require('../../../cloud/park.cjs');
function source(seed){return function(){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed/4294967296};}
const random=source(+process.argv[3]||912);
const p={balanceUnits:505000,peaches:0},s=park.fresh();const out=[];const N=+process.argv[2];
const kinds={tony:12,tucker:13,ray:14};
for(let i=1;i<=N;i++){
 const stake=s.cloverFreeBetUnits||[100,250,500,1000,10][i%5];
 const cost=park.spinCost(s,stake/100,9);if(cost>p.balanceUnits)p.balanceUnits+=500000;
 const x=park.spin(p,s,stake/100,String(i),random,9);
 p.peaches=x.peaches;p.peachBank=x.peachBank;
 let w=null;if(s.wheel){park.bonus(s,String(i),random);w=s.wheel.result;s.wheel=null;}
 const bonus=w?w.extraUnits:0,net=x.winUnits+bonus-(x.tony?.stolenUnits||0);p.balanceUnits+=net-cost;
 const v=x.tony?'tony':x.tucker?'tucker':x.ray?'ray':null,vv=v?x[v]:null;
 const stolen=v==='tony'?vv.stolenUnits:v?vv.stolen:0;
 out.push([i,x.grid.join(' '),cost,net,x.winUnits,s.cedros,p.peaches,p.peachBank.units,s.cloverFreeBetUnits||0,s.spins,p.balanceUnits,
  v?kinds[v]:-1,vv?.dice?[vv.dice.value,vv.dice.index,vv.dice.faces.join('')].join('/'):'-',stolen,
  x.defense?[x.defense.cell,x.defense.replacement,x.defense.beforeGrid.join('')].join('/'):'-',
  x.feature?[x.feature.sym,x.feature.grid.join(':'),x.feature.rounds.length,x.feature.res.winUnits??Math.round(x.feature.res.win*100)].join('/'):'-',
  w?[w.multiplier,w.index,w.winUnits].join('/'):'-',x.cedarAward||0,x.freeSpinAward?1:0,(x.wheelLines||[]).join(''),x.res.lines.join(''),x.res.cells.join('')].join(','));
}
require('fs').writeFileSync(process.argv[4],out.join('\n')+'\n');
