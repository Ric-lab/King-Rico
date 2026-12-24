import { doc, getDoc, runTransaction, serverTimestamp } from 'firebase/firestore';
import engine from './engine.cjs';
import parkEngine from './park.cjs';

const fail = (code, message) => { throw Object.assign(new Error(message), {code}); };
const requestIdPattern = /^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$/i;
export const publicPlayer = p => ({balance:p.balanceUnits/100, peaches:p.peaches, bonus:p.bonus,
  settings:p.settings, analyticsConsent:p.analyticsConsent, revision:p.revision,...(p.peachBank===undefined?{}:{peachBank:p.peachBank}),...(p.rechargeCount===undefined?{}:{rechargeCount:p.rechargeCount}),...(p.rechargeDaily===undefined?{}:{rechargeDaily:p.rechargeDaily})});
// O banco não guarda lista dentro de lista: a cascata, que tem as trincas de cada queda, vai como texto no recibo.
const pack=result=>result.outcome?.cascade?{...result,outcome:{...result.outcome,cascade:JSON.stringify(result.outcome.cascade)}}:result;
const unpack=result=>typeof result?.outcome?.cascade==='string'?{...result,outcome:{...result.outcome,cascade:JSON.parse(result.outcome.cascade)}}:result;
export const dayIndex = ms => Math.floor((ms - 10800000)/86400000);

// Firebase Spark: the browser computes the lottery. Firestore transactions persist
// and deduplicate the result; Security Rules validate ownership and bounded changes.
// This is suitable for the virtual-coin prototype, not a trusted prize economy.
export function createGameStore(db, uid, dependencies={}) {
  const transact = dependencies.transact || (fn => runTransaction(db,fn));
  const reference = dependencies.reference || (path => doc(db,...path));
  const stamp = dependencies.stamp || serverTimestamp;
  const read = dependencies.read || getDoc;
  const now = dependencies.now || Date.now;
  const rng = dependencies.rng;
  // Só a conta oficial traz o sorteio (cloud/rtp-oficial.cjs). Sem ele, esta carteira não gira nem paga bônus.
  const rtp = dependencies.lottery;
  // Regras da versão atual (cloud/rodada.mjs). Com elas, o giro e a troca de peças são os da prévia.
  const rounds = dependencies.rounds;
  const slotVersion = rounds?.VERSION || engine.SLOT_VERSION;
  const playerRef = reference(['players',uid]);
  const parkRef=reference(['players',uid,'park','state']);
  return async data => {
    const allowed={royalComplete:['action','requestId','roundId','quit'],parkBonus:['action','requestId','wheelId'],parkBonusClose:['action','requestId','wheelId'],
      bootstrap:['action','requestId','analyticsConsent'],spin:['action','requestId','game','bet','park','slotVersion','freeSpinId',...(rounds?['sure']:[])],...(rounds?{swap:['action','requestId','spinId']}:{}),
      bonus:['action','requestId'],recharge:['action','requestId','source'],settings:['action','requestId','settings','analyticsConsent']};
    if (!data || !allowed[data.action] || Object.keys(data).some(k=>!allowed[data.action].includes(k)) ||
      !requestIdPattern.test(data.requestId || '')) fail('king-rico/invalid-argument','Pedido inválido.');
    if(data.action==='spin'&&(data.slotVersion!==slotVersion||data.game!=='circus'||data.park!==true))fail('king-rico/invalid-argument','Versão do giro inválida.');
    if(data.freeSpinId!==undefined&&!requestIdPattern.test(data.freeSpinId))fail('king-rico/invalid-argument','Giro grátis inválido.');
    if(data.sure!==undefined&&data.sure!==true)fail('king-rico/invalid-argument','Giro inválido.');
    if(data.action==='swap'&&!requestIdPattern.test(data.spinId||''))fail('king-rico/invalid-argument','Troca inválida.');
    if(['parkBonus','parkBonusClose'].includes(data.action)&&!requestIdPattern.test(data.wheelId||''))fail('king-rico/invalid-argument','Bônus inválido.');
    if(data.action==='royalComplete'&&(!requestIdPattern.test(data.roundId||'')||typeof data.quit!=='boolean'))fail('king-rico/invalid-argument','Royal Rico inválido.');
    if(data.action==='recharge' && data.source!==undefined && data.source!=='home')fail('king-rico/invalid-argument','Origem de recarga inválida.');
    if(!rtp&&['spin','royalComplete','parkBonus','parkBonusClose'].includes(data.action))fail('king-rico/invalid-argument','Ação indisponível nesta carteira.');
    if (data.analyticsConsent !== undefined && typeof data.analyticsConsent !== 'boolean') fail('king-rico/invalid-argument','Preferência inválida.');
    if (data.action==='spin' && !engine.BETS.includes(data.bet)) fail('king-rico/invalid-argument','Aposta inválida.');
    const settings=data.settings || {};
    if (data.action==='settings' && (typeof settings!=='object' || Array.isArray(settings) ||
      Object.entries(settings).some(([k,v])=>!Number.isInteger(v) || v<0 || v>(['sfxLvl','vibLvl'].includes(k)?2:k==='slotBetIdx'?engine.BETS.length-1:-1))))
      fail('king-rico/invalid-argument','Ajustes inválidos.');
    const financial = ['royalComplete','parkBonus','parkBonusClose','spin','swap','bonus','recharge'].includes(data.action);
    const operationRef=financial ? reference(['players',uid,'operations',data.requestId]) : null;
    const fingerprint=JSON.stringify(Object.keys(data).sort().map(k=>[k,data[k]]));
    const execute = () => transact(async tx => {
      // Read before writing, including on SDK retries caused by another device.
      const player=await tx.get(playerRef);
      const operation=financial ? await tx.get(operationRef) : null;
      const usesPark=['bootstrap','spin','swap','royalComplete','parkBonus','parkBonusClose'].includes(data.action);
      const parkSnapshot=usesPark?await tx.get(parkRef):null,park=parkSnapshot?.exists()?parkSnapshot.data():parkEngine.fresh();let parkDirty=false;
      const parkResult=()=>usesPark?{park:parkEngine.publicState(park)}:{};
      if (operation?.exists()) {
        const saved=operation.data();
        if (saved.fingerprint!==fingerprint) fail('king-rico/already-exists','Pedido já utilizado.');
        return {...unpack(saved.result),player:publicPlayer(player.data()),...parkResult(),replayed:true};
      }
      const time=now(), isNew=!player.exists();
      if (isNew && data.action!=='bootstrap') fail('king-rico/failed-precondition','Conecte sua conta novamente.');
      // As regras do banco conferem estes campos na criação da conta, inclusive os dois últimos ajustes.
      const p=isNew ? {balanceUnits:100000,peaches:0,settings:{sfxLvl:2,vibLvl:2,slotBetIdx:3,wheelBetIdx:3,neckBetIdx:3},
        bonus:{day:null,dayIndex:-1,streak:0},analyticsConsent:data.analyticsConsent===true,
        analyticsFromCreation:data.analyticsConsent===true,createdAt:stamp(),updatedAt:stamp(),
        firstSpinAt:null,lastSpinAt:null,revision:0,lastOperationId:null} : player.data();
      let result={}, betUnits=0, winUnits=0;
      if (data.action==='bootstrap' && !isNew) return {player:publicPlayer(p),...parkResult(),isNew:false};
      if(data.action==='royalComplete'){const royal=rtp.closeRoyal(park,data.roundId,data.quit);winUnits=royal.winUnits;p.balanceUnits+=winUnits;result={royal};parkDirty=true;
      }else if(data.action==='parkBonus'){winUnits=parkEngine.bonus(park,data.wheelId,rng);rtp.recordBonus(park,winUnits);p.balanceUnits+=winUnits;result={wheel:structuredClone(park.wheel)};parkDirty=true;
      }else if(data.action==='parkBonusClose'){if(!park.wheel?.result||park.wheel.id!==data.wheelId)fail('king-rico/round-conflict','Esse bônus já foi encerrado.');const current=park.wheel.economyVersion===6;park.wheel=null;if(!current){park.spins=0;if('cycleWagerUnits' in park)park.cycleWagerUnits=0;}parkDirty=true;
      }else if(rounds&&['spin','swap'].includes(data.action)){
        const spin=data.action==='spin';
        if(spin&&p.lastSpinAt&&time-p.lastSpinAt.toMillis()<700)fail('king-rico/resource-exhausted','Aguarde antes de girar.');
        const round=rounds[data.action](p,park,data,rng);
        result=round.result;betUnits=round.cost;winUnits=result.outcome.winUnits;parkDirty=true;
        if(spin){p.lastSpinAt=stamp();p.firstSpinAt ||= stamp();}
      }else if (data.action==='spin') {
        if (p.lastSpinAt && time-p.lastSpinAt.toMillis()<700) fail('king-rico/resource-exhausted','Aguarde antes de girar.');
        if((data.freeSpinId||park.cloverFreeSpinId)&&data.freeSpinId!==park.cloverFreeSpinId)fail('king-rico/round-conflict','Esse giro grátis já foi utilizado em outro aparelho.');
        betUnits=parkEngine.spinCost(park,data.bet);
        if (p.balanceUnits<betUnits) fail('king-rico/failed-precondition','Saldo insuficiente.');
        const outcome=parkEngine.spin(p,park,data.bet,data.requestId,rng,rtp.plan(p,park,data.bet));
        rtp.recordSpin(park,outcome,data.bet);
        const before=p.balanceUnits,stolen=outcome.tony?.stolenUnits||0;
        winUnits=outcome.winUnits;p.balanceUnits=before-betUnits+winUnits-stolen;
        p.peaches=outcome.peaches;p.peachBank=outcome.peachBank;parkDirty=true;
        p.lastSpinAt=stamp();p.firstSpinAt ||= stamp();
        p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);
        result={game:data.game,bet:data.bet,balanceBefore:before/100,balanceDebited:(before-betUnits)/100,outcome,
          baseBalance:(before-betUnits+engine.units(outcome.res.win)-stolen)/100};
      } else if (data.action==='bonus') {
        const today=dayIndex(time), gap=today-p.bonus.dayIndex;
        if (gap===0) return {amount:0,player:publicPlayer(p)};
        if (gap<0) fail('king-rico/invalid-argument','Confira a data do aparelho.');
        const index=gap===1 ? p.bonus.streak%7 : 0;
        winUnits=[5000,10000,15000,20000,25000,50000,100000][index];p.balanceUnits+=winUnits;
        p.bonus={day:engine.dayKey(time),dayIndex:today,streak:index+1};
        result={amount:winUnits/100};
      } else if (data.action==='recharge') {
        const home=data.source==='home';
        if(!home && p.balanceUnits>=engine.units(engine.BETS[0])) return {amount:0,player:publicPlayer(p)};
        if(home){
          const today=dayIndex(time),daily=p.rechargeDaily,count=daily?.dayIndex===today?daily.count:0;
          if(daily?.dayIndex>today)fail('king-rico/invalid-argument','Confira a data do aparelho.');
          p.rechargeDaily={dayIndex:today,count:count+1};
        }
        winUnits=100000;p.balanceUnits+=winUnits;
        if(home)p.rechargeCount=(p.rechargeCount||0)+1;
        result={amount:winUnits/100,...(home?{source:'home',count:p.rechargeCount}:{})};
      } else if (data.action==='settings') {
        p.settings={...p.settings,...settings};
        if (data.analyticsConsent!==undefined) p.analyticsConsent=data.analyticsConsent;
      }
      if (!isNew) p.revision++;
      p.updatedAt=stamp();
      if (financial) p.lastOperationId=data.requestId;
      if(parkDirty){park.revision++;park.lastOperationId=data.requestId;park.playerRevision=p.revision;tx.set(parkRef,park);}
      result={...result,player:publicPlayer(p),...parkResult()};
      // `p` traz todos os campos salvos, inclusive rodadas de jogos antigos: nada da conta é apagado.
      tx.set(playerRef,p);
      if (financial) {
        // The immutable operation stores the outcome; the current player is
        // already read by the transaction. Avoid duplicating the player and
        // revalidating that snapshot.
        const {player:ignored,park:ignoredPark,...savedResult}=result;
        tx.set(operationRef,{action:data.action,game:data.game || (data.action==='swap'?'circus':'home'),selected:-1,
          fingerprint,betUnits,winUnits,result:pack(savedResult),createdAt:stamp(),rulesVersion:engine.RULES_VERSION});
      }
      return {...result,isNew};
    });
    try { return await execute(); }
    catch(error) {
      // A simultaneous commit can make immutable-operation Rules deny a stale
      // write before the SDK retries. Recover an already committed matching ID.
      if (financial && error.code==='permission-denied') {
        let saved;
        try {saved=await read(operationRef);} catch {throw error;}
        if (saved.exists()) {
          const operation=saved.data();
          if (operation.fingerprint!==fingerprint) fail('king-rico/already-exists','Pedido já utilizado.');
          const current=await read(playerRef);
          const currentPark=await read(parkRef);return {...unpack(operation.result),player:publicPlayer(current.data()),park:parkEngine.publicState(currentPark.exists()?currentPark.data():undefined),replayed:true};
        }
        // Another tab may have recharged or collected the daily gift with a
        // different ID. Re-read once; the daily guard then returns zero.
        if(data.action==='recharge'||data.action==='bonus') return execute();
      }
      throw error;
    }
  };
}
