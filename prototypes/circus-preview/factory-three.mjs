import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {stageOf} from './forge.mjs';

const clamp=x=>Math.min(1,Math.max(0,x));
const smooth=x=>clamp(x)**2*(3-2*clamp(x));
const kitUrl=new URL('./forge-kit.glb?v=3',import.meta.url);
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
     c*=mix(vec3(.855,.83,.874),vec3(1.),getShadowMask());
     gl_FragColor=vec4(c,1.);
    }`
  });
 }
 const enamel=painted(`
   vec3 c=mix(vec3(.783,.62,.558),vec3(.941,.732,.591),smoothstep(.0,.97,N.z));
   float rim=pow(1.-clamp(abs(dot(N,normalize(vec3(.44,.61,.66)))),0.,1.),3.);
   c+=.21*rim+.09*max(N.y,0.);
   float ao=smoothstep(0.,2.9,p.y);
   c*=mix(vec3(.78,.7,.77),vec3(1.),ao);
   c-=.029*(1.-smoothstep(.0,.023,fract(p.y*.84)));
   c+=.095*max(N.z,0.)*exp(-16.*abs(abs(local.x)-1.));
   c+=.062*max(N.x,0.)*exp(-16.*abs(abs(local.z)-1.));
   c-=.047*(1.-smoothstep(0.,.33,local.y));
 `);
 const worktop=painted(`
   vec3 c=mix(vec3(.882,.84,1.),vec3(.727,.69,.931),.51+.13*local.x-.31*local.z);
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
    gl_FragColor=vec4(c+.13*N.z+.5*spec+.19*streak-.07*max(0.,N.x),1.);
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
 sun.target.position.set(3,3,0);scene.add(sun.target);sun.position.set(-1,17,4);sun.castShadow=true;
 sun.shadow.mapSize.set(768,768);
 Object.assign(sun.shadow.camera,{left:-6,right:6,top:8,bottom:-6,near:1,far:28});
 sun.shadow.radius=3;sun.shadow.normalBias=.026;sun.shadow.bias=-.00035;
 const rim=new T.DirectionalLight(0xa9ceff,1.55);rim.position.set(5,4,-6);
 scene.add(sun,rim,new T.HemisphereLight(0xfff7f5,0xad99ff,.85));
 const target=new T.Vector3(3,4.62,1);
 camera.position.set(13.1,19.14,16.3);camera.lookAt(target);
 function resize(){
  const w=host.clientWidth,h=host.clientHeight;if(!w||!h)return;
  const span=Math.max(8.51,13.41*w/h);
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
   float ao=smoothstep(0.,2.,length(max(abs(v-vec2(3.,0.))-vec2(3.,2.),0.)));
   vec3 tint=mix(vec3(.13,.105,.27),vec3(.455,.47,.654),ao);
   float track=abs(v.y+3.19);
   tint*=.67+.33*smoothstep(.67,1.23,track);
   gl_FragColor=vec4(tint-grid*.065,smoothstep(-3.2,.4,front));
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
 // Two-metre bays. The feed, crusher, kiln and quench run clockwise.
 const top=7.15,mid=5.48,kiln=3.58,bath=2.02;
 for(const [x,z,h] of [[1,-1,top],[1,1,mid],[3,-1,4.5],[3,1,kiln],[5,0,bath]]){
  const tower=put('Tower',x,0,z);
  const deck=put('Deck',x,h,z);
  tower.scale.y=h-.12;
  if(x===5)tower.scale.z=deck.scale.z=2;
 }
 put('Tray',1,top,-1);
 const outlet=put('Outlet',1,9.37,-1.63);
 const rams=[.39,1,1.61].map(x=>put('Push',x,top,-1.56));
 put('Crusher',1,mid,1);
 const rolls=[1.33,1.7].map(x=>put('Roll',x,mid+.355,1));
 put('Kiln',3,kiln,1);
 const flame=Array.from({length:9},(_,i)=>{
  const m=new T.Mesh(new T.ConeGeometry(.089,.29,6),new T.MeshBasicMaterial({color:i%2?0xffc200:0xff7400}));
  m.position.set(3.949,kiln+.26,.49+i*.128);scene.add(m);return m;
 });
 put('Pump',5,bath,-1.37);
 const trampoline=put('Spring',3,4.6,-1);
 const portals=[put('Entry',2.12,5.32,-.88),put('Exit',3.05,5.21,-.44)];
 portals[0].rotation.y=1.42;
 const pipe=put('Pipe',5,bath+.52,-.84);
 pipe.rotation.x=.29;
 const spray=new T.InstancedMesh(kit.getObjectByName('Water').children[0].geometry,kit.getObjectByName('Water').children[0].material,38);
 const transform=new T.Object3D();
 spray.frustumCulled=false;scene.add(spray);
 contact(5,bath+.01,-1.37,.98,.81);
 put('Track',-.25,0,3.19);
 const ripple=new T.Mesh(new T.RingGeometry(.155,.193,26),new T.MeshBasicMaterial({color:0xaaf3ff,transparent:true,opacity:.73}));
 ripple.rotation.x=-Math.PI/2;ripple.position.set(5,bath+.036,.99);scene.add(ripple);
 const cart=put('Cart',5.15,.31,3.19);
 const cartShadow=contact(5.15,.17,3.19,2.45,1.91);
 const bars=Array.from({length:6},()=>put('Ingot'));
 // A shallow bed of stock is visual only. Only the feed masks advance inventory.
 const pile=Array.from({length:10},(_,i)=>{
  const x=.25+i%5*.37,z=-.25-Math.floor(i/5)*.34;
  const m=put('Ore',x,top+.148,z);m.rotation.set(.4*i,1.73*i,.63*i);
  m.scale.setScalar(.61+.042*Math.sin(i));return m;
 });
 const goods=Array.from({length:4},(_,j)=>Array.from({length:5},()=>{
  const m=put(j===3?'Ingot':'Ore');
  m.scale.setScalar(j===3?.58:.62);
  m.userData.contact=contact(0,0,0,.53,.46);
  return m;
 }));
 const pickup=document.createElement('span');pickup.className='forge-pickup';
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 function draw(t,f,feed,drops,flash){
  const u=reduced.matches?.41:t,stage=stageOf(f);
  trampoline.visible=stage===2;
  trampoline.position.y=4.6+.134*Math.sin(Math.PI*clamp((u-.35)*4));
  for(const gate of portals){gate.visible=stage===3;gate.rotation.z=u*Math.PI/3;}
  const ring=u*3%1;
  ripple.scale.setScalar(.33+ring*1.45);ripple.material.opacity=.86*(1-ring);
  const jump=Math.max(0,...drops.map(d=>1-(performance.now()-d)/240));
  outlet.position.y=9.37+(reduced.matches?0:jump*.074);
  const push=i=>.175*(1-Math.cos(2*Math.PI*(u+i/3)));
  rams.forEach((m,i)=>m.position.z=-1.61+push(i));
  pile.forEach((m,i)=>{m.position.z=-.24-Math.floor(i/5)*.34+push(i%3)*.22;m.rotation.x=.4*i+push(i%3)*.41;});
  rolls.forEach((m,i)=>m.rotation.z=(i?1:-1)*u*4*Math.PI);
  flame.forEach((m,i)=>m.scale.y=.47+.94*(.5+.5*Math.sin(i*17+u*8*Math.PI)));
  for(let i=0;i<spray.count;i++){
   const v=(i*.618+u*3)%1;
   const r=.025+.156*v*v;
   transform.position.set(5+Math.sin(i*9)*r,bath+Math.max(.043,.45-.72*v*v),-.57+2*v+.14*Math.cos(i*16)*v);
   transform.scale.setScalar(.54+.54*Math.sin(i*92)**2);
   transform.updateMatrix();spray.setMatrixAt(i,transform.matrix);
  }
  spray.instanceMatrix.needsUpdate=true;
  const trip=f.turn>3&&f.turn%4===0&&!reduced.matches;
  cart.position.x=cartShadow.position.x=5.15+(trip?5.7*Math.sin(Math.PI*clamp(u/.66))**2:0);
  bars.forEach((m,i)=>{
   m.visible=i<Math.min(f.iron,trip&&u<.33?6:f.turn%4*2);
   m.position.set(cart.position.x+(i%2-.5)*.59,.56,2.81+Math.floor(i/2)*.38);
   m.scale.setScalar(.73);
  });
  goods.forEach((row,j)=>row.forEach((m,i)=>{
   const shadow=m.userData.contact;
   shadow.visible=false;
   m.visible=!!((j?f.rows[j-1]:feed)&(1<<i));
   if(!m.visible)return;
   const lane=(i-2)*.32;
   const delay=[0,.16,.08,.32,.24][i];
   const v=clamp((u-delay)/(1-delay));
   let y;
   if(j===0){
    const a=reduced.matches?1:clamp(Math.min(v/.52,(performance.now()-drops[i])/430));
    y=top;
    m.position.set(1+lane*smooth(a),y+.16+2.03*(1-a*a)+.14*Math.sin(Math.PI*clamp((v-.65)/.35)),-1.37+.63*a);
    m.rotation.set(a*5,i,a*3);
   }else if(j===1){
    const a=clamp((v-.39)/.61);
    const z=-.74+1.68*v;
    y=z<0?top:mid+.42;
    m.position.set(1+lane+(.51-lane)*smooth(a),top+.16+.18*Math.sin(Math.PI*a)-1.25*a*a,z);
    m.rotation.x=8*v;
   }else if(j===2&&stage>1){
    y=4.5;
    const a=clamp(v/.48),b=clamp((v-.48)/.52);
    m.scale.setScalar(.62);
    if(stage===2){
     m.position.set(1.51+1.49*a+lane*.61,mid+.58-1.24*a+2.7*a*(1-a)-.99*b+3.1*b*(1-b),.94-1.94*a+2*b);
    }else{
     const enter=clamp(v/.42),exit=clamp((v-.48)/.52);
     m.scale.multiplyScalar(1-smooth((v-.34)/.08)+smooth((v-.48)/.08));
     m.position.set(1.51+.61*enter+(v>.44?.93:0)+lane*.55,mid+.58-.74*enter-1.49*exit*exit,.94-1.82*enter+(v>.44?.44:0)+1.44*exit);
    }
    m.rotation.x=9*v;
   }else if(j===2){
    const a=clamp((v-.23)/.63);
    y=a<.25?mid+.42:kiln+.095;
    m.position.set(1.51+.05*Math.sin(18*v)+1.69*smooth(a),mid+.58+.35*a-2.66*a*a,.94+lane*.8);
    m.rotation.z=-10*v;
    if(v>.81)m.scale.setScalar(.62*(1-smooth((v-.81)/.19)));
    else m.scale.setScalar(.62);
   }else{
    const release=clamp(v/.47),fall=clamp((v-.71)/.29);
    const x=3.75+(1.25+lane*.61)*smooth(release);
    y=release<.52?kiln:bath;
    m.position.set(x,kiln+.11+.25*release-1.9*release*release+.18*fall-1.55*fall*fall,
      .8+lane*.51+1.03*smooth((v-.34)/.45)+1.36*fall);
    m.rotation.z=-.38*Math.sin(Math.PI*release);m.rotation.x=fall*.37;
   }
   const height=m.position.y-y;
   shadow.visible=height>=0&&height<.39&&(j===0||(j===1&&m.position.z<0)||(j===3&&m.position.z<1.91&&m.position.x>4.12));
   shadow.position.set(m.position.x,y+.029,m.position.z);
  }));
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
