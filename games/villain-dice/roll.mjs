import * as CANNON from 'cannon-es';
export const DIE_HALF=.95;
// Shared by camera, table bounds and pointer-to-felt projection.
// 15° achatava o dado e virava corredor (câmera sem perspectiva + tela em pé). 27° = mais baixo que antes, dado com volume.
export const TABLE_ELEVATION=Math.PI*.3,TABLE_FORESHORTENING=Math.sin(TABLE_ELEVATION);
export function diceTableBounds(width=390,height=844){
 // A mesa É a tela: as 4 bordas douradas ficam nas 4 bordas da tela (o dado bate e volta, nunca sai de vista).
 // Câmera a 54°: a tela em pé pede vista mais alta; em ângulo baixo a mesa vira corredor e o dado some.
 const halfHeight=4.5*height/Math.max(1,width),c=Math.cos(TABLE_ELEVATION),s=TABLE_FORESHORTENING;
 // Borda de cima bem mais grossa (+1.4): a mesa termina mais baixo, longe da câmera/entalhe do celular.
 const top=1.4,halfZ=Math.max(DIE_HALF*3,(2*halfHeight-.34*c)/(2*s)-.39-top/2),shift=(halfZ+.39+top)*s+.34*c-halfHeight;
 return {halfX:4.05,halfZ,startZ:halfZ-DIE_HALF*2.1,shift,wallH:0,top};
}
export const START_Z=diceTableBounds().startZ;
// Simulate the gesture once through genuine rest. Playback preserves the same
// rigid-body motion; no torque, face change or pose correction after stopping.
export function planDiceRoll({dx=0,dy=-150,duration=240,width=390,height=844,start}={},attempt=0){
 const world=new CANNON.World({gravity:new CANNON.Vec3(0,-15.5,0),allowSleep:true});
 world.defaultContactMaterial.friction=.12;world.defaultContactMaterial.restitution=.51;
 const dieMaterial=new CANNON.Material('die'),wallMaterial=new CANNON.Material('wall');world.addContactMaterial(new CANNON.ContactMaterial(dieMaterial,wallMaterial,{friction:.025,restitution:.3}));
 const floor=new CANNON.Body({mass:0,shape:new CANNON.Plane()});floor.quaternion.setFromEuler(-Math.PI/2,0,0);world.addBody(floor);
 const bounds=diceTableBounds(width,height);
 for(const [x,z,w,d]of [[-bounds.halfX,0,.22,bounds.halfZ*2],[bounds.halfX,0,.22,bounds.halfZ*2],[0,-bounds.halfZ,9,.22],[0,bounds.halfZ,9,.22]]){
  const wall=new CANNON.Body({mass:0,material:wallMaterial,shape:new CANNON.Box(new CANNON.Vec3(w/2,12,d/2))});wall.position.set(x,10,z);world.addBody(wall);
 }
 const clamp=(v,a,b)=>Math.max(a,Math.min(b,v)),seconds=Math.max(.1,duration/1000),vx=clamp(dx/seconds/width*6,-11,11),vz=clamp(dy/seconds/height*11,-18,12),force=Math.min(7.8,Math.hypot(vx,vz)*1.07);
 const body=new CANNON.Body({mass:1,material:dieMaterial,allowSleep:false,shape:new CANNON.Box(new CANNON.Vec3(DIE_HALF,DIE_HALF,DIE_HALF)),linearDamping:.055,angularDamping:.05,sleepSpeedLimit:.025,sleepTimeLimit:.6});
 body.position.set(clamp(start?.x||0,-bounds.halfX+DIE_HALF+.2,bounds.halfX-DIE_HALF-.2),start?.y??DIE_HALF+.22,clamp(start?.z??bounds.startZ,-bounds.halfZ+DIE_HALF+.2,bounds.halfZ-DIE_HALF-.2));
 if(start?.q)body.quaternion.set(...start.q);
 body.velocity.set(vx*1.07,4.9+force*.26,vz*1.07);
 // Forward rolling: omega × the floor contact must oppose translation.
 // The previous negative-vz sign added backspin, braking the die on contact.
 body.angularVelocity.set(vz/DIE_HALF*1.45,vx*.65+2+attempt*.73,-vx/DIE_HALF*1.45);world.addBody(body);
 const frames=[],impacts=[];let lastImpact=-1;
 body.addEventListener('collide',e=>{const t=frames.length/120;const speed=Math.abs(e.contact.getImpactVelocityAlongNormal());
  if(speed<1.1||t<.05)return;
  const hit={time:t,speed,wall:e.body!==floor};
  if(t-lastImpact>.075){lastImpact=t;impacts.push(hit);}
  else if(speed>impacts.at(-1).speed)impacts[impacts.length-1]=hit;});
 let t=0,stable=0;for(let i=0;i<(attempt<4?720:1200);i++){
  // Free launch first, then a gradual felt drag rather than an abrupt brake.
  const drag=clamp((i/120-2.7)/2.2,0,1);
  body.linearDamping=.055+drag*.5;body.angularDamping=.05+drag*.5;
  world.defaultContactMaterial.friction=.12+drag*.3;
  // A resilient rail releases the die before it can wedge between wall and felt.
  for(const [k,limit] of [['x',bounds.halfX],['z',bounds.halfZ]]){
   const x=body.position[k],inward=-Math.sign(x);
   if(limit-Math.abs(x)<1.79 && body.position.y<1.78 && Math.abs(body.velocity[k])<1.85)
    body.force[k]=inward*42;
  }
  world.step(1/120);t=(i+1)/120;
  frames.push({p:[body.position.x,body.position.y,body.position.z],q:[body.quaternion.x,body.quaternion.y,body.quaternion.z,body.quaternion.w]});
  const u=body.quaternion.conjugate().vmult(new CANNON.Vec3(0,1,0));
  stable=t>1.5&&Math.max(Math.abs(u.x),Math.abs(u.y),Math.abs(u.z))>.9999&&body.velocity.lengthSquared()<.0025&&body.angularVelocity.lengthSquared()<.0025?stable+1:0;
  if(stable>=12)break;
 }
 // Reject a wedged trajectory before playback. Only the initial spin changes.
 if(stable<12&&attempt<4)return planDiceRoll({dx,dy,duration,width,height,start},attempt+1);
 const axes=[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]];
 const up0=body.quaternion.conjugate().vmult(new CANNON.Vec3(0,1,0));
 const axis=axes.reduce((a,b)=>up0.dot(new CANNON.Vec3(...a))>up0.dot(new CANNON.Vec3(...b))?a:b);
 // Keep the stopped pose still briefly, before announcing its face.
 const last=frames.at(-1);for(let i=0;i<30;i++)frames.push(last);
 const localUp=body.quaternion.conjugate().vmult(new CANNON.Vec3(0,1,0));
 return {frames,impacts,axis,vx,vz,duration:Math.min(4.8,frames.length/120),flatness:localUp.dot(new CANNON.Vec3(...axis)),restSpeed:Math.max(body.velocity.length(),body.angularVelocity.length())};
}
