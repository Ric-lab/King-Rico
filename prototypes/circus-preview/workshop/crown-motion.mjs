// Phase 1 only. Positions are shared by the meshes and the contact tests.
import {clamp,ease,flight,mix,outlet,rack,route} from './motion.mjs'

export const seat=[-2,7,-3.48]
export const bite=[-1.49,6.09,-1.55]
export const dump=.43, impact=.82, lip=.39, crush=.81
export const beltEnd=.57
// Trapezoidal velocity. The piston accelerates, travels, then brakes.
export function stroke(x){
 const t=clamp(x),r=.21
 if(t<r)return t*t/(2*r*(1-r))
 if(t>1-r)return 1-(1-t)**2/(2*r*(1-r))
 return (t-r/2)/(1-r)
}
export function loadTray(origin,t){
 const hit=clamp((t-dump)/(impact-dump))
 const p=flight(origin,seat,hit)
 const bounce=clamp((t-impact)/.134)
 p[1]+=.094*4*bounce*(1-bounce)
 return p
}
export function pushOre(t){
 const edge=[-2,7,-2.56]
 if(t<=lip)return mix(seat,edge,stroke(t/lip))
 const p=flight(edge,bite,clamp((t-lip)/(crush-lip)))
 p[1]-=.39*ease((t-crush)/(1-crush))
 return p
}
// Deliver behind the occupied slots. A short side rail guides the nugget
// to the open row before it slides across, always clear of the previous one.
export function feedRack(t,count){
 const target=rack(0,count)
 const edge=route(0,1)
 edge[0]-=.1
 const lane=[edge[0],target[1],target[2]]
 if(t<=beltEnd)return mix(outlet,edge,t/beltEnd)
 if(t<=.78)return mix(edge,lane,stroke((t-beltEnd)/.21))
 const p=mix(lane,target,stroke((t-.78)/.22))
 const hop=clamp((t-.78)/.22)
 p[1]+=(count%2?.52:.105)*4*hop*(1-hop)
 return p
}
export function pickup(t,step){
 const travel=step===2?stroke((t-.29)/.71):step===3?1:step===4?1-stroke(t):0
 const lower=step===1?stroke(t/.68):step===2?1-stroke(t/.29):0
 const p=mix([2,6.28,-.46],[-.83,4.72,.62],travel)
 p[1]+=.66*Math.sin(travel*Math.PI)-1.25*lower
 const open=step===1?1-ease((t-.68)/.29):step===2?0:step===3?ease(t/.19):1
 const drop=step===3?clamp((t-.17)/.63):0
 return {p,open,drop,load:flight(p,[-.83,3.27,.62],drop)}
}
