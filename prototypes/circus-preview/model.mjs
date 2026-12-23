// Carteira da prévia: moedas de teste, guardadas no próprio aparelho.
import {directRound,forcedRound,recordBonus} from './director.mjs';
import {chargeLuck,LUCK_GOAL,LUCK_ON} from './cascade.mjs';
import {offerFor,playSwap} from './swap.mjs';
import {randomUUID} from 'node:crypto';
import {Timestamp} from 'firebase/firestore';
import {createGameStore,publicPlayer} from '../../cloud/store.mjs';
import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';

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
const fresh=()=>({spins:0,wheel:null});
// Seletor 🎯: deixa os contadores no ponto que a cena pede. Só mexe em moeda de teste.
function prepare(park,p,{shields,shots,luck},stake){
 if(shields!=null)park.cedros=shields;
 if(shots!=null){p.peaches=shots;p.peachBank={count:shots,units:stake*shots};}
 if(luck){park.spins=10-10/LUCK_GOAL;park.cycleWagerUnits=stake*park.spins;park.luckCarry=[];}
}
// O Quebra-cofre saiu do jogo. Quem deixou um aberto recebe o prêmio dele uma vez, sem perder nada.
function closeCoffer(p,park,rng){
 if(!park.wheel)return;
 if(p&&park.wheel.baseUnits>0){const extra=parkRules.bonus(park,park.wheel.id,rng);p.balanceUnits+=extra;recordBonus(park,extra);}
 park.wheel=null;
}
export function createPreview(saved={},rng=Math.random,clock=Date.now){
 saved=compact(saved);
 const records=new Map(saved.records||[]),park=saved.park||fresh();
 const ref='players/preview';
 closeCoffer(records.get(ref),park,rng);
 const deps={reference:p=>p.join('/'),stamp:()=>Timestamp.fromMillis(clock()),now:clock,rng,read:async p=>snap(p),
  transact:async fn=>{const writes=new Map();const result=await fn({get:async p=>snap(p),set:(p,v)=>writes.set(p,v)});for(const [p,v]of writes)records.set(p,v);return result;}};
 function snap(path){const value=structuredClone(records.get(path));if(value&&path===ref)for(const k of ['createdAt','updatedAt','lastSpinAt','firstSpinAt'])if(value[k])value[k]=new Timestamp(value[k].seconds,value[k].nanoseconds);return {exists:()=>records.has(path),data:()=>value};}
 const call=createGameStore(null,'preview',deps);
 const player=()=>publicPlayer(records.get(ref));
 const state=()=>parkRules.publicState(park);
 function envelope(extra={}){updateLevel(park,records.get(ref).balanceUnits);return {...extra,player:player(),park:state()};}
 const exportState=()=>({records:[...records],park});
 const once=new Map(saved.once||[]);
 async function run(data){
  if(!records.has(ref)){await call({action:'bootstrap',requestId:randomUUID()});records.get(ref).balanceUnits=saved.initialBalanceUnits??500000;}
  // Preview only: every page load offers a fresh scratch card and test credit.
  // The production store/calendar remain unchanged; repeated claims within the
  // same visit still use the normal saved daily guard and immutable receipt.
  if(data.action==='state'){records.get(ref).bonus={day:null,dayIndex:-1,streak:0};return envelope();}
  if(!/^[\da-f-]{36}$/i.test(data.requestId||''))fail('Pedido inválido.');
  const fingerprint=JSON.stringify({...data,requestId:undefined});
  if(once.has(data.requestId)){const old=once.get(data.requestId);if(old.fingerprint!==fingerprint)fail('Pedido já utilizado.');return envelope({...old.result,replayed:true});}
  const p=records.get(ref);let result;
  if(data.action==='previewBalance'){
   if(!Number.isSafeInteger(data.balanceUnits)||data.balanceUnits<0||data.balanceUnits>1e12)fail('Saldo de teste inválido.');
   if(park.cloverFreeSpinId)fail('Conclua a rodada antes de trocar o saldo.');
   p.balanceUnits=data.balanceUnits;p.revision++;result={};
  }else if(data.action==='spin'&&data.game==='circus'){
   if(!engine.BETS.includes(data.bet))fail('Aposta inválida.');
   if((data.freeSpinId||park.cloverFreeSpinId)&&data.freeSpinId!==park.cloverFreeSpinId)fail('Esse giro grátis já foi utilizado em outro aparelho.');
   const base=parkRules.spinCost(park,data.bet),guaranteed=!!data.sure&&base>0&&!data.force;
   const cost=base*(guaranteed?5:1),before=p.balanceUnits;if(before<cost)fail('Moedas insuficientes.');
   if(data.force)prepare(park,p,data.force,engine.units(data.bet));
   const outcome=data.force?forcedRound(p,park,data,rng):directRound(p,park,data,rng,guaranteed,cost);
   // Os testes ainda montam um Good Luck, para ele continuar inteiro enquanto está desligado.
   chargeLuck(park,outcome,data.bet,rng,LUCK_ON||!!data.force?.luck);
   p.balanceUnits=before-cost+outcome.winUnits-(outcome.tony?.stolenUnits||0);p.peaches=outcome.peaches;p.peachBank=outcome.peachBank;
   // Girar de novo deixa a troca anterior para trás. A joia continua guardada.
   delete park.offer;
   const offer=offerFor(outcome,data.bet,data.requestId,park.cedros);
   // Giro montado: as peças combinadas que a cascata não usou caem depois da troca.
   const used=outcome.cascade?.steps.reduce((n,s)=>n+s.from.filter(i=>i<0).length,0)||0;
   if(offer){park.offer=data.force?.refill?{...offer,refill:data.force.refill.slice(used)}:offer;outcome.offer={id:offer.id,a:offer.a,b:offer.b};}
   p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);p.revision++;
   result={game:'circus',bet:data.bet,balanceBefore:before/100,balanceDebited:(before-cost)/100,baseBalance:p.balanceUnits/100,outcome};
  }else if(data.action==='swap'){
   const offer=park.offer;
   if(!offer||offer.id!==data.spinId)fail('Essa troca já passou. Gire de novo.');
   if(!(p.peaches>0))fail('Junte 3 joias iguais para trocar peças.');
   const before=p.balanceUnits,{grid,round,cedarLines}=playSwap(offer,rng),cedarAward=Math.min(5-(park.cedros||0),cedarLines.length);
   delete park.offer;p.peaches--;park.cedros=(park.cedros||0)+cedarAward;p.balanceUnits+=round.units;p.revision++;recordBonus(park,round.units);
   const res={...engine.evaluate(grid,offer.bet),win:round.units/100};
   const outcome={grid,res,cascade:round,winUnits:round.units,peaches:p.peaches,feature:null,cedarLines,cedarAward,triples:round.steps.reduce((n,s)=>n+s.lines.length,0),swap:{a:offer.a,b:offer.b}};
   result={game:'circus',bet:offer.bet,balanceBefore:before/100,balanceDebited:before/100,baseBalance:p.balanceUnits/100,outcome};
  }else if(['settings','recharge','bonus'].includes(data.action))result=await call(data);
  else fail('Ação indisponível nesta prévia.');
  const out=envelope(result);once.set(data.requestId,{fingerprint,result:structuredClone(result)});
  while(once.size>KEEP)once.delete(once.keys().next().value);
  return out;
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
