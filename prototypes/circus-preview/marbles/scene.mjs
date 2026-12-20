import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {stageOf,stages} from '../forge.mjs';

import {oreImpact,laneDelay,metalImpact} from '../factory-timing.mjs';
const clamp=x=>Math.min(1,Math.max(0,x));
const smooth=x=>clamp(x)**2*(3-2*clamp(x));
const kitUrl=new URL('./forge-kit.glb?v=8',import.meta.url);
export async function createWorkshop(host,signal){
 const {scene:kit}=await new GLTFLoader().loadAsync(kitUrl.href);
 if(signal.aborted)return;
 // Display-space enamel colors. Keep the work surface darker than the silver.
 const decks=[0x723259,0x396ab7,0x9a3963,0x5058af,0x903da9,0x137998];
 const colors={face:{value:new T.Color()},side:{value:new T.Color()},surface:{value:new T.Color()}};
 // Reuse Three's directional shadow lookup on the painted, sRGB surfaces.
 function painted(fragment){
  return new T.ShaderMaterial({
   lights:true,uniforms:{...T.UniformsUtils.clone(T.UniformsLib.lights),...colors},
   vertexShader:`
    #include <common>
    #include <shadowmap_pars_vertex>
    varying vec3 n, local, p;
    void main(){
     vec3 transformedNormal=normalMatrix*normal;
     vec4 worldPosition=modelMatrix*vec4(position,1.);
     #include <shadowmap_vertex>
     local=position;p=worldPosition.xyz;n=inverseTransformDirection(transformedNormal,viewMatrix);
     gl_Position=projectionMatrix*viewMatrix*worldPosition;
    }`,
   fragmentShader:`
    #include <common>
    uniform vec3 face,side,surface;
    #include <bsdfs>
    #include <lights_pars_begin>
    #include <shadowmap_pars_fragment>
    #include <shadowmask_pars_fragment>
    varying vec3 n, local, p;
    void main(){
     vec3 N=normalize(n);
     ${fragment}
     c*=mix(vec3(.76,.718,.78),vec3(1.),mix(1.,getShadowMask(),smoothstep(.05,.5,N.y)));
     gl_FragColor=vec4(c,1.);
    }`
  });
 }
 const enamel=painted(`
   vec3 c=mix(side,face,smoothstep(.0,.97,N.z));
   float rim=pow(1.-clamp(abs(dot(N,normalize(vec3(.44,.61,.66)))),0.,1.),3.);
   float edge=pow(max(0.,dot(N,normalize(vec3(.24,.1,.97)))),45.);
   c+=.048*rim+.052*edge+.05*local.y;
   c*=mix(vec3(.65,.55,.68),vec3(1.),smoothstep(0.,2.2,p.y));
   float seam=exp(-48.*max(0.,1.-local.y));
   c-=.13*seam;
   // Contact gradient behind each piece of equipment.
   float foot=exp(-2.2*max(0.,p.y-3.58))*(1.-smoothstep(3.95,4.15,p.x));
   c-=vec3(.084,.092,.055)*foot;
 `);
 const worktop=painted(`
   vec3 c=mix(surface+.13,surface-.045,.51+.13*local.x-.31*local.z);
 `);
 // Broad light cards reflected in the bevels, with a moving glint on the top.
 const silver=new T.ShaderMaterial({
  vertexShader:`varying vec3 n;varying vec3 p;
  void main(){n=mat3(modelMatrix)*normal;p=(modelMatrix*vec4(position,1.)).xyz;
   gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
  fragmentShader:`varying vec3 n;varying vec3 p;void main(){
    vec3 N=normalize(n);
    float spec=pow(max(0.,dot(N,normalize(vec3(.02,1.,.57)))),18.);
    float streak=pow(.5+.5*cos(4.5*p.x+3.1*p.z),6.);
    vec3 c=mix(vec3(.235,.305,.46),vec3(.765,.855,.996),smoothstep(.05,.94,N.y));
    float heat=(1.-smoothstep(3.98,4.99,p.x))*smoothstep(2.14,3.34,p.y);
    vec3 cold=c+.13*N.z+.5*spec+.19*streak-.07*max(0.,N.x);
    gl_FragColor=vec4(mix(cold,vec3(1.,.38,.06)+vec3(0.,.5,.24)*max(0.,N.y),heat),1.);
  }`
 });
 kit.traverse(o=>{
  if(!o.isMesh)return;
  if(o.material.name==='Silver')o.material=silver;
  if(o.material.name==='Porcelain')o.material=enamel;
  if(o.material.name==='Worktop')o.material=worktop;
 });
 const scene=new T.Scene(),camera=new T.OrthographicCamera(-5,5,6,-6,.1,70);
 const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'low-power'});
 renderer.setPixelRatio(Math.min(devicePixelRatio,1.5));
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.0;
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFShadowMap;
 const canvas=renderer.domElement;
 canvas.className='forge-gl';
 const env=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer);
 const reflections=pm.fromScene(env,.04);
 scene.environment=reflections.texture;scene.environmentIntensity=.63;
 pm.dispose();env.dispose();
 const sun=new T.DirectionalLight(0xfff4e0,2.24);
 sun.target.position.set(3,3,0);scene.add(sun.target);sun.position.set(-1,17,4);sun.castShadow=true;
 sun.shadow.mapSize.set(768,768);
 Object.assign(sun.shadow.camera,{left:-6,right:6,top:8,bottom:-6,near:1,far:28});
 sun.shadow.radius=3;sun.shadow.normalBias=.026;sun.shadow.bias=-.00035;
 const rim=new T.DirectionalLight(0xa9ceff,1.55);rim.position.set(5,4,-6);
 scene.add(sun,rim,new T.HemisphereLight(0xfff7f5,0xad99ff,.85));
 const target=new T.Vector3(3.08,5.19,1);
 camera.position.set(13.1,19.74,16.3);camera.lookAt(target);
 function resize(){
  const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
  const span=Math.max(8.15,14.08*w/h);
  camera.left=-span/2;camera.right=span/2;camera.top=span*h/w/2;camera.bottom=-camera.top;
  camera.updateProjectionMatrix();renderer.setSize(w,h,false);
 }
 const observer=new ResizeObserver(resize);observer.observe(host);resize();
 function put(name,x=0,y=0,z=0){
  const model=kit.getObjectByName(name).clone();
  model.position.set(x,y,z);
  model.traverse(o=>{if(o.isMesh){o.castShadow=true;o.receiveShadow=true;}});
  scene.add(model);return model;
 }
 // Tiled workshop floor fading into the blue backdrop.
 const floor=new T.Mesh(new T.PlaneGeometry(38,38),new T.ShaderMaterial({
  uniforms:{cool:{value:0}},transparent:true,depthWrite:false,
  vertexShader:'varying vec2 v; void main(){v=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`uniform float cool; varying vec2 v; void main(){
   vec2 d=abs(fract(v*.64)-.5);
   float grid=smoothstep(.484,.50,max(d.x,d.y));
   float front=dot(v,vec2(.55,-.835));
   float ao=smoothstep(0.,2.,length(max(abs(v-vec2(3.,0.))-vec2(3.,2.),0.)));
   vec3 tint=mix(vec3(.13,.105,.27),vec3(.315,.23,.53),ao);
   tint=mix(tint,mix(vec3(.04,.1,.17),vec3(.21,.33,.46),ao),cool);
   float track=abs(v.y+3.19);
   tint*=.67+.33*smoothstep(.67,1.23,track);
   gl_FragColor=vec4(tint-grid*.025,smoothstep(.7,3.95,front));
  }`
 }));
 floor.rotation.x=-Math.PI/2;floor.position.y=-.03;scene.add(floor);
 // Soft contact shadows under equipment and moving stock.
 const shadowGeometry=new T.PlaneGeometry(1,1);
 const shadowMaterial=new T.ShaderMaterial({
  transparent:true,depthWrite:false,
  vertexShader:`varying vec2 q;void main(){q=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 q;void main(){gl_FragColor=vec4(.071,.037,.185,.55*(1.-smoothstep(.05,.5,length(q))));}`
 });
 function contact(x,y,z,w,d){
  const m=new T.Mesh(shadowGeometry,shadowMaterial);
  m.rotation.x=-Math.PI/2;m.position.set(x,y+.012,z);m.scale.set(w,d,1);scene.add(m);return m;
 }
 // Keep the first and last bays fixed while switching the equipment between them.
 const bays=[];
 const top=7.15,mid=5.48,kiln=3.58,bath=2.02;
 for(const [x,z,h] of [[1,-1,top],[1,1,mid],[3,-1,4.5],[3,1,kiln],[5,0,bath]]){
  const tower=put('Tower',x,0,z);
  const deck=put('Deck',x,h,z);
  tower.scale.y=h-.12;
  bays.push({tower,deck});
 }
 put('Tray',1,top,-1);
 // Work in the plane parallel to the camera through the receiving tray.
 const rig=new T.Group();
 rig.position.set(1,top+.16,-.74);
 rig.quaternion.copy(camera.quaternion);
 scene.add(rig);
 function link(name){
  const part=put(name);
  rig.add(part);
  part.traverse(o=>o.castShadow=false);
  return part;
 }
 const pivot=link('Pivot'),upper=link('Boom'),lower=link('Boom'),elbow=link('Hinge'),bucket=link('Bucket');
 const lip=new T.Vector3(),landing=new T.Vector3(),axisZ=new T.Vector3(0,0,1),axisX=new T.Vector3(1,0,0);

 bucket.rotation.x=.39;bucket.scale.setScalar(1.12);
 // Forward kinematics: both steel links keep their length. The bucket
 // curls to collect, lowers under load, tips, then takes a higher return arc.
 function swing(part,from,to,length,angle){
  part.position.copy(from.position);
  part.rotation.set(.24,0,angle,'ZXY');
  part.scale.x=length;
  to.position.set(from.position.x+length*Math.cos(angle),from.position.y+length*Math.sin(angle),0);
 }
 const dumpOffset=new T.Vector3(1.55*Math.cos(2.98)+1.44*Math.cos(3.86),
  1.55*Math.sin(2.98)+1.44*Math.sin(3.86),0);
 const curl=t=>-.34-.46*smooth(t/.105)+1.92*smooth((t-.245)/.205)-1.46*smooth((t-.54)/.37);
 function excavate(u){
  const lift=camera.top-7.31;
  const down=smooth((u-.08)/.26);
  const back=smooth((u-.52)/.48);
  const extend=smooth((u-.06)/.28)-smooth((u-.59)/.41);
  pivot.position.set(3.07,2.91+lift+.31*clamp(camera.right-4.75),0);
  const shoulder=2.65+.33*(down-back)-.105*Math.sin(Math.PI*back);
  swing(upper,pivot,elbow,1.55,shoulder);
  swing(lower,elbow,bucket,1.44,3.31+.55*extend);
  bucket.rotation.z=curl(u);

 }
 const rams=[.39,1,1.61].map(x=>put('Push',x,top,-1.56));
 const crusher=put('Crusher',1,mid,1);
 const rolls=[1.33,1.7].map(x=>put('Roll',x,mid+.355,1));
 const furnace=put('Kiln',3,kiln,1);
 const melt=foundry(scene,camera,kiln,bath);
 const flame=Array.from({length:9},(_,i)=>{
  const m=new T.Mesh(new T.ConeGeometry(.089,.29,6),new T.MeshBasicMaterial({color:i%2?0xffc200:0xff7400}));
  m.position.set(3.949,kiln+.26,.49+i*.128);scene.add(m);return m;
 });
 // A small additive pool of light at the furnace mouth.
 const glow=new T.Mesh(new T.PlaneGeometry(2.3,1.5),new T.ShaderMaterial({
  transparent:true,blending:T.AdditiveBlending,depthWrite:false,
  uniforms:{strength:{value:0}},
  vertexShader:'varying vec2 q;void main(){q=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'uniform float strength;varying vec2 q;void main(){float w=max(0.,1.-2.*length(q));gl_FragColor=vec4(1.,.34,.045,w*w*strength);}'
 }));
 glow.position.set(4.06,kiln+.39,1.08);glow.quaternion.copy(camera.quaternion);scene.add(glow);
 const cinders=new T.InstancedMesh(new T.OctahedronGeometry(.043),new T.MeshBasicMaterial({color:0xffdb72}),10);
 cinders.frustumCulled=false;scene.add(cinders);
 const pump=put('Pump',5,bath,-1.37);
 const springs=[put('Spring',1,mid+.076,1),put('Spring',3,4.58,-1)];
 const cascade=put('Plinko',1,5.46,.105);
 const carousel=put('Carousel',3,mid,-1),rotor=put('Rotor',3,mid+.358,-1);
 const portals=[put('Entry',1,mid+.78,.87),put('Exit',3,5.36,-.57)];
 portals[0].rotation.x=-Math.PI/2;
 const fields=portals.map((gate,index)=>{
  const field=new T.Mesh(new T.CircleGeometry(.487,32),new T.ShaderMaterial({
   uniforms:{tint:{value:index?new T.Vector3(.08,.76,1):new T.Vector3(1,.49,.06)},pulse:{value:0}},
   vertexShader:'varying vec2 q;void main(){q=uv*2.-1.;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
   fragmentShader:`varying vec2 q;
    uniform vec3 tint;
    uniform float pulse;
    void main(){
     float r=length(q);
     float wave=.5+.5*cos(16.*r-8.*pulse);
     float light=.16+.69*pow(r,3.)+.32*pulse+.16*wave;
     gl_FragColor=vec4(tint*light+vec3(.08,.04,.21)+.44*smoothstep(.87,.99,r),1.);
    }`
  }));
  gate.add(field);
  return field;
 });
 const pipe=put('Pipe',5,bath+.52,-.84);
 pipe.rotation.x=.29;
 const spray=new T.InstancedMesh(kit.getObjectByName('Water').children[0].geometry,kit.getObjectByName('Water').children[0].material,38);
 const transform=new T.Object3D();
 spray.frustumCulled=false;scene.add(spray);
 const pumpShadow=contact(5,bath+.01,-1.37,.98,.81);
 put('Track',-.25,0,3.19);
 const ripple=new T.Mesh(new T.RingGeometry(.155,.193,26),new T.MeshBasicMaterial({color:0xaaf3ff,transparent:true,opacity:.73}));
 ripple.rotation.x=-Math.PI/2;ripple.position.set(5,bath+.036,.99);scene.add(ripple);
 const cart=put('Cart',5.15,.31,3.19);
 const cartShadow=contact(5.15,.17,3.19,2.45,1.91);
 const bars=Array.from({length:6},()=>put('Ingot'));
 // A shallow bed of stock is visual only. Only the feed masks advance inventory.
 const pile=Array.from({length:0},(_,i)=>{
  const x=.25+i%5*.37,z=-.25-Math.floor(i/5)*.34;
  const m=put('Ore',x,top+.148,z);m.rotation.set(.4*i,1.73*i,.63*i);
  m.scale.setScalar(.67+.042*Math.sin(i));return m;
 });
 const goods=Array.from({length:4},(_,j)=>Array.from({length:5},()=>{
  const m=put(j>=2?'Ingot':'Ore');
  m.scale.setScalar(j===3?.72:.62);
  m.userData.contact=contact(0,0,0,.53,.46);
  return m;
 }));
 const sphere=new T.SphereGeometry(.31,20,14);
 const marbleFinish=[0xff1946,0xffc400,0x059aff,0x1ef881].map(color=>
  new T.MeshStandardMaterial({color,roughness:.16,metalness:.08,emissive:color,emissiveIntensity:.14}));
 const paint=(m,i)=>m.material=marbleFinish[i%4];
 function clean(){
  const m=new T.Mesh(sphere,marbleFinish[0]);scene.add(m);return m;
 }
 goods[2]=goods[2].map(old=>{
  old.visible=false;const m=clean();m.userData=old.userData;return m;
 });
 function block(x,y,z,w,h,d,color){
  const m=new T.Mesh(new T.BoxGeometry(w,h,d),new T.MeshStandardMaterial({color,roughness:.32}));
  m.position.set(x,bath+y,z);scene.add(m);return m;
 }
 const rack=Array.from({length:4},()=>put('Ingot'));
 block(5,.05,.03,1.82,.1,3.68,0x26395b);
 for(const x of [4.18,5.82]){
  block(x,.28,0,.1,.46,3.69,0xffb51f);
  block(x,.52,1.25,.15,.91,.21,0x753edc);
 }
 block(5,1,1.25,1.8,.22,.35,0x55259c);
 const dyes=[0xff1232,0xffca00,0x137aff,0x12db47].map((c,i)=>block(4.4+i*.4,1.18,1.25,.31,.29,.3,c));
 block(5,.57,-.13,1.44,.91,.81,0xff9521);
 block(5,.49,.29,1.26,.69,.06,0x441c34);
 const fire=block(5,.46,.33,1.04,.45,.04,0xff4d00);
 const blank=block(5,.29,.6,.76,.24,.56,0xfff3d2);
 const jet=block(5,.63,1.25,.42,.54,.13,0xffffff);

 const stock=Array.from({length:12},clean),pair=[clean(),clean()];
 const pos=i=>new T.Vector3(2.47+(i%2)*.48,4.83+.42*Math.floor(i/6),-.43-.56*(Math.floor(i/2)%3));
 const navy=0x192649,amber=0xffb221;
 function piece(parent,x,y,z,w,h,d,c){
  const m=block(x,y-bath,z,w,h,d,c);parent.add(m);return m
 }
 for(const z of [-1.94,-.06])piece(scene,3,4.62,z,1.97,.21,.08,amber);
 piece(scene,3.97,4.62,-1,.08,.21,1.91,amber);
 piece(scene,3.89,5.84,-1.78,.14,2.68,.14,navy);
 piece(scene,3.39,7.14,-1.78,1.15,.18,.18,amber);
 piece(scene,2.91,7.14,-.31,.16,.18,3.13,navy);
 const lift=new T.Group();scene.add(lift);
 piece(lift,0,0,0,.78,.26,.46,amber);
 piece(lift,0,.17,0,.34,.14,.35,navy);
 const cable=piece(scene,0,0,0,.054,1,.054,0x8898bc);
 const jaws=[-1,1].map(d=>{
  const g=new T.Group();lift.add(g);
  piece(g,0,-.27,0,.115,.6,.22,navy);
  piece(g,-d*.09,-.56,0,.27,.11,.22,amber);return g;
 });
 const modules=Array.from({length:9},()=>{const g=new T.Group();scene.add(g);return g});
 const belt=modules[0],tilt=modules[5];
 for(const g of [belt,tilt,modules[8]]){
  g.position.set(2,5.47,.28);g.rotation.order='YXZ';g.rotation.y=-.64;
  piece(g,0,0,0,.62,.13,1.54,navy);
  for(const x of [-.32,.32])piece(g,x,.08,0,.055,.12,1.55,amber)
 }
 const treads=Array.from({length:8},()=>piece(belt,0,.09,0,.57,.07,.13,0x36bce2));
 const fan=new T.Group();modules[6].add(fan);fan.position.set(1.6,6,1.37);
 for(let j=0;j<4;j++){
  const blade=new T.Group();fan.add(blade);blade.rotation.z=j*Math.PI/2;
  piece(blade,0,.22,0,.15,.38,.09,0x42e3ff)
 }
 const magnet=new T.Group();modules[7].add(magnet);
 piece(magnet,0,.17,0,.58,.16,.2,0xfa2144);
 for(const d of [-1,1]){
  piece(magnet,d*.21,0,0,.16,.3,.2,0xfa2144);
  piece(magnet,d*.21,-.18,0,.16,.13,.2,0xdbf6ff);
 }
 for(let i=0;i<4;i++)piece(modules[4],1.76+i*.19,5.73-i*.22,.68-i*.29,.52,.13,.39,i%2?0x189bff:0x44fff9);
 const coolant=Array.from({length:14},()=>{const m=clean();modules[8].add(m);m.scale.setScalar(.18);return m});
 function transfer(f,u){
  const r=f.path;
  modules.forEach((m,i)=>m.visible=i===r);
  belt.rotation.x=-.57;tilt.rotation.x=-1.1*smooth(u);
  treads.forEach((m,i)=>m.position.z=.71-1.44*((i/8+u)%1));
  fan.rotation.z=6.283*u;
  coolant.forEach((m,i)=>m.position.set(.2*Math.sin(i*8),.16+.8*((i/14-u+1)%1),.45*Math.cos(i*3)));
  portals.forEach((g,i)=>{g.visible=r===1;g.position.set(i?2.64:1.7,i?5.86:5.78,i?-.48:.72);g.scale.setScalar(.65);fields[i].material.uniforms.pulse.value=u});
  springs.forEach((g,i)=>{g.visible=r===2;g.scale.setScalar(.49);g.position.set(1.58+i*.48,5.66-i*.44,.9-i*.62)});
  for(const g of [carousel,rotor]){g.visible=r===3;g.scale.setScalar(.56);g.position.set(2.05,5.26+(g===rotor?.2:0),.25)}
  rotor.rotation.y=u*Math.PI*2;
  const arm=f.arm,forward=arm===2?smooth(u):arm===3?1:arm===4?1-smooth(u):0;
  const grab=arm===1?smooth(u/.72):arm===2?1-smooth(u/.38):0;
  const x=2.71+.29*forward,z=-.43+1.43*forward;
  lift.position.set(x,6.44-1.2*grab,z);
  cable.position.set(2.91,(7.14+lift.position.y)/2,z);
  cable.scale.y=7.14-lift.position.y;
  const open=arm===1?1-smooth((u-.71)/.29):arm===2?0:arm===3?smooth(u/.27):1;
  jaws.forEach((g,i)=>{g.position.x=(i?1:-1)*.46;g.rotation.z=(i?1:-1)*(.04+.61*open)});
  pair.forEach((m,i)=>{
   paint(m,f.first+i-2+4);
   m.visible=arm===2||arm===3;
   const fall=arm===3?clamp((u-.14)/.8):0;
   m.position.set(x+(i-.5)*.48,lift.position.y-.41-2.22*fall**2,z);
   m.scale.setScalar(.76*(1-smooth((fall-.85)/.15)));
  });
  stock.forEach((m,i)=>{
   paint(m,f.first+i);m.visible=i<f.clean;if(!m.visible)return;
   m.scale.setScalar(.76);
   m.position.copy(pos(i));
   if(arm===2)m.position.lerpVectors(pos(i+2),pos(i),smooth(u));
  });
  const end=pos(Math.min(11,f.clean));
  const a=smooth(u);
  const p=new T.Vector3(1.51,6.06,.94).lerp(end,a);
  const arc=Math.sin(Math.PI*u);
  if(r===1){
   if(u<.5)p.set(1.51+.38*u,6.06-.55*u,.94-.44*u);
   else p.lerpVectors(new T.Vector3(2.64,5.86,-.48),end,(u-.5)*2)
  }else if(r===2)p.y+=.84*Math.abs(Math.sin(2*Math.PI*u));
  else if(r===3){p.x+=.48*arc*Math.cos(u*6.283);p.z+=.48*arc*Math.sin(u*6.283)}
  else if(r===4)p.y+=.22*Math.abs(Math.sin(u*4*Math.PI));
  else if(r===5)p.y+=.34*arc;
  else if(r===6)p.y+=1.2*arc;
  else if(r===7)p.y+=.57*arc;
  magnet.position.copy(p);magnet.position.y+=.47;
  return p;
 }
 const templates=[
 [[0,0],[1,0],[0,1],[1,1]], [[0,0],[1,0],[2,0]], [[0,0],[0,1],[1,1]], [[0,0],[1,0],[2,0],[1,1]]
 ].map((cells,k)=>{
 const g=new T.Group(),mat=new T.MeshStandardMaterial({color:[0xff1232,0xffca00,0x137aff,0x12db47][k],roughness:.33});
 for(const [x,z] of cells){
  for(const [shape,y] of [[new T.BoxGeometry(.29,.22,.29),0],[new T.CylinderGeometry(.077,.077,.08,12),.14]]){
   const m=new T.Mesh(shape,mat);m.position.set((x-(k%2?1:.5))*.29,y,(z-.5)*.29);g.add(m)
  }
 }
 return g
 });
 const parts=templates.map(g=>{scene.add(g);return g});
 const pickup=document.createElement('span');pickup.className='forge-pickup';
 const sparks=Array.from({length:8},(_,i)=>{
  const sp=new T.Mesh(new T.OctahedronGeometry(.13),new T.MeshBasicMaterial({color:i%2?0xffe85a:0x66f9ff,transparent:true,depthWrite:false}));
  sp.visible=false;scene.add(sp);return sp;
 });
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 let active=0;
 function setStage(level){
  active=level;
  const {route:stage,depth}=stages[level-1];
  floor.material.uniforms.cool.value=stage===3?1:0;
  const front=0xffe5c9,edge=0xc4afbd,deckColor=decks[stage-1];
  colors.face.value.setHex(front,T.LinearSRGBColorSpace);
  colors.side.value.setHex(edge,T.LinearSRGBColorSpace);
  colors.surface.value.setHex(deckColor,T.LinearSRGBColorSpace);
  // New seams vary the ore trajectories as well as the order of stations.
  const hue=[0,.032,-.04,.067,-.072,.014][depth];
  colors.surface.value.offsetHSL(hue,0,0);
  const heights=[top,stage===5?0:stage===4?3.74:mid,
   stage===5?mid:stage===2||stage===3||stage===6?4.5:0,kiln,bath];
  bays.forEach(({tower,deck},i)=>{
   const h=heights[i];
   tower.visible=deck.visible=h>0;
   if(!h)return;
   tower.scale.y=h-.12;
   deck.position.y=h;
   if(i===4){
    tower.scale.z=deck.scale.z=stage===6?2:1;
    tower.position.z=deck.position.z=stage===6?0:1;
   }
  });
  for(const m of [crusher,...rolls])m.visible=stage===1||stage===6;
  furnace.visible=stage!==6;
  for(const tip of flame)tip.visible=stage!==6;
  for(const m of springs)m.visible=stage===2;
  for(const m of portals)m.visible=stage===3;
  cascade.visible=stage===4;
  rotor.visible=carousel.visible=stage===5;
  for(const m of [pump,pipe,pumpShadow,spray,ripple])m.visible=stage===6;
 }
 function draw(t,f,feed,flash,level=stageOf(f),shakeAt=-9999){
  const {route:stage,depth}=stages[level-1];
  const u=t;
  const ms=performance.now();
  const shakeAge=ms-shakeAt;
  if(!reduced.matches&&shakeAge>=0&&shakeAge<420){
   const amp=(1-shakeAge/420)*.34;
   camera.position.set(13.1+Math.sin(shakeAge*.065)*amp,19.74+Math.cos(shakeAge*.09)*amp*.5,16.3+Math.sin(shakeAge*.05)*amp);
   camera.lookAt(target);
  }else if(camera.position.x!==13.1||camera.position.y!==19.74){
   camera.position.set(13.1,19.74,16.3);camera.lookAt(target);
  }
  if(active!==level)setStage(level);
  if(stage===6){
   let delay=1;
   for(let i=0;i<5;i++)if(f.rows[2]&(1<<i))delay=Math.min(delay,laneDelay(i,depth));
   melt(true,reduced.matches?0:ms,delay===1?0:clamp((u-delay)/(1-delay)),f.rows[2]);
  }else melt(false);
  rotor.rotation.y=Math.PI*.5*smooth(u/.55)+Math.PI/6*smooth((u-.55)/.45);
  if(stage===3)portals.forEach((gate,i)=>{
   gate.rotation.z=u*Math.PI/3;
   const transit=i?f.rows[1]:f.rows[0];
   fields[i].material.uniforms.pulse.value=transit?smooth(i?1-u/.38:(u-.67)/.33):0;
  });
  springs.forEach((pad,i)=>{
   const stroke=Math.sin(Math.PI*clamp((u-(i?.46:0))/.2));
   pad.scale.y=1+stroke*.63;
  });
  const ring=u*3%1;
  ripple.scale.setScalar(.33+ring*1.45);ripple.material.opacity=.86*(1-ring);
  excavate(feed?u:0);
  const push=i=>.21*(1-Math.cos(2*Math.PI*(u+i/3)));
  const shock=clamp((u-.705)/.29);
  rams.forEach((m,i)=>m.position.z=-1.61+push(i));
  pile.forEach((m,i)=>{m.position.z=-.24-Math.floor(i/5)*.34+push(i%3)*.22;m.rotation.x=.4*i+push(i%3)*.41;
   m.position.y=top+.148+(feed&&!reduced.matches ? .16*Math.abs(Math.sin(shock*7+i*.22))*Math.sin(shock*Math.PI):0);});
  rolls.forEach((m,i)=>m.rotation.z=(i?1:-1)*u*4*Math.PI);
  flame.forEach((m,i)=>m.scale.y=.47+.94*(.5+.5*Math.sin(i*17+u*8*Math.PI)));
  const forging=f.rows[2]&&!reduced.matches?1-smooth((u-.28)/.31):0;
  glow.material.uniforms.strength.value=.44+forging*.92;
  cinders.visible=forging>0;
  if(cinders.visible){
   for(let i=0;i<10;i++){
    const t=clamp((u-.023*i)/.31),h=4*t*(1-t);
    transform.position.set(3.99+t*(.4+.07*i),kiln+.42+h*(.28+.04*i)-t*t*.88,.64+.086*i);
    transform.scale.setScalar(h*forging);
    transform.updateMatrix();cinders.setMatrixAt(i,transform.matrix);
   }
   cinders.instanceMatrix.needsUpdate=true;
  }
  if(stage===6)for(let i=0;i<spray.count;i++){
   const v=(i*.618+u*3)%1;
   const r=.025+.156*v*v;
   transform.position.set(5+Math.sin(i*9)*r,bath+Math.max(.043,.45-.72*v*v),-.57+2*v+.14*Math.cos(i*16)*v);
   transform.scale.setScalar(.54+.54*Math.sin(i*92)**2);
   transform.updateMatrix();spray.setMatrixAt(i,transform.matrix);
  }
  if(stage===6)spray.instanceMatrix.needsUpdate=true;
  const trip=false&&f.turn>3&&f.turn%4===0&&!reduced.matches;
  cart.position.x=cartShadow.position.x=5.15+(trip?5.7*Math.sin(Math.PI*clamp(u/.66))**2:0);
  bars.forEach((m,i)=>{
   m.visible=i<Math.min(f.iron,trip&&u<.33?6:f.turn%4*2);
   m.position.set(cart.position.x+(i%2-.5)*.59,.56,2.81+Math.floor(i/2)*.38);
   m.scale.setScalar(.73);
  });
  for(const item of [spray,pipe,pump,pumpShadow,ripple])item.visible=false;
  const load=f.oven?smooth(u/.66):0;
  rack.forEach((m,i)=>{
   m.visible=f.oven||i<f.bar;
   m.position.set(5+(i%2-.5)*.72,bath+.24,(-1.52+.57*Math.floor(i/2))*(1-load));
   m.scale.setScalar(.82);
  });
  fire.material.emissive.setHex(f.oven?0xffaa14:0x661100);
  blank.visible=!!(f.oven&&u>.58||f.batch.length&&u<.44);
  blank.position.z=f.oven?.34+.37*smooth((u-.58)/.42):.71+.56*smooth(u/.44);
  jet.visible=!!f.batch.length&&u>.3&&u<.64;
  if(jet.visible)jet.material.color.copy(dyes[f.batch[0]].material.color);

  const transport=transfer(f,u);
  parts.forEach((g,k)=>{
   g.visible=f.batch[0]===k&&u>=.44;
   const a=clamp((u-.73)/.27);
   g.position.set(5,bath+.29-1.72*a*a,1.27+.53*smooth((u-.44)/.29)+1.39*a);
  });
  goods.forEach((row,j)=>row.forEach((m,i)=>{
   const shadow=m.userData.contact;
   shadow.visible=false;
   m.visible=!!((j?f.rows[j-1]:feed)&(1<<i));
   if(!m.visible)return;
   const lane=(i-2)*.32;
   const delay=laneDelay(i,depth);
   const v=clamp((u-delay)/(1-delay));
   let y;
   if(j===0){
    // A single tipping bucket feeds all five lanes. Keep the stones in the
    // scoop through pickup and release them in sequence during the dump.
    const release=oreImpact(i)-.36;
    const a=clamp((u-release)/.36);
    const pour=smooth((u-release+.067)/.067);
    const angle=curl(release);
    lip.set(-.343-.443*pour,-.213-.176*pour,lane*.29)
      .multiplyScalar(bucket.scale.x)
      .applyAxisAngle(axisZ,u<release?bucket.rotation.z:angle)
      .applyAxisAngle(axisX,bucket.rotation.x);
    if(u<release)lip.add(bucket.position);
    else lip.add(pivot.position).add(dumpOffset);
    lip.applyQuaternion(rig.quaternion).add(rig.position);
    landing.set(1+lane,top+.16,-.74);
    m.position.copy(lip).lerp(landing,a);
    m.position.y+=(lip.y-landing.y)*a*(1-a)+.092*Math.sin(Math.PI*clamp((u-release-.36)/.152));
    m.rotation.set(a*5,i,a*3);
    m.scale.setScalar(.7*(.7+.3*pour));
    y=top;
   }else if(j===1||j===2){
    // Two cycles per route. Each segment starts where the preceding batch landed.
    const first=j===1, arc=4*v*(1-v);
    const dx=lane*.61;
    m.rotation.set(v*6,i,-v*5);
    m.scale.setScalar(.7);
    y=-5;
    if(stage===1||stage===6){
     if(first){
      const z=-.74+1.68*v,a=clamp((v-.39)/.61);
      y=z<0?top:mid+.42;
      m.position.set(1+lane+(.51-lane)*smooth(a),top+.16+.18*Math.sin(Math.PI*a)-1.25*a*a,z);
     }else{
      paint(m,f.first+f.clean);m.position.copy(transport);
      m.scale.setScalar(.76*(f.path===1?clamp(Math.abs(u-.5)*6):1));
     }
    }else if(stage===2){
     if(first){
      const a=clamp((v-.38)/.62);
      m.position.set(1+lane,top+.16-1.43*a*a,-.74+1.74*v);
     }else{
      const a=clamp(v/.5),b=clamp((v-.5)/.5);
      m.position.set(1+lane+2*a-(lane-dx)*a,mid+.4-.98*a+(5+.44*depth)*a*(1-a)-1.06*b+(4+.26*depth)*b*(1-b),1-2*a+2*b);
     }
    }else if(stage===3){
     if(first){
      m.position.set(1+lane*(1-.64*v),top+.16-1.05*v*v,-.74+1.61*v);
      m.scale.multiplyScalar(1-smooth((v-.82)/.18));
     }else{
      m.position.set(3+dx*(.6+.4*v),5.36-1.51*v*v,-.57+1.57*v);
      m.scale.multiplyScalar(smooth(v/.17));
     }
    }else if(stage===4){
     if(first){
      // Cross each row through its .446-wide gaps. Shift lanes halfway between rows.
      const q=clamp((v-.22)/.78)*5.6;
      const shift=((i+depth)%2?1:-1)*.223;
      const laneX=(i%3-1)*.446;
      const offset=shift*(.5-.5*Math.cos(q*Math.PI));
      m.scale.setScalar(.44);
      m.position.set(1+laneX+offset,top+.16-.572*q,-.74+1.1*smooth(v/.25));
     }else{
      const offset=(i%3-1)*.446+((i+depth)%2?1:-1)*.077;
      m.scale.setScalar(.44);
      m.position.set(1+offset+(2-offset+dx)*v,4.11-.27*v+.44*arc,.36+.64*v);
     }
    }else if(stage===5){

     const radius=.47+lane*.21;
     if(first){
      const a=clamp(v/.51);
      m.position.set(1+lane+(2-radius-lane)*a,top+.16-1.43*a*a,-.74-.26*a);
     }else{
      const a=clamp(v/.55),b=clamp((v-.55)/.45);
      const theta=Math.PI*(1-.5*smooth(a));
      m.position.set(3+radius*Math.cos(theta)+dx*b,mid+.4-2.03*b*b,-1+radius*Math.sin(theta)+(2-radius)*b);
     }
    }
   }else if(stage===6){
    const travel=smooth((v-.38)/.62);
    const slot=f.bar%4;
    m.scale.setScalar(.78*smooth((v-.3)/.13));
    m.position.set(5+(slot%2-.5)*.72*travel,bath+.26+.99*Math.sin(Math.PI*travel),1+(-2.52+.57*Math.floor(slot/2))*travel);
    y=bath;
   }else{
    const release=clamp(v/metalImpact),fall=clamp((v-.71)/.29);
    const x=3.75+(1.25+lane*.61)*smooth(release);
    y=release<.52?kiln:bath;
    m.scale.setScalar(.72);
    const travel=1.03;
    const entry=.8;
    m.position.set(x,kiln+.11+.25*release-1.9*release*release+.18*fall-1.55*fall*fall,
      entry+lane*.51*(1-fall)+travel*smooth((v-.34)/.45)+(3.19-entry-travel)*fall);
    const settle=clamp((v-metalImpact)/.14);
    m.position.y+=.095*Math.sin(Math.PI*settle)*(1-settle);
    m.rotation.z=-.38*Math.sin(Math.PI*release)+.08*Math.sin(2*Math.PI*settle)*(1-settle);m.rotation.x=fall*.37;
   }
   const height=m.position.y-y;
   shadow.visible=height>=0&&height<.39&&(j===0||(j===1&&m.position.z<0)||(j===3&&m.position.z<1.91&&m.position.x>4.12));
   shadow.position.set(m.position.x,y+.029,m.position.z);
  }));
  sparks.forEach((sp,i)=>{
   const activeSpark=!!flash&&u<.48&&!reduced.matches;
   sp.visible=activeSpark;
   if(!activeSpark)return;
   const a=clamp(u/.48);
   const ang=i*Math.PI/4+a*2.1;
   sp.position.set(cart.position.x+Math.cos(ang)*(.35+a*1.05),.82+a*1.7-(a*a)*.65,3.19+Math.sin(ang)*(.35+a*.8));
   sp.rotation.set(a*6,a*5,0);
   sp.scale.setScalar(1-a*.75);
   sp.material.opacity=1-a;
  });
  pickup.hidden=!flash||u>.48;
  if(!pickup.hidden){
   pickup.textContent='+'+flash;
   pickup.style.transform='translateY('+(-u*62)+'px)';
   pickup.style.opacity=1-smooth((u-.23)/.25);
  }
  renderer.render(scene,camera);
 }
 function dispose(){
  observer.disconnect();canvas.remove();pickup.remove();
  const resources=new Set();
  scene.traverse(o=>{if(o.isMesh){resources.add(o.geometry);resources.add(o.material);}});
  resources.forEach(r=>r.dispose());sun.shadow.dispose();reflections.dispose();renderer.dispose();renderer.forceContextLoss();
 }
 signal.addEventListener('abort',dispose,{once:true});
 host.append(canvas,pickup);
 return draw;
}

// An open crucible replaces the closed kiln on the cooling route.
function foundry(scene,camera,kiln,bath){
 const group=new T.Group();
 scene.add(group);
 const iron=new T.MeshStandardMaterial({color:0x273359,metalness:.56,roughness:.36});
 const brass=new T.MeshStandardMaterial({color:0xffaa24,metalness:.46,roughness:.31});
 function mesh(shape,material,x,y,z){
  const m=new T.Mesh(shape,material);
  m.position.set(x,y,z);group.add(m);return m;
 }
 const box=(w,h,d,mat,x,y,z)=>mesh(new T.BoxGeometry(w,h,d),mat,x,y,z);
 box(1.86,.39,1.86,iron,3,kiln+.2,1);
 for(const s of [-1,1]){
  box(.13,.14,1.86,brass,3+s*.865,kiln+.42,1);
  box(1.62,.14,.13,brass,3,kiln+.42,1+s*.865);
  box(1.8,.064,.04,brass,3,kiln+.14,1+s*.93);
  for(let i=-2;i<=2;i++)mesh(new T.SphereGeometry(.055,8,6),brass,3+i*.33,kiln+.29,1+s*.93);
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
 mesh(new T.PlaneGeometry(1.63,1.63),lava,3,kiln+.406,1).rotation.x=-Math.PI/2;
 const path=new T.CatmullRomCurve3([
  new T.Vector3(3.66,kiln+.43,1),new T.Vector3(4.1,kiln+.55,1),
  new T.Vector3(4.52,kiln+.3,1),new T.Vector3(5,bath+.12,1)]);
 for(const s of [-1,1]){
  box(.66,.12,.08,brass,3.98,kiln+.53,1+s*.23);
  box(1.69,.1,.072,iron,5,bath+.07,1+s*.35);
 }
 const stream=mesh(new T.TubeGeometry(path,24,.15,10,false),lava,0,0,0);
 const light=new T.PointLight(0xff520b,0,3.8);
 light.position.set(3.6,kiln+.95,1);group.add(light);
 const fog=new T.ShaderMaterial({
  uniforms:{opacity:{value:0}},transparent:true,depthWrite:false,
  vertexShader:'varying vec2 p;void main(){p=uv-.5;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:'varying vec2 p;uniform float opacity;void main(){gl_FragColor=vec4(.84,.98,1.,opacity*(1.-smoothstep(.04,.5,length(p))));}'
 });
 const puff=Array.from({length:7},()=>mesh(new T.PlaneGeometry(1,1),fog,0,0,0));
 return (enabled,ms,u,row)=>{
  group.visible=enabled;
  light.intensity=0;
  if(!enabled)return;
  time.value=ms*.002;
  heat.value=row?1-smooth((u-.3)/.24):0;
  light.intensity=3+heat.value*5+.45*Math.sin(time.value*3);
  stream.visible=!!row&&u<.73;
  const head=clamp(u/.34),tail=clamp((u-.39)/.34);
  stream.geometry.setDrawRange(Math.floor(tail*24)*60,(Math.ceil(head*24)-Math.floor(tail*24))*60);
  fog.uniforms.opacity.value=row ? .68*Math.sin(Math.PI*clamp((u-.32)/.55)):0;
  puff.forEach((p,i)=>{
   const a=clamp((u-.32-i*.021)/.46);
   p.visible=fog.uniforms.opacity.value>0;
   p.position.set(5+Math.sin(i*12)*(.25+a*.4),bath+.12+a*(1.4+.1*i),1+.23*Math.cos(i*5)+a*.38);
   p.scale.setScalar(.18+a*.93);p.quaternion.copy(camera.quaternion);
  });
 };
}
