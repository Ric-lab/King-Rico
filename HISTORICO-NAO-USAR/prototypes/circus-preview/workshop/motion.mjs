// Distances in workshop units. A tick is one bucket stroke.
export const clamp=x=>Math.max(0,Math.min(1,x))
export const ease=x=>clamp(x)**2*(3-2*clamp(x))
export const lerp=(a,b,t)=>a+(b-a)*t
export const mix=(a,b,t)=>a.map((v,i)=>lerp(v,b[i],t))
export const flight=(a,b,t,h=0)=>{
 const p=mix(a,b,t)
 // Solve the vertical component to arrive at the receiving surface.
 p[1]+=(Math.max(0,a[1]-b[1])+4*h)*t*(1-t)
 return p
}
export const outlet=[-1.45,5.99,-1.55]
export const layouts=[
 ['Mina Real',2,4.85,-1.4],['Portais',2.26,5.5,-2.18],
 ['Salto duplo',2.28,4.42,-1.32],['Carrossel',2.33,5.35,-1.58],
 ['Cascata',2.12,4.12,-1.23],['Gangorra',2.38,4.6,-1.55],
 ['Turbina',2.18,5.56,-1.88],['Ímã',2.34,4.36,-1.26],
 ['Resfriamento',2.36,4.75,-1.95]
]
export function rack(r,i){
 const [,x,y,z]=layouts[r]
 return [x+(i%2?1:-1)*.235,y+.18,z+.94-.375*Math.floor(i/2)]
}
export function route(r,t){
 const [,x,y,z]=layouts[r],end=[x-.56,y+.18,z],a=outlet
 const middle=mix(a,end,.5)
 switch(r){
 case 1:return t<.5?mix(a,[-.44,5.99,-1.55],2*t):flight([x-.56,y+1.61,z],end,2*t-1)
 case 2:return t<.5?flight(a,middle,2*t,.65):flight(middle,end,2*t-1,.86)
 case 3:{
  const p=mix(a,end,.5-.5*Math.cos(t*Math.PI))
  p[2]+=.93*Math.sin(t*Math.PI)
  return p
 }
 case 4:{
  const n=Math.min(3,Math.floor(t*4)),u=t*4-n
  const p=mix(a,end,n/4),q=mix(a,end,(n+1)/4)
  p[2]+=.34*(n%2);q[2]+=.34*((n+1)%2)
  return flight(p,q,u,.072)
 }
 case 5:{
  const p=mix(a,end,t*t)
  p[1]+=.67*t*t*(1-t*t)*(1-2*t)
  return p
 }
 case 6:return flight(a,end,t,1.36)
 case 7:{
  const p=mix(a,end,ease((t-.22)/.56))
  p[1]=t<.5?lerp(a[1],6.75,ease(t/.22)):lerp(6.75,end[1],ease((t-.78)/.22))
  return p
 }
 default:return mix(a,end,r===8?t*t:t)
 }
}
// Only the first two slots face the jaws. The belt indexes after lift-off.
export function claw(r,arm,t){
 const [,x,y,z]=layouts[r],u=arm===2?ease((t-.32)/.68):arm===3?1:arm===4?1-ease(t):0
 const down=arm===1?ease(t/.72):arm===2?1-ease(t/.32):0
 const h=Math.max(y+1.26,5.62)
 const open=arm===1?1-ease((t-.72)/.28):arm===2?0:arm===3?ease(t/.21):1
 const p=[lerp(x,-.83,u),lerp(h,y+.18,down)-1.04*ease((u-.53)/.47),lerp(z+.94,.62,u)]
 const drop=arm===3?clamp((t-.19)/.76):0
 return {p,open,drop,load:[p[0],lerp(p[1],3.24,drop*drop),p[2]]}
}
