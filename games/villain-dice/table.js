import * as THREE from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
// Keep the historical API; the approved table now has a continuous gold frame.
// The inner edge stays on the existing physics perimeter.
export function createWoodTable(scene){
 // A tiny studio reflection supplies the broad highlights gold needs; direct
 // light alone made the old rails brown, while diffuse yellow looked flat.
 const canvas=document.createElement('canvas');canvas.width=256;canvas.height=128;
 const ctx=canvas.getContext('2d'),light=ctx.createLinearGradient(0,0,0,128);
 for(const [at,color]of [[0,'#b8b8b8'],[.2,'#f5f5f5'],[.38,'#ffffff'],[.48,'#969696'],[.62,'#dedede'],[.8,'#6a6a6a'],[1,'#9c9c9c']])light.addColorStop(at,color);
 ctx.fillStyle=light;ctx.fillRect(0,0,256,128);
 const reflection=new THREE.CanvasTexture(canvas);reflection.colorSpace=THREE.SRGBColorSpace;reflection.mapping=THREE.EquirectangularReflectionMapping;
 const railMaterial=new THREE.MeshPhysicalMaterial({color:0xf5ae2b,envMap:reflection,envMapIntensity:.8,roughness:.27,metalness:.78,clearcoat:.5,clearcoatRoughness:.24});
 const baseMaterial=new THREE.MeshStandardMaterial({color:0xd98b16,roughness:.45,metalness:.15});
 const group=new THREE.Group();scene.add(group);let last='';
 function roundedRect(path,w,h,r,cy=0){
  const x=-w/2,y=-h/2+cy;
  path.moveTo(x+r,y);path.lineTo(x+w-r,y);path.quadraticCurveTo(x+w,y,x+w,y+r);
  path.lineTo(x+w,y+h-r);path.quadraticCurveTo(x+w,y+h,x+w-r,y+h);
  path.lineTo(x+r,y+h);path.quadraticCurveTo(x,y+h,x,y+h-r);
  path.lineTo(x,y+r);path.quadraticCurveTo(x,y,x+r,y);path.closePath();
 }
 function add(geometry,material,x,y,z){
  const mesh=new THREE.Mesh(geometry,material);mesh.position.set(x,y,z);
  mesh.castShadow=mesh.receiveShadow=true;group.add(mesh);
 }
 return {
  resize({halfX,halfZ,wallH=0,top=0}){
   const key=halfX+':'+halfZ+':'+wallH+':'+top;if(key===last)return;last=key;
   for(const mesh of [...group.children]){mesh.geometry.dispose();group.remove(mesh);}
   add(new RoundedBoxGeometry(halfX*2+.8,.65,halfZ*2+.8+top,3,.1),baseMaterial,0,-.42,-top/2);
   // One closed shape removes butt joints and corner gaps on every screen size.
   const frame=new THREE.Shape(),hole=new THREE.Path();
   roundedRect(frame,halfX*2+.78,halfZ*2+.78+top,.3);
   roundedRect(hole,halfX*2-.22,halfZ*2-.22,.12,-top/2);
   // The top rail is intentionally deeper, while the playable inner edge stays put.
   frame.holes.push(hole);
   const geometry=new THREE.ExtrudeGeometry(frame,{depth:.24,bevelEnabled:true,bevelThickness:.09,bevelSize:.12,bevelSegments:3,curveSegments:8,steps:1});
   geometry.rotateX(-Math.PI/2);
   add(geometry,railMaterial,0,-.01,-top/2);
   if(wallH>0)add(new RoundedBoxGeometry(halfX*2+.8,wallH,.5,3,.1),baseMaterial,0,wallH/2-.1,-(halfZ+.64));
  },
  dispose(){for(const mesh of group.children)mesh.geometry.dispose();group.removeFromParent();railMaterial.dispose();baseMaterial.dispose();reflection.dispose();}
 };
}
