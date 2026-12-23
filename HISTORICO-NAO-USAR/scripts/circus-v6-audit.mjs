import engine from '../cloud/engine.cjs';
import park from '../cloud/park.cjs';
import {seeded} from './economy-audit.mjs';
import {readFileSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {pathToFileURL} from 'node:url';
export function auditV6({spins=5000000,bet=10,seed=472831,strategy='fixed',armor=false,version=6}={}){
 const rng=seeded(seed),p={balanceUnits:1e14,peaches:0,peachBank:{count:0,units:0}},s=park.fresh();
 let wagered=0,paid=0,royal=0,royalRounds=0,wheel=0,theft=0,defenses=0,awards=0,hits=0,features=0;const villains={tony:0,tucker:0,ray:0},triggerPrizes={wheelRounds:0,barRounds:0,zeroCash:0},incidental={singles:0,pairs:0};let freeSpins=0;const featureResults={regular:0,big:0,mega:0,super:0,fiveSmall:0};
 for(let i=0;i<spins;i++){
  const b=s.cloverFreeBetUnits?s.cloverFreeBetUnits/100:strategy==='tenth-high'?(s.spins===9?1000:1):strategy==='armor-farm'?(s.cedros?1000:1):strategy==='alternating'?(i%2?1000:1):bet,stake=park.spinCost(s,b,version);
  if(armor)s.cedros=5;
  const x=park.spin(p,s,b,'audit',rng,version),loss=x.tony?.stolenUnits||0;
  p.balanceUnits+=x.winUnits-stake-loss;p.peaches=x.peaches;p.peachBank=x.peachBank;
  freeSpins+=!!x.freeSpin;wagered+=stake;paid+=x.winUnits;theft+=loss;defenses+=x.defense?1:0;awards+=x.cedarAward||0;hits+=x.winUnits>0;features+=!!x.feature;
  if(s.wheel)triggerPrizes.wheelRounds++;if(x.feature)triggerPrizes.barRounds++;if((s.wheel||x.feature)&&x.res.win<=0&&!(version>=8&&x.wheelLines?.length))triggerPrizes.zeroCash++;
  if(!x.tony&&!x.tucker&&!x.ray){const n=x.grid.filter(v=>v>=12&&v<=14).length;incidental.singles+=n===1;incidental.pairs+=n===2;}
  if(x.feature){const f=x.feature,t=engine.circusProfile.tier(f.res.win,f.bet);featureResults[t.id]++;if(t.id==='regular'&&f.rounds.length===5)featureResults.fiveSmall++;}
  for(const k of Object.keys(villains))villains[k]+=!!x[k];
  if(s.royal){royalRounds++;const r=park.completeRoyal(s,s.royal.id);royal+=r.winUnits;p.balanceUnits+=r.winUnits;}
  if(s.wheel){const extra=park.bonus(s,s.wheel.id,rng);wheel+=extra;p.balanceUnits+=extra;s.wheel=null;}
 }
 const r=(paid+royal+wheel-theft)/wagered,v7=version>=7;
 const inRange=v7?Math.abs(r-engine.circusProfile.TARGET_RTP_V7)<=.005&&r<1&&triggerPrizes.zeroCash===0:r>=.885&&r<=.915&&triggerPrizes.zeroCash===0;
 return {version,spins,bet,strategy,armor,seed,pays:version>=9?engine.circusProfile.PAYS_V9:v7?engine.circusProfile.PAYS_V7:engine.circusProfile.PAYS_V6,...(version>=9?{innerWeights:engine.circusProfile.INNER_V9,setSize:engine.circusProfile.SET_SIZE_V9}:{}),weights:version>=9?engine.circusProfile.WEIGHTS_V9:version>=8?engine.circusProfile.WEIGHTS_V8:v7?engine.circusProfile.WEIGHTS_V7:engine.circusProfile.WEIGHTS_V6,...(v7?{lineMultipliers:engine.circusProfile.LINE_MULTS_V7,targetRtp:engine.circusProfile.TARGET_RTP_V7}:{}),cedarProbability:engine.circusProfile.CEDAR_P,featureHitProbability:engine.circusProfile.FEATURE_HIT_V6,featureResults,components:{wagered:wagered/100,paid:paid/100,royal:royal/100,wheel:wheel/100,theft:theft/100},return:r,royalRounds,freeSpins,defenses,awards,villains,triggerPrizes,incidental,prizeRate:hits/spins,features,inRange};
}
export const auditV7=opts=>auditV6({...opts,version:7});
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){const n=Number(process.argv.find(x=>x.startsWith('--spins='))?.split('=')[1]||5000000),ver=Number(process.argv.find(x=>x.startsWith('--version='))?.split('=')[1]||6);const results=[1,10,100,1000].map(bet=>{const r=auditV6({spins:n,bet,version:ver});console.error('v'+ver,bet,r.return);return r;});const highStakes=[2500,5000,10000].map(bet=>{const r=auditV6({spins:n,bet,version:ver});console.error('v'+ver,bet,r.return);return r;});const sourceHashes=Object.fromEntries(['cloud/engine.cjs','cloud/park.cjs','cloud/circus-profile.cjs','cloud/circus-control-v6.cjs','cloud/truncated-normal.cjs','cloud/villain-dice.cjs','scripts/circus-v6-audit.mjs'].map(f=>[f,createHash('sha256').update(readFileSync(f)).digest('hex')]));console.log(JSON.stringify({passed:[...results,...highStakes].every(x=>x.inRange),sourceHashes,results,highStakes},null,2));}
