const fs=require("fs"),{chromium}=require('playwright'), path=require('path').resolve(require.resolve('three'),'../..')+'/';
const parts=require('./parts.json'),mat='data:image/png;base64,'+fs.readFileSync(__dirname+'/Rico-Robot-novo.png').toString('base64');
(async()=>{
 let b=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--use-angle=swiftshader','--enable-unsafe-swiftshader']})
 try{
 let p=await b.newPage()
 p.on('console',m=>console.log(m.text().slice(0,155)));p.on('pageerror',console.error)
 await p.addScriptTag({content:'var exports={};\n'+fs.readFileSync(path+'build/three.cjs','utf8')+'\n window.THREE=exports;'})
 await p.evaluate(async({parts,mat})=>{
 const T=window.THREE,scene=new T.Scene(),cam=new T.OrthographicCamera(-.724,.724,.644,-.620,.01,10);cam.position.z=2
 const tex=await new T.TextureLoader().loadAsync(mat);tex.flipY=false;tex.colorSpace=T.SRGBColorSpace;tex.generateMipmaps=false;tex.minFilter=T.LinearFilter
 let m=new T.MeshBasicMaterial({map:tex,vertexColors:true,side:T.DoubleSide});
 // Pelagem contínua no encontro do polegar com a palma. A luz acompanha o volume da mão.
 const handMaterial=m.clone()
 handMaterial.onBeforeCompile=shader=>{
  shader.vertexShader='varying vec2 localHand;\n'+shader.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
  localHand=vec2(position.x*1000.,592.-position.y*1000.);`)
  shader.fragmentShader='varying vec2 localHand;\n'+shader.fragmentShader.replace('#include <map_fragment>',`#include <map_fragment>
  float xx=abs(localHand.x),yy=localHand.y;
  float blendH=smoothstep(259.,315.,xx)*smoothstep(583.,634.,yy)*(1.-smoothstep(671.,748.,yy))*(1.-smoothstep(383.,460.,xx));
  if(blendH>0.){
    vec2 field=vec2(714.+(xx-367.)*sign(localHand.x)*.90,513.+(yy-658.)*.68);
    vec3 fur=texture2D(map,field/vec2(1448.,1086.)).rgb;
    float edge=321.+min(0.,(yy-660.)*.94);
    float shade=mix(.51,1.0,smoothstep(edge-4.,edge+71.,xx));
    float bulge=length(vec2((xx-346.)/31.,(yy-697.)/46.));
    shade+=.39*exp(-bulge*bulge);
    diffuseColor.rgb=mix(diffuseColor.rgb,fur*shade,blendH);
  }`)
 }
 for(const item of parts){
 let geom=new T.BufferGeometry()
 geom.setAttribute('position',new T.Float32BufferAttribute(item.xyz,3));geom.setAttribute('uv',new T.Float32BufferAttribute(item.uv,2));geom.setAttribute('color',new T.Float32BufferAttribute(item.color,3));geom.setIndex(item.idx)
 let obj=new T.Mesh(geom,item.name==="Peito e braços"?handMaterial:m);obj.name=item.name;scene.add(obj)
 }
 let render=new T.WebGLRenderer({antialias:true,alpha:true,preserveDrawingBuffer:true})
 window.getFig=(w,h)=>{render.setSize(w,h);render.render(scene,cam);return render.domElement.toDataURL().split(',')[1]}
 },{parts,mat})
 for(let w of process.argv.slice(2).map(Number)){
 let data=await p.evaluate(w=>getFig(w,Math.round(w*1264/1448)),w);fs.writeFileSync(__dirname+'/v'+w+'.png',Buffer.from(data,'base64'))
 }
 }finally{await b.close()}
})()
