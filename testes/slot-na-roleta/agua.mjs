// TESTE · água que anda (dono, 30/12: "água sem se mexer não existe"). A pintura de cada lugar continua sendo a água: um programa curto na placa de vídeo do celular lê essa pintura e faz as ondas
// andarem para quem olha, balançarem o reflexo e acenderem a crista, da linha do horizonte até o terceiro aro do piso. O reflexo da Estátua, do sol e dos prédios fica no lugar dele, como na água de verdade.
// Onde não houver WebGL, ou se o celular tomar a placa de volta, a peça some e fica a pintura parada, que está embaixo.
const W=863,DETALHE=.85;
// Quanto da largura do quadro ela desenha e de quanto em quanto tempo. Celular que não acompanha desce um degrau: a água fica mais macia, mas não para.
const RITMOS=[[.85,33],[.6,33],[.45,50]];
const VERTICE='attribute vec2 p;varying vec2 v;uniform vec4 q;void main(){v=vec2(q.x+(p.x*.5+.5)*q.z,q.y+(.5-p.y*.5)*q.w);gl_Position=vec4(p,0.,1.);}';
const COR=`precision highp float;varying vec2 v;uniform vec4 q;uniform sampler2D A,B,M;uniform float m,t,fuga,vento,crista,chuva,borda;
float h(vec2 p){vec3 a=fract(vec3(p.xyx)*.1031);a+=dot(a,a.yzx+33.33);return fract((a.x+a.y)*a.z);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1.,0.)),f.x),mix(h(i+vec2(0.,1.)),h(i+vec2(1.,1.)),f.x),f.y);}
float aro(float x){float k=1.-x/431.5;k*=k;return 1370.+40.*k+2.*k*k;}
vec3 le(vec2 p){p.y=min(p.y,aro(p.x)-30.);vec2 u=(p-q.xy)/q.zw;u.x=1.-abs(1.-abs(u.x));u.y=clamp(u.y,.001,.999);return mix(texture2D(A,u).rgb,texture2D(B,u).rgb,m);}
void main(){
 float d=max(v.y-fuga,6.),z=900./d,perto=d/900.;vec2 g=vec2((v.x-431.5)*z/900.,z);
 // Três ondas em rumos e passos diferentes, deitadas no plano da água: por isso são largas e altas perto do piso e finas no horizonte.
 float some=smoothstep(40.,190.,d),
  a=n(vec2(g.x*6.+t*.16,g.y*26.+t*vento*.75)),b=n(vec2(g.x*12.-t*.26+9.,g.y*52.+t*vento*1.05)),c=n(vec2(g.x*25.+t*.4,g.y*105.+t*vento*1.5+5.)),
  onda=a*.44+b*.34+c*.22,calma=mix(1.,.55,smoothstep(300.,860.,d));       // e mais mansas perto do piso, onde ficam o visor e os botões
 vec2 leva=vec2((b-.5)*46.+(c-.5)*20.,(onda-.5)*58.)*perto;
 // A pintura escorre um pouco e volta ao começo já apagada, enquanto a outra leitura dela aparece: nada pula e nada sai do lugar.
 float f=t*.16+n(g*vec2(5.,9.))*.9,f0=fract(f),f1=fract(f+.5);vec2 corre=vec2(26.,34.*perto)*perto;
 vec3 cor=mix(le(v+leva-corre*(f0-.5)),le(v+leva-corre*(f1-.5)),abs(1.-2.*f0));
 float sobe=smoothstep(.56,.74,onda),desce=smoothstep(.46,.28,onda),luz=dot(cor,vec3(.3,.55,.15));
 float cabe=1.-.75*smoothstep(.35,.8,luz);   // água já clara (amanhecer) não estoura em branco
 cor+=(cor*.5+luz*.3)*sobe*crista*calma*cabe*some;cor*=1.-desce*.2*crista*some;
 // Onde a pintura já é clara (a esteira do sol, da lua, das luzes) a ponta da onda faísca.
 cor+=cor*cor*smoothstep(.62,.86,c)*smoothstep(.5,.7,onda)*calma*cabe*some*min(crista,1.);
 if(chuva>.01)for(int i=0;i<2;i++){                                       // pingos: anéis deitados que abrem e somem
  float e=float(i);vec2 r=vec2(g.x*(17.+e*9.),g.y*(9.+e*5.))+e*3.7,o=floor(r);float s=h(o+e*7.),l=fract(t*(.9+s*.7)+s*9.);
  vec2 w=(fract(r)-.5-(vec2(h(o+3.),h(o+8.))-.5)*.4)*vec2(1.,1.15);float R=length(w);
  cor+=vec3(.75,.85,1.)*smoothstep(.05,.0,abs(R-l*.27))*(1.-l)*step(.35,s)*chuva*.38*some;}
 float alfa=texture2D(M,(v-q.xy)/q.zw).r*smoothstep(q.y,q.y+borda,v.y)*smoothstep(0.,18.,aro(v.x)+1.-v.y);   // junto do aro volta a pintura, que já tem o clarão dele
 gl_FragColor=vec4(cor*alfa,alfa);}`;

// lados: onde os pilares acabam. topo: onde a água começa. fuga: a altura do horizonte dela. fontes: por nome, as imagens que juntas dão a pintura inteira, cada uma com o y e a altura no quadro (e o x e a largura, se não for de lado a lado).
// Para água que é só uma tira ao fundo: base diz onde ela acaba, borda em quantos pontos ela aparece junto do horizonte, e recorte é [imagem em cinza, [de, até]] (que parte da altura da imagem usar): branco é água.
// agora() diz o que está em cena: [nome de baixo, nome de cima, quanto o de cima cobre, quanto chove, nome que vem depois, para já ficar pronto].
// Quando a cena sai da tela a água se desliga sozinha e devolve a memória.
export function agua({piece},tela,{lados:[x0,x1]=[56,807],topo,base=1414,fuga,vento=1,crista=1,borda=34,recorte,fontes,agora=()=>[Object.keys(fontes)[0],'',0,0,'']}){
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 const w=x1-x0,alta=base-topo,folha=document.createElement('canvas'),caixa=piece(tela,{x:x0,y:topo,w,h:alta,css:'opacity:0;transition:opacity .7s;'});
 caixa.className+=' kr-agua';folha.style.cssText='position:absolute;inset:0;width:100%;height:100%;';caixa.append(folha);
 const gl=folha.getContext('webgl',{alpha:true,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});
 if(!gl)return caixa.remove();
 const prog=gl.createProgram();
 for(const [tipo,texto] of [[gl.VERTEX_SHADER,VERTICE],[gl.FRAGMENT_SHADER,COR]]){const s=gl.createShader(tipo);gl.shaderSource(s,texto);gl.compileShader(s);gl.attachShader(prog,s);}
 gl.linkProgram(prog);
 if(!gl.getProgramParameter(prog,gl.LINK_STATUS)){console.warn(gl.getProgramInfoLog(prog));return caixa.remove();}
 gl.useProgram(prog);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,1,-1,-1,1,1,1]),gl.STATIC_DRAW);
 const lugar=gl.getAttribLocation(prog,'p');gl.enableVertexAttribArray(lugar);gl.vertexAttribPointer(lugar,2,gl.FLOAT,false,0,0);
 const u=Object.fromEntries(['q','A','B','M','m','t','fuga','vento','crista','chuva','borda'].map(nome=>[nome,gl.getUniformLocation(prog,nome)]));
 gl.uniform4f(u.q,x0,topo,w,alta);gl.uniform1i(u.A,0);gl.uniform1i(u.B,1);gl.uniform1i(u.M,3);gl.uniform1f(u.borda,borda);gl.uniform1f(u.fuga,fuga);gl.uniform1f(u.vento,vento);gl.uniform1f(u.crista,crista);
 const textura=(onde,poe)=>{
  const tex=gl.createTexture();gl.activeTexture(onde);gl.bindTexture(gl.TEXTURE_2D,tex);poe();
  for(const [par,valor] of [[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,par,valor);
  return tex;
 };
 // O recorte diz o que é água e o que está na frente dela. Sem recorte, tudo é água; com ele, nada aparece antes de ele chegar.
 let cortada=!recorte;
 textura(gl.TEXTURE3,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,1,1,0,gl.LUMINANCE,gl.UNSIGNED_BYTE,new Uint8Array([255])));
 if(recorte){const im=new Image();im.src=recorte[0];im.decode().then(()=>{
  if(!raf)return;
  const mesa=document.createElement('canvas'),c=mesa.getContext('2d'),[de,ate]=recorte[1];mesa.width=im.naturalWidth;mesa.height=Math.round(im.naturalHeight*(ate-de));c.drawImage(im,0,-im.naturalHeight*de);
  textura(gl.TEXTURE3,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.LUMINANCE,gl.LUMINANCE,gl.UNSIGNED_BYTE,mesa));mesa.width=mesa.height=0;cortada=true;
 }).catch(()=>{});}
 let raf=0,antes=0,t=20,ritmo=0,lentos=0,quadros=0,ultimo=0;
 const mede=()=>{folha.width=Math.round(w*RITMOS[ritmo][0]);folha.height=Math.round(alta*RITMOS[ritmo][0]);gl.viewport(0,0,folha.width,folha.height);};mede();
 // Na memória ficam só as pinturas em uso e a que vem depois; a que saiu de cena é devolvida.
 const prontas=new Map(),pedidas=new Set();
 const busca=async nome=>{
  if(!nome||pedidas.has(nome)||prontas.has(nome))return;pedidas.add(nome);
  try{
   const partes=await Promise.all(fontes[nome].map(async([art,...onde])=>{const im=new Image();im.src=art;await im.decode();return [im,...onde];}));
   if(!raf)return;
   const mesa=document.createElement('canvas'),c=mesa.getContext('2d');mesa.width=Math.round(w*DETALHE);mesa.height=Math.round(alta*DETALHE);c.scale(mesa.width/w,mesa.height/alta);c.translate(-x0,-topo);
   for(const [im,y,h,x=0,larga=W] of partes)c.drawImage(im,x,y,larga,h);
   const tex=textura(gl.TEXTURE2,()=>gl.texImage2D(gl.TEXTURE_2D,0,gl.RGB,gl.RGB,gl.UNSIGNED_BYTE,mesa));
   mesa.width=mesa.height=0;prontas.set(nome,tex);
  }catch{setTimeout(()=>pedidas.delete(nome),4000);return;}
  pedidas.delete(nome);
 };
 const mostra=sim=>{const o=sim?'1':'0';if(caixa.style.opacity!==o)caixa.style.opacity=o;};
 const passo=ms=>{
  if(!caixa.isConnected){raf=0;gl.getExtension('WEBGL_lose_context')?.loseContext();folha.width=folha.height=0;return;}
  raf=requestAnimationFrame(passo);
  if(ms-ultimo<500){quadros++;if(ms-ultimo>42)lentos++;}ultimo=ms;
  if(quadros>=90){if(lentos>45&&ritmo<RITMOS.length-1){ritmo++;mede();}quadros=lentos=0;}
  if(ms-antes<RITMOS[ritmo][1]-5)return;
  t=(t+Math.min(.1,(ms-antes)/1000))%3000;antes=ms;
  const [de,para,m,chove,vem]=agora(),usa=para&&m>0;for(const nome of [de,para,vem])busca(nome);
  // Sem a pintura desta hora na mão, aparece a que está embaixo, que é a mesma parada.
  if(!cortada||!prontas.has(de)||usa&&!prontas.has(para))return mostra(false);
  for(const [nome,tex] of prontas)if(![de,para,vem].includes(nome)){gl.deleteTexture(tex);prontas.delete(nome);}
  gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,prontas.get(de));gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,prontas.get(usa?para:de));
  gl.uniform1f(u.m,usa?m:0);gl.uniform1f(u.t,t);gl.uniform1f(u.chuva,chove);gl.drawArrays(gl.TRIANGLE_STRIP,0,4);mostra(true);
 };
 folha.addEventListener('webglcontextlost',()=>{cancelAnimationFrame(raf);mostra(false);});
 raf=requestAnimationFrame(passo);
}
