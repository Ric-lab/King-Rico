'use strict';
// Uma rodada da slot: grade, escudos, balas, vilões, giro grátis e prêmio das 5 balas.
// Quem decide a cena é o diretor (prototypes/circus-preview/director.mjs) ou, só na versão oficial, rtp-oficial.cjs.
const engine=require('./engine.cjs');
const {villainRound}=require('./villains.cjs');
const METER_SPINS=10,BONUS_SHARE=.20;
const POCKETS=[10,2,4,2,6,4,2,8,4,2,6,4,2];
// `tickets` e `passes` não têm uso no jogo: as regras do banco exigem os campos no documento da conta.
const fresh=()=>({version:1,revision:0,lastOperationId:null,tickets:0,spins:0,wheel:null,passes:{}});
const publicState=s=>({...structuredClone(s||fresh()),meterSpins:METER_SPINS});
const secure=()=>crypto.getRandomValues(new Uint32Array(1))[0]/2**32;
const fail=(code,message)=>{throw Object.assign(new Error(message),{code:'king-rico/'+code});};
function spinCost(s,bet){
 const stake=engine.units(bet);
 if(!s.cloverFreeBetUnits)return stake;
 if(s.cloverFreeBetUnits!==stake)fail('round-conflict','O giro grátis mantém a aposta que o gerou.');
 return 0;
}
// plan.villain(): {kind,budget} quando o giro é visita de vilão.
// plan.ready: grade já escolhida. plan.meter: barra do Good Luck da versão oficial (na prévia ela enche por trincas).
// plan.stock: a joia fica guardada até o jogador usar (prévia), sem bônus das 5. Com 5 guardadas, a trinca dela dá giro grátis.
// Na prévia, o escudo que barra um vilão também fecha uma trinca.
function spin(p,s,bet,id,rng,{villain=null,ready=null,meter=null,stock=false}={}){
 if(s.wheel)fail('round-conflict','Conclua a rodada bônus antes de girar novamente.');
 if(s.royal)fail('round-conflict','Conclua o Royal Rico antes de girar.');
 rng||=secure;
 const free=spinCost(s,bet)===0;
 s.cedros??=0;
 if(s.spins>=10){s.spins=0;s.cycleWagerUnits=0;}
 s.cycleWagerUnits??=0;
 const visit=villain?.(rng);
 let x;
 if(visit)x=villainRound(p,s,bet,visit.kind,rng,visit.budget,stock);
 else{
  const {wheelUnits,...round}=engine.slot(bet,p.peaches,rng,p.peachBank,{ready,stock,meter:meter?.(rng)});
  const cedarLines=engine.ALL_LINES.flatMap((line,i)=>line.every(c=>round.grid[c]===engine.SHIELD)?[i]:[]);
  const cedarAward=Math.min(5-s.cedros,cedarLines.length);
  x={...round,parkVersion:1,ticketAward:0,cedarAward,cedarLines};
  // Escudos cheios: a trinca vira giro grátis com a mesma aposta. Na prévia, joias cheias também (dono, 23/12).
  if(s.cedros===5&&cedarLines.length||stock&&p.peaches===engine.SHOT_GOAL&&round.res.peach.length){s.cloverFreeBetUnits=engine.units(bet);s.cloverFreeSpinId=id;x.freeSpinAward=true;}
  s.cedros+=cedarAward;
  if(wheelUnits>0)s.wheel={id,roundId:id,prizeVersion:4,economyVersion:6,baseUnits:Math.max(1,Math.round(wheelUnits*BONUS_SHARE)),pockets:[...POCKETS],result:null};
 }
 if(free)x.freeSpin=true;
 if(!x.freeSpinAward){delete s.cloverFreeBetUnits;delete s.cloverFreeSpinId;}
 return x;
}
// Prêmio das 5 balas. Contas reais podem ter um prêmio salvo de versão anterior: ele mantém a tabela com que nasceu.
function bonus(s,wheelId,rng=secure){
 const w=s.wheel;if(!w||w.id!==wheelId)fail('round-conflict','Esse bônus já foi encerrado.');
 if(w.result)return 0;
 const weights=[.34,.34,.20,.10,.02],multipliers=w.pockets?.includes(8)?[2,4,6,8,10]:[1,2,3,5,10];
 let v=rng(),i=0;while(i<4&&v>=weights[i])v-=weights[i++];
 const multiplier=multipliers[i],matches=w.pockets.flatMap((m,j)=>m===multiplier?[j]:[]);
 const index=matches[Math.min(matches.length-1,Math.floor(rng()*matches.length))],winUnits=w.baseUnits*multiplier;
 w.result={index,multiplier,winUnits,extraUnits:w.prizeVersion===4?winUnits:winUnits-w.baseUnits};
 return w.result.extraUnits;
}
module.exports={METER_SPINS,POCKETS,fresh,publicState,spinCost,spin,bonus};
