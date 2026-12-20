import {rack,claw,route,layouts,outlet} from '../prototypes/circus-preview/workshop/motion.mjs'
import assert from 'node:assert/strict'
const near=(a,b)=>assert(Math.hypot(...a.map((v,i)=>v-b[i]))<1e-6)
for(const [r,[name,x,y,z]] of layouts.entries()){
 near(route(r,0),outlet);near(route(r,1),[x-.56,y+.18,z])
 for(let i=0;i<4;i++)near(claw(r,i,1).p,claw(r,i+1,0).p)
 near(claw(r,4,1).p,claw(r,0,0).p)
 for(let i=0;i<2;i++){
 const p=claw(r,2,0).load;p[0]+=(i?1:-1)*.235;near(p,rack(r,i))
 }
 near(claw(r,3,1).load,[-.83,3.24,.62])
 for(let i=0;i<=100;i++)assert(route(r,i/100).every(Number.isFinite))
}
console.log('9 routes checked')

import {stroke,seat,bite,crush,loadTray,pushOre,feedRack,pickup} from '../prototypes/circus-preview/workshop/crown-motion.mjs'
near(loadTray([-1,9,-4],1),seat)
near(pushOre(0),seat)
near(pushOre(crush),bite)
for(let i=0;i<12;i++){
 near(feedRack(0,i),outlet)
 near(feedRack(1,i),rack(0,i))
 for(let j=1;j<=500;j++){
  const t=j/500
  assert(stroke(t)>=stroke(t-.002)-1e-10)
  assert(Math.hypot(...feedRack(t,i).map((x,k)=>x-feedRack(t-.002,i)[k]))<.05)
 }
}
for(let i=0;i<4;i++)near(pickup(1,i).p,pickup(0,i+1).p)
for(const i of [0,1]){
 const [x,y,z]=pickup(1,1).p
 near([x+(i?.235:-.235),y,z],rack(0,i))
}
near(pickup(1,3).load,[-.83,3.27,.62])
