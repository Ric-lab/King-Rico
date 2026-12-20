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
