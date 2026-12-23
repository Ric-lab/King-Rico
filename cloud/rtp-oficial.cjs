'use strict';
// SÓ VERSÃO OFICIAL (conta Google). NÃO É O JOGO ATUAL: na prévia quem escolhe a cena é o diretor.
// Mantém o sorteio com meta de retorno enquanto o diretor não existir para contas reais, porque
// as regras do banco conferem este histórico em cada giro. Não copiar daqui para a prévia.
const engine=require('./engine.cjs');
const {tonyLimit}=require('./villains.cjs');
const TARGET=980,RESOURCE_P=.008,BAR_P=.12;
const fresh=()=>({version:1,rounds:0,wageredUnits:0,paidUnits:0,tigerUnits:0});
function budget(s,bet){
 const e=s.economyV6||fresh(),charged=s.cloverFreeBetUnits?0:engine.units(bet);
 return Math.max(0,e.paidUnits-e.tigerUnits-Math.floor(((e.wageredUnits+charged)*TARGET+999)/1000));
}
// Decisões que a versão oficial entrega para park.spin.
function plan(p,s,bet){
 const stake=engine.units(bet);
 return {
  villain(rng){
   const extra=budget(s,bet),draw=rng();
   const tony=tonyLimit(p,s,bet,extra)>=stake?.012+.07*Math.min(1,extra/(stake*40))+.22*Math.min(1,Math.max(0,extra-stake*60)/(stake*120)):0;
   const kind=draw<tony?'tony':draw<tony+RESOURCE_P?'tucker':draw<tony+2*RESOURCE_P?'ray':null;
   return kind&&{kind,budget:extra};
  },
  meter:rng=>fired=>{
   if(rng()>=1-BAR_P&&s.spins<(fired?9:10)){s.spins++;s.cycleWagerUnits+=stake;}
   return s.spins===10?s.cycleWagerUnits:0;
  }
 };
}
function recordSpin(s,x,bet){
 const e=s.economyV6||fresh();
 s.economyV6={...e,rounds:e.rounds+1,wageredUnits:e.wageredUnits+(x.freeSpin?0:engine.units(bet)),paidUnits:e.paidUnits+x.winUnits,tigerUnits:e.tigerUnits+(x.tony?.stolenUnits||0)};
}
function recordBonus(s,extra){
 // Prêmio salvo de versão anterior usa o histórico antigo da própria conta.
 const ledger=s.wheel?.economyVersion===6?'economyV6':'economy';
 if(extra&&s[ledger])s[ledger]={...s[ledger],paidUnits:s[ledger].paidUnits+extra};
}
// Royal Rico saiu do jogo. Conta real que ficou com um aberto recebe o que ele já tinha decidido.
function closeRoyal(s,roundId,quit=false){
 const round=s.royal;
 if(!round||round.id!==roundId)throw Object.assign(new Error('Esse Royal Rico já foi encerrado.'),{code:'king-rico/round-conflict'});
 const winUnits=!quit&&round.won?round.betUnits*10:0;
 delete s.royal;
 if(s.economyV6)s.economyV6={...s.economyV6,paidUnits:s.economyV6.paidUnits+winUnits};
 return {...round,won:winUnits>0,quit,winUnits};
}
module.exports={budget,plan,recordSpin,recordBonus,closeRoyal};
