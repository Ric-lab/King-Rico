'use strict';
// Visita de um vilão: três retratos em linha, o dado e o que ele leva. O escudo barra Tony e Tucker.
// O Ray leva escudos, por isso não é barrado.
const engine=require('./engine.cjs');
const {resourceDie}=require('./villain-dice.cjs');
const FACE={tony:12,tucker:13,ray:14};
const BACK=[10,2,0,6,8,10,2,0,6];
// Tony leva até 5 apostas, nunca mais que o saldo nem que `budget` (teto extra da versão oficial).
function tonyLimit(p,s,bet,budget=Infinity){
 const stake=engine.units(bet),charged=s.cloverFreeBetUnits?0:stake;
 return Math.min(stake*5,Math.max(0,p.balanceUnits-charged),budget);
}
// `closes` (prévia): a peça que entra no lugar do vilão sempre fecha a trinca que cruza ali. Na oficial ela é sorteada.
function villainRound(p,s,bet,kind,rng,budget,closes=false){
 const stake=engine.units(bet),li=Math.min(7,Math.floor(rng()*8)),cells=[...engine.ALL_LINES[li]];
 const grid=[...BACK];cells.forEach(i=>grid[i]=FACE[kind]);
 const bank=p.peachBank||{count:p.peaches,units:p.peaches*stake},before=s.cedros||0;
 const shielded=before>0&&(kind==='tony'||kind==='tucker'&&p.peaches>0);
 const x={grid,res:{win:0,cells,lines:[li],full:false,peach:[]},feature:null,peaches:p.peaches,peachBank:bank,
  slotVersion:engine.SLOT_VERSION,parkVersion:1,ticketAward:0,cedarAward:0,winUnits:0};
 if(shielded){
  // O escudo troca o retrato do meio por um símbolo comum, que pode fechar outra linha e pagar.
  s.cedros=before-1;
  const cash=[10,2,0,6,8],cell=cells[1],pair=cash[Math.min(2,Math.floor(rng()*3))];
  const crossing=engine.ALL_LINES.find(l=>l.includes(cell)&&l.every(i=>i===cell||!cells.includes(i)));
  const spare=cash.filter(v=>v!==pair);let next=0;
  const beforeGrid=Array.from({length:9},(_,i)=>cells.includes(i)?FACE[kind]:crossing.includes(i)?pair:spare[next++]);
  const replacement=closes?pair:cash[Math.min(cash.length-1,Math.floor(rng()*cash.length))];
  x.grid=beforeGrid.slice();x.grid[cell]=replacement;
  x.res=engine.evaluate(x.grid,bet);x.winUnits=engine.units(x.res.win);
  x.defense={against:kind,beforeGrid,cell,replacement,line:li};
 }
 if(kind==='tony'){
  const dice=shielded?null:resourceDie(Math.floor(tonyLimit(p,s,bet,budget)/stake),rng),amount=(dice?.value||0)*stake;
  x.tony=shielded?{version:3,minUnits:stake,maxUnits:0,stolenUnits:0,hits:[0,0,0]}
   :{version:5,...(dice?{dice}:{}),stolenUnits:amount,hits:[Math.floor(amount/3),Math.floor(amount/3),amount-2*Math.floor(amount/3)]};
 }else if(kind==='tucker'){
  const count=p.peaches,dice=shielded?null:resourceDie(count,rng),stolen=dice?.value||0,left=count-stolen;
  x.peaches=left;x.peachBank={count:left,units:count?bank.units-Math.round(bank.units*stolen/count):0};
  x.tucker=shielded?{version:3,stolen:0}:{version:5,...(dice?{dice}:{}),stolen};
 }else{
  const dice=resourceDie(before,rng),stolen=dice?.value||0;s.cedros=before-stolen;
  x.ray={version:5,...(dice?{dice}:{}),before,stolen,remaining:before-stolen};
 }
 return x;
}
module.exports={villainRound,tonyLimit};
