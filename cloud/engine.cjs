'use strict';
// A slot atual: grade 3×3, 8 linhas, Good Luck e presente do dia. Roda no navegador e nos testes.
const profile=require('./circus-profile.cjs');
const random=()=>crypto.getRandomValues(new Uint32Array(1))[0]/2**32;
const SLOT_VERSION=9;
const BETS=[1,2.5,5,10,25,50,100,250,500,1000,2500,5000,10000];
const ALL_LINES=[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]];
const CASH=[0,2,6,8,10],SHIELD=5,SHOT=11,SHOT_GOAL=5,FEAT_SPINS=5;
const NAMES=['diamond','','coin','','','shield','crown','','chest','','cape','shot','tony','tucker','ray'];
const SYMBOLS=NAMES.map((id,i)=>({id,pay:profile.PAYS[i],w:profile.WEIGHTS[i],active:!!id}));
const slotSymbols=()=>SYMBOLS;
const lineMultiplier=li=>profile.LINE_MULTS[li];
const units=value=>Math.round(value*100);
const coins=value=>value/100;
// Gravada em cada operação da conta. As regras do banco só aceitam nomes conhecidos.
const RULES_VERSION='2026-10-28-fingo-free-v11';
function weighted(pool,rng){
 let r=rng()*pool.reduce((a,s)=>a+s.w,0);
 for(let i=0;i<pool.length;i++){r-=pool[i].w;if(r<=0)return i;}
 return 0;
}
function drawTrio(rng){
 const pool=[...CASH],w=pool.map(i=>profile.WEIGHTS[i]),out=[];
 for(let k=0;k<profile.SET_SIZE;k++){
  let r=rng()*w.reduce((a,b)=>a+b,0),j=0;
  for(;j<pool.length-1;j++){r-=w[j];if(r<=0)break;}
  out.push(pool.splice(j,1)[0]);w.splice(j,1);
 }
 return out;
}
function fromTrio(rng,trio){
 const w=trio.map(i=>profile.INNER[i]);let r=rng()*w.reduce((a,b)=>a+b,0);
 for(let j=0;j<trio.length;j++){r-=w[j];if(r<=0)return trio[j];}
 return trio.at(-1);
}
const special=r=>r<profile.SHOT_P?SHOT:r<profile.SHOT_P+profile.SHIELD_P?SHIELD:-1;
// Só enfeita a fita que passa girando. Não decide resultado.
function pick(rng=random){const s=special(rng());return s<0?weighted(SYMBOLS,rng):s;}
function roll(rng=random){
 const trio=drawTrio(rng),grid=Array.from({length:9},()=>{const s=special(rng());return s<0?fromTrio(rng,trio):s;});
 // Bala só cai em trinca: as soltas viram símbolo comum e uma linha inteira recebe a joia.
 if(grid.includes(SHOT)){
  for(let i=0;i<9;i++)if(grid[i]===SHOT)grid[i]=fromTrio(rng,trio);
  ALL_LINES[Math.min(7,Math.floor(rng()*8))].forEach(i=>grid[i]=SHOT);
 }
 return grid;
}
function evaluate(grid,bet){
 let tenths=0;const cells=new Set(),lines=[];
 ALL_LINES.forEach((line,li)=>{
  const s=grid[line[0]];
  if(!CASH.includes(s)||!line.every(i=>grid[i]===s))return;
  tenths+=Math.round(profile.PAYS[s]*10)*lineMultiplier(li);lines.push(li);line.forEach(i=>cells.add(i));
 });
 const full=tenths>0&&grid.every(v=>v===grid[0]);
 return {win:coins(Math.round(units(bet)*tenths*(full?10:1)/10)),cells:[...cells].sort((a,b)=>a-b),lines,full,
  peach:ALL_LINES.filter(line=>line.every(i=>grid[i]===SHOT)).map(line=>line[1])};
}
// Good Luck: um símbolo trava nas casas durante até cinco giros e sempre fecha pelo menos uma linha.
function feature(bet,rng=random){
 const sym=weighted(SYMBOLS.slice(0,11),rng),grid=Array(9).fill(-1),rounds=[];
 for(let round=0;round<FEAT_SPINS&&grid.some(v=>v<0);round++){
  const result=[];
  const lock=i=>{grid[i]=sym;const c=result.find(o=>o.i===i);if(c)c.v=sym;else result.push({i,v:sym});};
  for(const i of [6,3,0,7,4,1,8,5,2])if(grid[i]<0){const v=rng()<profile.FEATURE_HIT?sym:-1;grid[i]=v;result.push({i,v});}
  if(round===0&&grid.every(v=>v<0))lock(4);
  if(round===FEAT_SPINS-1&&!ALL_LINES.some(l=>l.every(i=>grid[i]===sym)))ALL_LINES[1].forEach(lock);
  rounds.push({result}); // o banco não guarda lista dentro de lista
 }
 return {sym,rounds,grid,res:evaluate(grid,bet)};
}
// `ready` é uma grade já escolhida (seletor 🎯 e testes). `meter` é a barra da versão oficial.
// `stock`: na prévia a joia fica guardada, até 5, e não dispara bônus.
function slot(bet,peaches=0,rng=random,bank=null,{ready=null,meter=null,stock=false}={}){
 const grid=ready?.slice()||roll(rng);
 let res=evaluate(grid,bet);
 const stake=units(bet),total=peaches+res.peach.length,saved=bank?.count===peaches?bank.units:peaches*stake;
 const fired=!stock&&total>=SHOT_GOAL,left=fired?total-SHOT_GOAL:stock?Math.min(SHOT_GOAL,total):total;
 const wheelUnits=fired?saved+(SHOT_GOAL-peaches)*stake:0;
 const barUnits=meter?meter(fired):0;
 if((fired||barUnits>0)&&res.win<=0){
  // O giro que abre um bônus também paga uma linha de capa, quando ainda cabe uma.
  const free=ALL_LINES.filter(line=>line.every(i=>grid[i]!==SHOT));
  for(const i of free.length?free[Math.min(free.length-1,Math.floor(rng()*free.length))]:[])grid[i]=10;
  res=evaluate(grid,bet);
 }
 if(!ready){
  // Vilão solto é só suspense: ocupa casa que não paga e nunca vira ataque.
  const paid=new Set(res.cells),open=grid.flatMap((s,i)=>!paid.has(i)&&CASH.includes(s)?[i]:[]);
  if(open.length&&rng()<profile.SUSPENSE_P){
   const villain=12+Math.min(2,Math.floor(rng()*3)),count=Math.min(open.length,rng()<.3?2:1);
   for(let n=0;n<count;n++)grid[open.splice(Math.min(open.length-1,Math.floor(rng()*open.length)),1)[0]]=villain;
   res=evaluate(grid,bet);
  }
 }
 const featureBet=barUnits>0?Math.max(1,Math.floor(barUnits/10))/100:bet;
 const bonus=barUnits>0?{...feature(featureBet,rng),bet:featureBet}:null;
 return {grid,res,feature:bonus,peaches:left,peachBank:{count:left,units:fired?left*stake:saved+res.peach.length*stake},
  slotVersion:SLOT_VERSION,wheelUnits,wheelLines:ALL_LINES.flatMap((line,i)=>line.every(c=>grid[c]===SHOT)?[i]:[]),
  winUnits:units(res.win)+(bonus?units(bonus.res.win):0)};
}
function dayKey(ms){
 const parts=new Intl.DateTimeFormat('en-CA',{timeZone:'America/Sao_Paulo',year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date(ms));
 const get=key=>parts.find(p=>p.type===key).value;
 return `${get('year')}-${get('month')}-${get('day')}`;
}
module.exports={SLOT_VERSION,BETS,ALL_LINES,CASH,SHIELD,SHOT,SHOT_GOAL,SYMBOLS,slotSymbols,lineMultiplier,profile,tier:profile.tier,
 RULES_VERSION,units,coins,pick,roll,evaluate,feature,slot,dayKey};
