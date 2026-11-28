/* One original RGBA texture, a continuous 2D mesh, deterministic small motions.
 * No regeneration, recoloring, hidden-part fabrication or 3D geometry. */
const smooth=(a,b,x)=>{const t=Math.max(0,Math.min(1,(x-a)/(b-a)));return t*t*(3-2*t);};
function mask(p,poly,feather=.035){
 let inside=false,min=1e9;
 for(let i=0,j=poly.length-1;i<poly.length;j=i++){
  const a=poly[i],b=poly[j];
  if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])inside=!inside;
  const dx=b[0]-a[0],dy=b[1]-a[1],l=dx*dx+dy*dy;
  const t=l?Math.max(0,Math.min(1,((p[0]-a[0])*dx+(p[1]-a[1])*dy)/l)):0;
  min=Math.min(min,Math.hypot(p[0]-a[0]-t*dx,p[1]-a[1]-t*dy));
 }
 return inside?smooth(0,feather,min):0;
}
const PARTS={
 head:{pivot:[.56,.47],poly:[[.19,.16],[.43,0],[.65,0],[.70,.11],[.90,.17],[.90,.41],[.72,.51],[.42,.50],[.22,.45]]},
 earL:{pivot:[.40,.28],poly:[[.19,.15],[.31,.10],[.44,.15],[.42,.31],[.36,.43],[.29,.48],[.20,.44],[.22,.35],[.26,.26]]},
 earR:{pivot:[.68,.27],poly:[[.61,.12],[.79,.10],[.88,.19],[.90,.37],[.81,.43],[.68,.42],[.67,.30]]},
 armL:{pivot:[.38,.52],poly:[[.03,.16],[.25,.16],[.27,.36],[.25,.47],[.41,.48],[.43,.55],[.32,.61],[.26,.82],[.13,.82],[.09,.52]]},
 armR:{pivot:[.73,.51],poly:[[.70,.47],[.82,.48],[.91,.57],[.94,.72],[.82,.74],[.73,.64]]},
 capeL:{pivot:[.30,.57],poly:[[.18,.57],[.31,.58],[.35,.74],[.31,.90],[.18,.97],[.07,.94],[.10,.85],[.14,.75]]},
 capeR:{pivot:[.74,.54],poly:[[.72,.49],[.81,.52],[.87,.73],[.97,.91],[.94,.96],[.82,.95],[.72,.89]]}
};
// Retarget only control coordinates to approved v2; never modify source UVs.
for(const d of Object.values(PARTS)){d.pivot=[d.pivot[0]-.01,Math.max(0,.98*d.pivot[1]-.035)];d.poly=d.poly.map(([x,y])=>[x-.01,Math.max(0,.98*y-.035)]);}
const transform=(x,y,p,angle,dx=0,dy=0)=>{const u=x-p[0],v=y-p[1],c=Math.cos(angle),s=Math.sin(angle);return [p[0]+u*c-v*s+dx,p[1]+u*s+v*c+dy];};
export class KingRico2D{
 constructor(canvas){
  this.canvas=canvas;this.mode='idle';this.amplitude=.65;this.padding=.065;this.running=false;this.time=0;this.loaded=false;this.frameCount=0;this.manual={head:0,earL:0,earR:0,armL:0,armR:0,capeL:0,capeR:0,x:0,y:0,rotation:0,scale:1};
  this.gl=canvas.getContext('webgl2',{alpha:true,premultipliedAlpha:false,antialias:false,preserveDrawingBuffer:false});
  if(!this.gl)throw Error('WebGL2 indisponível: use a referência estática.');
  const gl=this.gl;
  const compile=(type,src)=>{const sh=gl.createShader(type);gl.shaderSource(sh,src);gl.compileShader(sh);if(!gl.getShaderParameter(sh,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(sh));return sh;};
  const vs=compile(gl.VERTEX_SHADER,`#version 300 es\nin vec2 p;in vec2 uv;out vec2 tex;uniform float pad;void main(){vec2 q=vec2(pad)+(1.-2.*pad)*p;gl_Position=vec4(2.*q.x-1.,1.-2.*q.y,0,1);tex=uv;}`);
  const fs=compile(gl.FRAGMENT_SHADER,`#version 300 es\nprecision highp float;in vec2 tex;out vec4 color;uniform sampler2D image;void main(){color=texture(image,tex);}`);
  this.program=gl.createProgram();gl.attachShader(this.program,vs);gl.attachShader(this.program,fs);gl.linkProgram(this.program);if(!gl.getProgramParameter(this.program,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(this.program));gl.useProgram(this.program);
  gl.disable(gl.BLEND);gl.disable(gl.DITHER);gl.disable(gl.DEPTH_TEST);
  const cols=64,rows=68;this.rest=new Float32Array((cols+1)*(rows+1)*2);this.weights=[];
  for(let j=0;j<=rows;j++)for(let i=0;i<=cols;i++){
   const k=j*(cols+1)+i,x=i/cols,y=j/rows;this.rest[k*2]=x;this.rest[k*2+1]=y;
   const w=Object.fromEntries(Object.entries(PARTS).map(([n,d])=>[n,mask([x,y],d.poly)]));w.head*=1-w.armL;w.earL*=1-w.armL;this.weights.push(w);
  }
  this.positions=new Float32Array(this.rest);const ix=[];
  for(let j=0;j<rows;j++)for(let i=0;i<cols;i++){const k=j*(cols+1)+i;ix.push(k,k+1,k+cols+1,k+1,k+cols+2,k+cols+1);}
  this.indices=new Uint16Array(ix);
  this.positionBuffer=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,this.positionBuffer);gl.bufferData(gl.ARRAY_BUFFER,this.positions,gl.DYNAMIC_DRAW);const p=gl.getAttribLocation(this.program,'p');gl.enableVertexAttribArray(p);gl.vertexAttribPointer(p,2,gl.FLOAT,false,0,0);
  const uv=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,uv);gl.bufferData(gl.ARRAY_BUFFER,this.rest,gl.STATIC_DRAW);const at=gl.getAttribLocation(this.program,'uv');gl.enableVertexAttribArray(at);gl.vertexAttribPointer(at,2,gl.FLOAT,false,0,0);
  const ib=gl.createBuffer();gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER,ib);gl.bufferData(gl.ELEMENT_ARRAY_BUFFER,this.indices,gl.STATIC_DRAW);
  this.texture=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.LINEAR);gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL,gl.NONE);
  this.buffers=[this.positionBuffer,uv,ib];this.shaders=[vs,fs];
  this.visibility=()=>{if(document.hidden){this.wasRunning=this.running;this.stop();}else if(this.wasRunning)this.start();};document.addEventListener('visibilitychange',this.visibility);
 }
 async load(url){
  const image=new Image();await new Promise((resolve,reject)=>{image.onload=resolve;image.onerror=()=>reject(Error('Não foi possível carregar a imagem.'));image.src=url;});
  this.image=image;this.canvas.width=image.naturalWidth;this.canvas.height=image.naturalHeight;
  const gl=this.gl;gl.bindTexture(gl.TEXTURE_2D,this.texture);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,image);this.loaded=true;this.draw(0);return this;
 }
 pose(t,mode=this.mode){
  const a=this.amplitude,phase=t*Math.PI*2/3.6,active=mode!=='still';
  const breath=active?Math.sin(phase):0,hop=mode==='jump'?Math.max(0,Math.sin(Math.PI*(t%1.8)/1.8)):0;
  const wave=mode==='celebrate'?Math.sin(t*5)*Math.sin(Math.min(1,t)*Math.PI/2):0;
  const blink=0; // Closed lids need approved expression art; do not squash the eyes.
  const animation=Object.entries({head:[.006*breath,0,-.002*breath],earL:[-.010*Math.sin(phase-.5),0,0],earR:[.010*Math.sin(phase-.5),0,0],armL:[.004*breath,0,0],armR:[.005*breath+.018*wave,0,0],capeL:[-.009*Math.sin(phase-.8),0,.002*hop],capeR:[.009*Math.sin(phase-.8),0,.002*hop]});
  const commands=animation.map(([name,v])=>[name,[(active?v[0]*a:0)+this.manual[name]*Math.PI/180,active?v[1]*a:0,active?v[2]*a:0]]);
  for(let i=0;i<this.weights.length;i++){
   const x=this.rest[i*2],y=this.rest[i*2+1],w=this.weights[i];let px=x,py=y;
   {
    for(const [name,values] of commands){if(w[name]===0)continue;const v=transform(x,y,PARTS[name].pivot,...values);px+=w[name]*(v[0]-x);py+=w[name]*(v[1]-y);}
    const torso=Math.exp(-(((x-.53)/.21)**4+((y-.602)/.19)**4));px+=(x-.53)*.0025*breath*torso*a;py+=(y-.70)*.0020*breath*torso*a;
    if(blink){for(const [cx,cy] of [[.4797,.2433],[.6054,.2351]]){const r=Math.hypot((x-cx)/.065,(y-cy)/.061);const ew=1-smooth(.52,1,r);py-=.92*blink*(y-cy)*ew;}}
    const lift=.047*hop*a,scale=1-.004*hop*a;px=.53+(px-.53)*scale;py=.93+(py-.93)*scale-lift;
   }
   const m=this.manual,angle=m.rotation*Math.PI/180,u=(px-.53)*m.scale,v=(py-.93)*m.scale;
   this.positions[i*2]=.53+u*Math.cos(angle)-v*Math.sin(angle)+m.x;this.positions[i*2+1]=.93+u*Math.sin(angle)+v*Math.cos(angle)+m.y;
  }
  return this.positions;
 }
 draw(t=this.time){if(!this.loaded)return;this.time=t;const gl=this.gl;this.pose(t);gl.viewport(0,0,this.canvas.width,this.canvas.height);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);gl.useProgram(this.program);gl.uniform1f(gl.getUniformLocation(this.program,'pad'),this.padding);gl.bindBuffer(gl.ARRAY_BUFFER,this.positionBuffer);gl.bufferSubData(gl.ARRAY_BUFFER,0,this.positions);gl.drawElements(gl.TRIANGLES,this.indices.length,gl.UNSIGNED_SHORT,0);this.frameCount++;}
 start(){if(this.running)return;this.running=true;let previous=performance.now();const tick=now=>{if(!this.running)return;if(now-previous>=1000/30){this.time+=Math.min(.08,(now-previous)/1000);previous=now;this.draw();}this.raf=requestAnimationFrame(tick);};this.raf=requestAnimationFrame(tick);}
 stop(){this.running=false;cancelAnimationFrame(this.raf);}
 setMode(mode){if(!['still','idle','jump','celebrate','blink'].includes(mode))throw Error('Unknown motion');this.mode=mode;this.time=0;this.draw(0);}
 validMesh(){let min=Infinity;const q=this.positions;for(let i=0;i<this.indices.length;i+=3){const a=this.indices[i]*2,b=this.indices[i+1]*2,c=this.indices[i+2]*2;min=Math.min(min,(q[b]-q[a])*(q[c+1]-q[a+1])-(q[b+1]-q[a+1])*(q[c]-q[a]));}return min>1e-8;}
 setManual(values){const previous={...this.manual};this.manual={...previous,...values};this.pose(this.time);if(!this.validMesh()){this.manual=previous;this.draw();return false;}this.draw();return true;}
 project(u,v){const fx=Math.max(0,Math.min(63.999,u*64)),fy=Math.max(0,Math.min(67.999,v*68)),i=Math.floor(fx),j=Math.floor(fy),tx=fx-i,ty=fy-j;const read=(x,y,k)=>this.positions[((y*65)+x)*2+k];const xy=[0,1].map(k=>(1-ty)*((1-tx)*read(i,j,k)+tx*read(i+1,j,k))+ty*((1-tx)*read(i,j+1,k)+tx*read(i+1,j+1,k)));return xy.map(x=>this.padding+(1-2*this.padding)*x);}
 pixelData(){const data=new Uint8Array(this.canvas.width*this.canvas.height*4);this.gl.readPixels(0,0,this.canvas.width,this.canvas.height,this.gl.RGBA,this.gl.UNSIGNED_BYTE,data);return data;}
 dispose(){this.stop();document.removeEventListener('visibilitychange',this.visibility);for(const b of this.buffers)this.gl.deleteBuffer(b);for(const sh of this.shaders)this.gl.deleteShader(sh);this.gl.deleteTexture(this.texture);this.gl.deleteProgram(this.program);}
}
export const rigDefinition={sourceSpace:'normalized x/y; y down',mesh:[64,68],parts:PARTS,scope:'Small frontal 2D motions only. No hidden geometry, no profile, no generated expression library.'};
