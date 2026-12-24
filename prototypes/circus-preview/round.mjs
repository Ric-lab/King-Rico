// Uma rodada e uma troca, do débito ao crédito. A prévia (model.mjs) e a conta Google (cloud/store.mjs) usam estas
// mesmas funções: só muda onde o resultado é guardado. Quem chama já conferiu saldo de outra aba, recibo e repetição.
import {directRound,forcedRound,recordBonus} from './director.mjs';
import {chargeLuck,LUCK_ON} from './cascade.mjs';
import {offerFor,playSwap} from './swap.mjs';
import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';

const fail=(code,message)=>{throw Object.assign(new Error(message),{code:'king-rico/'+code});};
// Nível por saldo, em centavos. Nunca desce.
const FIRST_UNLOCK=600000,LEVEL_STEP=100000;
export function updateLevel(park,balance){
 const reached=balance<FIRST_UNLOCK?1:2+Math.floor((balance-FIRST_UNLOCK)/LEVEL_STEP);
 park.coinLevel=Math.max(park.coinLevel||1,reached);
 park.nextLevelCoins=(FIRST_UNLOCK+(park.coinLevel-1)*LEVEL_STEP)/100;
 delete park.slotPhase;
 return park;
}
// `prepare` arruma os contadores para um giro montado (seletor 🎯 e testes). Só a prévia passa.
export function playSpin(p,park,data,rng,prepare){
 if(!engine.BETS.includes(data.bet))fail('invalid-argument','Aposta inválida.');
 if((data.freeSpinId||park.cloverFreeSpinId)&&data.freeSpinId!==park.cloverFreeSpinId)fail('round-conflict','Esse giro grátis já foi utilizado em outro aparelho.');
 const base=parkRules.spinCost(park,data.bet),guaranteed=!!data.sure&&base>0&&!data.force;
 const cost=base*(guaranteed?5:1),before=p.balanceUnits;if(before<cost)fail('failed-precondition','Moedas insuficientes.');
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
 p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);
 return {cost,result:{game:'circus',bet:data.bet,balanceBefore:before/100,balanceDebited:(before-cost)/100,baseBalance:p.balanceUnits/100,outcome}};
}
export function playOffer(p,park,data,rng){
 const offer=park.offer;
 if(!offer||offer.id!==data.spinId)fail('round-conflict','Essa troca já passou. Gire de novo.');
 if(!(p.peaches>0))fail('failed-precondition','Junte 3 joias iguais para trocar peças.');
 const before=p.balanceUnits,{grid,round,cedarLines}=playSwap(offer,rng),cedarAward=Math.min(5-(park.cedros||0),cedarLines.length);
 delete park.offer;p.peaches--;park.cedros=(park.cedros||0)+cedarAward;p.balanceUnits+=round.units;recordBonus(park,round.units);
 const res={...engine.evaluate(grid,offer.bet),win:round.units/100};
 const outcome={grid,res,cascade:round,winUnits:round.units,peaches:p.peaches,feature:null,cedarLines,cedarAward,triples:round.steps.reduce((n,s)=>n+s.lines.length,0),swap:{a:offer.a,b:offer.b}};
 return {cost:0,result:{game:'circus',bet:offer.bet,balanceBefore:before/100,balanceDebited:before/100,baseBalance:p.balanceUnits/100,outcome}};
}
