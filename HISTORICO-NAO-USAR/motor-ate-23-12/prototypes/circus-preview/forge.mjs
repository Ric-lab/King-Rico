// ANTIGO, AINDA LIGADO (docs/JOGO-ATUAL.md). Não é referência do jogo e não deve crescer.
export const IRON_PRICE=30;
export const freshForge=()=>({iron:0,power:0,speed:0,auto:0,rows:[0,0,0],turn:0,total:0});
export const cycleMs=f=>2400-100*f.speed;
const routes=['Triturador','Salto duplo','Portais','Cascata','Carrossel','Resfriamento'];
// Each deeper seam changes the order, heights and timing of the six machines.
const seams=[
 [1,2,3,4,5,6],[4,1,5,3,6,2],[5,6,2,1,3,4],
 [3,5,4,6,2,1],[6,3,1,2,4,5],[2,4,3,5,1,6]
];
let start=0;
export const stages=seams.flatMap((order,depth)=>order.map((route,index)=>{
 const n=6*depth+index;
 const goal=150+100*n+60*n*n;
 const stage={name:routes[route-1],route,depth,start,goal};
 start+=goal;
 return stage;
}));
export function stageOf(f){
 let phase=1;
 while(phase<stages.length&&(f.total??0)>=stages[phase].start)phase++;
 return phase;
}
const prices={
 power:[1500,4000,8500,16000,30000,50000,85000,140000,225000,350000],
 speed:[1200,3000,6000,12000,22000,39000,65000,105000,170000,270000],
 auto:[25000,80000,200000,500000]
};
const unlocks={power:[1,3,6,9,12,15,19,23,27,32],speed:[1,2,5,8,11,14,17,21,25,30],auto:[6,14,22,30]};
export const intervals=[0,10,6,4,2];
export function upgradeFor(f,key){
 if(!Object.hasOwn(prices,key))throw Error('Melhoria inválida.');
 const level=f[key]??0;
 return {level,cost:prices[key][level],phase:unlocks[key][level]};
}
export function autoLane(f){
 const period=intervals[f.auto??0];
 return period&&(f.turn+1)%period===0?1<<(Math.floor(f.turn/period)%5):0;
}
export const count=bits=>bits.toString(2).replaceAll('0','').length;

export function runForge(park,player,command,mask){
 const f=park.forge??=freshForge();
 if(command==='press'){
  if(!Number.isInteger(mask)||mask<0||mask>31)throw Error('Posição inválida.');
  const feed=mask|autoLane(f);
  const produced=count(f.rows.pop())*(1+f.power);
  f.rows.unshift(feed);
  f.turn++;
  f.total=(f.total??0)+produced;
  f.iron+=produced;
  return {produced};
 }
 const {level,cost,phase}=upgradeFor(f,command);
 if(!cost)throw Error('Nível máximo.');
 if(stageOf(f)<phase)throw Error('Libera na fase '+phase+'.');
 if(player.balanceUnits<cost*100)throw Error('Moedas insuficientes.');
 player.balanceUnits-=cost*100;
 f[command]=level+1;
 return {};
}
