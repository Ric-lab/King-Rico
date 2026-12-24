// Diretor: escolhe a cena do próximo giro. Não existe sorteio por meta de retorno (RTP) aqui.
// Ele nunca inventa resultado. Sorteia rodadas pelas regras da slot até achar uma da cena pedida.
// Só moedas de teste. Não usar com carteira paga: aqui a chance depende do saldo do jogador.
import engine from '../../cloud/engine.cjs';
import parkRules from '../../cloud/park.cjs';
import villains from '../../cloud/villains.cjs';
import {cascade,settle,SUPER,MEGA,MAX} from './cascade.mjs';
import {STOCK} from './swap.mjs';

// Prêmio de cada cena, em apostas, até a explosão. Todo prêmio devolve pelo menos a aposta; o bis vem por cima.
export const PRIZE={pequeno:[1,2],medio:[2,6],grande:[6,20],festa:[20,45],super:[1.5,9],mega:[5,20],max:[45,80]};
// Peso de cada cena por momento, e quantos giros vazios seguidos ele aceita.
export const MOOD={
 ajuda:{nada:38,pequeno:28,medio:26,grande:8,seca:2},
 sobe:{nada:57,pequeno:24,medio:16,grande:3,seca:3},
 desce:{nada:81,pequeno:14,medio:4,grande:1,seca:5},
 livre:{nada:82,pequeno:11,medio:6,grande:1,seca:6}
};
// De quantos em quantos giros cada visita aparece.
export const EVERY={bala:[11,16],escudo:[30,48],vilao:[18,30],festa:[45,75],super:[20,30],mega:[130,190]};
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
 if(p.peaches<STOCK)d.next.bala=Math.min(d.next.bala,EVERY.bala[1]); // Usou uma joia: a próxima volta ao ritmo comum.
 if(d.dry>=MOOD[now].seca)return weighted({pequeno:55,medio:38,grande:7},rng);
 const due=Object.keys(d.next).filter(k=>d.next[k]<=0).sort((a,b)=>d.next[a]-d.next[b]);
 for(const k of due){
  // A festa espera a onda parar de descer. O MEGA não: a descida é longa e ele quase não apareceria. Sem rede, os dois são raros.
  if(k==='festa'&&now==='desce'||(k==='festa'||k==='mega')&&now==='livre'&&rng()<.95)continue;
  if(k==='vilao'){
   const kind=villain(p,park,now,rng);
   if(kind)return kind;
   d.next.vilao=5;
   continue;
  }
  return k==='festa'&&rng()<.25?'max':k; // Uma em cada quatro festas é MAX.
 }
 return weighted(MOOD[now],rng);
}
const BLAST={super:SUPER,mega:MEGA,max:MAX};
const VILLAINS=['tony','tucker','ray'],has=(round,times)=>round?.steps.some(s=>s.blast?.times===times);
// O que a rodada paga até a primeira explosão. A faixa da cena vale para essa parte: se o bis entrasse na conta,
// as rodadas com bis passariam do limite e seriam as descartadas.
export function untilBlast(round){
 const i=round.steps.findIndex(s=>s.blast);
 return i<0?round.baseUnits:round.steps.slice(0,i+1).reduce((n,s)=>n+s.units,0);
}
function candidate(p,park,data,rng,scene){
 const state=structuredClone(park);
 const villain=VILLAINS.includes(scene)?()=>({kind:scene}):null;
 // MAX: nove peças iguais saem 1 vez em 15.000, então a grade já vem montada, de capas ou de moedas. O valor é o da regra.
 const ready=scene==='max'?Array(9).fill(rng()<.5?10:2):null;
 return {x:parkRules.spin(p,state,data.bet,data.requestId,rng,{villain,ready,stock:true}),state};
}
// O escudo barrou o vilão e fechou uma trinca (dono, 23/12): ela segue a rodada comum, com roleta e cascata,
// e a roleta traz um valor que devolve pelo menos a aposta.
function defended(x,bet,rng,spinX){
 if(!x.defense)return;
 const stake=engine.units(bet),round=cascade(x.grid,bet,rng,1);
 const factors=[1,2,5].filter(n=>round.baseUnits*n>=stake&&round.baseUnits*n<stake*6);
 settle(x,round,spinX||factors[Math.floor(rng()*factors.length)]||1);
}
function fits({x},scene,stake,rng,bet){
 if(VILLAINS.includes(scene)){defended(x,bet,rng);return true;}
 const ammo=x.res.peach.length>0,shield=x.cedarLines?.length>0;
 if(scene==='bala'||scene==='escudo'){
  if(scene==='bala'?!ammo||shield:!shield||ammo)return false;
  settle(x,cascade(x.grid,bet,rng,1),1);
  return x.winUnits===0||x.winUnits>=stake;
 }
 if(ammo||shield)return false;
 if(scene==='nada'){
  if(x.res.win)return false;
  settle(x,cascade(x.grid,bet,rng,1),1);
  return true;
 }
 if(!x.res.win)return false;
 const [low,high]=PRIZE[scene],round=cascade(x.grid,bet,rng,1),units=untilBlast(round);
 if(BLAST[scene]&&round.steps.find(s=>s.blast)?.blast.times!==BLAST[scene])return false;
 const factors=[1,2,5,10].filter(n=>units*n>=stake*low&&units*n<stake*high);
 if(!factors.length)return false;
 settle(x,round,factors[Math.floor(rng()*factors.length)]);
 return true;
}
export function directRound(p,park,data,rng,guaranteed,cost){
 const balance=p.balanceUnits,stake=engine.units(data.bet);
 const d=structuredClone(park.director)||fresh(balance,rng);
 // O salvo pode ter visita que mudou de nome ou que ainda não existia.
 d.next=Object.fromEntries(Object.entries(EVERY).map(([k,v])=>[k,d.next[k]??between(v,rng)]));
 // Recarga, presente e saldo do seletor mudam o ponto de partida, não contam como sorte.
 d.anchor=Math.max(stake,d.anchor+balance-d.last);
 const now=mood(d,balance,stake),free=cost===0;
 const scene=chooseScene(d,p,park,{now,free,guaranteed},rng);
 let found=null,played=scene;
 for(const goal of [scene,'pequeno']){
  if(goal==='tony'&&villains.tonyLimit(p,park,data.bet)<stake)continue; // sem saldo não há o que levar
  for(let i=0;i<TRIES&&!found;i++){
   const c=candidate(p,park,data,rng,goal);
   if(fits(c,goal,stake,rng,data.bet))found=c;
  }
  played=goal;
  if(found)break;
 }
 if(!found)throw Error('Não foi possível preparar o giro. Nenhuma moeda foi debitada.');
 const {x,state}=found;
 const visit=VILLAINS.includes(played)?'vilao':played==='max'?'festa':played;
 // Com as joias cheias a trinca delas dá giro grátis, então vem no ritmo do escudo.
 if(EVERY[visit])d.next[visit]=between(EVERY[visit==='bala'&&x.peaches>=STOCK?'escudo':visit],rng);
 // Também quando saiu por conta própria.
 for(const name of ['super','mega'])if(has(x.cascade,BLAST[name]))d.next[name]=between(EVERY[name],rng);
 if(visit==='festa')d.next.vilao=Math.max(d.next.vilao,6);
 if(!free&&!guaranteed)d.dry=x.winUnits>=stake?0:d.dry+1;
 d.last=balance-cost+x.winUnits-(x.tony?.stolenUnits||0);
 state.director=d;
 x.scene=played;
 for(const key of Object.keys(park))if(!(key in state))delete park[key];
 Object.assign(park,state);
 return x;
}
// Giro montado, para o seletor 🎯 e os testes: a grade ou o vilão já vêm escolhidos e o resto segue a regra normal.
// `refill` são os símbolos que caem na cascata, na ordem. Acabando, o sorteio volta ao normal.
export function forcedRound(p,park,data,rng){
 const {villain,grid,spinX,refill=[]}=data.force,queue=refill.map(s=>(engine.CASH.indexOf(s)+.5)/engine.CASH.length);
 const x=parkRules.spin(p,park,data.bet,data.requestId,rng,{ready:grid,stock:true,villain:villain?()=>({kind:villain}):null});
 const next=()=>queue.shift()??rng();
 if(villain)defended(x,data.bet,next,spinX);
 else settle(x,cascade(x.grid,data.bet,next,1,refill.length?null:undefined),spinX||1);
 x.scene='montado';
 return x;
}
// A troca faz parte da onda: o prêmio conta como ganho e encerra a seca.
export function recordBonus(park,units){if(park.director){park.director.last+=units;park.director.dry=0;}}
