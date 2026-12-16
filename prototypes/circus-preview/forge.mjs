export const COSTS=[100,250,500,1000,2000];
export const IRON_PRICE=30;
export const freshForge=()=>({iron:0,power:0,speed:0,rows:[0,0,0],turn:0,total:0});
export const cycleMs=f=>1900-240*f.speed;
export const stages=[
 {name:'Triturador',start:0},
 {name:'Salto duplo',start:30},
 {name:'Portais',start:90},
 {name:'Cascata',start:180},
 {name:'Carrossel',start:300},
 {name:'Resfriamento',start:450}
];
export function stageOf(f){
 let phase=1;
 while(phase<stages.length&&(f.total??0)>=stages[phase].start)phase++;
 return phase;
}
export const autoLane=f=>1<<[2,0,4,1,3][f.turn%5];
export const count=bits=>bits.toString(2).replaceAll('0','').length;

export function runForge(park,player,command,mask){
 const f=park.forge??=freshForge();
 if(command==='press'){
  if(!Number.isInteger(mask)||mask<0||mask>31)throw Error('Posição inválida.');
  // A free feed advances one lane per cycle. Taps fill the remaining lanes.
  const feed=mask | autoLane(f);
  const produced=count(f.rows.pop())*(1+f.power);
  f.rows.unshift(feed);
  f.turn++;
  f.total=(f.total??0)+produced;
  f.iron+=produced;
  return {produced};
 }
 if(command!=='power'&&command!=='speed')throw Error('Melhoria inválida.');
 const cost=COSTS[f[command]];
 if(!cost)throw Error('Nível máximo.');
 if(player.balanceUnits<cost*100)throw Error('Saldo insuficiente.');
 player.balanceUnits-=cost*100;
 f[command]++;
 return {};
}
