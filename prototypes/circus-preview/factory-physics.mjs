// Real 3D rigid-body physics for the Factory (cannon-es).
// Drives physical ore piles, kinematic rams, route-specific contraptions (crusher,
// double-jump springs, portals, Plinko pegs, carousel, cooling water jet),
// tumbling silver ingots into the cart, and physical Shake impulses.
import * as CANNON from 'cannon-es';

const TOP=7.15,MID=5.48,KILN=3.58,BATH=2.02;
const MAX_ORE=34,MAX_INGOT=16;

export function createFactoryPhysics(){
 const world=new CANNON.World({gravity:new CANNON.Vec3(0,-20,0)});
 world.broadphase=new CANNON.SAPBroadphase(world);
 world.allowSleep=true;
 const matWorld=new CANNON.Material('world');
 const matOre=new CANNON.Material('ore');
 const matIngot=new CANNON.Material('ingot');
 world.addContactMaterial(new CANNON.ContactMaterial(matWorld,matOre,{friction:.22,restitution:.32}));
 world.addContactMaterial(new CANNON.ContactMaterial(matOre,matOre,{friction:.18,restitution:.26}));
 world.addContactMaterial(new CANNON.ContactMaterial(matWorld,matIngot,{friction:.16,restitution:.28}));
 world.addContactMaterial(new CANNON.ContactMaterial(matIngot,matIngot,{friction:.2,restitution:.22}));

 const statics=[];
 function addBox(x,y,z,hx,hy,hz,rx=0,ry=0,rz=0){
  const body=new CANNON.Body({mass:0,material:matWorld,shape:new CANNON.Box(new CANNON.Vec3(hx,hy,hz))});
  body.position.set(x,y,z);
  if(rx||ry||rz)body.quaternion.setFromEuler(rx,ry,rz);
  world.addBody(body);
  statics.push(body);
  return body;
 }
 function clearStatics(){
  while(statics.length)world.removeBody(statics.pop());
 }

 // 3 kinematic pusher rams on Bay 0 (top tray)
 const ramBodies=[.39,1,1.61].map(x=>{
  const b=new CANNON.Body({
   type:CANNON.Body.KINEMATIC,
   material:matWorld,
   shape:new CANNON.Box(new CANNON.Vec3(.27,.22,.28))
  });
  b.position.set(x,TOP+.22,-1.61);
  world.addBody(b);
  return b;
 });

 // Pooled Ore & Ingot dynamic bodies
 const oreShape=new CANNON.Sphere(.19);
 const ingotShape=new CANNON.Box(new CANNON.Vec3(.24,.09,.14));
 const ores=Array.from({length:MAX_ORE},()=>({
  active:false,age:0,coolSpring:0,portaled:false,
  body:new CANNON.Body({mass:1,material:matOre,shape:oreShape,linearDamping:.12,angularDamping:.25})
 }));
 const ingots=Array.from({length:MAX_INGOT},()=>({
  active:false,age:0,inCart:false,
  body:new CANNON.Body({mass:1.2,material:matIngot,shape:ingotShape,linearDamping:.1,angularDamping:.28})
 }));
 for(const p of [...ores,...ingots]){
  p.body.sleepSpeedLimit=.12;
  p.body.sleepTimeLimit=.8;
  p.body.position.set(0,-50,0);
 }

 let route=1,oreCursor=0,ingotCursor=0;

 function buildStageColliders(nextRoute){
  route=nextRoute;
  clearStatics();
  // Bay 0: Top receiving tray (slightly tilted forward so rams push ore cleanly over z=0)
  addBox(1,TOP-.18,-1,.98,.2,.98,.04,0,0);
  // Side & back guardrails on Bay 0
  addBox(.02,TOP+.45,-1,.08,.55,1.02);
  addBox(1.98,TOP+.45,-1,.08,.55,1.02);
  addBox(1,TOP+.45,-1.98,1.02,.55,.08);

  // Mid bays depend on route (1..6)
  if(route===1){
   // Bay 1 (Crusher deck): slopes right toward Kiln (Bay 3)
   addBox(1,MID-.15,1,.98,.2,.98,0,0,-.14);
   addBox(.02,MID+.55,1,.08,.65,1.02);
   addBox(1,MID+.55,1.98,1.02,.65,.08);
   // Bridge chute into Kiln
   addBox(2.25,MID-.45,1,.55,.12,.85,0,0,-.45);
  }else if(route===2){
   // Bay 1 (Spring 0) & Bay 2 (Spring 1)
   addBox(1,MID-.15,1,.98,.2,.98);
   addBox(.02,MID+.55,1,.08,.65,1.02);
   addBox(1,MID+.55,1.98,1.02,.65,.08);
   addBox(3,4.5-.15,-1,.98,.2,.98);
   addBox(3.98,4.5+.55,-1,.08,.65,1.02);
   addBox(3,4.5+.55,-1.98,1.02,.65,.08);
  }else if(route===3){
   // Bay 1 (Entry Portal) & Bay 2 (Exit Portal slide toward Kiln)
   addBox(1,MID-.15,1,.98,.2,.98);
   addBox(.02,MID+.55,1,.08,.65,1.02);
   addBox(1,MID+.55,1.98,1.02,.65,.08);
   addBox(3,4.5-.15,-1,.98,.2,.98,.12,0,0);
   addBox(2.02,4.5+.55,-1,.08,.65,1.02);
   addBox(3.98,4.5+.55,-1,.08,.65,1.02);
  }else if(route===4){
   // Plinko peg board angled gently toward +z into lower Bay 1 (y=3.74)
   addBox(1,5.15,-.05,.96,.12,1.65,.62,0,0);
   addBox(.02,5.3,.1,.08,1.9,1.2);
   addBox(1.98,5.3,.1,.08,1.9,1.2);
   // Real 3D Plinko pegs!
   for(let row=0;row<4;row++){
    const py=6.45-row*.56,pz=-.15+row*.22;
    const cols=row%2?2:3;
    for(let c=0;c<cols;c++){
     const px=1+(c-(cols-1)/2)*.52;
     addBox(px,py,pz,.09,.09,.16);
    }
   }
   addBox(1,3.74-.15,1,.98,.2,.98,0,0,-.12);
   addBox(.02,3.74+.55,1,.08,.65,1.02);
   addBox(1,3.74+.55,1.98,1.02,.65,.08);
  }else if(route===5){
   // Route 5: Bay 0 drops right onto Bay 2 (Carousel at 3, mid, -1)
   addBox(2.0,MID+.55,-1,.5,.12,.85,0,0,-.42);
   addBox(3,MID-.15,-1,.98,.2,.98,.08,0,0);
   addBox(3.98,MID+.55,-1,.08,.65,1.02);
   addBox(3,MID+.55,-1.98,1.02,.65,.08);
  }else{
   // Route 6 (Cooling): Bay 1 slopes right to Kiln
   addBox(1,MID-.15,1,.98,.2,.98,0,0,-.15);
   addBox(.02,MID+.55,1,.08,.65,1.02);
   addBox(1,MID+.55,1.98,1.02,.65,.08);
  }

  // Bay 3 (Kiln hopper floor)
  addBox(3,KILN-.15,1,.98,.2,.98);
  // Bay 4 (Cooling bath / exit deck leading off z=+2.0 into the Cart)
  const bathZ=route===6?0:1,bathHz=route===6?1.95:.98;
  addBox(5,BATH-.15,bathZ,.98,.2,bathHz,.09,0,0);
  addBox(4.02,BATH+.45,bathZ,.08,.55,bathHz+.05);
  addBox(5.98,BATH+.45,bathZ,.08,.55,bathHz+.05);
  // Cart floor + walls at (5.15, .31, 3.19) so ingots pile visibly inside!
  addBox(5.15,.36,3.19,.78,.12,.68);
  addBox(4.35,.72,3.19,.08,.36,.72);
  addBox(5.95,.72,3.19,.08,.36,.72);
  addBox(5.15,.72,2.49,.82,.36,.08);
  addBox(5.15,.72,3.89,.82,.36,.08);
 }

 function spawnOre(x,y,z,vx=0,vy=0,vz=0){
  const slot=ores[oreCursor%MAX_ORE];
  oreCursor++;
  if(!slot.active){world.addBody(slot.body);slot.active=true;}
  slot.age=0;slot.coolSpring=0;slot.portaled=false;
  slot.body.wakeUp();
  slot.body.position.set(x,y,z);
  slot.body.velocity.set(vx,vy,vz);
  slot.body.angularVelocity.set((Math.random()-.5)*6,(Math.random()-.5)*6,(Math.random()-.5)*6);
  slot.body.quaternion.setFromEuler(Math.random()*6,Math.random()*6,Math.random()*6);
  return slot;
 }

 function spawnIngot(x,y,z,vx=2.6,vy=1.2,vz=.4){
  const slot=ingots[ingotCursor%MAX_INGOT];
  ingotCursor++;
  if(!slot.active){world.addBody(slot.body);slot.active=true;}
  slot.age=0;slot.inCart=false;
  slot.body.wakeUp();
  slot.body.position.set(x,y,z);
  slot.body.velocity.set(vx,vy,vz);
  slot.body.angularVelocity.set((Math.random()-.5)*5,(Math.random()-.5)*4,(Math.random()-.5)*5);
  slot.body.quaternion.setFromEuler(0,(Math.random()-.5)*.4,0);
  return slot;
 }

 function seedPile(){
  for(let i=0;i<12;i++){
   const x=.32+(i%4)*.45+(Math.random()-.5)*.12;
   const z=-.32-Math.floor(i/4)*.38+(Math.random()-.5)*.1;
   spawnOre(x,TOP+.28+Math.floor(i/4)*.18,z,0,0,0);
  }
 }

 function shake(){
  for(const o of ores){
   if(!o.active)continue;
   o.body.wakeUp();
   o.body.velocity.x+=(Math.random()-.5)*.8;
   o.body.velocity.y+=2.1+Math.random()*.9;
   o.body.velocity.z+=1.5+Math.random()*.9;
   o.body.angularVelocity.set((Math.random()-.5)*10,(Math.random()-.5)*10,(Math.random()-.5)*10);
  }
  for(const g of ingots){
   if(!g.active||g.inCart)continue;
   g.body.wakeUp();
   g.body.velocity.y+=2.0+Math.random()*.8;
   g.body.velocity.z+=2.0+Math.random()*.8;
  }
 }

 buildStageColliders(1);
 seedPile();

 function step(dt,ramPositions,cartX,onKilnEat,onCartLand){
  const clamped=Math.min(.05,Math.max(.001,dt));
  // Move kinematic pusher rams with velocity so they physically shove ore!
  for(let i=0;i<3;i++){
   const rb=ramBodies[i];
   const targetZ=ramPositions[i];
   const vz=(targetZ-rb.position.z)/clamped;
   rb.velocity.set(0,0,Math.max(-8,Math.min(8,vz)));
   rb.position.z=targetZ;
  }
  world.step(1/60,clamped,3);

  // Route-specific active forces & triggers on ores
  let activeTopCount=0;
  for(const o of ores){
   if(!o.active)continue;
   o.age+=clamped;
   if(o.coolSpring>0)o.coolSpring-=clamped;
   const p=o.body.position,v=o.body.velocity;

   // Keep ores cleanly inside the tower footprint so none drift into empty air
   if(p.x<.12){p.x=.12;v.x=Math.abs(v.x)*.4+.4;}
   if(p.x>3.92){p.x=3.92;v.x=-Math.abs(v.x)*.4-.3;}
   if(p.z<-1.88){p.z=-1.88;v.z=Math.abs(v.z)*.4+.3;}
   if(p.z>1.88){p.z=1.88;v.z=-Math.abs(v.z)*.4-.3;}

   // Count pieces resting on Bay 0 so the tray always feels alive
   if(p.y>TOP-.2&&p.z<.1&&p.x>0&&p.x<2)activeTopCount++;

   // Route 1: Crusher rolls pull & launch ore right toward Kiln
   if(route===1&&p.y<MID+.9&&p.y>MID-.3&&p.x>.1&&p.x<2.1&&p.z>.1&&p.z<1.9){
    v.x=Math.max(v.x,3.2);
    v.z+=(1-p.z)*2.5*clamped;
   }
   // Route 2: Double jump springs!
   if(route===2&&o.coolSpring<=0){
    if(p.y<MID+.55&&p.y>MID-.2&&p.x>.1&&p.x<1.95&&p.z>.15&&p.z<1.85){
     o.body.wakeUp();
     v.set(3.2,8.0,-3.3);
     o.coolSpring=.45;
    }else if(p.y<4.5+.55&&p.y>4.3&&p.x>2.1&&p.x<3.95&&p.z>-1.85&&p.z<-.15){
     o.body.wakeUp();
     v.set((3-p.x)*1.4,7.0,3.6);
     o.coolSpring=.45;
    }
   }
   // Route 3: Portals (Entry at 1, mid+.78, .87 -> Exit at 3, 5.36, -.57)
   if(route===3&&!o.portaled&&p.y<MID+1.1&&p.y>MID-.2&&p.x>.15&&p.x<1.85&&p.z>.2&&p.z<1.65){
    o.portaled=true;
    o.body.wakeUp();
    p.set(3+(Math.random()-.5)*.45,5.36,-.45);
    v.set((Math.random()-.5)*.8,-.8,3.6);
   }
   // Route 4: Lower Bay 1 slides ore right into Kiln
   if(route===4&&p.y<4.3&&p.y>3.4&&p.x>.1&&p.x<2.2&&p.z>.1&&p.z<1.9){
    v.x=Math.max(v.x,3.4);
   }
   // Route 5: Bay 0 right chute & Carousel spin on Bay 2
   if(route===5){
    if(p.y>MID+.6&&p.z>-.15&&p.x<2.2){
     v.x=Math.max(v.x,3.8);v.z=-1.2;
    }
    if(p.y<MID+.8&&p.y>MID-.2&&p.x>2.1&&p.x<3.95&&p.z>-1.9&&p.z<-.05){
     v.z=Math.max(v.z,3.1);
     v.x+=(3-p.x)*2*clamped;
    }
   }
   // Route 6: Bay 1 guide into Kiln
   if(route===6&&p.y<MID+.8&&p.y>MID-.2&&p.x>.1&&p.x<2.2&&p.z>.1&&p.z<1.9){
    v.x=Math.max(v.x,3.4);
   }

   // Kiln intake zone (Bay 3: x~3, y~kiln, z~1) -> smelt into a physical Silver Ingot!
   if(p.y<KILN+.95&&p.y>KILN-.4&&p.x>2.25&&p.x<3.95&&p.z>.15&&p.z<1.85){
    world.removeBody(o.body);o.active=false;p.set(0,-50,0);
    spawnIngot(4.15,KILN+.15,.7+Math.random()*.55,2.2+Math.random()*.7,1.4+Math.random()*.6,.35);
    onKilnEat?.();
    continue;
   }

   // Cleanup fallen/expired ores
   if(p.y<-2||o.age>14){
    world.removeBody(o.body);o.active=false;p.set(0,-50,0);
   }
  }

  // Keep a small visual bed of ore on Bay 0 so the rams always push something
  if(activeTopCount<5){
   spawnOre(.4+Math.random()*1.2,TOP+.45,-.45-Math.random()*.75,0,-.5,0);
  }

  // Guide ingots along Bay 4 (cooling bath) into the Cart
  for(const g of ingots){
   if(!g.active)continue;
   g.age+=clamped;
   const p=g.body.position,v=g.body.velocity;
   if(p.y<BATH+.7&&p.y>BATH-.3&&p.x>4.0&&p.x<6.0&&p.z<2.05){
    v.z=Math.max(v.z,route===6?3.5:2.4);
    v.x+=(5.1-p.x)*1.8*clamped;
   }
   if(!g.inCart&&p.y<1.15&&p.y>.2&&p.z>2.45&&p.z<3.9&&Math.abs(p.x-5.15)<1.0){
    g.inCart=true;
    onCartLand?.();
   }
   // If cart drives away on delivery trip, clear settled ingots smoothly
   if(g.inCart&&cartX>6.2){
    world.removeBody(g.body);g.active=false;p.set(0,-50,0);continue;
   }
   if(p.y<-2||g.age>12){
    world.removeBody(g.body);g.active=false;p.set(0,-50,0);
   }
  }
 }

 function dispose(){
  clearStatics();
  for(const rb of ramBodies)world.removeBody(rb);
  for(const p of [...ores,...ingots]){if(p.active)world.removeBody(p.body);}
 }

 return {
  ores,ingots,
  setRoute(next){if(next!==route)buildStageColliders(next);},
  spawnOre,spawnIngot,shake,step,dispose
 };
}
