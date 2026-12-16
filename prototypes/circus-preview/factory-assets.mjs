// Bake the reusable low-poly models once per preview build, not on a player's phone.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {writeFile} from 'node:fs/promises';

const mat=(color,metalness=.1,roughness=.36)=>new T.MeshStandardMaterial({color,metalness,roughness});
const wine=mat(0x760843,.23,.27),berry=mat(0xc12c65),gold=mat(0xff9d05,.18,.29),
 bronze=mat(0xcd5b15,.4),ivory=mat(0xfff2e2),steel=mat(0x9eacd4,.52),
 shade=mat(0x331735),rubber=mat(0x25203e),silver=mat(0xd4e5ff,.62,.18),
 jade=mat(0x02a872,.26),blue=mat(0x333367),blueGem=mat(0x008bff,.36,.15),
 fire=mat(0xff7500),lamp=mat(0xffea87);
fire.emissive.set(0xff4500);lamp.emissive.set(0xff9b20);
ivory.name='Porcelain';
silver.name='Silver';
const kit=new T.Group();
let parts=new Map();
function add(g,m,x,y,z,rx=0,ry=0,rz=0){
 g.deleteAttribute("uv");g.rotateX(rx);g.rotateY(ry);g.rotateZ(rz);g.translate(x,y,z);
 if(!parts.has(m))parts.set(m,[]);
 parts.get(m).push(g.index?g.toNonIndexed():g);
}
function box(m,x,y,z,w,h,d,r=0){
 add(r?new RoundedBoxGeometry(w,h,d,1,r):new T.BoxGeometry(w,h,d),m,x,y,z);
}
function disk(m,x,y,z,r,h,axis='y',r2=r){
 add(new T.CylinderGeometry(r,r2,h,20),m,x,y,z,axis==='z'?Math.PI/2:0,0,axis==='x'?-Math.PI/2:0);
}
function finish(name){
 const model=new T.Group();model.name=name;
 for(const [m,gs] of parts)model.add(new T.Mesh(mergeVertices(mergeGeometries(gs)),m));
 kit.add(model);parts.clear();
}
function badge(x,y,z,s){
 const crown=new T.Shape();
 [[-1,.56],[-.46,.13],[0,.87],[.46,.13],[1,.56],[.78,-.55],[-.78,-.55]].forEach(([a,b],i)=>crown[i?'lineTo':'moveTo'](s*a,s*b));
 add(new T.ExtrudeGeometry(crown,{depth:.03,bevelSize:.018,bevelThickness:.02,bevelSegments:1}),gold,x,y,z);
 box(gold,x,y-.74*s,z,s*1.58,.075,.09,.03);
 add(new T.OctahedronGeometry(.29*s),blueGem,x,y,z+.06);
 for(const k of [-1,0,1])add(new T.SphereGeometry(s*.13,8,6),gold,x+k*s,y+(k?.56:.87)*s,z+.02);
}
// Wine enamel hopper with a flared brass mouth and a jewel crest.
box(wine,0,.94,0,1.55,1.84,1.85,.21);
box(berry,0,1.76,0,1.7,.25,1.99,.11);
box(gold,0,1.87,0,1.82,.19,2.08,.08);
box(shade,0,1.965,0,1.56,.03,1.79,.02);
box(gold,0,.12,0,1.65,.22,1.92,.07);
box(gold,.77,.44,0,.19,.9,1.76,.08);
box(shade,.86,.42,0,.08,.77,1.56,.04);
box(fire,.91,.68,0,.06,.05,1.32);
badge(0,1,.94,.48);
for(const x of [-.64,.64])for(const y of [.35,1.47])disk(gold,x,y,.92,.055,.08,'z');
finish('Hopper');
// Steam furnace and the separate travelling press head.
box(wine,0,.05,0,1.85,.55,1.75,.13);
box(gold,0,.32,0,1.9,.09,1.8,.04);
box(shade,0,.38,0,1.61,.08,1.53);
box(fire,0,.426,0,1.4,.04,1.32);
for(const x of [-.76,.76])for(const z of [-.69,.69]){
 disk(steel,x,1.02,z,.087,1.25);
 for(const y of [.5,1.57])disk(gold,x,y,z,.14,.23);
}
box(wine,0,1.86,0,1.98,.53,1.93,.16);
box(gold,0,2.08,0,2.04,.15,1.98,.07);
box(berry,0,2.18,0,1.76,.14,1.69,.065);
for(const x of [-.54,-.27,0,.27,.54])box(shade,x,2.259,0,.13,.025,1.18,.01);
for(const x of [-.5,0,.5])disk(lamp,x,1.86,.965,.09,.04,'z');
for(const [x,h] of [[-.68,.73],[-.12,.46]]){
 disk(wine,x,2.16+h/2,-.57,.195,h);
 disk(gold,x,2.2+h,-.57,.23,.12);
 disk(shade,x,2.27+h,-.57,.155,.025);
}
box(shade,0,.04,.88,1.42,.29,.06,.03);
for(let i=-3;i<=3;i++)box(fire,i*.18,.04,.92,.085,.2,.03);
finish('Furnace');
disk(steel,0,.55,0,.28,1.04);
box(bronze,0,.15,0,1.32,.26,1.28,.08);
box(gold,0,.05,0,1.36,.08,1.3,.035);
finish('Piston');
// Open wagon, with a recessed bed so the bars disappear behind the rim.
box(jade,0,.26,0,1.62,.28,1.85,.12);
for(const k of [-1,1]){
 box(jade,0,.55,k*.86,1.64,.76,.16,.075);
 box(jade,k*.74,.55,0,.16,.76,1.64,.075);
 box(gold,0,.94,k*.89,1.78,.15,.16,.06);
 box(gold,k*.81,.94,0,.16,.15,1.78,.06);
 for(const x of [-.52,.52]){
  disk(rubber,k*.755,.08,x,.255,.18,'x');
  disk(gold,k*.85,.08,x,.155,.05,'x');
  disk(steel,k*.89,.08,x,.08,.03,'x');
 }
}
badge(0,.56,.96,.26);
finish('Wagon');
for(let i=-18;i<=18;i++)box(blue,0,.04,i*.49,1.86,.08,.26);
for(const k of [-1,1])box(steel,k*.755,.115,0,.12,.08,18);
finish('Railway');
const white=mat(0xfff6ff),orange=mat(0xff8206),lilac=mat(0xaaa3df);
box(white,0,-.099,0,5,.19,1.97,.08);
box(ivory,0,-.29,0,4.96,.26,1.94,.05);
box(lilac,0,-.009,0,4.83,.02,1.80,.009);
for(const k of [-1,1]){
 // Leave an opening for the transfer to the lower conveyor.
 if(k<0)box(orange,0,.025,k*.941,4.94,.12,.09,.04);
 else box(orange,-.85,.025,k*.941,3.24,.12,.09,.04);
 for(const a of [-2.28,2.28])box(gold,a,.08,k*.941,.23,.18,.13,.04);
}
lilac.name='Worktop';
finish('Track');
box(rubber,0,-.21,0,5,.32,1.83,.1);
for(const k of [-1,1]){
 box(gold,0,-.08,k*.921,5,.22,.15,.062);
 for(let i=-2;i<=2;i++)disk(steel,i*1.04,-.25,k*.92,.092,.04,'z');
}
finish('Belt');
box(blue,0,-.05,0,.375,.11,1.7,.035);
finish('Tread');
box(ivory,0,.5,0,4.96,1,1.94,.036);
finish('Tier');
box(orange,0,.155,0,.36,.31,1.7,.074);
box(white,0,.33,0,.32,.08,1.59,.036);

finish('Ram');
box(steel,.5,0,0,1,.145,.37,.05);
finish('Rod');
// Paired luminous gates with protective segmented housings.
for(const [name,color,glow] of [['Amber',0xff8700,0xffb01a],['Ice',0x0096ff,0x35eaff]]){
 const casing=mat(color,.24,.26),core=mat(glow);
 core.emissive.set(glow);
 add(new T.TorusGeometry(.79,.095,8,36),casing,0,0,0,0,Math.PI/2);
 add(new T.TorusGeometry(.713,.042,8,36),core,.049,0,0,0,Math.PI/2);
 for(let k=0;k<8;k++){
  const a=k*Math.PI/4;
  add(new RoundedBoxGeometry(.27,.18,.22,1,.04),blue,0,.84*Math.cos(a),.84*Math.sin(a),a);
  disk(core,.14,.84*Math.cos(a),.84*Math.sin(a),.05,.02,'x');
 }
 finish(name);
}
box(blue,0,0,0,.95,.13,1.7,.06);
for(let i=-3;i<=3;i++)box(jade,0,.072,i*.225,.88,.12,.207,.056);
finish('Spring');
const g=new RoundedBoxGeometry(.69,.28,.4,1,.06);
const pos=g.attributes.position;
for(let i=0;i<pos.count;i++){
 const s=1-pos.getY(i)*.72;
 pos.setX(i,pos.getX(i)*s);pos.setZ(i,pos.getZ(i)*s);
}
g.computeVertexNormals();add(g,silver,0,.14,0);
box(steel,0,.281,0,.18,.006,.1);
finish('Ingot');
add(new T.DodecahedronGeometry(.245),mat(0x464258,.3),0,0,0,.2,.3,.1);
add(new T.IcosahedronGeometry(.145),mat(0x70667e,.28),.1,.12,.07);
for(const [x,y,z] of [[-.11,.16,.1],[.12,.1,.17],[.02,.17,-.14]])add(new T.OctahedronGeometry(.081),gold,x,y,z,.3,.7);
finish('Ore');
const previous=globalThis.FileReader;
try{
 globalThis.FileReader=class {async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend();}};
 const data=await new GLTFExporter().parseAsync(kit,{binary:true});
 await writeFile('dist/ui/park/forge-kit.glb',new Uint8Array(data));
}finally{globalThis.FileReader=previous;}
