// TESTE · Rico Robot, o boneco de pelúcia com rosto de luz numa bola de cristal (dono, 01/01/2027: "ajuste isso e ponha ele no jogo").
// Um desenho só, em duas telas: atrás da roda ficam tronco, cabeça e cristal; na frente dela, os braços, para as mãos pousarem no aro. Medidas em pontos da pintura dele (1448x1264).
// Quem manda continua sendo KingRico.dc.html (humor) e zoom.mjs (momentos). Aqui nada escolhe giro, prêmio nem espera.
//
// Cor do cristal: um recado de cada vez, e só depois que o resultado já está na tela (ATRASO). Suspense nunca muda a cor.
// A luz do pelo é outra coisa: é a da cidade (rico-luz.mjs), porque a pintura dele vinha com uma luz só (dono, 01/01/2027: "precisa ser ajustado em cada cidade do jogo").
//   rosa normal · dourado prêmio · verde joia · azul escudo · vermelho vilão · branco carimbo do passaporte
import {LUZ} from './rico-luz.mjs';
import {MAOS,maos,ate} from './vaivem.mjs';
export const CORES={ // fundo, meio, clara, luz em volta do rosto
 rosa:[[.74,.20,.50],[1,.55,.78],[1,.94,.98],[1,.56,.79]],branco:[[.56,.53,.66],[.91,.89,.96],[1,1,1],[.92,.90,1]],azul:[[0,.06,.42],[.03,.36,.95],[.62,.93,1],[.21,.79,1]],
 verde:[[0,.20,.10],[.02,.66,.34],[.72,1,.80],[.27,1,.63]],vermelho:[[.28,0,.03],[.86,.05,.10],[1,.72,.55],[1,.42,.30]],dourado:[[.42,.16,0],[.98,.60,.05],[1,.95,.66],[1,.82,.24]]};
const CLARA={rosa:1,branco:1};
export const ATRASO=260;

// O que cada tela mostra, em pontos da pintura: x, y, largura, altura.
export const VISTA={tras:[110,-30,1250,850],frente:[-100,30,1750,1070]};
// Centro da roda: o corpo balança em volta dele, e as mãos escorregam pelo aro em vez de atravessar.
const RODA=[703.9,1756.6],CABECA=[723.5,247.5],VIDRO=188;

// ---------- rosto ----------
// E e D são as pálpebras [fora, dentro], de 0 aberta a 1 fechada; r olho rindo [esquerdo, direito]; x e y para onde ele olha; g tamanho do olho;
// b a boca [x0,y0, meio x,y, x1,y1], a quanto ela abre, k o canto do sorriso, o os óculos escuros. Sem nariz (dono).
const R=(o={})=>({E:[0,0],D:[0,0],r:[0,0],x:0,y:0,g:1,b:[-45,60,2,101,49,60],a:0,k:0,o:0,...o});
export const CARAS={
 normal:R(),
 contente:R({b:[-50,56,2,96,54,56],a:20}),
 feliz:R({y:-3,b:[-52,52,2,68,56,52],a:48}),
 ri:R({r:[1,1],b:[-58,48,2,64,60,48],a:66}),
 oculos:R({b:[-34,66,10,92,52,54],k:1,o:1}),
 festa:R({b:[-50,54,4,70,58,50],a:50,o:1}),
 grito:R({y:4,b:[-46,54,2,64,50,54],a:56}),
 pisca:R({r:[0,1],b:[-38,64,8,94,52,54],k:1}),
 olha:R({y:13,b:[-36,70,2,94,40,70]}),
 torce:R({y:9,g:1.05,b:[-40,64,2,78,44,64],a:34}),
 forca:R({E:[.46,.46],D:[.46,.46],y:4,b:[-30,70,10,92,48,58],k:1}),
 tenso:R({y:12,g:1.16,b:[-22,80,2,74,26,80],a:9}),
 susto:R({g:1.2,y:-4,b:[-17,70,0,56,17,70],a:38}),
 bravo:R({E:[.14,.47],D:[.14,.47],y:3,b:[-36,79,4,64,44,79]}),
 triste:R({E:[.52,.16],D:[.52,.16],y:9,b:[-34,86,2,58,38,86]})
};
const mist=(a,b,t)=>typeof a==='number'?a+(b-a)*t:Array.isArray(a)?a.map((v,i)=>mist(v,b[i],t)):Object.fromEntries(Object.keys(a).map(k=>[k,mist(a[k],b[k],t)]));
const longe=(a,b)=>typeof a==='number'?Math.abs(a-b):Object.keys(a).reduce((m,k)=>Math.max(m,longe(a[k],b[k])),0);

// A máscara do rosto: vermelho é luz, verde é a lente escura. O brilho em volta sai dela mesma, borrada na placa de vídeo.
function pintaRosto(g,N,c,fecha){
 const K=N/300,luz='#f00';g.setTransform(1,0,0,1,0,0);g.fillStyle='#000';g.fillRect(0,0,N,N);g.setTransform(K,0,0,K,N/2,N/2);g.lineCap=g.lineJoin='round';
 if(c.o<.97)[[-1,c.E,c.r[0]],[1,c.D,c.r[1]]].forEach(([s,L,r])=>{
  const x=s*54+c.x*(s*c.x>0?.8:1),y=-14+c.y,a=33*c.g*(1-Math.abs(c.x)*.004),b=40*c.g,em=v=>y-b+2*b*Math.max(v,fecha*.93),e=s<0?[em(L[0]),em(L[1])]:[em(L[1]),em(L[0])];
  g.save();g.beginPath();g.moveTo(x-a-4,L[0]+L[1]+fecha?e[0]:y-b-9);g.lineTo(x+a+4,L[0]+L[1]+fecha?e[1]:y-b-9);g.lineTo(x+a+4,y+b+6);g.lineTo(x-a-4,y+b+6);g.closePath();g.clip();
  g.fillStyle=luz;g.beginPath();g.ellipse(x,y-r*4,a,b-r*6,0,0,7);g.fill();
  if(r>.01){g.fillStyle='#000';g.beginPath();g.ellipse(x,y+b-r*b*.72+6,a*(.96-.1*r),b*.98,0,0,7);g.fill();}
  g.restore();
 });
 const b=c.b,X=c.x*.8;g.strokeStyle=g.fillStyle=luz;g.lineWidth=17;g.beginPath();g.moveTo(b[0]+X,b[1]);g.quadraticCurveTo(b[2]+X,b[3],b[4]+X,b[5]);
 if(c.a>1){g.bezierCurveTo(b[4]+X-2,b[5]+c.a*.9,b[0]+X+2,b[1]+c.a*.9,b[0]+X,b[1]);g.lineWidth=17-Math.min(9,c.a*.18);g.fill();}g.stroke();
 if(c.k>.02){g.lineWidth=12*c.k;g.beginPath();g.moveTo(b[4]+X-6,b[5]-7);g.quadraticCurveTo(b[4]+X+5,b[5]-6,b[4]+X+7,b[5]+5);g.stroke();}
 if(c.o>.01){
  // Os óculos descem pelo vidro e encaixam. Lente escura, aro de luz e dois riscos de reflexo.
  g.save();g.translate(c.x*.8,-150*(1-Math.min(1,c.o))+14*Math.max(0,c.o-1)+c.y*.5);g.rotate(.10*(1-Math.min(1,c.o))-.035);
  const lente=s=>{g.beginPath();g.moveTo(s*11,-38);g.lineTo(s*99,-42);g.quadraticCurveTo(s*107,-41,s*105,-30);g.quadraticCurveTo(s*99,26,s*62,27);g.quadraticCurveTo(s*20,28,s*12,-12);g.closePath();};
  for(const s of [-1,1]){lente(s);g.fillStyle='#0f0';g.fill();g.strokeStyle=luz;g.lineWidth=7.5;g.stroke();}
  g.lineWidth=13;g.beginPath();g.moveTo(-98,-40);g.lineTo(98,-40);g.stroke();g.lineWidth=9;g.beginPath();g.moveTo(-14,-22);g.quadraticCurveTo(0,-32,14,-22);g.stroke();
  for(const s of [-1,1]){g.save();lente(s);g.clip();g.strokeStyle=luz;g.globalAlpha=.8;for(const [d,w] of [[0,11],[17,5]]){g.lineWidth=w;g.beginPath();g.moveTo(s*58-20+d,-24);g.lineTo(s*58-44+d,16);g.stroke();}g.restore();}
  g.restore();
 }
}

// ---------- braços ----------
// Cada braço é um tubo: a pintura anda por cima do próprio eixo. A pose são dois ângulos, no ombro e no cotovelo, somados à curva parada; 0 e 0 é a pintura como ela é, com a mão no aro.
const apoia=[0,0],alto=[9,150],soco=[15,166],aberto=[4,96],meio=[5,172],aceno=[9,146],magia=[9,176];
const S3=x=>{x=x<0?0:x>1?1:x;return x*x*(3-2*x);};
const FATIAS=44,COLUNAS=14;
function eixo(D,lado){ // pontos, direção e comprimento do eixo parado
 const P=D.braco.map(([x,y])=>[lado<0?x:2*D.eixo-x,y]),o=[];let d=[0];for(let i=1;i<P.length;i++)d.push(d[i-1]+Math.hypot(P[i][0]-P[i-1][0],P[i][1]-P[i-1][1]));
 const L=d.at(-1);for(let k=0,i=0;k<=FATIAS;k++){const s=k/FATIAS*L;while(i<P.length-2&&d[i+1]<s)i++;const u=(s-d[i])/(d[i+1]-d[i]);o.push([P[i][0]+(P[i+1][0]-P[i][0])*u,P[i][1]+(P[i+1][1]-P[i][1])*u]);}
 const suave=o.map((p,i)=>i&&i<FATIAS?[(o[i-1][0]+2*p[0]+o[i+1][0])/4,(o[i-1][1]+2*p[1]+o[i+1][1])/4]:p);
 return {P:suave,a:suave.map((p,i)=>{const q=suave[Math.max(0,i-1)],r=suave[Math.min(FATIAS,i+1)];return Math.atan2(r[1]-q[1],r[0]-q[0]);})};
}
// vira: onde está, na pintura, o mesmo ponto do outro lado do eixo, a direção do eixo e quanto dele pode virar (nada no ombro, tudo na mão).
function malha(D,lado){const e=eixo(D,lado),uv=[],q=[],vira=[];for(let i=0;i<=FATIAS;i++)for(let j=0;j<=COLUNAS;j++){const t=(j/COLUNAS*2-1)*D.largo;uv.push(e.P[i][0]-Math.sin(e.a[i])*t,e.P[i][1]+Math.cos(e.a[i])*t);vira.push(e.P[i][0]+Math.sin(e.a[i])*t,e.P[i][1]-Math.cos(e.a[i])*t,e.a[i],S3((i/FATIAS-.56)/.14));}
 for(let i=0;i<FATIAS;i++)for(let j=0;j<COLUNAS;j++){const a=i*(COLUNAS+1)+j,b=a+COLUNAS+1;q.push(a,b,a+1,a+1,b,b+1);}return {e,uv,q,vira};}
// Ao subir, a mão vira a palma para a frente: o polegar, que parado fica do lado do corpo, continua do lado da cabeça.
// O braço fica como no desenho e quem mexe é a mão: a dobra é no pulso (dono, 01/01/2027: "tem que ser mais pra baixo a divisão do que se mexe" e, na volta seguinte, "ainda mais pra baixo, mais a mão que mexe").
// A levanta um pouco o braço inteiro, B dobra a mão, C é a ponta, que chega atrasada. Por fora a pelúcia estica; por dentro ela se junta numa prega, com sombra, em vez de atravessar a si mesma.
// puxa: quantos graus a mão está à frente do corpo em volta da roda, quando segura o aro. O ombro não sente, a mão vai inteira. agacha: o corpo desce e a mão fica.
const BRACO=[.06,.40],MAO=[.56,.30],PONTA=[.78,.18],ESTICA=1.05;
function dobra(m,lado,[A,B,C],D,alvo,gira,corpo,puxa,agacha){
 const g=-lado*Math.PI/180,P=m.e.P,o=[],X=[P[0]],forte=Math.min(1,Math.abs(A+B)/50);
 for(let i=0;i<=FATIAS;i++){const s=i/FATIAS;o.push(g*(A*S3((s-BRACO[0])/BRACO[1])+B*S3((s-MAO[0])/MAO[1])+C*S3((s-PONTA[0])/PONTA[1])));
  if(i){const h=(o[i]+o[i-1])/2,e=1+ESTICA*S3((Math.abs(B)-40)/95)*S3((s-.52)/.12)*(1-S3((s-.88)/.12)),c=Math.cos(h)*e,n=Math.sin(h)*e,dx=P[i][0]-P[i-1][0],dy=P[i][1]-P[i-1][1];X.push([X[i-1][0]+dx*c-dy*n,X[i-1][1]+dx*n+dy*c]);}}
 if(puxa||agacha)for(let i=0;i<=FATIAS;i++){const w=S3((i/FATIAS-.10)/.66),a=puxa*w*Math.PI/180,c=Math.cos(a),n=Math.sin(a),x=X[i][0]-RODA[0],y=X[i][1]-RODA[1];X[i]=[RODA[0]+x*c-y*n,RODA[1]+x*n+y*c-agacha*w];}
 const a=X.map((p,i)=>{const q=X[Math.max(0,i-1)],r=X[Math.min(FATIAS,i+1)];return Math.atan2(r[1]-q[1],r[0]-q[0]);}),volta=v=>Math.atan2(Math.sin(v),Math.cos(v));
 for(let i=0,k=0;i<=FATIAS;i++){
  const p=Math.max(0,i-2),q=Math.min(FATIAS,i+2),ds=Math.hypot(X[q][0]-X[p][0],X[q][1]-X[p][1]),kp=volta(a[q]-a[p])/Math.max(ds,30)*forte*S3((i/FATIAS-.34)/.16),r0=volta(a[i]-m.e.a[i])+corpo,cs=Math.cos(a[i]),sn=Math.sin(a[i]);
  for(let j=0;j<=COLUNAS;j++){
   let t=(j/COLUNAS*2-1)*D.largo,r=t*kp,sombra=1;if(r>.5){const novo=.5+.44*(1-Math.exp(-(r-.5)/.44));sombra=1-.62*S3((r-.5)/1.1);t*=novo/r;}
   alvo[k]=X[i][0]-sn*t;gira[k++]=Math.cos(r0)*sombra;alvo[k]=X[i][1]+cs*t;gira[k++]=Math.sin(r0)*sombra;}
 }
}

// ---------- placa de vídeo ----------
const VSP='attribute vec2 p,q,o;attribute vec4 e;uniform mat3 M,V;uniform vec4 F;varying vec2 u,w,c,l;varying vec3 x;void main(){vec3 r=M*vec3(p,1.);w=r.xy;c=o;u=q*F.xy+F.zw;x=vec3(e.xy*F.xy+F.zw,e.w);l=vec2(sin(e.z),cos(e.z));gl_Position=vec4((V*r).xy,0.,1.);}';
// A luz da cidade no pelo. n é para onde o pelo olha (direita, cima, frente); s, a sombra de contato; g, a claridade do cristal naquele ponto.
const LUZES=`uniform vec3 kd,kc,ceu,chao,esq,dir,halo;
vec3 pelo(vec3 a,vec3 n,float s,float g){float d=max(0.,(dot(n,normalize(kd))+.22)/1.22),f=pow(1.-clamp(n.z,0.,1.),1.4);vec3 l=mix(chao,ceu,smoothstep(-.9,.9,n.y))*s+kc*d*1.22*(.45+.55*s)+halo*g*s;
return a*l+mix(esq,dir,smoothstep(-.45,.45,n.x))*f*1.45*(.66+.34*n.y)*mix(a,vec3(1.),.5)*s;}`;
const FSP='precision highp float;varying vec2 u,w,c,l;varying vec3 x;uniform sampler2D T,N;uniform vec3 B,K;uniform float W;'+LUZES+`void main(){float vi=W*x.z;vec4 t=texture2D(T,u);if(vi>.002)t=mix(t,texture2D(T,x.xy),vi);if(t.a<.004)discard;float fora=K.z>0.?smoothstep(K.z-6.,K.z+6.,distance(w,K.xy)):1.;if(fora<.004)discard;float pr=min(1.,length(c));vec2 c=c/max(pr,.01);vec3 v=texture2D(N,u).rgb;vec2 m=v.rg*2.-1.;if(vi>.002){vec3 y=texture2D(N,x.xy).rgb;vec2 k=y.rg*2.-1.;k-=2.*dot(k,l)*l;m=mix(m,k,vi);v.b=mix(v.b,y.b,vi);}v.b*=pr;m=vec2(m.x*c.x+m.y*c.y,m.y*c.x-m.x*c.y);float z=sqrt(max(0.,1.-dot(m,m)));
vec2 h=B.xy-w;float k=length(h);h=vec2(h.x,-h.y)/max(k,1.);float g=B.z*exp(-max(0.,k-225.)/95.)*max(0.,dot(vec3(m,z),vec3(h,.35)));gl_FragColor=vec4(pelo(t.rgb/t.a,vec3(m,z),v.b,g)*t.a,t.a)*fora;}`;
const VSC='attribute vec2 p;uniform mat3 M,V;varying vec2 u;void main(){u=p;gl_Position=vec4((V*M*vec3(p,1.)).xy,0.,1.);}';
const FSC=`precision highp float;varying vec2 u;uniform sampler2D T,A,C;uniform vec4 F;uniform vec2 G;uniform float t,e,m,claro,bola;uniform vec3 a1,b1,c1,a2,b2,c2;${LUZES}
float h(vec2 p){return fract(sin(dot(p,vec2(127.1,311.7)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
float fb(vec2 p){float s=0.,g=.5;for(int i=0;i<4;i++){s+=g*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;g*=.5;}return s;}
vec3 tx(vec2 q){float r=length(q);if(r>.9)q*=.9/r;return texture2D(T,q*.5+.5).rgb;}mat2 gi(float x){return mat2(cos(x),-sin(x),sin(x),cos(x));}
vec2 R(vec2 q,float b){return texture2D(C,q,b).rg;}
vec2 borra(vec2 q,float d,float b){return (R(q,b)*2.+R(q+vec2(d,0.),b)+R(q-vec2(d,0.),b)+R(q+vec2(0.,d),b)+R(q-vec2(0.,d),b)+R(q+d*.7,b)+R(q-d*.7,b)+R(q+vec2(d,-d)*.7,b)+R(q+vec2(-d,d)*.7,b))*.1;}
void main(){vec4 o=vec4(0.);vec2 v=u/${VIDRO.toFixed(1)};float r=length(v);
if(r<1.02){float z=sqrt(max(0.,1.-r*r));vec2 q=v*(.62+.38*(1.-z))/(.80+.2*z)*1.18;
vec2 w=vec2(fb(q*1.7+vec2(t*.17,-t*.11)),fb(q*1.7+vec2(5.2-t*.13,1.3+t*.16)))-.47;vec3 s1=tx(gi(.22*sin(t*.35)+t*.05)*(q+w*.42)),s2=tx(gi(2.3-t*.06)*(q*1.1-w*.36));
float nev=fb(q*2.3+w*2.2+vec2(-t*.10,t*.07)),w2=smoothstep(-.16,.16,m*1.75-.22-r-(nev-.47)*.7);vec3 a=mix(a1,a2,w2),b=mix(b1,b2,w2),c=mix(c1,c2,w2);float onda=w2*(1.-w2)*4.*step(.001,m)*step(m,.999);
float k0=.50*s1.r+.26*s2.r+.55*(nev-.34),fio=max(s1.g,s2.g*.8)*(.55+.45*sin(t*2.1+q.x*5.+nev*8.));vec2 mei=v-vec2(0.,.1);float calmo=1.-.55*exp(-dot(mei,mei)*3.2);
k0=k0*calmo+.10;vec3 k=mix(a,b,smoothstep(.05,.62,k0));k=mix(k,c,smoothstep(.58,1.05,k0)*.75);k+=c*fio*(.55+.5*e)*mix(.5,1.,calmo);
k*=mix(.50,1.,smoothstep(0.,.55,z));float luz=max(0.,dot(normalize(vec3(v,z)),normalize(vec3(.35,.72,.25))));k+=c*pow(luz,5.)*.42*(1.-.3*z);float bd=smoothstep(.90,.985,r)*(1.-smoothstep(.985,1.,r)*.6);k+=c*bd*.22+c*onda*.35;k*=1.+.16*e;
vec2 f=v*.5*${(2*188/376).toFixed(4)}+.5,fx=f-vec2(.5),ff=.5+fx*(1.+.05*dot(v,v)),g1=borra(ff,.022,2.2),g2=borra(ff,.055,4.);float s=R(ff,-.5).r;
k=mix(k,a*.62,clamp(g2.r*.75+g1.r*(.35+.55*claro),0.,1.)*(.62+.28*claro));k+=halo*(g2.r*.85+g1.r*.9)*(1.-.68*claro)*(1.+.2*e);
float le=R(ff,-.5).g;k=mix(k,a*.20+vec3(.01,.01,.04),le*.93);k=mix(k,mix(vec3(1.),halo,.22*(1.-claro)*smoothstep(.45,.75,ff.y)),smoothstep(.25,.75,s));
vec2 y=v*${(188/186).toFixed(4)};float lado=smoothstep(-.25,.25,kd.x);float bri=mix(texture2D(T,y*.5+.5).b,texture2D(T,vec2(-y.x,y.y)*.5+.5).b,lado)*step(r,.985);vec3 cj=max(kc,ceu*.9);cj/=max(cj.r,max(cj.g,cj.b));k=mix(k,mix(vec3(1.),cj,.45),bri*(.62+.34*min(1.,dot(kc,vec3(.5)))));k+=mix(esq,dir,smoothstep(-.5,.5,v.x))*smoothstep(.84,.99,r)*.20*(1.-claro*.5);o=vec4(k,1.)*smoothstep(1.02,.995,r);}
vec2 x=(u+228.)/456.;vec4 an=texture2D(A,x*F.xy+F.zw)*step(abs(u.x),228.)*step(abs(u.y),228.);if(an.a>.004){float R=length(u),q=clamp((R-201.)/20.,-.95,.98);vec2 h=vec2(u.x,-u.y)/R;h=vec2(h.x*G.x+h.y*G.y,h.y*G.x-h.x*G.y);vec2 n=h*(q*.86+.10);an.rgb=pelo(an.rgb/an.a,vec3(n,sqrt(max(0.,1.-dot(n,n)))),1.,(.16+bola*.9)*smoothstep(214.,189.,R)*(1.+.9*e))*an.a;}gl_FragColor=an+o*(1.-an.a);}`;

function tela(cv,kit){
 const g=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:true,powerPreference:'low-power'});if(!g)return null;
 const sh=(k,s)=>{const o=g.createShader(k);g.shaderSource(o,s);g.compileShader(o);if(!g.getShaderParameter(o,g.COMPILE_STATUS)&&!g.isContextLost())throw Error(g.getShaderInfoLog(o));return o;};
 const prog=(a,b)=>{const P=g.createProgram();g.attachShader(P,sh(g.VERTEX_SHADER,a));g.attachShader(P,sh(g.FRAGMENT_SHADER,b));g.bindAttribLocation(P,0,'p');g.bindAttribLocation(P,1,'q');g.bindAttribLocation(P,2,'o');g.bindAttribLocation(P,3,'e');g.linkProgram(P);const c={};return {P,u:n=>c[n]??=g.getUniformLocation(P,n)};};
 const textura=(img,mult=true)=>{const t=g.createTexture();g.bindTexture(g.TEXTURE_2D,t);g.pixelStorei(g.UNPACK_PREMULTIPLY_ALPHA_WEBGL,mult);if(img)g.texImage2D(g.TEXTURE_2D,0,g.RGBA,g.RGBA,g.UNSIGNED_BYTE,img);for(const [k,v] of [[g.TEXTURE_WRAP_S,g.CLAMP_TO_EDGE],[g.TEXTURE_WRAP_T,g.CLAMP_TO_EDGE],[g.TEXTURE_MIN_FILTER,g.LINEAR],[g.TEXTURE_MAG_FILTER,g.LINEAR]])g.texParameteri(g.TEXTURE_2D,k,v);return t;};
 const buf=(tipo,dados,uso)=>{const b=g.createBuffer();g.bindBuffer(tipo,b);g.bufferData(tipo,dados,uso||g.STATIC_DRAW);return b;};
 g.enable(g.BLEND);g.blendFunc(g.ONE,g.ONE_MINUS_SRC_ALPHA);g.enableVertexAttribArray(0);
 return {g,prog,textura,buf,folha:textura(kit.img),volume:textura(kit.volume,false)};
}
// Matrizes 3x3 em coluna, do jeito que a placa lê.
const vezes=(a,b)=>{const o=[];for(let c=0;c<3;c++)for(let l=0;l<3;l++)o.push(a[l]*b[c*3]+a[3+l]*b[c*3+1]+a[6+l]*b[c*3+2]);return o;};
const giro=(a,x,y)=>{const c=Math.cos(a),s=Math.sin(a);return [c,s,0,-s,c,0,x-c*x+s*y,y-s*x-c*y,1];},escala=(a,b,x,y)=>[a,0,0,0,b,0,x-a*x,y-b*y,1],anda=(x,y)=>[1,0,0,0,1,0,x,y,1];
const vista=([x,y,w,h])=>[2/w,0,0,0,-2/h,0,-2*x/w-1,2*y/h+1,1];

export function criaRico(tras,frente,kit,{calmo=false}={}){
 const D=kit.dados,T=tela(tras,kit),F=T&&tela(frente,kit);if(!F)return null;
 const [fw,fh]=D.folha,quadro=n=>{const p=D.pecas[n],[X,Y,w,h]=p.folha,[x0,y0,x1,y1]=p.caixa,kx=w/(x1-x0)/fw,ky=h/(y1-y0)/fh;return [kx,ky,X/fw-x0*kx,Y/fh-y0*ky];};
 // Atrás: tronco e cabeça.
 const tp=T.prog(VSP,FSP),tc=T.prog(VSC,FSC),tg=T.g,[x0,y0,x1,y1]=D.pecas.tronco.caixa,bt=T.buf(tg.ARRAY_BUFFER,new Float32Array([x0,y0,x1,y0,x0,y1,x1,y1])),bc=T.buf(tg.ARRAY_BUFFER,new Float32Array([-228,-228,228,-228,-228,228,228,228]));
 const cristal=T.textura(kit.cristal,false),N=256,face=document.createElement('canvas');face.width=face.height=N;const fg=face.getContext('2d',{alpha:false}),tf=T.textura(null);tg.texParameteri(tg.TEXTURE_2D,tg.TEXTURE_MIN_FILTER,tg.LINEAR_MIPMAP_LINEAR);
 const an=D.pecas.anel.folha,fa=[an[2]/fw,an[3]/fh,an[0]/fw,an[1]/fh];
 // Na frente: os dois braços.
 const fp=F.prog(VSP,FSP),g=F.g,lados=[-1,1].map(l=>{const m=malha(D,l);return {l,m,uv:F.buf(g.ARRAY_BUFFER,new Float32Array(m.uv)),ix:F.buf(g.ELEMENT_ARRAY_BUFFER,new Uint16Array(m.q)),vira:F.buf(g.ARRAY_BUFFER,new Float32Array(m.vira)),pos:new Float32Array(m.uv.length),vb:F.buf(g.ARRAY_BUFFER,new Float32Array(m.uv),g.DYNAMIC_DRAW),gira:new Float32Array(m.uv.length),gb:F.buf(g.ARRAY_BUFFER,new Float32Array(m.uv),g.DYNAMIC_DRAW),q:quadro(l<0?'esq':'dir')};});g.enableVertexAttribArray(1);g.enableVertexAttribArray(2);g.enableVertexAttribArray(3);
 const clareia=(q,P,halo)=>{for(const [n,v] of [['kd',luz.dir],['kc',luz.luz],['ceu',luz.ceu],['chao',luz.chao],['esq',luz.esq],['dir',luz.dir2],['halo',halo]])q.uniform3fv(P.u(n),v);};

 // ---------- estado ----------
 let t=Math.random()*40,hora=0,humor='idle',u=0,parou=null,coluna=0,vez=0,dura=900,volta=0,brilho=0,pintada=null,fecha=0,fechada=-1;
 let luz=LUZ.circus.sol,alvoLuz=luz,cor='rosa',antes='rosa',passa=1,marcada=null,cara=CARAS.normal;
 const mola=(k,c)=>({x:0,v:0,k,c,vai(alvo,dt){this.v+=((alvo-this.x)*this.k-this.v*this.c)*dt;this.x+=this.v*dt;return this.x;}});
 const bE=[mola(250,19),mola(210,16)],bD=[mola(250,19),mola(210,16)],balanco=mola(420,30),hx=mola(160,18),hy=mola(260,20),hg=mola(150,16),hk=mola(260,20),ocul=mola(190,17);
 const tom={forca:1,sorri:false,ginga:0,bis:false};
 // SPIN em três tempos: 'arma' (agarra o aro, abaixa e puxa a roda para trás, e segura até o jogo responder), 'leva' (arremessa, com a mão presa na roda) e solto (os braços passam do ponto e sobem para torcer).
 // mao é o ângulo das mãos em volta da roda; torta, quanto a roda está fora do lugar por causa delas.
 const CORPO=.55;let fase='',ts=0,mao=0,mao0=0,torta=0,solto=9;const puxa=mola(240,21),agacha=mola(300,22);
 function segura(dt){
  solto+=dt;ts+=dt;
  if(fase==='arma'){const q=1-Math.min(1,ts/.19);mao=torta=MAOS.puxa*(1-q*q*q)+(ts>.19?.45*Math.sin(ts*52):0);if(ts>2.5){fase='';mao0=torta;solto=.3;}}
  else if(fase==='leva'){const f=Math.max(0,ts)*1e3;torta=mao0;mao=mao0+maos(f);if(f>=ate()-40)atras=true;if(f>=ate()){fase='';solto=(f-ate())/1e3;puxa.v=150;balanco.v=Math.min(balanco.v,110);}}
  else if(torta){torta=mao0*(1-S3((solto)/.26));if(Math.abs(torta)<.01)torta=0;}
 }
 // Com a roda girando os braços ficam atrás dela: mão na frente parece freio (dono, 02/01/2027). some vai de 0 (na frente) a 1 (atrás); no caminho a mão escorrega para fora do aro, sem pular de camada.
 // Só voltam para a frente com a roda parada e a mão descendo para pousar, ou quando ele agarra o aro para o próximo giro.
 const FUNDO=300;let atras=false,some=0,aro=null;
 const pulso=(a,d)=>Math.sin(Math.PI*Math.min(1,Math.max(0,(u-a)/d)));
 function empurrao(){
  const p={c:'forca',E:[0,-16],D:[0,-16],x:0,y:0,g:0,k:1,corpo:0,baixa:0};
  const resta=ate()/1e3-ts;
  if(fase==='arma'||fase==='leva'&&resta>MAOS.ms/1e3){p.y=42;p.x=46;p.g=-7;p.k=1.05;p.baixa=30;if(fase==='arma'&&ts>.19)p.x+=3*Math.sin(ts*52);}
  else if(fase==='leva'){p.c=resta>.09?'forca':'grito';p.E=[-6,14];p.D=[6,-22];p.y=12;p.x=30;p.g=13;p.baixa=-10;}
  else{p.c='grito';p.E=[6,64];p.D=[6,74];p.y=-2;p.x=14;p.g=8;p.corpo=10;p.baixa=-12;}
  return p;
 }
 // A pose de cada humor: cara, braços e cabeça. Nada fica congelado: parado ele respira, pisca e olha em volta.
 function pose(m,u){
  if(fase||solto<.15)return empurrao();
  const p={c:'normal',E:apoia,D:apoia,x:0,y:0,g:0,k:1};
  if(m==='root'){
   // Torce até as fitas pararem, balançando as mãos.
   const b=Math.sin(u*9.2),passo=parou===null?0:Math.max(0,1-(t-parou)/.22);p.c='torce';p.E=[alto[0]+5*b,alto[1]-22*b];p.D=[alto[0]-5*b,alto[1]+22*b];p.y=5+5*Math.abs(b)+12*passo;p.g=2.6*Math.sin(u*4.6);p.x=(coluna-1)*9;return p;
  }
  if(m==='quase'||m==='unha'){
   // Suspense: congela com os braços no ar, olho arregalado e a cabeça indo para a frente. Com vilão no par, os braços fecham perto do rosto.
   const s=Math.min(1,u*1e3/dura),f=1.6+2.6*s,b=Math.sin(u*43)*f,perto=m==='unha';p.c='tenso';p.E=perto?[meio[0]+b,meio[1]+34+b]:[meio[0]+6+b,meio[1]-b];p.D=perto?[meio[0]-b,meio[1]+34-b]:[meio[0]+6-b,meio[1]+b];p.y=6+12*s;p.k=1+.035*s;p.x=8*s;p.g=Math.sin(u*37)*.5*f*.4;return p;
  }
  if(m==='happy'||m==='wave'){
   if(m==='wave'){const b=Math.sin(u*13)*17;p.c=u<1.1?'feliz':'contente';p.D=u<1.15?[aceno[0],aceno[1]+b]:apoia;p.g=5*Math.min(1,u*5);if(u>1.5)return pose('idle',u-1.5);return p;}
   const s=Math.sin(Math.min(1,u/.62)*Math.PI);p.c='feliz';p.E=p.D=u<.62?soco:alto;p.y=-5*s;p.g=4*Math.sin(u*7);if(u>.62){const b=8*Math.sin(u*8);p.E=[alto[0]+b,alto[1]-b];p.D=[alto[0]-b,alto[1]+b];}return p;
  }
  // A joia ou o escudo voa até o rosto, e a luz sai dele: mãos ao lado da cabeça, como quem faz a mágica, e a cabeça para a frente.
  if(m==='tap'){const v=u<.9?Math.min(1,u*6):Math.max(0,1-(u-.9)*3);p.c=u<.9?'torce':'contente';if(u<1.15){const b=3*Math.sin(u*26)*v;p.E=[magia[0]+b,magia[1]-b];p.D=[magia[0]+b,magia[1]-b];}p.y=14*v;p.k=1+.05*v;return p;}
  if(m==='surprise'){const v=Math.min(1,Math.max(0,(u-.34)/.16));p.c=v<.5?'susto':'bravo';p.E=p.D=v<.5?aberto:apoia;p.y=v<.5?-6:13;p.k=1+.045*v;p.g=v<.5?0:1.5*Math.sin(t*3.1);p.x=v<.5?0:4*Math.sin(t*3.1);return p;}
  if(m==='cheer'||m==='dance'){
   const d=m==='dance',w=u*(d?8.4:10);p.c=d?'festa':'ri';const b=Math.sin(w);
   if(d){p.E=b>0?soco:[alto[0]-20,alto[1]+6];p.D=b>0?[alto[0]-20,alto[1]+6]:soco;p.x=17*b;p.g=8.5*b;}else{const h=Math.abs(b);p.E=p.D=[alto[0]+18*h,alto[1]-28*h];p.g=5*Math.sin(u*5);}
   p.y=2+9*Math.cos(w*2);return p;
  }
  const fim=d=>u>=d?pose('idle',u-d):null;
  if(m==='sad'){const f=fim(.95);if(f)return f;const h=Math.sin(Math.min(1,u/.95)*Math.PI);p.c='triste';p.y=15*h;p.g=-4*h;return p;}
  if(m==='ombro'){const f=fim(1);if(f)return f;const h=Math.sin(Math.min(1,u/.9)*Math.PI);p.c='triste';p.E=p.D=u<.62?aberto:apoia;p.y=-3*h;p.g=5*h;return p;}
  if(m==='nega'){const f=fim(1.15);if(f)return f;const h=Math.sin(Math.min(1,u/.85)*Math.PI);p.c=u<.8?'triste':'normal';p.x=13*h*Math.sin(u*15);p.g=3*h*Math.sin(u*15);p.y=7*h;return p;}
  if(m==='espera'){const f=fim(1.5);if(f)return f;const h=Math.sin(u/1.5*Math.PI);p.c='olha';p.y=14*h;p.x=14*h*Math.sin(u*3.6);return p;}
  if(m==='olha'){const f=fim(1.6);if(f)return f;p.c=u<.6?'olha':'pisca';p.y=u<.6?13:0;p.g=u<.6?0:6;return p;}
  if(m==='assente'){const f=fim(1.25);if(f)return f;const h=u<1?Math.abs(Math.sin(u/.5*Math.PI)):0;p.c='oculos';p.y=13*h;return p;}
  if(m==='pisca'){const f=fim(1.5);if(f)return f;p.c='oculos';p.g=7*Math.sin(Math.min(1,u/1.4)*Math.PI);return p;}
  if(m==='torce'){const f=fim(2);if(f)return f;if(u<1.5){const b=Math.sin(u*10);p.c='torce';p.E=[alto[0]+10*b,alto[1]-14*b];p.D=[alto[0]+10*b,alto[1]-14*b];p.y=4-6*Math.abs(b);}else p.c='oculos';return p;}
  if(m==='anima'){const f=fim(1.4);if(f)return f;p.c=u<.9?'contente':'pisca';if(u>.12&&u<.9)p.D=u<.5?soco:alto;p.g=u<.9?6:3;return p;}
  // Parado: normal, de olho redondo. Com o embalo no topo ele põe os óculos e ginga; de vez em quando olha em volta.
  const q=tom.ginga,ciclo=u%11;p.g=(q?4.6:1.7)*Math.sin(t*(q?3.1:1.5));p.x=(q?10:5)*Math.sin(t*(q?3.1:1.1));p.y=3*Math.sin(t*1.9);p.c=q?'oculos':tom.sorri?'contente':'normal';
  if(!q&&ciclo>6.2&&ciclo<8.6){const l=ciclo<7.4?-1:1;p.olhar=[14*l,4];p.g+=2.4*l;p.x+=7*l;}
  return p;
 }
 // Cor: entra ATRASO ms depois do aviso (contados do aviso, e não do último quadro: passou() diz quantos ms faz), nasce no meio do cristal e toma a bola.
 function pinta(nova,ms=ATRASO){if(!CORES[nova]||(marcada?marcada.cor:cor)===nova)return;marcada={cor:nova,em:hora*1e3+rico.passou()+(ms||0)};}
 const SEM_PREMIO=new Set(['sad','ombro','nega','espera','anima','torce']);

 const rico={
  tom,passou:()=>0,girando:false,get atras(){return some>=1;},get passando(){return some>0&&some<1;},
  // Onde está o aro da roda agora, nas medidas da pintura: só interessa enquanto os braços passam de um lado para o outro.
  aro(x,y,r){aro=[x,y,r];},
  get humor(){return humor;},get calmo(){return humor==='idle'&&u>.6&&!fase&&solto>.9;},get parado(){return calmo;},get segura(){return !!fase;},get torta(){return torta;},get mao(){return mao;},get cor(){return cor;},get proxima(){return marcada?.cor||cor;},
  play(m){
   if(m==='idle'&&(humor==='cheer'||humor==='dance')&&u<1.3){volta=1.3-u;return;} // a comemoração não é cortada no meio; humor novo corta na hora
   volta=0;
   humor=m;u=0;parou=null;if(m==='root'){coluna=0;pinta('rosa',0);}if(m==='tap')brilho=1;
   if(m==='surprise')pinta('vermelho');else if(m==='idle')pinta('rosa',cor==='vermelho'?0:420);else if(SEM_PREMIO.has(m))pinta('rosa',200);else if((m==='cheer'||m==='dance')&&(marcada?.cor||cor)==='rosa')pinta('dourado');
  },
  empurra(){if(!calmo&&fase!=='arma'){fase='arma';ts=0;}pinta('rosa',0);},
  // A roda saiu há s segundos: a partir daqui a mão vai com ela.
  larga(s=0){if(calmo)return;mao0=fase==='arma'?torta:0;fase='leva';ts=s;},
  reelStop(c){parou=t;coluna=Math.min(2,c+1);},
  suspense(v,ms){dura=ms||900;this.play(v||vez++%2?'unha':'quase');}, // com vilão no par, sempre as mãos perto do rosto
  pinta,
  // Cidade e hora: de e para são duas horas do dia dela, e m é quanto da segunda já se vê. A troca é macia; agora pula a passagem.
  cidade(id,de='sol',para='',m=0,agora){const c=LUZ[id]||LUZ.circus,a=c[de]||c.sol,b=c[para];alvoLuz=b&&m>0?mist(a,b,m):a;if(agora)luz=alvoLuz;},
  avanca(dt){
   hora+=dt; // a cor conta o tempo de verdade: em celular lento os quadros rareiam, e ela não pode atrasar com eles
   const cheio=dt;luz=luz===alvoLuz?luz:mist(luz,alvoLuz,1-Math.exp(-Math.min(.1,dt)*3.2));
   segura(Math.min(.5,dt));dt=Math.min(.05,dt);t+=dt;u+=dt;if(volta&&(volta-=dt)<=0){volta=0;u=9;this.play('idle');}if(marcada&&hora*1e3>=marcada.em){if(marcada.cor!==cor){antes=cor;cor=marcada.cor;passa=0;brilho=Math.max(brilho,cor==='rosa'?0:.9);}marcada=null;}
   passa=Math.min(1,passa+Math.min(.25,cheio)/.62);brilho*=Math.exp(-dt*3.4);
   const p=pose(humor,u);let q=CARAS[p.c];if(p.olhar)q={...q,x:p.olhar[0],y:q.y+p.olhar[1]};
   if(fase==='arma'||atras&&!fase&&!this.girando&&solto>.25&&Math.min(p.E[1],p.D[1])<30)atras=false;
   some=atras?Math.min(1,some+dt/.07):Math.max(0,some-dt/(fase?.09:.17));
   const oc=calmo?q.o:ocul.vai(q.o,Math.min(dt,.033));cara={...mist(cara,q,calmo?1:1-Math.exp(-dt*21)),o:Math.max(0,oc)};
   // Pisca a cada quatro segundos e pouco; nunca de óculos, rindo ou no susto.
   const ci=t%4.3,pode=!calmo&&['normal','contente','olha','triste'].includes(p.c);fecha=pode?Math.max(0,1-Math.abs(ci-4.1)/.085):0;
   const f=tom.forca,n=Math.max(1,Math.ceil(dt/.012)),h=dt/n,ca=calmo?0:1;
   for(let i=0;i<n;i++){
    for(const [b,a] of [[bE,p.E],[bD,p.D]])b.forEach((m,j)=>m.vai(a[j]*ca,h));
    if(!fase)balanco.vai((p.corpo||0)*ca,h);agacha.vai((p.baixa||0)*ca,h);if(!fase)puxa.vai(0,h);hx.vai(p.x*f*ca,h);hy.vai(p.y*(p.y<0?1:f)*ca,h);hg.vai(p.g*f*ca,h);hk.vai(p.k-1,h);
   }
   if(fase){const v=mao*CORPO;balanco.v=dt?(v-balanco.x)/dt:0;balanco.x=v;puxa.x=mao-v;} // a mão não escorrega no aro: o que o corpo não andou, o braço estica
  },
  desenha(){
   const res=(calmo?0:.006*Math.sin(t*1.9))+Math.max(-.02,Math.min(.03,balanco.v*-.0004)),B=vezes(vezes(giro(balanco.x*Math.PI/180,...RODA),anda(0,agacha.x)),escala(1-res*.5,1+res,724,790));this.corpo=B;
   // A cabeça não sobe mais que 4 pontos: acima disso ela encosta no passaporte.
   const C=vezes(vezes(B,vezes(anda(hx.x,Math.max(-4,hy.x)),vezes(giro(hg.x*Math.PI/180,CABECA[0],420),escala(1+hk.x,1+hk.x,CABECA[0],420)))),anda(...CABECA));
   if(fecha!==fechada||!pintada||longe(pintada,cara)>.012){
    pintaRosto(fg,N,cara,fecha);pintada=cara;fechada=fecha;tg.bindTexture(tg.TEXTURE_2D,tf);tg.pixelStorei(tg.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);tg.texImage2D(tg.TEXTURE_2D,0,tg.RGBA,tg.RGBA,tg.UNSIGNED_BYTE,face);tg.generateMipmap(tg.TEXTURE_2D);
   }
   const V=vista(VISTA.tras),c1=CORES[antes],c2=CORES[cor],s=passa*passa*(3-2*passa),halo=mist(c1[3],c2[3],s),meio=[C[6],C[7],luz.bola*(1+1.1*Math.min(1,brilho))],rolo=balanco.x*Math.PI/180;this.matriz=vezes(V,C);
   tg.viewport(0,0,tras.width,tras.height);tg.clearColor(0,0,0,0);tg.clear(tg.COLOR_BUFFER_BIT);
   tg.useProgram(tp.P);tg.bindBuffer(tg.ARRAY_BUFFER,bt);tg.vertexAttribPointer(0,2,tg.FLOAT,false,0,0);tg.enableVertexAttribArray(1);tg.vertexAttribPointer(1,2,tg.FLOAT,false,0,0);tg.vertexAttrib2f(2,Math.cos(rolo),Math.sin(rolo));tg.activeTexture(tg.TEXTURE1);tg.bindTexture(tg.TEXTURE_2D,T.volume);tg.uniform1i(tp.u('N'),1);tg.activeTexture(tg.TEXTURE0);tg.bindTexture(tg.TEXTURE_2D,T.folha);clareia(tg,tp,halo);tg.uniform3fv(tp.u('B'),meio);
   tg.uniformMatrix3fv(tp.u('M'),false,B);tg.uniformMatrix3fv(tp.u('V'),false,V);tg.uniform4fv(tp.u('F'),quadro('tronco'));tg.uniform1i(tp.u('T'),0);tg.drawArrays(tg.TRIANGLE_STRIP,0,4);
   tg.useProgram(tc.P);tg.disableVertexAttribArray(1);tg.bindBuffer(tg.ARRAY_BUFFER,bc);tg.vertexAttribPointer(0,2,tg.FLOAT,false,0,0);
   [[cristal,'T'],[T.folha,'A'],[tf,'C']].forEach(([x,n],i)=>{tg.activeTexture(tg.TEXTURE0+i);tg.bindTexture(tg.TEXTURE_2D,x);tg.uniform1i(tc.u(n),i);});tg.activeTexture(tg.TEXTURE0);
   tg.uniformMatrix3fv(tc.u('M'),false,C);tg.uniformMatrix3fv(tc.u('V'),false,V);tg.uniform4fv(tc.u('F'),fa);tg.uniform1f(tc.u('t'),t);tg.uniform1f(tc.u('e'),Math.min(1.1,brilho)+(cor==='dourado'&&!calmo?.28+.24*Math.sin(t*9):0));tg.uniform1f(tc.u('m'),s);
   const cl=n=>CLARA[n]||0;tg.uniform1f(tc.u('claro'),cl(antes)*(1-s)+cl(cor)*s);'abc'.split('').forEach((n,i)=>{tg.uniform3fv(tc.u(n+1),c1[i]);tg.uniform3fv(tc.u(n+2),c2[i]);});clareia(tg,tc,halo);tg.uniform1f(tc.u('bola'),luz.bola);{const a=(balanco.x+hg.x)*Math.PI/180;tg.uniform2f(tc.u('G'),Math.cos(a),Math.sin(a));}tg.drawArrays(tg.TRIANGLE_STRIP,0,4);
   const W=vista(VISTA.frente);g.viewport(0,0,frente.width,frente.height);g.clearColor(0,0,0,0);g.clear(g.COLOR_BUFFER_BIT);g.useProgram(fp.P);g.activeTexture(g.TEXTURE0);g.bindTexture(g.TEXTURE_2D,F.folha);g.uniform1i(fp.u('T'),0);g.uniformMatrix3fv(fp.u('M'),false,B);g.uniformMatrix3fv(fp.u('V'),false,W);g.activeTexture(g.TEXTURE1);g.bindTexture(g.TEXTURE_2D,F.volume);g.uniform1i(fp.u('N'),1);g.activeTexture(g.TEXTURE0);clareia(g,fp,halo);g.uniform3fv(fp.u('B'),meio);g.uniform3fv(fp.u('K'),aro&&some>0&&some<1?[aro[0],aro[1],aro[2]-FUNDO*(1-some)]:[0,0,0]);
   lados.forEach((a,i)=>{const b=i?bD:bE;dobra(a.m,a.l,[b[0].x,b[1].x,Math.max(-24,Math.min(24,b[1].v*-.03))],D,a.pos,a.gira,rolo,puxa.x,agacha.x);g.bindBuffer(g.ARRAY_BUFFER,a.gb);g.bufferSubData(g.ARRAY_BUFFER,0,a.gira);g.vertexAttribPointer(2,2,g.FLOAT,false,0,0);g.bindBuffer(g.ARRAY_BUFFER,a.vb);g.bufferSubData(g.ARRAY_BUFFER,0,a.pos);g.vertexAttribPointer(0,2,g.FLOAT,false,0,0);g.bindBuffer(g.ARRAY_BUFFER,a.uv);g.vertexAttribPointer(1,2,g.FLOAT,false,0,0);g.bindBuffer(g.ARRAY_BUFFER,a.vira);g.vertexAttribPointer(3,4,g.FLOAT,false,0,0);g.uniform1f(fp.u('W'),S3((b[1].x-18)/46));g.bindBuffer(g.ELEMENT_ARRAY_BUFFER,a.ix);g.uniform4fv(fp.u('F'),a.q);g.drawElements(g.TRIANGLES,a.m.q.length,g.UNSIGNED_SHORT,0);});
  },
  // Onde está um ponto do rosto na tela de trás, de 0 a 1. Zero, zero é o meio da bola.
  ponto(x=0,y=0){const m=this.matriz;if(!m)return [(CABECA[0]-VISTA.tras[0])/VISTA.tras[2],(CABECA[1]-VISTA.tras[1])/VISTA.tras[3]];return [(m[0]*x+m[3]*y+m[6]+1)/2,(1-m[1]*x-m[4]*y-m[7])/2];},
  solta(){for(const q of [tg,g])q.getExtension('WEBGL_lose_context')?.loseContext();}
 };
 return rico;
}
