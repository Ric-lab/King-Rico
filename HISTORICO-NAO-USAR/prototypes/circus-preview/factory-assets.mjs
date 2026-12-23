// Bake the reusable low-poly models once per preview build, not on a player's phone.
import * as T from 'three';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {mergeGeometries,mergeVertices} from 'three/addons/utils/BufferGeometryUtils.js';
import {GLTFExporter} from 'three/addons/exporters/GLTFExporter.js';
import {writeFile} from 'node:fs/promises';

const mat=(color,metalness=.1,roughness=.36)=>new T.MeshStandardMaterial({color,metalness,roughness});
const gold=mat(0xffa209,.32,.23),
 ivory=mat(0xfff2e2),steel=mat(0x9eacd4,.52),
 rubber=mat(0x25203e),silver=mat(0xd4e5ff,.62,.18),
 blue=mat(0x34326c),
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
const orange=mat(0xff8a00), porcelain=mat(0xfffcff), purple=mat(0x403269), charcoal=mat(0x292739),
 green=mat(0x13c698), pine=mat(0x076562), lavender=mat(0xcfc6ff), water=mat(0x9becff);
lavender.name='Worktop';
// Vertical fillets retain their radius when the tower changes height.
const column=new T.Shape();
for(let k=0;k<4;k++){
 const a=k*Math.PI/2,x=((k===0||k===3) ? .876:-.876),y=k<2?-.876:.876;
 column.absarc(x,y,.12,a-Math.PI/2,a,false);
}
column.closePath();
add(new T.ExtrudeGeometry(column,{depth:1,bevelEnabled:false,curveSegments:3}),ivory,0,0,0,-Math.PI/2);
finish('Tower');
box(porcelain,0,-.09,0,2.04,.18,2.04,.086);
box(blue,0,-.196,0,2.012,.062,2.012,.03);
box(lavender,0,-.012,0,1.91,.04,1.91,.02);
finish('Deck');
// Local +X points along each link. The hydraulic rod changes length at runtime.
const yellow=mat(0xffb300,.27,.23), darkSteel=mat(0x303955,.42,.32);
function joint(radius){
 disk(darkSteel,0,0,0,radius,.44,'z');
 disk(yellow,0,0,.232,radius*.82,.061,'z');
 disk(steel,0,0,.273,radius*.5,.061,'z');
 disk(charcoal,0,0,.304,radius*.22,.035,'z');
}
box(darkSteel,0,0,0,.88,.66,.55,.085);
box(yellow,0,.25,0,1.04,.26,.63,.06);
for(let i=-1;i<=1;i++)add(new T.BoxGeometry(.108,.232,.035),rubber,i*.244,.25,.322,0,0,-.38);
joint(.284);
finish('Pivot');
box(yellow,.5,0,0,1,.292,.286,.064);
box(orange,.5,.112,.145,.83,.065,.03,.014);
box(darkSteel,.5,0,.156,.64,.082,.024,.011);
disk(steel,.5,-.241,0,.057,.88,'x');
disk(darkSteel,.32,-.241,0,.091,.45,'x');
for(const x of [.135,.895])box(yellow,x,-.16,0,.073,.206,.163,.034);
finish('Boom');
joint(.205);
finish('Hinge');
const scoop=new T.Shape();
scoop.moveTo(-.12,.075);
scoop.lineTo(.137,-.05);
scoop.quadraticCurveTo(.214,-.58,-.225,-.62);
scoop.lineTo(-.754,-.54);
scoop.lineTo(-.487,-.325);
scoop.lineTo(-.186,-.33);
scoop.closePath();
for(const z of [-.29,.24]){
 add(new T.ExtrudeGeometry(scoop,{depth:.055,bevelSize:.018,bevelThickness:.015,bevelSegments:2}),yellow,0,0,z);
}
box(darkSteel,-.31,-.539,0,.756,.12,.501,.04);
box(darkSteel,.052,-.299,0,.155,.475,.487,.042);
for(const z of [-.231,0,.231])box(steel,-.74,-.523,z,.233,.116,.098,.023);
disk(darkSteel,0,0,0,.146,.65,'z');
disk(steel,0,0,.34,.085,.05,'z');
add(new RoundedBoxGeometry(.44,.069,.036,1,.015),orange,-.322,-.463,.327,0,0,.07);
for(const x of [-.48,-.185])disk(darkSteel,x,-.467,.352,.033,.027,'z');
finish('Bucket');
for(const x of [-.97,.97])box(gold,x,.099,0,.073,.205,2,.018);
box(orange,0,.295,-.971,2.16,.58,.1,.033);
box(blue,0,.3,-.914,2.1,.36,.018);
for(const x of [-.95,.95]){
 box(blue,x,.18,0,.115,.23,1.92,.05);
 box(gold,x,.31,0,.112,.054,1.94,.024);
 disk(steel,x,.168,.98,.047,.036,'z');
}
for(const x of [-.73,-.24,.24,.73])box(lamp,x,.371,-.897,.28,.068,.047,.02);
finish('Tray');
box(porcelain,0,.156,0,.603,.32,.72,.036);
box(orange,0,.156,.35,.615,.338,.11,.031);
box(blue,0,.322,0,.44,.024,.48,.011);
for(const z of [-.12,0,.12])box(steel,0,.34,z,.28,.022,.05,.01);
finish('Push');
box(orange,-.96,.186,0,.08,.16,2,.027);
box(steel,-.96,.075,0,.059,.122,2);
for(const z of [-.9,.9])box(orange,-.96,.104,z,.095,.234,.065);
for(const x of [-.76,-.54,-.32])box(porcelain,x,.018,0,.027,.028,1.46);
box(charcoal,.51,.071,0,.93,.148,1.97,.046);
for(const z of [-.9,.9])box(orange,.51,.319,z,.962,.646,.219,.075);
box(charcoal,.51,.335,1.015,.557,.326,.024,.01);
for(const x of [.269,.751])for(const y of [.22,.45])disk(steel,x,y,1.033,.019,.016,'z');
for(const x of [.113,.907])box(orange,x,.518,0,.118,.12,1.68,.04);
for(const x of [.3,.51,.72])box(lamp,x,.335,1.043,.111,.086,.03,.014);
finish('Crusher');
disk(charcoal,0,0,0,.181,1.61,'z');
for(let i=0;i<8;i++)for(let k=0;k<5;k++){
 const a=i*Math.PI/4+k*.28;
 add(new T.BoxGeometry(.068,.076,.26),rubber,.172*Math.sin(a),.172*Math.cos(a),k*.31-.62,0,0,-a);
}
finish('Roll');
box(charcoal,0,.045,0,1.9,.09,1.9,.041);
for(const z of [-.7,.02,.74])box(gold,-.49,.096,z,.064,.01,.43);
for(const z of [-.8,.8])box(purple,.56,.404,z,.657,.794,.285,.058);
box(purple,.56,.367,0,.627,.598,1.82,.059);
box(charcoal,.88,.398,0,.043,.479,1.297);
box(fire,.91,.372,0,.031,.342,1.195);
box(lavender,.441,.834,0,.643,.26,1.88,.06);
box(purple,.27,1.053,.566,.289,.25,.301,.05);
disk(gold,.772,.951,0,.197,2.035,'z');
for(const z of [-1.02,1.02])disk(orange,.772,.951,z,.174,.034,'z');
for(const z of [-.8,.8]){
 box(steel,.58,.52,z,.74,.096,.306,.038);
 box(gold,.58,.19,z,.73,.12,.31,.042);
}
for(const z of [-.44,-.22,0,.22,.44])box(charcoal,.95,.38,z,.06,.41,.043,.02);
disk(charcoal,.772,.951,1.036,.108,.044,'z');
disk(steel,.772,.951,1.066,.061,.023,'z');
finish('Kiln');
box(purple,0,.068,0,.52,.142,.55,.042);
disk(orange,0,.194,0,.179,.17);
box(purple,0,.41,0,.225,.39,.239,.04);
disk(porcelain,0,.62,0,.137,.45,'x');
disk(gold,0,.635,.18,.105,.321,'z');
add(new T.SphereGeometry(.159,12,8),steel,0,.815,-.068);
finish('Pump');
disk(steel,0,0,0,.072,.562,'z');
for(const z of [-.25,.25])disk(orange,0,0,z,.114,.103,'z');
finish('Pipe');
add(new T.IcosahedronGeometry(.043,0),water,0,0,0);
finish('Water');
box(pine,0,.17,0,1.62,.123,1.42,.058);
for(const k of [-1,1]){
 box(green,0,.415,k*.687,1.585,.487,.073,.035);
 box(green,k*.759,.415,0,.068,.481,1.345,.032);
 box(pine,0,.684,k*.697,1.699,.095,.121,.045);
 box(pine,k*.793,.684,0,.107,.097,1.341,.042);
 for(const x of [-.516,.516]){
  disk(blue,x,.035,k*.689,.17,.165,'z');
  disk(steel,x,.035,k*.781,.087,.025,'z');
  disk(purple,x,.035,k*.8,.039,.019,'z');
 }
}
box(blue,0,.417,.734,.91,.36,.055,.025);
for(const x of [-.22,0,.22])box(gold,x,.417,.771,.12,.22,.038,.018);
for(const x of [-.6,.6])box(pine,x,.415,.718,.078,.49,.072,.03);
for(const a of [-1,1])for(const b of [.28,.56])disk(steel,a*.689,b,.73,.025,.024,'z');
finish('Cart');
for(let i=0;i<33;i++)box(blue,i*.39,.04,0,.29,.105,1.96,.038);
for(const z of [-.78,.78]){box(steel,6.25,.123,z,12.83,.101,.14,.044);box(gold,6.25,.066,z*1.16,12.83,.102,.07,.025);};
for(const z of [-.96,.96])box(purple,0,.52,z,.133,1.04,.138);
box(purple,0,1,0,.16,.106,2);
finish('Track');
const g=new RoundedBoxGeometry(.72,.32,.43,2,.068);
const pos=g.attributes.position;
for(let i=0;i<pos.count;i++){
 const s=1-pos.getY(i)*.72;
 pos.setX(i,pos.getX(i)*s);pos.setZ(i,pos.getZ(i)*s);
}
g.computeVertexNormals();add(g,silver,0,.14,0);
add(new T.BoxGeometry(.135,.01,.135),blue,0,.302,0,0,.785);
add(new T.BoxGeometry(.072,.012,.072),silver,0,.308,0,0,.785);
finish('Ingot');
add(new T.DodecahedronGeometry(.245),mat(0x32253c,.16),0,0,0,.2,.3,.1);
add(new T.IcosahedronGeometry(.145),mat(0x665675,.16),.1,.12,.07);
for(const [x,y,z] of [[-.11,.16,.1],[.12,.1,.17],[.02,.17,-.14]])add(new T.OctahedronGeometry(.105),gold,x,y,z,.3,.7);
finish('Ore');
box(purple,0,0,0,1.56,.12,1.41,.055);
for(let i=-3;i<=3;i++)box(green,0,.078,i*.188,1.46,.135,.176,.049);
finish('Spring');
const plum=mat(0x6821ce),teal=mat(0x02b6d9);
box(plum,0,0,0,1.87,.152,1.87,.075);
disk(teal,0,.12,0,.854,.14);
disk(porcelain,0,.201,0,.69,.035);
disk(purple,0,.226,0,.62,.041);
for(let i=0;i<6;i++){
 const a=i*Math.PI/3;
 disk(gold,.716*Math.cos(a),.22,.716*Math.sin(a),.09,.08);
}
finish('Carousel');
for(let i=0;i<6;i++){
 const a=i*Math.PI/3;
 add(new RoundedBoxGeometry(.61,.24,.088,1,.04),orange,.41*Math.cos(a),0,.41*Math.sin(a),0,-a);
}
disk(gold,0,0,0,.204,.31);
disk(porcelain,0,.15,0,.127,.062);
finish('Rotor');
box(plum,0,0,0,1.93,3.26,.133,.066);
box(purple,0,0,.072,1.78,3.07,.051,.025);
for(const side of [-1,1])box(teal,side*.915,0,.115,.096,3.24,.18,.046);
for(let r=0;r<5;r++)for(let i=0;i<3+(r%2);i++){
 const x=(i-1-(r%2)*.5)*.446;
 disk(r%2?gold:orange,x,1.18-r*.572,.245,.098,.3,'z');
 disk(lamp,x,1.18-r*.572,.396,.059,.013,'z');
}
finish('Plinko');
for(const [name,color] of [['Entry',gold],['Exit',water]]){
 add(new T.TorusGeometry(.53,.072,8,28),color,0,0,0);
 for(let i=0;i<6;i++){
  const a=i*Math.PI/3;
  add(new RoundedBoxGeometry(.144,.2,.176,1,.027),purple,.54*Math.cos(a),.54*Math.sin(a),0,0,0,a);
 }
 finish(name);
}
const previous=globalThis.FileReader;
try{
 globalThis.FileReader=class {async readAsArrayBuffer(blob){this.result=await blob.arrayBuffer();this.onloadend();}};
 const data=await new GLTFExporter().parseAsync(kit,{binary:true});
 await writeFile('dist/ui/park/forge-kit.glb',new Uint8Array(data));
}finally{globalThis.FileReader=previous;}
