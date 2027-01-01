// Rico Robot vivo: cristal que se mexe e muda de cor com o jogo, e rosto de luz desenhado por parâmetros
const CORES={ // fundo, meio, clara, halo do rosto
rosa:[[.74,.20,.50],[1,.55,.78],[1,.94,.98],'#ff8fca'],branco:[[.42,.38,.58],[.79,.76,.90],[1,1,1],'#d9ccff'],azul:[[.0,.06,.42],[.03,.36,.95],[.62,.93,1],'#35c9ff'],verde:[[.0,.20,.10],[.02,.66,.34],[.72,1,.80],'#46ffa0'],vermelho:[[.28,.0,.03],[.86,.05,.10],[1,.72,.55],'#ff6a4d'],dourado:[[.42,.16,.0],[.98,.60,.05],[1,.95,.66],'#ffd23c']};
const VS='attribute vec2 p;varying vec2 u;void main(){u=p;gl_Position=vec4(p,0.,1.);}';
const FS=`precision highp float;varying vec2 u;uniform sampler2D T;uniform float t,e;uniform float m;uniform vec3 a1,b1,c1,a2,b2,c2;
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float s=0.,g=.5;for(int i=0;i<4;i++){s+=g*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;g*=.5;}return s;}
vec4 tx(vec2 q){float r=length(q);if(r>.9)q*=.9/r;return texture2D(T,vec2(q.x,-q.y)*.5+.5);}
mat2 gi(float x){return mat2(cos(x),-sin(x),sin(x),cos(x));}
void main(){float r=length(u);if(r>1.)discard;float z=sqrt(1.-r*r);vec2 q=u*(.62+.38*(1.-z)/.999+.0)/(.80+.2*z)*1.18; // lente
vec2 w=vec2(fb(q*1.7+vec2(t*.17,-t*.11)),fb(q*1.7+vec2(5.2-t*.13,1.3+t*.16)))-.47;
vec4 s1=tx(gi(.22*sin(t*.35)+t*.05)*(q+w*.42)),s2=tx(gi(2.3-t*.06)*(q*1.1-w*.36));
float nev=fb(q*2.3+w*2.2+vec2(-t*.10,t*.07));float w2=smoothstep(-.16,.16,m*1.75-.22-r-(nev-.47)*.7);vec3 a=mix(a1,a2,w2),b=mix(b1,b2,w2),c=mix(c1,c2,w2);float onda=w2*(1.-w2)*4.*step(.001,m)*step(m,.999);float v=.50*s1.r+.26*s2.r+.55*(nev-.34);
float fio=max(s1.g,s2.g*.8);fio*=.55+.45*sin(t*2.1+q.x*5.+nev*8.);float calmo=1.-.55*exp(-dot(u-vec2(0.,-.08),u-vec2(0.,-.08))*3.2);
v*=calmo;v+=.10;float l=smoothstep(.05,.62,v);vec3 k=mix(a,b,l);k=mix(k,c,smoothstep(.58,1.05,v)*.75);k+=c*fio*(.55+.5*e)*mix(.5,1.,calmo);
k*=mix(.50,1.,smoothstep(0.,.55,z));float luz=max(0.,dot(normalize(vec3(u,z)),normalize(vec3(.35,-.72,.25))));k+=c*pow(luz,5.)*.42*(1.-.3*z); // luz que atravessa e sai embaixo
k+=c*onda*.35;float bd=smoothstep(.90,.985,r)*(1.-smoothstep(.985,1.,r)*.6);k+=c*bd*.22;k*=1.+.16*e;gl_FragColor=vec4(k,1.)*smoothstep(1.,.992,r);}`;
function cristal(cv,img){const g=cv.getContext('webgl',{preserveDrawingBuffer:true,premultipliedAlpha:true,antialias:true});const sh=(k,s)=>{const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(o));return o;},P=g.createProgram();g.attachShader(P,sh(g.VERTEX_SHADER,VS));g.attachShader(P,sh(g.FRAGMENT_SHADER,FS));g.linkProgram(P);g.useProgram(P);
g.bindBuffer(g.ARRAY_BUFFER,g.createBuffer());g.bufferData(g.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),g.STATIC_DRAW);const l=g.getAttribLocation(P,'p');g.enableVertexAttribArray(l);g.vertexAttribPointer(l,2,g.FLOAT,false,0,0);
g.bindTexture(g.TEXTURE_2D,g.createTexture());g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,img);for(const[k,v]of[[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);
const U=n=>g.getUniformLocation(P,n);return(t,cor,e,cor2=cor,m=0)=>{g.viewport(0,0,cv.width,cv.height);g.uniform1f(U('t'),t);g.uniform1f(U('e'),e);g.uniform1f(U('m'),m);'abc'.split('').forEach((n,i)=>{g.uniform3fv(U(n+1),cor[i]);g.uniform3fv(U(n+2),cor2[i]);});g.drawArrays(g.TRIANGLE_STRIP,0,4);};}
// rosto: E/D = [pálpebra de fora, de dentro] 0 aberto 1 fechado; f = olho rindo; ox/oy olhar; boca b=[x0,y0,cx,cy,x1,y1], a = abertura, k = canto
const CARAS={malandro:{E:[.42,.36],D:[.20,.27],f:0,ox:0,oy:0,b:[-46,56,4,90,52,50],a:0,k:1},redondo:{E:[0,0],D:[0,0],f:0,ox:0,oy:0,b:[-46,54,2,92,50,54],a:0,k:0},lado:{E:[.34,.34],D:[.24,.24],f:0,ox:16,oy:2,b:[-24,62,20,76,58,50],a:0,k:1},
feliz:{E:[0,0],D:[0,0],f:0,ox:0,oy:-3,b:[-50,46,2,62,54,46],a:46,k:0},encara:{E:[.16,.46],D:[.16,.46],f:0,ox:0,oy:3,b:[-34,64,4,58,42,60],a:0,k:0},ri:{E:[0,0],D:[0,0],f:1,ox:0,oy:0,b:[-56,42,2,58,58,42],a:64,k:0},pisca:{E:[0,0],D:[0,0],f:0,ox:0,oy:0,b:[-46,54,2,92,50,54],a:0,k:0}};
const mist=(a,b,t)=>typeof a==='number'?a+(b-a)*t:Array.isArray(a)?a.map((v,i)=>mist(v,b[i],t)):Object.fromEntries(Object.keys(a).map(k=>[k,mist(a[k],b[k],t)]));
function rosto(cv,c,halo,pisca,sombra,claro=0){const g=cv.getContext('2d'),K=cv.width/300;const o=document.createElement('canvas');o.width=o.height=cv.width;const q=o.getContext('2d');q.scale(K,K);q.translate(150,150);q.fillStyle=q.strokeStyle='#fff';q.lineCap=q.lineJoin='round';
for(const[s,L]of[[-1,c.E],[1,c.D]]){const x=s*54+c.ox*(s<0?1:.85),y=-12+c.oy,a=33*(1-c.ox*s*.0035),b=40;q.save();const fe=1-(1-pisca)*(1);const yL=v=>y-b+2*b*Math.max(v,pisca*.93);const fora=yL(L[0]),dentro=yL(L[1]);const e=s<0?[fora,dentro]:[dentro,fora];
q.beginPath();q.moveTo(x-a-4,e[0]);q.lineTo(x+a+4,e[1]);q.lineTo(x+a+4,y+b+6);q.lineTo(x-a-4,y+b+6);q.closePath();if(L[0]+L[1]>0||pisca>0)q.clip();
q.beginPath();q.ellipse(x,y-c.f*4,a,b-c.f*6,0,0,7);q.fill();if(c.f>0){q.globalCompositeOperation='destination-out';q.beginPath();q.ellipse(x,y+b*1.0-c.f*b*.72+6,a*(.86+.1*(1-c.f)),b*.98,0,0,7);q.fill();}q.restore();}
const b=c.b;q.lineWidth=11;q.beginPath();q.moveTo(b[0],b[1]);q.quadraticCurveTo(b[2],b[3],b[4],b[5]);if(c.a>1){q.bezierCurveTo(b[4]-2,b[5]+c.a*.9,b[0]+2,b[1]+c.a*.9,b[0],b[1]);q.lineWidth=11-Math.min(5,c.a*.1);q.fill();}q.stroke();if(c.k>.02){q.lineWidth=8*c.k;q.beginPath();q.moveTo(b[4]-6,b[5]-6);q.quadraticCurveTo(b[4]+4,b[5]-5,b[4]+6,b[5]+4);q.stroke();}
g.setTransform(1,0,0,1,0,0);g.clearRect(0,0,cv.width,cv.height);const br=(r,cor,n,al)=>{g.save();g.globalAlpha=al;g.shadowColor=cor;g.shadowBlur=r*K;g.shadowOffsetX=5000;for(let i=0;i<n;i++)g.drawImage(o,-5000,0);g.restore();};
if(sombra)br(26,sombra,2,.55+.25*claro);br(30,halo,2,.9*(1-.75*claro));br(10,halo,2,.95*(1-.6*claro));if(claro>.01)br(9,sombra,3,.8*claro);br(3.5,'#fff',1,.8*(1-.5*claro));g.drawImage(o,0,0);
// miolo claro e beirada com um fio da cor, para o olho não ficar chapado
const m=document.createElement('canvas');m.width=m.height=cv.width;const w=m.getContext('2d');w.drawImage(o,0,0);w.globalCompositeOperation='source-in';const gr=w.createLinearGradient(0,75*K,0,185*K);gr.addColorStop(0,'rgba(255,255,255,0)');gr.addColorStop(.55,'rgba(255,255,255,0)');gr.addColorStop(1,halo);w.fillStyle=gr;w.fillRect(0,0,cv.width,cv.height);g.globalAlpha=.42*(1-.7*claro);g.drawImage(m,0,0);g.globalAlpha=1;}
