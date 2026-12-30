// TESTE · água que anda (dono, 30/12: "água sem se mexer não existe"). A pintura de cada lugar continua sendo a água: um programa curto na placa de vídeo do celular lê essa pintura e faz as ondas
// andarem para quem olha, balançarem o reflexo e acenderem a crista, da linha do horizonte até o terceiro aro do piso. O reflexo da Estátua, do sol e dos prédios fica no lugar dele, como na água de verdade.
// Onde não houver WebGL, ou se o celular tomar a placa de volta, a peça some e fica a pintura parada, que está embaixo.
const W=863,PASSO=1000/30,DETALHE=.85;
const VERTICE='attribute vec2 p;varying vec2 v;uniform vec4 q;void main(){v=vec2(q.x+(p.x*.5+.5)*q.z,q.y+(.5-p.y*.5)*q.w);gl_Position=vec4(p,0.,1.);}';
const COR=`precision highp float;varying vec2 v;uniform vec4 q;uniform sampler2D A,B;uniform float m,t,fuga,vento,crista,chuva;
float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
float aro(float x){float k=1.-x/431.5;k*=k;return 1370.+40.*k+2.*k*k;}
vec3 le(vec2 p){p.y=min(p.y,aro(p.x)-5.);vec2 u=(p-q.xy)/q.zw;u.x=1.-abs(1.-abs(u.x));u.y=clamp(u.y,.001,.999);return mix(texture2D(A,u).rgb,texture2D(B,u).rgb,m);}
void main(){
 float d=max(v.y-fuga,6.),z=900./d,perto=d/900.;vec2 g=vec2((v.x-431.5)*z/900.,z);
 // Três ondas em rumos e passos diferentes, deitadas no plano da água: por isso são largas e altas perto do piso e finas no horizonte.
 float some=smoothstep(40.,190.,d),
  a=n(vec2(g.x*7.+t*.21,g.y*21.+t*vento*.95)),b=n(vec2(g.x*13.-t*.33+9.,g.y*37.+t*vento*1.3)),c=n(vec2(g.x*26.+t*.5,g.y*64.+t*vento*1.9+5.)),
  onda=a*.5+b*.33+c*.17;
 vec2 leva=vec2((b-.5)*46.+(c-.5)*20.,(onda-.5)*58.)*perto;
 // A pintura escorre um pouco e volta ao começo já apagada, enquanto a outra leitura dela aparece: nada pula e nada sai do lugar.
 float f=t*.16+n(g*vec2(5.,9.))*.9,f0=fract(f),f1=fract(f+.5);vec2 corre=vec2(26.,34.*perto)*perto;
 vec3 cor=mix(le(v+leva-corre*(f0-.5)),le(v+leva-corre*(f1-.5)),abs(1.-2.*f0));
 float sobe=smoothstep(.56,.74,onda),desce=smoothstep(.46,.28,onda),luz=dot(cor,vec3(.3,.55,.15));
 cor+=(cor*.55+luz*.35)*sobe*crista*some;cor*=1.-desce*.2*crista*some;
 // Onde a pintura já é clara (a esteira do sol, da lua, das luzes) a ponta da onda faísca.
 cor+=cor*cor*smoothstep(.62,.86,c)*smoothstep(.5,.7,onda)*1.3*some;
 if(chuva>.01)for(int i=0;i<2;i++){                                       // pingos: anéis deitados que abrem e somem
  float e=float(i);vec2 r=vec2(g.x*(17.+e*9.),g.y*(9.+e*5.))+e*3.7,o=floor(r);float s=h(o+e*7.),l=fract(t*(.9+s*.7)+s*9.);
  vec2 w=(fract(r)-.5-(vec2(h(o+3.),h(o+8.))-.5)*.4)*vec2(1.,1.15);float R=length(w);
  cor+=vec3(.75,.85,1.)*smoothstep(.05,.0,abs(R-l*.27))*(1.-l)*step(.35,s)*chuva*.38*some;}
 float alfa=smoothstep(q.y,q.y+34.,v.y)*clamp((aro(v.x)+1.-v.y)*.85+.5,0.,1.);
 gl_FragColor=vec4(cor*alfa,alfa);}`;

// lados: onde os pilares acabam. topo: onde a água começa. fuga: a altura do horizonte dela. fontes: por nome, as imagens que juntas dão a pintura inteira, cada uma com o y e a altura no quadro.
// agora() diz o que está em cena: [nome de baixo, nome de cima, quanto o de cima cobre, quanto chove]. seguintes: o nome que vem depois, para já deixar pronto.
export function agua({piece},tela,{lados:[x0,x1]=[56,807],topo,fuga,vento=1,crista=1,fontes,agora=()=>[Object.keys(fontes)[0],'',0,0]}){
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return {viva:()=>false,para(){}};
 const y1=1414,w=x1-x0,alta=y1-topo,folha=document.createElement('canvas'),caixa=piece(tela,{x:x0,y:topo,w,h:alta,css:'visibility:hidden;'});
 folha.width=Math.round(w*DETALHE);folha.height=Math.round(alta*DETALHE);folha.style.cssText='position:absolute;inset:0;width:100%;height:100%;';caixa.append(folha);
 const gl=folha.getContext('webgl',{alpha:true,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
 let raf=0,antes=0,t=20,viva=false,fim=false;const nada={viva:()=>false,para(){}};
 if(!gl){caixa.remove();return nada;}
 const liga=(tipo,texto)=>{const s=gl.createShader(tipo);gl.shaderSource(s,texto);gl.compileShader(s);return s;},prog=gl.createProgram();
 gl.attachShader(prog,liga(gl.VERTEX_SHADER,VERTICE));gl.attachShader(prog,liga(gl.FRAGMENT_SHADER,COR));gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){caixa.remove();return nada;}
 gl.useProgram(prog);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
 gl.enableVertexAttribArray(0);gl.bindAttribLocation(prog,0,'p');gl.vertexAttribPointer(gl.getAttribLocation(prog,'p'),2,gl.FLOAT,false,0,0);
 const u=Object.fromEntries(['q','A','B','m','t','fuga','vento','crista','chuva'].map(nome=>[nome,gl.getUniformLocation(prog,nome)]));
 gl.uniform4f(u.q,x0,topo,w,alta);gl.uniform1i(u.A,0);gl.uniform1i(u.B,1);gl.uniform1f(u.fuga,fuga);gl.uniform1f(u.vento,vento);gl.uniform1f(u.crista,crista);gl.viewport(0,0,folha.width,folha.height);
 // Só ficam na memória as duas pinturas em uso; a que saiu de cena é devolvida.
 const prontas=new Map(),pedidas=new Set();
 const busca=async nome=>{
  if(pedidas.has(nome)||prontas.has(nome))return;pedidas.add(nome);
  try{
   const partes=await Promise.all(fontes[nome].map(async([art,y,h])=>{const im=new Image();im.src=art;await im.decode();return [im,y,h];}));
   if(fim)return;
   const mesa=document.createElement('canvas'),c=mesa.getContext('2d');mesa.width=folha.width;mesa.height=folha.height;c.scale(DETALHE,DETALHE);c.translate(-x0,-topo);
   for(const [im,y,h] of partes)c.drawImage(im,0,y,W,h);
   const tex=gl.createTexture();gl.activeTexture(gl.TEXTURE2);gl.bindTexture(gl.TEXTURE_2D,tex);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,mesa);
   for(const [par,valor] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,par,valor);
   mesa.width=mesa.height=0;prontas.set(nome,tex);
  }catch{}finally{pedidas.delete(nome);}
 };
 const mostra=sim=>{if(sim===viva)return;viva=sim;caixa.style.visibility=sim?'':'hidden';};
 const passo=ms=>{
  raf=requestAnimationFrame(passo);if(ms-antes<PASSO-4)return;
  t=(t+Math.min(.1,(ms-antes)/1000))%3000;antes=ms;
  const [de,para,m,chove]=agora(),usa=para&&m>0;busca(de);if(para)busca(para);
  // Sem a pintura desta hora na mão, aparece a que está embaixo, que é a mesma parada.
  if(!prontas.has(de)||usa&&!prontas.has(para))return mostra(false);
  for(const [nome,tex] of prontas)if(nome!==de&&nome!==para){gl.deleteTexture(tex);prontas.delete(nome);}
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,prontas.get(de));gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,prontas.get(usa?para:de));
  gl.uniform1f(u.m,usa?m:0);gl.uniform1f(u.t,t);gl.uniform1f(u.chuva,chove);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);mostra(true);
 };
 folha.addEventListener('webglcontextlost',()=>{cancelAnimationFrame(raf);mostra(false);});
 raf=requestAnimationFrame(passo);
 return {viva:()=>viva,para(){fim=true;cancelAnimationFrame(raf);mostra(false);gl.getExtension('WEBGL_lose_context')?.loseContext();folha.width=folha.height=0;}};
}
