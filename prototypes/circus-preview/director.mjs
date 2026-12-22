// Diretor: escolhe a cena do próximo giro em vez de sortear por RTP.
// Ele nunca inventa resultado. Sorteia rodadas pelas regras da slot até achar uma da cena pedida.
// Só moedas de teste. Não usar com carteira paga: aqui a chance depende do saldo do jogador.
import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';
import controllerV6 from '../../cloud/circus-control-v6.cjs';
import profile from '../../cloud/circus-profile.cjs';
import {cascade} from './cascade.mjs';

// Prêmio de cada cena, em apostas. Todo prêmio devolve pelo menos a aposta.
export const PRIZE={pequeno:[1,2],medio:[2,6],grande:[6,20],festa:[20,45],super:[50,90]};
// Peso de cada cena por momento, e quantos giros vazios seguidos ele aceita.
export const MOOD={
 ajuda:{nada:38,pequeno:28,medio:26,grande:8,seca:2},
 sobe:{nada:52,pequeno:26,medio:18,grande:4,seca:3},
 desce:{nada:73,pequeno:18,medio:8,grande:1,seca:5},
 livre:{nada:77,pequeno:13,medio:8,grande:2,seca:6}
};
// De quantos em quantos giros cada visita aparece.
export const EVERY={bala:[9,14],escudo:[30,48],vilao:[18,30],festa:[45,75]};
const SURE={medio:82,grande:16,festa:2};
const TRIES=1500;

const between=([a,b],rng)=>a+Math.floor(rng()*(b-a+1));
function weighted(weights,rng){
 const names=Object.keys(PRIZE).concat('nada').filter(k=>weights[k]);
 let r=rng()*names.reduce((n,k)=>n+weights[k],0);
 for(const k of names){r-=weights[k];if(r<0)return k;}
 return names.at(-1);
}
function fresh(balance,rng){
 return {phase:'sobe',anchor:balance,last:balance,dry:0,next:Object.fromEntries(Object.entries(EVERY).map(([k,v])=>[k,between(v,rng)]))};
}
// A onda: o saldo sobe até o topo, desce até perto do começo e recomeça um pouco acima.
export function mood(d,balance,stake){
 const height=Math.min(d.anchor*.35,stake*40);
 if(d.phase==='sobe'&&balance>=d.anchor+height)d.phase='desce';
 else if(d.phase==='desce'&&balance<=d.anchor+height*.1){d.phase='sobe';d.anchor=balance;}
 if(stake>d.anchor/12)return 'livre'; // Aposta alta demais joga sem rede.
 return d.phase==='sobe'&&balance<d.anchor-height*.4?'ajuda':d.phase;
}
function villain(p,park,now,rng){
 const kinds=[];
 if(p.peaches>0)kinds.push('tucker');
 if(park.cedros>0)kinds.push('ray');
 // Na subida o Tony só vem quando há escudo para barrar.
 if(now==='desce'||now==='livre')kinds.push('tony','tony','tony');
 else if(park.cedros>0)kinds.push('tony','tony');
 return kinds[Math.floor(rng()*kinds.length)];
}
export function chooseScene(d,p,park,{now,free,guaranteed},rng){
 if(guaranteed)return weighted(SURE,rng);
 if(free)return weighted({pequeno:40,medio:45,grande:15},rng);
 for(const k of Object.keys(d.next))d.next[k]--;
 if(d.dry>=MOOD[now].seca)return weighted({pequeno:55,medio:38,grande:7},rng);
 const due=Object.keys(d.next).filter(k=>d.next[k]<=0).sort((a,b)=>d.next[a]-d.next[b]);
 for(const k of due){
  if(k==='festa'&&(now==='desce'||now==='livre'&&rng()<.95))continue;
  if(k==='vilao'){
   const kind=villain(p,park,now,rng);
   if(kind)return kind;
   d.next.vilao=5;
   continue;
  }
  return k==='festa'&&rng()<.1?'super':k;
 }
 return weighted(MOOD[now],rng);
}
const VILLAINS=['tony','tucker','ray'];
function candidate(p,park,data,rng,scene,stake){
 const state=structuredClone(park);
 Object.defineProperty(state,'_barSpins',{value:park._barSpins,writable:true,configurable:true});
 const memory=state.economyV6;
 // O primeiro número do sorteio decide se há vilão. O histórico de RTP não opina mais.
 state.economyV6={...controllerV6.freshEconomy(),paidUnits:scene==='tony'?stake*100:0};
 const first={tony:0,tucker:profile.RES_P_V9*.5,ray:profile.RES_P_V9*1.5}[scene]??.999;
 let started=false;
 const x=parkRules.spin(p,state,data.bet,data.requestId,()=>started?rng():(started=true,first),data.slotVersion,!data.previewForced);
 state.economyV6=memory;
 return {x,state};
}
function fits({x},scene,stake,rng,bet,version){
 if(VILLAINS.includes(scene))return !!x[scene]&&finish(x,1,rng,bet,version);
 if(x.tony||x.tucker||x.ray)return false;
 const ammo=x.res.peach.length>0,shield=x.cedarLines?.length>0;
 if(scene==='bala'||scene==='escudo'){
  if(x.feature||(scene==='bala'?!ammo||shield:!shield||ammo))return false;
  return finish(x,1,rng,bet,version)&&(x.winUnits===0||x.winUnits>=stake);
 }
 if(ammo||shield)return false;
 if(scene==='nada')return !x.feature&&!x.res.win&&finish(x,1,rng,bet,version);
 const [low,high]=PRIZE[scene];
 // Barra cheia: o Good Luck entra no lugar de um prêmio médio ou maior.
 if(x.feature)return scene!=='pequeno'&&x.winUnits>=stake*2&&x.winUnits<=stake*high;
 if(!x.res.win)return false;
 const round=cascade(x.grid,bet,version,rng,1);
 const factors=[1,2,5,10].filter(n=>round.baseUnits*n>=stake*low&&round.baseUnits*n<stake*high);
 if(!factors.length)return false;
 settle(x,round,factors[Math.floor(rng()*factors.length)]);
 return true;
}
function settle(x,round,spinX){
 round.spinX=spinX;round.units=round.baseUnits*spinX;
 x.cascade=round;x.winUnits=round.units;x.res.win=round.units/100;
}
function finish(x,spinX,rng,bet,version){
 // Defesas e roubos usam a apresentação própria, sem cascata.
 if(!x.tony&&!x.tucker&&!x.ray)settle(x,cascade(x.grid,bet,version,rng,1),spinX);
 return true;
}
export function directRound(p,park,data,rng,guaranteed,cost){
 const balance=p.balanceUnits,stake=engine.units(data.bet);
 const d=structuredClone(park.director)||fresh(balance,rng);
 // Recarga, presente e saldo do seletor mudam o ponto de partida, não contam como sorte.
 d.anchor=Math.max(stake,d.anchor+balance-d.last);
 const now=mood(d,balance,stake),free=cost===0;
 const scene=chooseScene(d,p,park,{now,free,guaranteed},rng);
 let found=null,played=scene;
 for(const goal of [scene,'pequeno']){
  for(let i=0;i<TRIES&&!found;i++){
   const c=candidate(p,park,data,rng,goal,stake);
   if(fits(c,goal,stake,rng,data.bet,data.slotVersion))found=c;
  }
  played=goal;
  if(found)break;
 }
 if(!found)throw Error('Não foi possível preparar o giro. Nenhuma moeda foi debitada.');
 const {x,state}=found;
 const visit=VILLAINS.includes(played)?'vilao':played==='super'?'festa':played;
 if(EVERY[visit])d.next[visit]=between(EVERY[visit],rng);
 if(visit==='festa')d.next.vilao=Math.max(d.next.vilao,6);
 if(!free&&!guaranteed)d.dry=x.winUnits>=stake?0:d.dry+1;
 d.last=balance-cost+x.winUnits-(x.tony?.stolenUnits||0);
 controllerV6.recordSpin(state,x,data.bet);
 if(guaranteed)state.economyV6.wageredUnits+=cost-stake;
 if(state.wheel)state.wheel.shots=0;
 state.director=d;
 x.scene=played;
 for(const key of Object.keys(park))if(!(key in state))delete park[key];
 Object.assign(park,state);park._barSpins=state._barSpins;
 return x;
}
// O cofrinho faz parte da onda: o prêmio conta como ganho.
export function recordBonus(park,units){if(park.director)park.director.last+=units;}
