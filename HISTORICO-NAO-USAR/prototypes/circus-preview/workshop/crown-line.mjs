// Phase 1: articulated conveyor, hopper, copper return lines and royal insignia.
import * as T from 'three'
import {route,ease,clamp} from './motion.mjs'
import {beltEnd} from './crown-motion.mjs'

export function crownLine(root,{group,box,shape,cap,tube,bake,bolt,halo,steel,gold,blue,ink}){
 const copper=0xd66021,red=0x990e32,brass=0xffb522
 const lamp=new T.MeshBasicMaterial({color:0xffec88})
 const base=group(0,0,0,root)
 const a=route(0,0),b=route(0,1)
 b[0]-=.1
 const axis=new T.Vector3(...b).sub(new T.Vector3(...a))
 const length=axis.length()
 const bed=group(...a,root)
 bed.quaternion.setFromUnitVectors(new T.Vector3(1,0,0),axis.normalize())
 const frame=group(0,0,0,bed)
 box(frame,ink,length/2,-.39,0,length+.15,.31,1.06,.11)
 for(const sign of [-1,1]){
  const z=.51*sign
  box(frame,brass,length/2,-.24,z,length+.15,.18,.082)
  box(frame,blue,length/2,-.36,z,length+.09,.09,.1)
  for(let j=0;j<4;j++)bolt(frame,.22+j*.79,-.34,z+.08)
 }
 bake(frame)
 const pitch=length/16
 const padMeshes=[]
 for(let i=0;i<16;i++){
  const pad=group(0,0,0,bed)
  box(pad,i%2?0x028677:0x0cb59b,0,-.225,0,pitch-.019,.095,.9,.022)
  if(i%4===0)for(const sign of [-1,1]){
   box(pad,0xa8ffe8,0,-.174,sign*.12,.047,.012,.29,.005).rotation.y=sign*.51
  }
  bake(pad);padMeshes.push(pad)
 }
 const gears=[.27,length-.24].map((x,i)=>{
  const gear=group(x,-.37,.575,bed)
  for(let k=0;k<8;k++){
   const phi=k*Math.PI/4
   box(gear,copper,.192*Math.sin(phi),.192*Math.cos(phi),0,.1,.12,.095,.016).rotation.z=-phi
  }
  cap(gear,gold,0,0,.01,.181,.13).rotation.x=Math.PI/2
  cap(gear,ink,0,0,.088,.11,.025).rotation.x=Math.PI/2
  bolt(gear,0,0,.115,.06)
  bake(gear)
  return gear
 })
 // A crown cut from brass sits on an enamel medallion above the crucible.
 const badge=group(-2,4.13,-.58,root)
 for(const [r,z,c] of [[.64,.04,ink],[.59,.11,brass],[.51,.155,red]]){
  cap(badge,c,0,0,z,r,.092).rotation.x=Math.PI/2
 }
 const crown=new T.Shape()
 crown.moveTo(-.29,-.12)
 for(const [x,y] of [[-.36,.19],[-.14,.065],[0,.305],[.14,.065],[.36,.19],[.29,-.12]])crown.lineTo(x,y)
 crown.closePath()
 shape(badge,new T.ExtrudeGeometry(crown,{depth:.044,bevelSize:.022,bevelThickness:.022,bevelSegments:3}),brass,0,0,.215)
 box(badge,gold,0,-.214,.24,.56,.095,.094,.04)
 for(const s of [-1,1])shape(badge,new T.SphereGeometry(.056,12,8),lamp,.36*s,.212,.24)
 shape(badge,new T.OctahedronGeometry(.092),0x17ffe7,0,-.006,.286)
 bake(badge)
 for(const s of [-1,1]){
  const x=-2+s*.82
  box(base,red,x,3.38,-.617,.08,2.87,.06)
  box(base,brass,x+s*.054,3.38,-.611,.046,2.86,.086)
 }
 // The rack's front panel counts the four moulds, one notch per ingot.
 box(base,blue,2,3.53,-.211,1.28,.65,.16,.09)
 box(base,ink,2,3.53,-.117,1.13,.44,.05)
 const lamps=Array.from({length:4},(_,i)=>{
  const m=new T.MeshStandardMaterial({color:0x425075,emissive:0xff9900,emissiveIntensity:0})
  return box(root,m,1.61+.26*i,3.53,-.075,.19,.3,.063)
 })
 for(const sign of [-1,1]){
  box(base,gold,2+sign*.59,3.53,-.14,.049,.48,.08)
  const x=2+sign*.54
  box(base,ink,x,4.91,-1.4,.056,.12,2.36)
 }
 // Twin copper pipes follow the wall below the crusher, clear of the ore.
 for(let k=0;k<2;k++){
  const x=-2.85-k*.2
  tube(base,k?brass:copper,[[x,4.88,-.99],[x,2.04,-.99],[x+.11,1.79,-.89],[-2.48,1.79,-.43],[-2.39,1.79,.6],[-2.22,1.8,.83],[-1.76,1.8,.83]],.077)
  for(const y of [2.25,4.48])cap(base,blue,x,y,-.99,.104,.115)
 }
 // Warm work lights. Their bloom is local, never over the ore.
 const bulbs=[]
 for(const x of [-2.79,-1.26]){
  box(base,ink,x,7.39,-4.45,.26,.32,.21)
  shape(base,new T.SphereGeometry(.104,14,9),lamp,x,7.41,-4.34)
  const bloom=halo(x,7.41,-4.28,.81,.81,0xffaf2e,.33,true)
  root.add(bloom);bulbs.push(bloom)
 }
 for(const x of [-1.6,-.06]){
  cap(base,copper,x,3.36,1.41,.12,.24)
  cap(base,lamp,x,3.5,1.41,.083,.044)
 }
 bake(base)
 const flash=halo(-1.49,6.12,-1.52,1.62,1.62,0xffcd63,0,true)
 root.add(flash)
 const pulse=halo(2,3.5,-.053,1.6,1,0xffaa00,0,true)
 root.add(pulse)
 return (t,f)=>{
  const travel=length*clamp(t/beltEnd)
  padMeshes.forEach((pad,i)=>pad.position.x=(i*pitch+travel)%length)
  gears.forEach(g=>g.rotation.z=-4*Math.PI*clamp(t/beltEnd))
  bulbs.forEach(g=>g.material.opacity=.42+.19*Math.sin(t*2*Math.PI))
  flash.material.opacity=f.rows[0]?.66*Math.sin(Math.PI*clamp((t-.8)/.2)):0
  pulse.material.opacity=f.oven?.52*Math.sin(Math.PI*t):0
  lamps.forEach((m,i)=>m.material.emissiveIntensity=i<f.bar||f.oven?1.9:0)
 }
}
