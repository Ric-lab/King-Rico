import {crownLine} from './crown-line.mjs'
import {pickup,feedRack,pushOre,loadTray,stroke,lip,crush,beltEnd} from './crown-motion.mjs'
import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from "three/addons/geometries/RoundedBoxGeometry.js";
import {mergeGeometries} from "three/addons/utils/BufferGeometryUtils.js";
import {clamp,ease,mix,flight,lerp,claw,layouts,rack,route} from "./motion.mjs";
const kitUrl=new URL('./forge-kit.glb?v=8',import.meta.url);
export async function createWorkshop(host,signal){
 const {scene:kit}=await new GLTFLoader().loadAsync(kitUrl.href);
 if(signal.aborted)return;
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-5,5,6,-6,.1,70);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});
 renderer.setPixelRatio(Math.min(2,Math.max(1.5,devicePixelRatio)));
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=.87;
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFShadowMap;
 const canvas=renderer.domElement;
 canvas.className='forge-gl';
 const env=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer);
 const reflections=pm.fromScene(env,.04);
 scene.environment=reflections.texture;scene.environmentIntensity=.38;
 pm.dispose();env.dispose();
 const sun=new T.DirectionalLight(0xffead4,2.65);
 sun.target.position.set(0,3,0);scene.add(sun.target);sun.position.set(-6,15,6);sun.castShadow=true;
 sun.shadow.mapSize.set(1024,1024);
 Object.assign(sun.shadow.camera,{left:-6,right:6,top:8,bottom:-6,near:1,far:28});
 sun.shadow.radius=4;sun.shadow.normalBias=.026;sun.shadow.bias=-.00035;
 const rim=new T.DirectionalLight(0x98cdff,2.15);rim.position.set(5,4,-6);
 scene.add(sun,rim,new T.HemisphereLight(0xfff7f5,0x6851bf,.49));
 const target=new T.Vector3(0,4.51,0);
 camera.position.set(5,18,20);camera.lookAt(target)
 function resize(){
  const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return
  const span=Math.max(7.7,12.96*w/h)
  camera.left=-span/2;camera.right=span/2;camera.top=span*h/w/2;camera.bottom=-camera.top
  camera.updateProjectionMatrix();renderer.setSize(w,h,false)
 }
 const observer=new ResizeObserver(resize);observer.observe(host);resize()
 function put(name,x=0,y=0,z=0){
  const model=kit.getObjectByName(name).clone();
  model.position.set(x,y,z);
  model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  scene.add(model);return model;
 }
 const steel=0xa6bed3,ink=0x131934,blue=0x253763,gold=0xff9009,cream=0xffe0a4,teal=0x05bda6
 const mats=new Map()
 function mat(c){
  if(typeof c!=='number')return c
  if(!mats.has(c))mats.set(c,new T.MeshStandardMaterial({color:c,roughness:c===gold?.235:.315,metalness:c===steel?.64:c===gold?.42:.20}))
  return mats.get(c)
 }
 function group(x=0,y=0,z=0,parent=scene){
  const g=new T.Group();g.position.set(x,y,z);parent.add(g);return g
 }
 function shape(g,geo,c,x,y,z){
  const m=new T.Mesh(geo,mat(c));g.add(m);m.position.set(x,y,z);m.castShadow=m.receiveShadow=true;return m
 }
 const box=(g,c,x,y,z,w,h,d,r=.04)=>shape(g,new RoundedBoxGeometry(w,h,d,2,r),c,x,y,z)
 const cap=(g,c,x,y,z,r,d)=>shape(g,new T.CylinderGeometry(r,r,d,16),c,x,y,z)
 function bolt(g,x,y,z,r=.05){const m=cap(g,steel,x,y,z,r,.05);m.rotation.x=Math.PI/2}
 // Batch the stationary trim once. Moving mechanisms stay independent.
 function bake(g){
  const batches=new Map()
  for(const m of [...g.children]){
   if(!m.isMesh)continue
   m.updateMatrix()
   const geo=m.geometry.index?m.geometry.toNonIndexed():m.geometry.clone()
   geo.applyMatrix4(m.matrix)
   if(!batches.has(m.material))batches.set(m.material,[])
   batches.get(m.material).push(geo);g.remove(m);m.geometry.dispose()
  }
  for(const [material,geos] of batches){
   shape(g,mergeGeometries(geos),material,0,0,0)
   geos.forEach(geo=>geo.dispose())
  }
 }
 // Contact shading across the wall, top lip and floor of each enameled plinth.
 function enamel(w,h,d){
  const surface=new T.MeshStandardMaterial({color:0xffe5be,roughness:.46,metalness:.045})
  surface.onBeforeCompile=shader=>{
   shader.vertexShader='varying vec3 unitPos;\n'+shader.vertexShader.replace('#include <begin_vertex>',
    '#include <begin_vertex>\nunitPos=position/vec3('+[w,h,d].map(x=>x.toFixed(4)).join(',')+')+.5;')
   shader.fragmentShader='varying vec3 unitPos;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    float y=unitPos.y;
    float top=smoothstep(.78,1.,y);
    float ao=.40+.60*smoothstep(0.,.62,y)-.43*top;
    float edge=smoothstep(.81,1.,abs(unitPos.x*2.-1.));
    diffuseColor.rgb*=mix(vec3(.42,.37,.58),vec3(1.,.90,.82),ao)+.14*edge;
   `)
  }
  surface.customProgramCacheKey=()=>[w,h,d].join('/')
  return surface
 }
 const haloTex=document.createElement('canvas')
 haloTex.width=haloTex.height=96
 const ctx=haloTex.getContext('2d'),gradient=ctx.createRadialGradient(48,48,0,48,48,48)
 gradient.addColorStop(0,'white');gradient.addColorStop(.5,'#ffffff60');gradient.addColorStop(1,'#ffffff00')
 ctx.fillStyle=gradient;ctx.fillRect(0,0,96,96)
 const soft=new T.CanvasTexture(haloTex)
 function halo(x,y,z,w,h,color,opacity,light=false){
  const m=new T.Mesh(new T.PlaneGeometry(w,h),new T.MeshBasicMaterial({map:soft,color,opacity,transparent:true,depthWrite:false,blending:light?T.AdditiveBlending:T.NormalBlending}))
  m.position.set(x,y,z)
  if(light)m.quaternion.copy(camera.quaternion)
  else m.rotation.x=-Math.PI/2
  scene.add(m);return m
 }
 const poolLight=halo(-.83,3.84,1.12,3.31,2.36,0xff6607,.44,true)
 halo(1.99,1.8,3.65,1.9,1.6,0xff6407,.51,true)
 halo(-2.1,.22,3.2,2.8,2.1,0x0b001e,.86)
 function deck(x,y,z,w,d,accent){
  const g=group(x,y,z)
  box(g,ink,0,-.32,0,w,.59,d,.12)
  box(g,accent,0,-.23,0,w+.035,.2,d+.035,.06)
  box(g,blue,0,-.055,0,w-.1,.11,d-.1)
  for(const s of [-1,1]){
   box(g,steel,s*(w/2-.07),.034,0,.09,.12,d-.18)
   bolt(g,s*(w/2-.14),-.24,d/2+.02)
   box(g,ink,s*(w/2-.21),-.49,d*.5,.125,.045,.05)
  }
  for(let i=-1;i<=1;i++)box(g,ink,i*.17,-.23,d*.5+.023,.07,.15,.035).rotation.z=-.33
  bake(g)
  box(g,enamel(w-.14,y-.54,d-.14),0,-y/2-.23,0,w-.14,y-.54,d-.14,.11)
  box(g,blue,0,-y+.13,0,w,.24,d,.09)
  return g
 }
 // Extend the tiled floor past the camera to avoid a hard cut at the base.
 const floor=new T.ShaderMaterial({
  vertexShader:'varying vec2 tile;void main(){tile=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 tile;
   void main(){
    vec2 cell=abs(fract(tile*.6)-.5);
    float line=smoothstep(.484,.498,max(cell.x,cell.y));
    float v=1.-smoothstep(2.,9.,length(tile));
    vec3 tint=mix(vec3(.052,.103,.238),vec3(.25,.32,.52),v);
    gl_FragColor=vec4(tint-.035*line*v,1.);
   }`})
 const floorMesh=shape(scene,new T.PlaneGeometry(60,60),floor,0,0,0)
 floorMesh.rotation.x=-Math.PI/2;floorMesh.castShadow=false
 for(const [x,z,w,d] of [[-2,-2,5,7],[1,1.55,6,5],[2,-1,4,5],[-1,1,4,5]])halo(x,.014,z,w,d,0x030626,.88)
 const tray=[-2,6.77,-3.56],crush=[-2,5.42,-1.55]
 deck(...tray,2.17,2,gold);put('Tray',...tray)
 deck(...crush,2.13,2,teal);put('Crusher',...crush)
 const rolls=[-1.67,-1.3].map(x=>put('Roll',x,5.775,-1.55))
 const ram=put('Push',-2,6.77,-4);ram.scale.x=2.78
 const raw=put('Ore'),next=put('Ore')
 const anchor=group(.84,8.72,-3.65)
 const pivot=put('Pivot');anchor.add(pivot)
 const boom=put('Boom'),stick=put('Boom'),elbow=put('Hinge'),bucket=put('Bucket')
 const brace=group()
 box(brace,ink,.84,4.35,-3.95,.39,8.7,.36)
 box(brace,steel,.84,6.59,-3.76,.17,3.95,.19)
 for(const y of [5.1,7.8,8.41])box(brace,gold,.84,y,-3.9,.49,.22,.54)
 bake(brace)
 function dig(t){
  const extend=ease(t/.37)-ease((t-.58)/.42)
  const a=2.71+.28*extend,b=3.55+.37*extend
  boom.position.copy(anchor.position);boom.scale.x=1.54;boom.rotation.z=a
  elbow.position.set(.84+1.54*Math.cos(a),8.72+1.54*Math.sin(a),-3.65)
  stick.position.copy(elbow.position);stick.rotation.z=b;stick.scale.x=1.46
  bucket.position.set(elbow.position.x+1.46*Math.cos(b),elbow.position.y+1.46*Math.sin(b),-3.65)
  bucket.rotation.z=-.29+1.65*(ease((t-.26)/.19)-ease((t-.55)/.31))
  return new T.Vector3(-.4,-.24,0).applyQuaternion(bucket.quaternion).add(bucket.position).toArray()
 }
 const release=dig(.43)
 const store=deck(0,4.4,0,1.5,2.44,teal)
 const ironOre=mat(0x91acc7);ironOre.flatShading=true
 const ores=Array.from({length:15},()=>{
  const m=shape(scene,new T.DodecahedronGeometry(.19),ironOre,0,0,0)

  for(const side of [-1,1])shape(m,new T.OctahedronGeometry(.085),gold,.07*side,.136,.04*side)
  return m
 })
 const deliveryShadow=halo(0,0,0,1,.7,0x160328,.76)
 const shadows=Array.from({length:12},()=>halo(0,0,0,.69,.46,0x090421,.89))
 const gantry=group(),lift=group()
 box(gantry,blue,0,0,0,1,.16,.22);box(gantry,gold,0,-.04,.12,1,.06,.03)
 const rope=cap(scene,steel,0,0,0,.035,1)
 box(lift,gold,0,.48,0,.88,.22,.43)
 box(lift,ink,0,.66,0,.49,.15,.32)
 for(const s of [-1,1])bolt(lift,s*.31,.48,.22,.061)
 const jaws=[-1,1].map(s=>{
  const g=group(s*.45,.42,0,lift)
  box(g,ink,0,-.25,0,.11,.57,.22)
  box(g,gold,-s*.094,-.54,0,.29,.095,.24)
  return g
 })
 const mast=box(scene,blue,0,0,0,.18,1,.18)
 const collar=cap(scene,gold,0,8.23,0,.177,.31)
 const hook=box(scene,steel,0,8.14,0,.24,.22,.26)
 function grip(f,t){
  const r=f.path,[,x,y,z]=layouts[r],{p,open,drop,load}=r===0?pickup(t,f.arm):claw(r,f.arm,t)
  store.position.set(x,y,z)
  const high=r===1||r===7?9.18:8.15
  const baseX=x+.82,baseZ=z+.94
  gantry.position.set((p[0]+baseX)/2,high,(p[2]+baseZ)/2)
  gantry.rotation.y=Math.atan2(p[2]-baseZ,baseX-p[0])
  gantry.scale.x=Math.hypot(baseX-p[0],baseZ-p[2])+.24
  mast.position.set(baseX,high/2,baseZ);mast.scale.y=high;collar.position.set(baseX,high,baseZ);hook.position.set(p[0],high-.05,p[2])
  lift.position.set(...p);rope.scale.y=high-p[1]-.55
  rope.position.set(p[0],high-rope.scale.y/2,p[2])
  jaws.forEach((g,i)=>g.rotation.z=(i?1:-1)*.68*open)
  for(let i=0;i<12;i++){
   shadows[i].visible=i<f.clean;
   const m=ores[i];m.visible=i<f.clean;if(!m.visible)continue
   const slot=rack(r,i)
   m.position.set(...(f.arm===2?mix(rack(r,i+2),slot,ease((t-.28)/.72)):slot))
  }
  for(let j=0;j<f.clean;j++)shadows[j].position.set(ores[j].position.x,y+.012,ores[j].position.z)
  for(let i=0;i<2;i++){
   const m=ores[i+12];m.visible=f.arm===2||f.arm===3
   m.position.set(load[0]+(i?1:-1)*.235,load[1],load[2])
   m.scale.setScalar(1-ease((drop-.92)/.08))
  }
 }
 const plant=group()
 deck(-.83,3.08,.62,1.94,1.88,gold)
 box(plant,ink,-.83,3.23,.62,1.85,.32,1.81,.08)
 for(const s of [-1,1]){
  box(plant,gold,-.83+s*.87,3.43,.62,.14,.2,1.84)
  box(plant,gold,-.83,3.43,.62+s*.84,1.66,.2,.14)
 }
 const time={value:0},heat={value:0};
 const lava=new T.ShaderMaterial({
  uniforms:{time,heat},side:T.DoubleSide,
  vertexShader:'varying vec2 p; void main(){p=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 p; uniform float time,heat;
   void main(){
    vec2 q=p*8.;
    q+=.8*vec2(sin(q.y+time),cos(q.x-time));
    float w=.5+.22*sin(q.x*2.+time)+.19*cos(q.y*2.-time)+.16*sin(q.x+q.y*1.5);
    float edge=min(min(p.x,p.y),min(1.-p.x,1.-p.y));
    vec3 c=mix(vec3(.68,.035,.005),vec3(1.,.42,.015),smoothstep(.02,.5,w));
    c=mix(c,vec3(1.,.98,.48),smoothstep(.53,.89,w+heat*.2));
    gl_FragColor=vec4(c*(.72+.28*smoothstep(0.,.1,edge)),1.);
   }`
 });
 shape(scene,new T.PlaneGeometry(1.62,1.56),lava,-.83,3.42,.62).rotation.x=-Math.PI/2
 const path=new T.CatmullRomCurve3([[-.14,3.44,.6],[.25,3.58,.64],[.49,3.47,.75],[.63,2.57,.95]].map(p=>new T.Vector3(...p)))
 const pour=shape(scene,new T.TubeGeometry(path,24,.113,10,false),lava,0,0,0)
 const light=new T.PointLight(0xff7121,4,3.8)
 light.position.set(-.61,4,.79);scene.add(light)
 deck(1.56,2.36,.99,2.64,1.61,steel)
 // Four ingot moulds on a short indexing table.
 const mold=i=>[1.49+i%2*.78,2.47,.67+Math.floor(i/2)*.64]
 for(let i=0;i<4;i++){
  const [x,y,z]=mold(i)
  box(plant,ink,x,y-.07,z,.76,.1,.57)
  box(plant,steel,x,y-.026,z,.67,.041,.4)
 }
 const ingots=Array.from({length:5},()=>put('Ingot'))
 deck(.79,1.18,2.84,4.27,1.93,teal)
 const oven=group(1.99,1.2,2.78)
 box(oven,ink,0,.58,0,1.72,1.15,1.54,.16)
 for(const s of [-1,1]){
  box(oven,gold,s*.69,.69,.08,.23,1.31,1.55,.11)
  box(oven,steel,0,1.21,s*.55,1.51,.1,.11)
  for(let j=0;j<3;j++)bolt(oven,s*.68,.3+j*.32,.86)
 }
 box(oven,gold,0,1.17,.69,1.6,.25,.35,.09)
 const fire=new T.MeshBasicMaterial({color:0xff6904})
 box(oven,fire,0,.56,.78,1.07,.61,.075)
 for(let i=-2;i<=2;i++)box(oven,ink,i*.202,.54,.83,.047,.67,.052)
 box(oven,ink,0,1.19,0,1.07,.12,.87)
 for(let i=0;i<5;i++)box(oven,steel,i*.215-.43,1.26,0,.067,.06,.77)
 bake(oven)
 const belt=group(.07,1.22,2.96)
 box(belt,ink,0,.054,0,2.38,.11,1.24)
 for(let i=0;i<13;i++)box(belt,teal,i*.176-1.06,.13,0,.147,.06,1.14)
 for(const z of [-.6,.6])box(belt,steel,0,.14,z,2.37,.12,.09)
 const pigment=[0xf52437,0xffc200,0x137fff,0x12d677]
 for(const z of [-.59,.59]){
  box(belt,blue,0,.58,z,.22,1,.18)
  bolt(belt,0,.95,z+.11)
 }
 box(belt,ink,0,1.1,0,.93,.21,1.48,.08)
 for(let i=0;i<4;i++){
  const x=(i%2-.5)*.4,z=(Math.floor(i/2)-.5)*.61
  cap(belt,pigment[i],x,1.44,z,.18,.49)
  cap(belt,steel,x,1.7,z,.148,.044)
 }
 const paint=cap(scene,pigment[0],.07,1.98,2.96,.22,.49)
 bake(belt)
 const blank=box(scene,cream,0,0,0,.75,.21,.55)
 const cart=put('Cart',-2.12,.31,3.16)
 const track=group(-2.12,0,3.16)
 for(const z of [-.62,.62])box(track,steel,0,.15,z,9,.12,.11)
 for(let i=-14;i<8;i++)box(track,blue,-.94+i*.31,.064,0,.22,.12,1.6)
 bake(track)
 const templates=[
 [[0,0],[1,0],[0,1],[1,1]], [[0,0],[1,0],[2,0]], [[0,0],[0,1],[1,1]], [[0,0],[1,0],[2,0],[1,1]]
 ].map((cells,k)=>{
 const g=new T.Group(),mat=new T.MeshStandardMaterial({color:[0xff1232,0xffca00,0x137aff,0x12db47][k],roughness:.33});
 for(const [x,z] of cells){
  for(const [shape,y] of [[new RoundedBoxGeometry(.29,.22,.29,1,.03),0],[new T.CylinderGeometry(.077,.077,.08,12),.14]]){
   const m=new T.Mesh(shape,mat);m.position.set((x-(k%2?1:.5))*.29,y,(z-.5)*.29);g.add(m)
  }
 }
 return g
 });
 const parts=templates.map(g=>{scene.add(g);return g});
 const cargo=Array.from({length:4},(_,i)=>parts.map(part=>{
  const m=part.clone();cart.add(m);m.scale.setScalar(.68)
  m.position.set(i%2?.355:-.355,.61+Math.floor(i/2)*.12,i<2?.25:-.26)
  return m
 }))
 const puff=Array.from({length:6},()=>halo(0,0,0,1,1,0xbceeff,.64,true))
 const sparks=Array.from({length:12},()=>shape(scene,new T.OctahedronGeometry(.046),new T.MeshBasicMaterial({color:0xffcd31}),0,0,0))
 function process(f,t){
  time.value=performance.now()*.002
  const full=f.cargo?.length===4
  cart.position.x=-2.12-(full?5*Math.sin(t*Math.PI)**2:0)
  cargo.forEach((row,i)=>row.forEach((m,j)=>m.visible=f.cargo?.[i]===j&&(!full||t<.5)))
  const smelt=!!f.rows[2]
  heat.value=smelt?1-t:0
  light.intensity=4+6*heat.value;poolLight.material.opacity=.34+.24*heat.value
  puff.forEach((m,i)=>{
   const v=clamp((t-.37-i*.032)/.47)
   m.visible=smelt&&v>0&&v<1
   m.material.opacity=.45*Math.sin(Math.PI*v)
   m.position.set(.66+.44*v*Math.cos(i*4),2.56+v*(1.04+i*.105),.98+.22*Math.sin(i))
   m.scale.setScalar(.31+v*.68)
  })
  sparks.forEach((m,i)=>{
   const a=(t+i*.31)%1
   m.visible=smelt||f.arm===3
   m.position.set(-.83+.61*Math.sin(53*i),3.5+2*a*(1-a),.62+.66*Math.cos(i*12))
   m.scale.setScalar(1-a)
  })
  const head=Math.ceil(24*clamp(t/.32)),tail=Math.floor(24*clamp((t-.3)/.32))
  pour.visible=smelt&&head>tail
  pour.geometry.setDrawRange(tail*60,(head-tail)*60)
  ingots.forEach((m,i)=>{
   if(i===4){
    m.visible=smelt
    m.position.set(...mix([.65,2.47,.95],mold(f.bar%4),ease((t-.54)/.46)))
    m.scale.setScalar(.87*ease((t-.26)/.32));return
   }
   m.visible=f.oven||i<f.bar
   const a=f.oven?ease((t-i*.085)/.53):0
   m.position.set(...mix(mold(i),[1.99,2.47,2.74],a))
   m.scale.setScalar(.87*(1-ease((a-.8)/.2)))
  })
  fire.color.setHex(f.oven?0xffdb50:0xf9510b)
  blank.visible=!!((f.oven&&t>.79)||(f.batch.length&&t<.43))
  blank.position.set(f.oven?1.16-.35*ease((t-.79)/.21):.81-.74*ease(t/.43),1.5,2.96)
  paint.visible=!!f.batch.length&&t>.26&&t<.59
  if(paint.visible)paint.material=mat(pigment[f.batch[0]])
  parts.forEach((g,k)=>{
   g.visible=f.batch[0]===k&&t>=.43
   const fall=clamp((t-.78)/.22)
   g.position.set(.07-1.36*ease((t-.43)/.35)-.83*fall,1.52-.91*fall*fall,2.96+.2*fall)
   g.rotation.z=fall*.3
   if(f.path===0){
    const slot=cargo[(f.cargo?.length||0)%4][k].position
    const v=clamp((t-.72)/.245)
    const bounce=clamp((t-.965)/.035)
    g.position.set(.07-1.36*stroke((t-.43)/.29)+(-.83+slot.x)*v,1.52+(slot.y-1.21)*v*v+.1*Math.sin(Math.PI*v)+.025*Math.sin(Math.PI*bounce),2.96+(.2+slot.z)*v)
    g.rotation.z=.21*Math.sin(Math.PI*v)
    g.scale.setScalar(1-.32*ease(v))
   }else g.scale.setScalar(1)
  })
 }
 bake(plant)
 const tumble=Array.from({length:5},(_,i)=>{
  const chip=put('Ore')
  chip.scale.setScalar(.55+.08*(i%3))
  return chip
 })
 const routes=layouts.map(()=>group())
 const drivers=routes.map(()=>[])

 const tube=(g,c,points,radius)=>shape(g,new T.TubeGeometry(new T.CatmullRomCurve3(points.map(p=>new T.Vector3(...p))),28,radius,10,false),c,0,0,0)
 const crownDrive=crownLine(routes[0],{group,box,shape,cap,tube,bake,bolt,halo,steel,gold,blue,ink})
 for(let r=0;r<routes.length;r++){
  const g=routes[r],a=route(r,0),b=route(r,1),mid=route(r,.5)
  const pin=(name,p,s)=>{
   const model=put(name,...p);g.add(model);model.scale.setScalar(s);return model
  }
  if(r===0)continue
  if(r===1){
   const gates=[[-.44,5.99,-1.55],[b[0],b[1]+1.61,b[2]]]
   gates.forEach((p,i)=>{
    const ring=pin(i?'Exit':'Entry',p,.93)
    const fill=shape(g,new T.CircleGeometry(.47,36),new T.ShaderMaterial({
     uniforms:{time:{value:0},tint:{value:new T.Color(i?0x28dfff:0xff8a04)}},
     vertexShader:'varying vec2 p;void main(){p=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
     fragmentShader:`varying vec2 p;uniform float time;uniform vec3 tint;
     void main(){float d=length(p)*2.;float arm=sin(atan(p.y,p.x)*3.+16.*d-6.283*time);
     gl_FragColor=vec4(tint*(.24+.4*d+.24*arm+.5*smoothstep(.78,.94,d))+.43*pow(d,6.),1.);}`
    }),...p)
    drivers[r].push((u)=>{ring.rotation.z=u*Math.PI*2;fill.material.uniforms.time.value=u})
    const base=group(p[0],p[1],p[2],g)
    box(base,ink,0,-.62,0,1.18,.18,.52)
    box(base,i?teal:gold,0,-.58,.25,.81,.07,.05)
    box(base,steel,0,-1.11,-.14,.26,1.04,.21)
   })
  }else if(r===2){
   for(let j=0;j<2;j++){
    const p=route(r,j*.5)
    const spring=pin('Spring',[p[0],p[1]-.33,p[2]],.61)
    cap(g,blue,p[0],p[1]-1.18,p[2],.31,1.56)
    for(let n=0;n<4;n++)cap(g,gold,p[0],p[1]-.52-n*.19,p[2],.37,.064)
    drivers[r].push(t=>spring.position.y=p[1]-.33-.14*Math.sin(Math.PI*clamp((t-j*.5)/.17)))
   }
  }else if(r===3){
   const center=mix(a,b,.5),radius=Math.hypot(b[0]-a[0],b[2]-a[2])/2
   const rotor=pin('Rotor',[center[0],center[1]-.14,center[2]],radius*1.07)
   pin('Carousel',[center[0],center[1]-.56,center[2]],radius*.88)
   cap(g,blue,center[0],center[1]-1.8,center[2],.66,2.4)
   drivers[r].push(t=>rotor.rotation.y=t*Math.PI)
  }else if(r===4){
   for(let i=1;i<=4;i++){
    const p=route(r,i/4)
    box(g,ink,p[0],p[1]-.33,p[2],.86,.32,1.03)
    box(g,i%2?gold:teal,p[0],p[1]-.23,p[2],.87,.13,1.04)
    box(g,blue,p[0],p[1]-1,p[2],.65,1.11,.8)
   }
  }else if(r===5){
   const plank=group(...mid,g)
   const len=Math.hypot(b[1]-a[1],b[0]-a[0])
   box(plank,ink,0,-.3,0,len,.22,.84)
   for(const z of [-.38,.38])box(plank,gold,0,-.145,z,len,.16,.08)
   cap(g,blue,mid[0],mid[1]-1.28,mid[2],.28,1.8)
   const axis=cap(g,steel,mid[0],mid[1]-.42,mid[2],.23,1.14);axis.rotation.x=Math.PI/2
   drivers[r].push(t=>plank.rotation.z=Math.atan2(b[1]-a[1]-.67*t*t*(1-t*t)*2,b[0]-a[0]))
  }else if(r===6){
   const fan=group(a[0]+.65,a[1]-.12,a[2],g)
   cap(g,ink,fan.position.x,a[1]-.35,a[2],.61,.36)
   cap(g,teal,fan.position.x,a[1]-.2,a[2],.63,.07)
   for(let j=0;j<6;j++){
    const blade=group(0,0,0,fan);blade.rotation.y=j*Math.PI/3
    box(blade,steel,.27,0,0,.41,.08,.17).rotation.x=.4
   }
   cap(fan,gold,0,.03,0,.17,.12)
   drivers[r].push(t=>fan.rotation.y=t*Math.PI*4)
  }else if(r===7){
   box(g,ink,mid[0],7.63,mid[2],3.86,.16,.2)
   box(g,gold,mid[0],7.64,mid[2]+.1,3.89,.063,.05)
   const magnet=group(0,0,0,g)
   box(magnet,0xde2332,0,.54,0,.71,.19,.29)
   for(const s of [-1,1]){
    box(magnet,0xde2332,s*.26,.39,0,.19,.38,.28)
    box(magnet,steel,s*.26,.23,0,.19,.13,.28)
   }
   const line=cap(g,steel,0,0,0,.036,1)
   drivers[r].push((t,u)=>{
    const p=route(r,t-ease((u-.76)/.24))
    magnet.position.set(...p);line.scale.y=7.14-p[1];line.position.set(p[0],7.63-line.scale.y/2,p[2])
   })
  }else{
   const points=Array.from({length:16},(_,i)=>route(r,i/15))
   for(const z of [-.39,.39])tube(g,r===8?teal:gold,points.map(([x,y,q])=>[x,y-.084,q+z]),.07)
   tube(g,ink,points.map(([x,y,z])=>[x,y-.38,z]),.28)
   for(let i=0;i<16;i++){
    const p=points[i]
    const m=box(g,r===8?0x1cb8df:blue,p[0],p[1]-.26,p[2],.26,.129,.78)
    m.rotation.z=Math.atan2(b[1]-a[1],b[0]-a[0])
   }
   if(r===8){
    const pipe=pin('Pipe',[mid[0],mid[1]+.47,mid[2]-.47],.86)
    pipe.rotation.x=.37
    for(let i=0;i<18;i++){
     const m=pin('Water',mid,.66)
     drivers[r].push(t=>{const v=(t*2+i*.61)%1;m.position.set(mid[0]+.23*Math.sin(i),mid[1]+.37-.59*v*v,mid[2]-.31+v*.62)})
    }
   }
  }
 }
 let frameCount=0,windowStart=0
 function draw(t,f,feed){
  // Step down only after a sustained frame-rate drop, ignoring initial shader compilation.
  if(++frameCount===4)windowStart=performance.now()
  if(frameCount===24&&performance.now()-windowStart>1200){
   renderer.setPixelRatio(1.25);resize()
  }
  routes.forEach((g,i)=>g.visible=f.path===i)
  drivers[f.path].forEach(fn=>fn(clamp(t/.76),t))
  dig(feed?t:0)
  raw.visible=!!feed;next.visible=!!f.rows[0]
  const royal=f.path===0
  if(royal)crownDrive(t,f)
  const hit=clamp((t-.43)/.43)
  const seat=[-2,7,-3.48]
  raw.position.set(...(t<.43?dig(t):royal?loadTray(release,t):flight(release,seat,hit)))
  if(!royal)raw.position.y+=.074*Math.sin(Math.PI*clamp((t-.86)/.14))
  raw.rotation.x=t*5
  tumble.forEach((chip,i)=>{

   const x=-1.87+(i%4)*.16
   chip.visible=!!f.rows[0]&&t>.82
   const slide=clamp((t-.82)/.18)
   chip.position.set(-1.51+(x+1.7)*2*slide,6.06+(.34+.1*i)*4*slide*(1-slide),-1.55+Math.sin(i*9)*slide*.63)
   chip.scale.setScalar((.18+.03*(i%3))*(1-ease((slide-.8)/.2))*(f.rows[0]?1:ease((t-.82)/.18)))
   chip.rotation.set(i+slide*6,i*3,slide*3)
  })
  const push=ease(t/.46),fall=clamp((t-.45)/.48)
  ram.position.z=-4.05+.89*(push-ease((t-.48)/.52))
  next.position.set(...flight([-2,7,-3.48+.93*push],[-1.49,6.13,-1.55],fall))
  if(royal){
   ram.position.z=-4.14+.92*(stroke(t/lip)-stroke((t-.44)/.42))
   next.position.set(...pushOre(t))
  }
  next.rotation.x=royal?5+5*stroke(t):t*7;next.scale.setScalar(1-.4*ease((t-.9)/.1))
  rolls.forEach((m,i)=>m.rotation.z=(i?1:-1)*t*Math.PI*(royal?4:1))
  if(royal)next.scale.setScalar(1-.95*ease((t-crush)/(1-crush)))
  grip(f,t)
  process(f,t)
  const clean=ores[14],r=f.path
  clean.visible=!!f.rows[1]
  const q=clamp(t/.76),index=ease((t-.76)/.24)
  clean.position.set(...(royal?feedRack(t,f.clean):mix(route(r,q),rack(r,f.clean),index)))
  clean.scale.setScalar(r===1?clamp(Math.abs(q-.5)*9):1)
  clean.rotation.x=royal?Math.PI*2*ease((t-beltEnd)/(1-beltEnd)):t*7
  const [,x,y,z]=layouts[r]
  deliveryShadow.visible=clean.visible&&Math.abs(clean.position.x-x)<.75
  deliveryShadow.position.set(clean.position.x,y+.02,clean.position.z)
  deliveryShadow.material.opacity=.76*clamp(1-(clean.position.y-y-.2))

  renderer.render(scene,camera)
 }
 host.append(canvas)
 return draw
}
