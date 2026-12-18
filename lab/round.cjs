const park=require('../cloud/park.cjs');
const p={balanceUnits:505000,peaches:0},s=park.fresh();
let seq=0;
window.ricoRound=function(stake){
 const bet=stake/100,id=String(++seq),cost=park.spinCost(s,bet,9);
 if(cost>p.balanceUnits)return '';
 const x=park.spin(p,s,bet,id,undefined,9);
 p.peaches=x.peaches;p.peachBank=x.peachBank;
 let bonus=0;
 if(s.wheel){bonus=park.bonus(s,id);s.wheel=null}
 const prize=x.winUnits+bonus-(x.tony?.stolenUnits||0);
 p.balanceUnits+=prize-cost;
 return [...x.grid,cost,prize,s.cedros,p.peaches,s.cloverFreeBetUnits||0,s.spins].join(',');
};
