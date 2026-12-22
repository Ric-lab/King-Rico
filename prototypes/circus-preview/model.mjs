import {drawRound,chargeLuck} from './cascade.mjs';
import {directRound,recordBonus} from './director.mjs';
import {runForge,IRON_PRICE} from './forge.mjs';
import {RIDE,rideIncome} from './ride.mjs';
import {randomUUID} from 'node:crypto';
import {Timestamp} from 'firebase/firestore';
import {createGameStore,publicPlayer} from '../../cloud/store.mjs';
import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';
import controller from '../../cloud/circus-control-v5.cjs';
import controllerV6 from '../../cloud/circus-control-v6.cjs';
import {rayDemo} from './ray-demo.mjs';
import {tuckerDemo} from './tucker-demo.mjs';
import paths from '../../games/fingo/paths.json' with {type:'json'};

export const PRICE=25, METER_SPINS=10;
export const WHEEL_POCKETS=[10,2,4,2,6,4,2,8,4,2,6,4,2];
export const ATTRACTIONS=['clown','penalty','flying','fingo','bounce'];
const fail=message=>{throw new Error(message);};
// Preview thresholds in cents. The director's moving anchor is independent.
const FIRST_UNLOCK=600000,LEVEL_STEP=100000;
function updateLevel(park,balance){
 const reached=balance<FIRST_UNLOCK?1:2+Math.floor((balance-FIRST_UNLOCK)/LEVEL_STEP);
 park.coinLevel=Math.max(park.coinLevel||1,reached);
 park.nextLevelCoins=(FIRST_UNLOCK+(park.coinLevel-1)*LEVEL_STEP)/100;
 delete park.slotPhase;
}
// Receipts only answer a retry of a recent request. Keeping every spin filled the phone's storage.
export const KEEP=40;
export function compact(saved){
 const all=saved.records||[],op=r=>r[0].startsWith('players/preview/operations/');
 const old=new Set(all.filter(op).slice(0,-KEEP));
 return {...saved,records:all.filter(r=>!old.has(r)),once:(saved.once||[]).slice(-KEEP)};
}
const fresh=()=>({tickets:3,spins:0,bankUnits:0,wheel:null,passes:{},fingo:null});
export function createPreview(saved={},rng=Math.random,clock=Date.now){
 saved=compact(saved);
 const records=new Map(saved.records||[]),park=saved.park||fresh();
 if(park._barSpins==null)Object.defineProperty(park,'_barSpins',{value:saved.barSpins??(park.spins>=9?25:park.spins*3),writable:true,configurable:true});
 let tuckerSeeded=!!saved.tuckerSeeded;
 const ref='players/preview';
 const deps={reference:p=>p.join('/'),stamp:()=>Timestamp.fromMillis(clock()),now:clock,rng,read:async p=>snap(p),
  transact:async fn=>{const writes=new Map();const result=await fn({get:async p=>snap(p),set:(p,v)=>writes.set(p,v)});for(const [p,v]of writes)records.set(p,v);return result;}};
 function snap(path){const value=structuredClone(records.get(path));if(value&&path===ref)for(const k of ['createdAt','updatedAt','lastSpinAt','firstSpinAt'])if(value[k])value[k]=new Timestamp(value[k].seconds,value[k].nanoseconds);return {exists:()=>records.has(path),data:()=>value};}
 const call=createGameStore(null,'preview',deps);
 function player(){return publicPlayer(records.get(ref));}
 function state(){return {...structuredClone(park),price:PRICE,meterSpins:METER_SPINS};}
 function envelope(extra={}){updateLevel(park,records.get(ref).balanceUnits);return {...extra,player:player(),park:state()};}
 function exportState(){return {records:[...records],park,barSpins:park._barSpins||0,tuckerSeeded};}
 const once=new Map(saved.once||[]);
 async function run(data){
  if(!records.has(ref)){await call({action:'bootstrap',requestId:randomUUID()});const p=records.get(ref);p.balanceUnits=saved.initialBalanceUnits??500000;p.settings={...p.settings,clownBetIdx:4,penaltyBetIdx:4,flyingBetIdx:4,fingoBetIdx:4,bounceBetIdx:4};}
  const current=records.get(ref);current.settings.fingoBetIdx=4;
  // A paid round from the first prototype becomes one prepaid original-style round.
  if(['state','fingo'].includes(data.action)&&park.fingo&&!park.fingo.done&&!current.fingoRound&&park.passes.fingo?.started){park.passes.fingo.prepaid=true;park.fingo=null;}
  // Preview only: every page load offers a fresh scratch card and test credit.
  // The production store/calendar remain unchanged; repeated claims within the
  // same visit still use the normal saved daily guard and immutable receipt.
  if(data.action==='state'){if(data.previewTuckerSetup&&!tuckerSeeded){current.peaches=3;current.peachBank={count:3,units:3*engine.units(engine.BETS[current.settings.slotBetIdx]||10)};tuckerSeeded=true;}current.bonus={day:null,dayIndex:-1,streak:0};return envelope();}
  if(!/^[\da-f-]{36}$/i.test(data.requestId||''))fail('Pedido inválido.');
  const fingerprint=JSON.stringify({...data,requestId:undefined});
  if(once.has(data.requestId)){const old=once.get(data.requestId);if(old.fingerprint!==fingerprint)fail('Pedido já utilizado.');return envelope({...old.result,replayed:true});}
  const p=records.get(ref);let result;
  if(data.action==='previewFactory'){
   if(park.wheel||park.royal||park.cloverFreeSpinId)fail('Conclua a rodada antes de entrar no parque.');
   result=runForge(park,p,data.command,data.mask);
   if(data.command!=='press')p.revision++;
  }else if(data.action==='previewRide'){
   if(park.wheel||park.royal||park.cloverFreeSpinId)fail('Conclua a rodada antes de entrar no parque.');
   const now=clock(),ride=park.ferris;
   if(data.command==='build'){
    if(ride)fail('Esta atração já é sua.');
    if((park.forge?.iron??0)<IRON_PRICE)fail('Faltam barras de ferro.');
    park.forge.iron-=IRON_PRICE;
    park.ferris={since:now};
   }else if(data.command==='buy'){
    if(ride)fail('Esta atração já é sua.');
    if(p.balanceUnits<RIDE.price)fail('Saldo insuficiente.');
    p.balanceUnits-=RIDE.price;
    park.ferris={since:now};
   }else if(data.command==='collect'&&ride){
    const amount=rideIncome(ride,now);
    if(!amount)fail('Ainda não há moedas para recolher.');
    p.balanceUnits+=amount;
    ride.since=amount===RIDE.capacity?now:ride.since+amount/100*RIDE.period;
    result={collected:amount/100};
   }else fail('Ação indisponível.');
   p.revision++;
   result??={};
  }else if(data.action==='previewBalance'){
   if(!Number.isSafeInteger(data.balanceUnits)||data.balanceUnits<0||data.balanceUnits>1e12)fail('Saldo de teste inválido.');
   if(park.wheel||park.royal||park.cloverFreeSpinId||Object.values(park.passes).some(pass=>pass.started)||['clown','penalty','flying','fingo','bounce'].some(game=>p[game+'Round']))fail('Conclua a rodada antes de trocar o saldo.');
   p.balanceUnits=data.balanceUnits;p.revision++;result={};
  }else if(data.action==='entry'){
   if(!ATTRACTIONS.includes(data.game))fail('Atração indisponível.');
   if(park.passes[data.game])return envelope();
   if(data.method==='ticket'){if(park.tickets<1)fail('Você não tem ingressos.');}
   else if(data.method!=='coins'||p.balanceUnits<PRICE*100)fail('Moedas insuficientes.');
   // Authorization only. The first actual play consumes the ticket/coins atomically.
   park.passes[data.game]={method:data.method,started:false};result={};
  }else if(data.action==='spin'&&data.game==='circus'){
   if(!engine.BETS.includes(data.bet))fail('Aposta inválida.');
   if(park.wheel)fail('Gire a roleta que está pronta antes de continuar.');
   if((data.freeSpinId||park.cloverFreeSpinId)&&data.freeSpinId!==park.cloverFreeSpinId)fail('Esse giro grátis já foi utilizado em outro aparelho.');
   const base=parkRules.spinCost(park,data.bet,data.slotVersion||8);
   const guaranteed=data.cascade&&data.sure&&base>0&&!data.previewForced;
   const cost=base*(guaranteed?5:1),before=p.balanceUnits;if(before<cost)fail('Moedas insuficientes.');
   if(data.previewFullClover)park.cedros=5;
   // Forced selector spins never change the history that regulates Tony (98% control).
   const savedEconomy=data.previewForced?park.economyV6:null;
   // Explicit visual demo only: seed test history, never a real wallet.
   if(data.previewTony)park.economyV6={...controllerV6.freshEconomy(),paidUnits:cost*100};
   if(data.previewGoodLuck){park.spins=9;park.cycleWagerUnits=(park.cycleWagerUnits||0)+cost*9;Object.defineProperty(park,'_barSpins',{value:25,writable:true,configurable:true});}
   if(data.previewWheel&&!park.wheel){if((data.slotVersion||8)>=6){p.peaches=4;p.peachBank={count:4,units:cost*4};}else{park.spins=9;park.cycleWagerUnits=(park.cycleWagerUnits||0)+cost*9;}}
   const outcome=data.previewRay?rayDemo(p,park,data.bet,data.slotVersion||8):data.previewTucker?tuckerDemo(p,park,data.bet,data.slotVersion||8):data.cascade?(data.director&&!data.previewForced?directRound:drawRound)(p,park,data,rng,guaranteed,cost):parkRules.spin(p,park,data.bet,data.requestId,rng,data.slotVersion||8);
   if(data.cascade&&!data.previewForced)chargeLuck(park,outcome,data.bet,rng);
   if(data.previewForced){if(savedEconomy)park.economyV6=savedEconomy;else delete park.economyV6;}
   p.balanceUnits=before-cost+outcome.winUnits-(outcome.tony?.stolenUnits||0);p.peaches=outcome.peaches;p.peachBank=outcome.peachBank;
   p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);p.revision++;
   result={game:'circus',bet:data.bet,balanceBefore:before/100,balanceDebited:(before-cost)/100,
    baseBalance:p.balanceUnits/100,outcome,ticket:outcome.ticketAward===3};
  }else if(data.action==='fire'){
   const w=park.wheel;
   if(!w||w.id!==data.wheelId||w.shots!==data.shot-1||w.shots>=5)fail('Disparo inválido.');
   w.shots++;
   result={shots:w.shots};
   if(w.shots===5){
    const extra=parkRules.bonus(park,w.id,rng);
    p.balanceUnits+=extra;p.revision++;recordBonus(park,extra);
    result.prizeUnits=extra;
   }
  }else if(data.action==='wheel'){
   if(park.wheel?.shots!=null)fail('Use o canhão.');
   if(!park.wheel||data.wheelId!==park.wheel.id)fail('Essa roleta já foi encerrada.');
   if(!park.wheel.result){const multipliers=park.wheel.pockets?.includes(8)?[2,4,6,8,10]:[1,2,3,5,10],weights=[.34,.34,.20,.10,.02];let v=rng(),i=0;while(i<4&&v>=weights[i])v-=weights[i++];
    const multiplier=multipliers[i],pockets=park.wheel.pockets;
    const matches=pockets?.flatMap((m,j)=>m===multiplier?[j]:[])||[i];
    const index=matches[Math.min(matches.length-1,Math.floor(rng()*matches.length))];
    const winUnits=park.wheel.baseUnits*multiplier,extraUnits=park.wheel.prizeVersion===3?winUnits-park.wheel.baseUnits:winUnits;
    park.wheel.result={index,multiplier,winUnits,extraUnits};
    if(park.wheel.economyVersion===6)controllerV6.recordBonus(park,extraUnits);else controller.recordBonus(park,extraUnits);p.balanceUnits+=extraUnits;p.revision++;}
   result={wheel:structuredClone(park.wheel)};
  }else if(data.action==='royalComplete'){
   if(typeof data.quit!=='boolean')fail('Conclusão inválida.');
   const royal=parkRules.completeRoyal(park,data.roundId,data.quit);p.balanceUnits+=royal.winUnits;p.revision++;result={royal};
  }else if(data.action==='wheel-close'){
   if(!park.wheel?.result||park.wheel.id!==data.wheelId)fail('Conclua a roleta primeiro.');
   const v6=park.wheel.economyVersion===6;park.wheel=null;if(!v6){park.spins=0;park.bankUnits=0;if('cycleWagerUnits' in park)park.cycleWagerUnits=0;}result={};
  }else if(data.action==='fingo-play'){
   const pass=park.passes.fingo;
   if(!pass)fail('Escolha como entrar na atração.');
   if(park.fingo?.done)fail('Essa partida já terminou.');
   const col=data.selected;if(!Number.isInteger(col)||col<0||col>4)fail('Escolha uma entrada.');
   if(!park.fingo){charge('fingo');park.fingo={id:randomUUID(),used:0,marks:[],targets:[7,19,34,52,68],slots:[7,19,34,52,68],done:false};}
   const round=park.fingo;
   if(data.used!==round.used)fail('Sua jogada já foi atualizada.');
   const trace=paths[col][Math.floor(rng()*paths[col].length)],bin=trace.bin,number=round.slots[bin];
   if(round.targets.includes(number)&&!round.marks.includes(number))round.marks.push(number);
   round.used++;round.done=round.marks.length===5||round.used===10;
   const winUnits=round.marks.length===5?PRICE*200:0;
   if(round.done){p.balanceUnits+=winUnits;p.revision++;delete park.passes.fingo;}
   else{
    const needed=round.targets.filter(n=>!round.marks.includes(n));round.slots=Array.from({length:5},()=>1+Math.floor(rng()*75));
    const offset=Math.floor(rng()*5);needed.forEach((n,i)=>round.slots[(offset+i)%5]=n);
   }
   result={outcome:{...structuredClone(round),bin,number,winUnits,trace}};
  }else if(data.action==='fingo-close'){
   if(!park.fingo?.done)fail('A partida ainda está em andamento.');park.fingo=null;result={};
  }else if(['clown','penalty','flying','fingo','bounce'].includes(data.action)){
   const game=data.action,round=p[game+'Round'],first=!round;
   const pass=park.passes[game];if(first&&!pass)fail('Escolha como entrar na atração.');
   if(data.bet!==PRICE)fail('Esta atração usa a entrada fixa do parque.');
   const before=p.balanceUnits,oldPark=structuredClone(park),oldRecords=structuredClone([...records]);
   try{
    if(first&&pass.prepaid){p.balanceUnits+=PRICE*100;delete pass.prepaid;}
    else if(first&&pass.method==='ticket'){if(park.tickets<1)fail('Você não tem ingressos.');park.tickets--;p.balanceUnits+=PRICE*100;}
    result=await call(data);
    if(first){park.passes[game].started=true;park.passes[game].roundId=data.roundId;result.balanceBefore=before/100;}
    if(game==='fingo'&&data.move==='drop'&&result.outcome.used>=10&&!result.outcome.ended){result.outcome.ended=true;records.get(ref).fingoRound=null;}
    if(result.outcome.ended)delete park.passes[game];
   }catch(e){Object.assign(park,oldPark);records.clear();for(const [k,v]of oldRecords)records.set(k,v);throw e;}
  }else if(data.action==='settings'){
   const settings={...data.settings};for(const k of ['clownBetIdx','penaltyBetIdx','flyingBetIdx','fingoBetIdx','bounceBetIdx'])if(k in settings)settings[k]=4;
   result=await call({...data,settings});
  }else if(['recharge','bonus'].includes(data.action))result=await call(data);
  else fail('Ação indisponível nesta prévia.');
  // Keep only recent automatic press receipts in the local preview save.
  if(data.action==='previewFactory'&&data.command==='press'){
   const ids=park.pressIds??=[];
   ids.push(data.requestId);
   if(ids.length>32)once.delete(ids.shift());
  }
  const out=envelope(result);once.set(data.requestId,{fingerprint,result:structuredClone(result)});
  while(once.size>KEEP)once.delete(once.keys().next().value);
  return out;
 }
 function charge(game){const pass=park.passes[game],p=records.get(ref);if(pass.started)return;
  if(pass.method==='ticket'){if(park.tickets<1)fail('Você não tem ingressos.');park.tickets--;}
  else {if(p.balanceUnits<PRICE*100)fail('Moedas insuficientes.');p.balanceUnits-=PRICE*100;}
  pass.started=true;p.revision++;
 }
 async function atomic(data){
  const backup=structuredClone(exportState());
  try{return await run(data);}catch(e){
   records.clear();for(const [k,v]of backup.records)records.set(k,v);
   for(const k of Object.keys(park))delete park[k];Object.assign(park,backup.park);throw e;
  }
 }
 return {run:atomic,state,exportState:()=>compact({...exportState(),once:[...once]})};
}
