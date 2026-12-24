// Carteira da prévia: moedas de teste, guardadas no próprio aparelho.
import {recordBonus} from './director.mjs';
import {LUCK_GOAL} from './cascade.mjs';
import {playOffer,playSpin,updateLevel} from './round.mjs';
import {randomUUID} from 'node:crypto';
import {Timestamp} from 'firebase/firestore';
import {COMECO,proximaAula} from './aula.mjs';
import {createGameStore,publicPlayer} from '../../cloud/store.mjs';
import parkRules from '../../cloud/park.cjs';

const fail=message=>{throw new Error(message);};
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
  if(!park.comecoCheio){park.comecoCheio=true;prepare(park,records.get(ref),COMECO,1000);}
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
   const aula=proximaAula(park,p,data);
   ({result}=playSpin(p,park,aula?{...data,force:aula}:data,rng,prepare));p.revision++;
   if(aula)result.outcome.aula=park.aula;
  }else if(data.action==='swap'){
   ({result}=playOffer(p,park,data,rng));p.revision++;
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
