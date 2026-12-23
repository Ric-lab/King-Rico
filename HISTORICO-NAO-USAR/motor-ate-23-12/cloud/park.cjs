'use strict';
const engine=require('./engine.cjs');
const controller=require('./circus-control-v5.cjs');
const controllerV6=require('./circus-control-v6.cjs');
const PRICE=25,METER_SPINS=10,TICKET=10;
const ATTRACTIONS=['clown','penalty','flying','fingo','bounce'];
const POCKETS=[10,1,2,1,3,2,1,5,2,1,3,2,1],POCKETS_V6=[10,2,4,2,6,4,2,8,4,2,6,4,2];
const fresh=()=>({version:1,revision:0,lastOperationId:null,tickets:0,spins:0,wheel:null,passes:{}});
const publicState=s=>({...structuredClone(s||fresh()),price:PRICE,meterSpins:METER_SPINS});
const fail=(code,message)=>{throw Object.assign(new Error(message),{code:'king-rico/'+code});};
// A ticket trinca uses the versioned five/eight combinations. Re-evaluate the displayed
// grid so coin prizes and highlighted cells always agree with the ticket row.
function placeTickets(x,bet,rng,version=1){
 const lines=version>=2?engine.ALL_LINES:engine.LINES;
 const cells=lines[Math.min(lines.length-1,Math.floor(rng()*lines.length))].slice();
 for(const i of cells)x.grid[i]=TICKET;
 x.res=engine.evaluate(x.grid.map(n=>n===TICKET?-1:n),bet,version);
 x.res.cells=[...new Set([...x.res.cells,...cells])];x.winUnits=engine.units(x.res.win);
 return cells;
}
// Non-winning ticket appearances never replace a paying symbol or Happeach.
// Up to two are shown, so only an actual straight/diagonal trinca earns tickets.
function scatterTickets(x,rng){
 const draw=rng();if(draw>=.5)return [];
 const count=draw<.3?1:2,blocked=new Set([...x.res.cells,...x.res.peach]),available=x.grid.flatMap((_,i)=>blocked.has(i)?[]:[i]),cells=[];
 for(let n=0;n<count&&available.length;n++){const at=Math.min(available.length-1,Math.floor(rng()*available.length));const [cell]=available.splice(at,1);x.grid[cell]=TICKET;cells.push(cell);}
 return cells;
}
// V4: fixed 5% Tony, 2.5% Tucker and 2.5% Ray; never based on past wins.
// 2026-11-10: vilões em 10% dos giros (Tony 5%, Tucker e Ray 2,5% cada). Total moedas+ingressos (25 moedas) ≈ 90%.
const TONY=12,TONY_CHANCE=.05,RES_CHANCE=.025;
function theftUnits(balanceUnits,betUnits){return Math.max(0,Math.min(Math.round(1.5*betUnits),Math.floor(Math.max(0,balanceUnits-betUnits)/20)));}
function tonySpin(p,s,bet,id,rng){
 const amount=theftUnits(p.balanceUnits,engine.units(bet));
 const line=Math.min(7,Math.floor(rng()*8)),cells=[...engine.ALL_LINES[line]];
 // A non-paying background: no wilds, tickets, Happeach or accidental coin lines.
 const grid=[0,1,2,3,4,5,6,7,8];cells.forEach(i=>grid[i]=TONY);
 const bank=p.peachBank||{count:p.peaches,units:p.peaches*engine.units(bet)};
 s.spins++;
 return {grid,res:{win:0,cells,lines:[line],full:false,peach:[]},feature:null,
  peaches:p.peaches,peachBank:bank,slotVersion:4,parkVersion:1,ticketAward:0,winUnits:0,
  tony:{version:1,stolenUnits:amount,hits:[Math.floor(amount/3),Math.floor(amount/3),amount-2*Math.floor(amount/3)]}};
}
// Resource villains share Tony's exclusive line layout; their receipts own the loss.
function resourceSpin(p,s,bet,kind,rng){
 const symbol=kind==='tucker'?13:14,line=Math.min(7,Math.floor(rng()*8)),cells=[...engine.ALL_LINES[line]];
 const grid=[0,1,2,3,4,5,6,7,8];cells.forEach(i=>grid[i]=symbol);
 const before=kind==='tucker'?p.peaches:s.tickets,stolen=Math.min(1,before),remaining=before-stolen;
 const bank=p.peachBank||{count:p.peaches,units:p.peaches*engine.units(bet)};
 const peachBank=kind==='tucker'?{count:remaining,units:before?bank.units-Math.round(bank.units/before):0}:bank;
 if(kind==='ray')s.tickets=remaining;
 s.spins++;
 return {grid,res:{win:0,cells,lines:[line],full:false,peach:[]},feature:null,
  peaches:kind==='tucker'?remaining:p.peaches,peachBank,slotVersion:4,parkVersion:1,ticketAward:0,winUnits:0,
  [kind]:{version:1,before,stolen,remaining}};
}
function spinLegacy(p,s,bet,id,rng,version=1){
 if(s.wheel)fail('round-conflict','Conclua a roleta bônus antes de girar novamente.');
 const random=rng||(()=>crypto.getRandomValues(new Uint32Array(1))[0]/2**32),filling=s.spins===9;
 if(version===4&&!filling){
  const draw=random();
  if(draw<TONY_CHANCE&&theftUnits(p.balanceUnits,engine.units(bet))>=3)return tonySpin(p,s,bet,id,random);
  if(draw>=TONY_CHANCE&&draw<TONY_CHANCE+RES_CHANCE)return resourceSpin(p,s,bet,'tucker',random);
  if(draw>=TONY_CHANCE+RES_CHANCE&&draw<TONY_CHANCE+2*RES_CHANCE)return resourceSpin(p,s,bet,'ray',random);
 }
 let x=engine.slot(bet,p.peaches,random,p.peachBank,version);
 if(filling&&version<5){let attempts=0;while((x.res.win<=0||x.feature)&&attempts++<128)x=engine.slot(bet,p.peaches,random,p.peachBank,version);
  if(x.res.win<=0||x.feature){const grid=[1,1,1,0,3,6,7,8,version>=5?6:5],res=engine.evaluate(grid,bet,version),bank={count:p.peaches,units:p.peachBank?.count===p.peaches?p.peachBank.units:p.peaches*engine.units(bet)};x={grid,res,feature:null,peaches:p.peaches,peachBank:bank,winUnits:engine.units(res.win)};}}
 const award=!filling&&!x.res.peach.length&&!x.feature&&random()<Math.min(.14,bet/40000)?3:0; // Ingressos valem 25 moedas na auditoria total.
 if(award){placeTickets(x,bet,random,version);s.tickets+=3;}else if(version>=2)scatterTickets(x,random);
 s.spins++;if(filling)s.wheel={id,roundId:id,prizeVersion:version>=5?4:3,baseUnits:version>=5?Math.max(1,Math.round(s.cycleWagerUnits*4/100)):engine.units(x.res.win),pockets:[...POCKETS],result:null};
 return {...x,...(version>=2?{slotVersion:version}:{}),parkVersion:1,ticketAward:award};
}
function spinCost(s,bet,version=6){
 const stake=engine.units(bet);
 if(version>=6&&s.cloverFreeBetUnits){
  if(s.cloverFreeBetUnits!==stake)fail('round-conflict','O giro grátis mantém a aposta que o gerou.');
  return 0;
 }
 return stake;
}
function spinV6(p,s,bet,id,rng,version=6,deferMeter=false){
 if(s.royal)fail('round-conflict','Conclua o Royal Rico antes de girar.');
 const freeSpin=spinCost(s,bet,version)===0;
 s.cedros??=0;
 if(s.spins>=10){s.spins=0;s.cycleWagerUnits=0;Object.defineProperty(s,'_barSpins',{value:0,writable:true,configurable:true});}
 s.cycleWagerUnits??=0;
 if(s._barSpins==null||(s.spins===9&&s._barSpins<22))Object.defineProperty(s,'_barSpins',{value:s.spins>=9?24:s.spins*3,writable:true,configurable:true});
 let x=(deferMeter||s.spins<=9)?controllerV6.candidate(p,s,bet,rng,version):null;
 if(!x){
  if(!deferMeter)s._barSpins++;
  const prof=engine.circusProfile;
  x=engine.slot(bet,p.peaches,rng,p.peachBank,version,deferMeter?null:wheelTrigger=>{
   const r=rng(),step=r>=1-prof.BAR_P1_V6?1:r>=1-prof.BAR_P1_V6-prof.BAR_P2_V6?2:0;
   const barCap=s._barSpins<25?Math.min(9,Math.ceil(s._barSpins*9/24)):10;
   const cap=Math.min(wheelTrigger?9:10,barCap);
   const next=Math.max(s.spins,Math.min(cap,s.spins+step)),delta=next-s.spins;
   s.spins=next;s.cycleWagerUnits+=delta*engine.units(bet);
   return s.spins===10?s.cycleWagerUnits:0;
  });
  const wheelUnits=x.wheelUnits||0;delete x.wheelUnits;
  const cedarLines=engine.ALL_LINES.flatMap((line,i)=>line.every(c=>x.grid[c]===5)?[i]:[]);
  const controllerLines=engine.ALL_LINES.flatMap((line,i)=>line.every(c=>x.grid[c]===15)?[i]:[]);
  const award=Math.min(5-s.cedros,cedarLines.length);
  x={...x,parkVersion:1,ticketAward:0,controllerLines,cedarAward:award,cedarLines};
  if(s.cedros===5&&cedarLines.length){s.cloverFreeBetUnits=engine.units(bet);s.cloverFreeSpinId=id;x.freeSpinAward=true;}
  s.cedros+=award;
  if(controllerLines.length){
   const won=rng()<.9,moves=15+Math.floor(rng()*16),endAt=won?moves-(rng()<.55?0:1):moves+1;
   s.royal={id,betUnits:engine.units(bet),won,moves,endAt};x.royal={...s.royal};
  }
  if(wheelUnits>0)s.wheel={id,roundId:id,prizeVersion:4,economyVersion:6,baseUnits:Math.max(1,Math.round(wheelUnits*prof.WHEEL_SHARE_V6)),pockets:[...POCKETS_V6],result:null};
 }
 if(freeSpin)x.freeSpin=true;
 if(!x.freeSpinAward){delete s.cloverFreeBetUnits;delete s.cloverFreeSpinId;}
 controllerV6.recordSpin(s,x,bet);return x;
}
function spin(p,s,bet,id,rng,version=1,deferMeter=false){
 if(s.wheel)fail('round-conflict','Conclua a roleta bônus antes de girar novamente.');
 const random=rng||(()=>crypto.getRandomValues(new Uint32Array(1))[0]/2**32);
 if(version>=6)return spinV6(p,s,bet,id,random,version,deferMeter);
 if(version>=5||'cycleWagerUnits' in s)s.cycleWagerUnits=(s.cycleWagerUnits??0)+engine.units(bet);
 const x=version>=5&&s.spins<9?controller.candidate(p,s,bet,random):null;
 const result=x||spinLegacy(p,s,bet,id,random,version);
 if(version>=5||s.economy)controller.recordSpin(s,result,bet);
 return result;
}
function completeRoyal(s,roundId,quit=false){
 const round=s.royal;if(!round||round.id!==roundId)fail('round-conflict','Esse Royal Rico já foi encerrado.');
 const winUnits=!quit&&round.won?round.betUnits*10:0;
 delete s.royal;controllerV6.recordBonus(s,winUnits);
 return {...round,won:winUnits>0,quit,winUnits};
}
function entry(p,s,game,method){
 if(!ATTRACTIONS.includes(game)||!['ticket','coins'].includes(method))fail('invalid-argument','Entrada inválida.');
 if(p[game+'Round'])fail('round-conflict','Conclua a partida que já está aberta.');
 if(method==='ticket'?s.tickets<1:p.balanceUnits<PRICE*100)fail('failed-precondition',method==='ticket'?'Ingressos insuficientes.':'Saldo insuficiente.');
 s.passes[game]={method,started:false};p.settings[game+'BetIdx']=4;
 return {game,method};
}
function payment(p,s,data){
 if(!ATTRACTIONS.includes(data.action))return null;
 const game=data.action,round=p[game+'Round'],pass=s.passes[game];
 const active=!!(round&&pass?.started&&pass.roundId===round.id);
 if(!data.park&&!active)return null;
 if(!pass||(!round&&pass.started)||(round&&!active))fail('round-conflict','Escolha uma entrada para esta partida.');
 if(data.bet!==PRICE)fail('invalid-argument','A entrada do parque é de 25 moedas.');
 const first=!round;
 if(first&&pass.method==='ticket'&&s.tickets<1)fail('failed-precondition','Ingressos insuficientes.');
 return {first,method:pass.method,debit:first&&pass.method==='coins'?PRICE*100:0};
}
function settle(s,data,x,payment){
 if(!payment)return;
 x.parkVersion=1;
 if(payment.first){if(payment.method==='ticket')s.tickets--;s.passes[data.action]={method:payment.method,started:true,roundId:data.roundId};}
 if(x.ended)delete s.passes[data.action];
}
function bonus(s,wheelId,rng){
 const w=s.wheel;if(!w||w.id!==wheelId)fail('round-conflict','Essa roleta já foi encerrada.');
 if(!w.result){const random=rng||(()=>crypto.getRandomValues(new Uint32Array(1))[0]/2**32);let v=random(),i=0;const weights=[.34,.34,.20,.10,.02],multipliers=w.pockets?.includes(8)?[2,4,6,8,10]:[1,2,3,5,10];while(i<4&&v>=weights[i])v-=weights[i++];const multiplier=multipliers[i],matches=w.pockets.flatMap((m,j)=>m===multiplier?[j]:[]),index=matches[Math.min(matches.length-1,Math.floor(random()*matches.length))],winUnits=w.baseUnits*multiplier;w.result={index,multiplier,winUnits,extraUnits:w.prizeVersion===4?winUnits:winUnits-w.baseUnits};if(w.economyVersion===6)controllerV6.recordBonus(s,w.result.extraUnits);else controller.recordBonus(s,w.result.extraUnits);return w.result.extraUnits;}
 return 0;
}
module.exports={completeRoyal,TONY,TONY_CHANCE,theftUnits,tonySpin,resourceSpin,PRICE,METER_SPINS,TICKET,ATTRACTIONS,POCKETS,POCKETS_V6,fresh,publicState,placeTickets,scatterTickets,spinCost,spin,entry,payment,settle,bonus};
