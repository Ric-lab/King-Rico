import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {stageOf} from './forge.mjs';

const clamp=x=>Math.min(1,Math.max(0,x));
const smooth=x=>clamp(x)**2*(3-2*clamp(x));
const kitUrl=new URL('./forge-kit.glb',import.meta.url);
export async function createWorkshop(host,signal){
 const {scene:kit}=await new GLTFLoader().loadAsync(kitUrl.href);
 if(signal.aborted)return;
 // Orthographic light study. Bake the warm/cool split into the enamel,
 // while the metal parts reflect the surrounding room.
 const enamel=new T.ShaderMaterial({
  vertexShader:`varying vec3 n;varying vec3 p;
  void main(){n=mat3(modelMatrix)*normal;p=(modelMatrix*vec4(position,1.)).xyz;
   gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
  fragmentShader:`varying vec3 n;varying vec3 p;
  void main(){
   vec3 N=normalize(n);
   vec3 c=mix(vec3(.686,.522,.486),vec3(.992,.8,.663),smoothstep(.04,1.,N.z));
   float rim=pow(1.-abs(dot(N,normalize(vec3(.44,.61,.66)))),3.);
   c+=.25*rim+.08*max(N.y,0.);
   c*=.68+.32*smoothstep(-.45,1.22,p.y);
   c*=1.-.08*smoothstep(1.2,2.6,p.x);
   gl_FragColor=vec4(c,1.);
  }`
 });
 const worktop=new T.ShaderMaterial({
  vertexShader:`varying vec2 p;void main(){p=position.xz;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`varying vec2 p;void main(){
   vec3 c=mix(vec3(.835,.8,1.),vec3(.747,.707,.946),.5+.18*p.x);
   float edge=smoothstep(.79,.91,abs(p.y));
   gl_FragColor=vec4(c-.08*edge,1.);
  }`
 });
 // Broad light cards reflected in the bevels, with a moving glint on the top.
 const silver=new T.ShaderMaterial({
  vertexShader:`varying vec3 n;varying vec3 p;
  void main(){n=mat3(modelMatrix)*normal;p=(modelMatrix*vec4(position,1.)).xyz;
   gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
  fragmentShader:`varying vec3 n;varying vec3 p;void main(){
    vec3 N=normalize(n);
    float spec=pow(max(0.,dot(N,normalize(vec3(.02,1.,.57)))),18.);
    float streak=pow(.5+.5*cos(7.*p.x+5.*p.z),6.);
    vec3 c=mix(vec3(.235,.305,.46),vec3(.765,.855,.996),smoothstep(.05,.94,N.y));
    gl_FragColor=vec4(c+.13*N.z+.5*spec+.26*streak,1.);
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
 renderer.setPixelRatio(Math.min(devicePixelRatio,2));
 renderer.toneMapping=T.ACESFilmicToneMapping;
 renderer.toneMappingExposure=1.08;
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFShadowMap;
 const canvas=renderer.domElement;
 canvas.className='forge-gl';
 const env=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer);
 const reflections=pm.fromScene(env,.04);
 scene.environment=reflections.texture;scene.environmentIntensity=.37;
 pm.dispose();env.dispose();
 const sun=new T.DirectionalLight(0xfffbf7,2.55);
 sun.position.set(-5,12,7);sun.castShadow=true;
 sun.shadow.mapSize.set(768,768);
 Object.assign(sun.shadow.camera,{left:-6,right:6,top:8,bottom:-6,near:1,far:28});
 sun.shadow.normalBias=.026;sun.shadow.bias=-.00035;
 const rim=new T.DirectionalLight(0xa9ceff,1.55);rim.position.set(5,4,-6);
 scene.add(sun,rim,new T.HemisphereLight(0xfff7f5,0xad99ff,.85));
 const target=new T.Vector3(0,3.47,0);
 camera.position.set(10.1,17.8,15.3);camera.lookAt(target);
 function resize(){
  const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
  const span=Math.max(9.28,12.05*w/h);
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
  transparent:true,depthWrite:false,
  vertexShader:'varying vec2 v; void main(){v=position.xy;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
  fragmentShader:`varying vec2 v; void main(){
   vec2 d=abs(fract(v*.64)-.5);
   float grid=smoothstep(.484,.50,max(d.x,d.y));
   float front=dot(v,vec2(.55,-.835));
   float ao=smoothstep(0.,2.,length(max(abs(v)-vec2(2.55,2.94),0.)));
   vec3 tint=mix(vec3(.13,.105,.27),vec3(.455,.47,.654),ao);
   gl_FragColor=vec4(tint-grid*.065,smoothstep(-4.3,-1.25,front));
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
 contact(-1.94,5.42,-2.12,2.9,1.88);
 contact(-1.21,1.46,2.12,2.7,1.9);
 contact(2.92,.04,2.12,2.56,2.55);
 const ram=put('Ram',-1.27,5.42,-2.12);
 const belts=[];
 const decks=[[-.47,5.42,-2.12],[0,3.44,0],[-.02,1.46,2.12]];
 for(const [j,[x,y,z]] of decks.entries()){
  const blocks=3-j;
  for(let k=0;k<blocks;k++){
   const tier=put('Tier',x,k*(y-.36)/blocks,z);
   tier.scale.y=(y-.36)/blocks;
   if(j===2)tier.scale.x=.77;
  }
  const track=put(j===1?'Belt':'Track',x,y,z);if(j===2)track.scale.x=.77;
  const pads=[];
  if(j!==1){belts.push(pads);continue;}
  for(let k=0;k<13;k++){
   const pad=put('Tread',x,y,z);
   if(j===2)pad.scale.x=.77;pad.traverse(o=>{o.castShadow=false;});pads.push(pad);
  }
  belts.push(pads);
 }
 for(let i=0;i<12;i++){
  const pile=put('Ore',-2.26+(i%3-1)*.4,7.39+Math.sin(i*17)*.11,-2.12+(Math.floor(i/3)-1.5)*.39);
  pile.rotation.y=i*2.4;
 }
 const hopper=put('Hopper',-2.26,5.42,-2.12);
 put('Furnace',-1.56,1.46,2.12);
 const piston=put('Piston',-1.56,2.36,2.12);
 const hot=new T.PointLight(0xff580a,1.6,2.2);hot.position.set(-1.48,2.14,2.93);scene.add(hot);
 const railMat=new T.MeshStandardMaterial({color:0x394472});
 for(const side of [-1,1]){
  const rail=new T.Mesh(new T.BoxGeometry(.095,.07,13),railMat);
  rail.position.set(2.87+side*.51,.031,2.12);scene.add(rail);
 }
 const wagon=put('Wagon',2.87,.19,2.12);
 const goods=Array.from({length:4},(_,j)=>Array.from({length:5},(_,i)=>{
  const m=put(j===3?'Ingot':'Ore');
  m.userData.shadow=contact(0,0,0,j===3?.92:.75,.61);
  m.scale.setScalar(j===3?.9:.96);
  return m;
 }));
 const stack=Array.from({length:6},(_,i)=>put('Ingot',2.54+i%2*.66,.59+Math.floor(i/4)*.26,1.85+(i%4>=2?.49:0)));
 const portals=[1.06,-.96].map((x,i)=>{
  const hoop=new T.Mesh(new T.TorusGeometry(.86,.091,10,40),new T.MeshStandardMaterial({color:i?0x36faff:0xffb920,emissive:i?0x00aac9:0xff6410}));
  hoop.rotation.y=Math.PI/2;hoop.position.set(x,4.1,0);scene.add(hoop);
  return hoop;
 });
 const spring=new T.Mesh(new T.BoxGeometry(.91,.16,1.68),new T.MeshStandardMaterial({color:0x10d5be}));
 scene.add(spring);
 const steam=Array.from({length:6},()=>{
  const puff=new T.Mesh(new T.IcosahedronGeometry(.13,1),new T.MeshBasicMaterial({color:0xffedf8,transparent:true,depthWrite:false}));
  scene.add(puff);return puff;
 });
 const pickup=document.createElement('span');pickup.className='forge-pickup';
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 function draw(t,f,feed,drops,flash){
  const phase=stageOf(f),u=reduced.matches?.42:t;
  for(let j=0;j<3;j++){
   const dir=j===1?-1:1;
   belts[j].forEach((pad,i)=>{
    pad.position.x=decks[j][0]+dir*((i+u*9)%13-6.5)*.385*(j===2?.77:1);
   });
  }
  const push=smooth(u/.55);
  const retract=smooth((u-.55)/.39);
  ram.position.x=-1.39+2.31*(push-retract);
  const squeeze=Math.sin(Math.PI*clamp((u-.55)*2.4))**2;
  piston.position.y=2.53-.63*squeeze;hot.intensity=1.4+4*squeeze;
  hopper.position.y=5.42+.04*Math.sin(Math.PI*2*u);
  wagon.position.y=.19-.056*Math.sin(Math.PI*clamp((u-.9)*10));
  stack.forEach((m,i)=>m.visible=i<Math.min(6,f.iron));
  for(const hoop of portals)hoop.visible=phase===3;
  spring.visible=phase===2;spring.position.set(.65,3.51+.18*Math.sin(Math.PI*clamp((u-.2)*7)),0);
  steam.forEach((p,i)=>{
   const a=(u+i/6)%1;
   p.position.set(-2.24-.41*a,4.4+a*.93,1.55);
   p.scale.setScalar(.56+a*1.24);
   p.material.opacity=(1-a)*.38;
  });
  const ms=performance.now();
  if(!reduced.matches){
   const pulse=Math.max(0,1-(ms-Math.max(...drops))/250);
   hopper.scale.set(1+.048*pulse,1-.09*pulse,1+.048*pulse);
  }
  for(let j=0;j<4;j++)goods[j].forEach((m,i)=>{
   m.visible=!!((j?f.rows[j-1]:feed)&(1<<i));
   const shade=m.userData.shadow;shade.visible=false;
   if(!m.visible)return;
   const dz=(i-2)*.31,dx=i%2?.21:-.21;
   const x0=-.91+dx;
   if(j===0){
    const a=reduced.matches?1:Math.min(clamp((ms-drops[i])/250),smooth((u-.78)/.2));
    if(!a){
     const launch=clamp((ms-drops[i])/330);
     m.visible=launch<1;
     m.position.set(-2.3+dx,8.57-1.29*launch*launch,-2.12+dz);
     m.rotation.z=launch*4;
     return;
    }
    m.position.set(x0-.72*(1-a),5.65+.29*Math.sin(Math.PI*a),-2.12+dz);

    m.rotation.z=-a*3;
   }else if(j===1){
    const fall=clamp((u-.66)/.34);
    m.position.set(x0+2.48*push,5.65-1.98*fall*fall,-2.12+dz+2.12*smooth(clamp(fall*1.65)));
    m.rotation.z=-u*9;
   }else if(j===2){
    const fall=clamp((u-.67)/.33);
    let p=clamp(u/.7);
    if(phase===3)p=p<.5?p*.36:.82+(p-.5)*.36;
    const jump=phase===2?clamp((u-.21)/.43):0;
    m.position.set(1.57+dx-3.13*p,3.67+4*jump*(1-jump)*1.22-1.52*fall*fall,dz+2.12*smooth(clamp(fall*1.65)));
    m.rotation.z=u*9;
    if(fall>.69)m.visible=false;
   }else{
    const fall=clamp((u-.72)/.28);
    m.position.set(-1.44+dx+4.30*smooth(u/.95),1.47+.30*Math.sin(Math.PI*fall)-.7*fall*fall,2.12+dz);
    m.rotation.z=-fall*.34;
   }
   const floorY=decks[Math.max(0,j-1)][1];
   shade.visible=m.visible && m.position.y>=floorY && m.position.y<floorY+.6;
   shade.position.set(m.position.x+.025,floorY+.017,m.position.z+.03);
  });
  pickup.hidden=!flash||t>.51;
  if(!pickup.hidden)pickup.textContent='+'+flash;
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
