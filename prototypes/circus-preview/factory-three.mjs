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
 // Reuse Three's directional shadow lookup on the painted, sRGB surfaces.
 function painted(fragment){
  return new T.ShaderMaterial({
   lights:true,uniforms:T.UniformsUtils.clone(T.UniformsLib.lights),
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
    #include <bsdfs>
    #include <lights_pars_begin>
    #include <shadowmap_pars_fragment>
    #include <shadowmask_pars_fragment>
    varying vec3 n, local, p;
    void main(){
     vec3 N=normalize(n);
     ${fragment}
     c*=mix(vec3(.77,.72,.83),vec3(1.),getShadowMask());
     gl_FragColor=vec4(c,1.);
    }`
  });
 }
 const enamel=painted(`
   vec3 c=mix(vec3(.69,.516,.475),vec3(1.,.816,.694),smoothstep(.0,.97,N.z));
   float rim=pow(1.-clamp(abs(dot(N,normalize(vec3(.44,.61,.66)))),0.,1.),3.);
   c+=.21*rim+.09*max(N.y,0.);
   float level=p.z<-.99?3.44:p.z<1.0?1.46:0.;
   float ground=smoothstep(0.,1.85,p.y-level);
   c*=mix(vec3(.76,.68,.7),vec3(1.),ground);
   c*=.94+.06*smoothstep(0.,.38,local.y);
   c+=.035*(1.-smoothstep(-2.,2.,p.x));
   c+=.06*smoothstep(.97,1.,local.y);
 `);
 const worktop=painted(`
   vec3 c=mix(vec3(.91,.88,1.),vec3(.73,.70,.925),.5+.16*local.x-.25*local.z);
   c-=.083*smoothstep(.68,.91,abs(local.z));
   c-=.18*(1.-smoothstep(.65,1.65,abs(p.x+(p.z<0.?2.26:1.56))));
 `);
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
 renderer.toneMappingExposure=1.0;
 renderer.shadowMap.enabled=true;
 renderer.shadowMap.type=T.PCFShadowMap;
 const canvas=renderer.domElement;
 canvas.className='forge-gl';
 const env=new RoomEnvironment(),pm=new T.PMREMGenerator(renderer);
 const reflections=pm.fromScene(env,.04);
 scene.environment=reflections.texture;scene.environmentIntensity=.48;
 pm.dispose();env.dispose();
 const sun=new T.DirectionalLight(0xfffbf7,2.55);
 sun.position.set(-4,14,4);sun.castShadow=true;
 sun.shadow.mapSize.set(768,768);
 Object.assign(sun.shadow.camera,{left:-6,right:6,top:8,bottom:-6,near:1,far:28});
 sun.shadow.radius=3;sun.shadow.normalBias=.026;sun.shadow.bias=-.00035;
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
 const wagonShade=contact(2.87,.16,2.12,2.56,2.55);
 const ram=put('Ram',-1.27,5.42,-2.12);
 const rod=put('Rod',-1.47,5.56,-2.12);
 const belts=[];
 const decks=[[-.47,5.42,-2.12],[0,3.44,0],[-.02,1.46,2.12]];
 for(const [j,[x,y,z]] of decks.entries()){
  const width=[.93,.81,.77][j];
  const blocks=3-j;
  for(let k=0;k<blocks;k++){
   const tier=put('Tier',x,k*(y-.36)/blocks,z);
   tier.scale.y=(y-.36)/blocks;
   tier.scale.x=width;
  }
  const track=put(j===1?'Belt':'Track',x,y,z);track.scale.x=width;
  const pads=[];
  if(j!==1){belts.push(pads);continue;}
  for(let k=0;k<13;k++){
   const pad=put('Tread',x,y,z);
   pad.scale.x=width;pad.traverse(o=>{o.castShadow=false;});pads.push(pad);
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
 put('Railway',2.87,0,2.12);
 const wagon=put('Wagon',2.87,.33,2.12);
 const ramShade=contact(0,5.42,-2.12,1.1,1.91);
 const goods=Array.from({length:4},(_,j)=>Array.from({length:5},(_,i)=>{
  const m=put(j===3?'Ingot':'Ore');
  m.userData.shadow=contact(0,0,0,j===3?.92:.75,.61);
  m.scale.setScalar(j===3?.9:.96);
  return m;
 }));
 const stack=Array.from({length:6},(_,i)=>put('Ingot',2.54+i%2*.66,.735+Math.floor(i/4)*.26,1.85+(i%4>=2?.49:0)));
 const portals=[put('Amber',.94,4.02,0),put('Ice',-.96,4.02,0)];
 const spring=put('Spring');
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
    pad.position.x=decks[j][0]+dir*((i+u*9)%13-6.5)*.385*.81;
   });
  }
  const push=smooth(u/.56);
  const retract=smooth((u-.56)/.31);
  ram.position.x=-1.23+2.02*(push-retract);
  rod.scale.x=ram.position.x-rod.position.x;
  ramShade.position.x=ram.position.x;
  const squeeze=f.rows[2]?Math.sin(Math.PI*clamp(u/.34))**2:0;
  piston.position.y=2.53-.63*squeeze;hot.intensity=1.4+4*squeeze;
  hopper.position.y=5.42+.04*Math.sin(Math.PI*2*u);
  // The loaded cart departs every fourth batch. Unload it off camera.
  const delivery=f.turn>3 && f.turn%4===0 && !reduced.matches;
  const travel=delivery?10*Math.sin(Math.PI*clamp(u/.68))**2:0;
  wagon.position.z=wagonShade.position.z=2.12+travel;
  const load=f.rows[2] ? .044*Math.sin(Math.PI*clamp((u-.87)*8)):0;
  wagon.position.y=.33-load;
  stack.forEach((m,i)=>{
   m.visible=i<Math.min(6,f.iron,delivery&&u<.31?6:(f.turn%4)*2);
   m.position.z=wagon.position.z+(i%4>=2?.24:-.24);
   m.position.y=wagon.position.y+.405+Math.floor(i/4)*.26;
  });
  for(const hoop of portals){
   hoop.visible=phase===3;
   hoop.rotation.x=u*Math.PI/2;
  }
  spring.visible=phase===2;spring.position.set(.54,3.51+.18*Math.sin(Math.PI*clamp((u-.2)*7)),0);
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
   const lag=[.068,.019,0,.089,.041][i];
   const v=clamp((u-lag)/(1-lag));
   const x0=-.69+dx*.65;
   if(j===0){
    const a=reduced.matches?1:Math.min(clamp((ms-drops[i])/250),smooth((v-.83)/.17));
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
    const fall=clamp((v-.54)/.46);
    const descend=clamp((fall-.27+.38*dz)/(.73+.38*dz));
    m.position.set(x0+2.02*push,5.65+.12*Math.sin(Math.PI*fall)-1.98*descend*descend,-2.12+dz+2.12*smooth(clamp(fall*1.65)));
    m.rotation.z=-push*4-fall*5;
   }else if(j===2){
    const fall=clamp((v-.56)/.44);
    let p=clamp(v/.61);
    if(phase===3){
     const scale=Math.abs(2*p-1);
     m.scale.setScalar(.96*smooth(scale*4));
     p=p<.5?p*.28:.79+(p-.5)*.42;
    }else m.scale.setScalar(.96);
    const jump=phase===2?clamp((v-.16)/.43):0;
    m.position.set(1.33+dx*.65-2.89*p,3.67+4*jump*(1-jump)*1.22-1.52*fall*fall,dz+2.12*smooth(clamp(fall*1.65)));
    m.rotation.z=v*9;
    // Feed the covered inlet behind the press.
    m.position.z=dz*(1-fall)+1.12*smooth(fall);
    m.scale.multiplyScalar(1-smooth((fall-.68)/.32));
   }else{
    const fall=clamp((v-.77)/.23);
    const release=smooth((v-.23)/.59);
    if(v<.23){m.visible=false;return;}
    m.position.set(-1.44+dx+4.30*release,1.47+.46*(1-smooth((release-.17)*3))+.16*Math.sin(Math.PI*fall)-.6*fall*fall,2.12+dz*.86);
    m.rotation.z=-fall*.34;
   }
   const deck=j===1 && m.position.z>-1.1?1:Math.max(0,j-1);
   const floorY=decks[deck][1];
   shade.visible=m.visible && m.position.y>=floorY && m.position.y<floorY+.6 && (j!==3 || m.position.x<1.8) && Math.abs(m.position.z-decks[deck][2])<.92;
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
