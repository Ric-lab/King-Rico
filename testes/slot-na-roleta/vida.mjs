// TESTE · o que se mexe só nos fundos da slot redonda: os fogos, as janelas do castelo e o carrossel do parque, a caravana do Egito, os barquinhos de Nova York, a Skytree, os maneki-neko, os tsurus e os peixes do Fuji, os monges, as lanternas, as bandeiras e o panda da Muralha, o cometa do Taj Mahal, a bandeira de Paris, as nuvens, a chuva, o relógio, as janelas e a roda-gigante acesos e o 30 St Mary Axe de Londres e as luzinhas de Moscou.
// Tudo medido no quadro da arte (863 × 1823). place-life.mjs empresta as ferramentas: {piece, forever, acted}.
import {agua as mar} from './agua.mjs';
const passo=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));
// Folha de n quadros lado a lado que anda por transform: quem troca o quadro é a placa de vídeo, sem repintar a cada passo como em acted.
function folha({piece,forever},onde,{x,y,w,h,art},n,roteiro,mais){
 const T=roteiro.reduce((s,[,ms])=>s+ms,0),tira=piece(piece(onde,{x,y,w,h,css:'overflow:hidden;'}),{x:0,y:0,w:w*n,h,art}),em=k=>`translateX(${(-k*w).toFixed(2)}px)`;
 let t=0;forever(tira,[...roteiro.map(([k,ms])=>{const offset=t/T;t+=ms;return {transform:em(k),offset,easing:'steps(1,end)'};}),{transform:em(roteiro[0][0]),offset:1}],T,mais);
 return tira;
}

// Fogos: cada flor [raio, cor, [[x, y, quando, tamanho]…]] abre depressa, cai um pouco e se apaga. A mesma flor estoura em mais de um lugar por volta, porque cada uma ocupa memória de vídeo. As três cores estão lado a lado na mesma imagem.
function fogos({piece,forever},tela,T,flores){
 const abre=825/T,em=([x,y,,s=1],k,opacity,offset,easing='linear')=>({opacity,transform:`translate(${x}px,${y}px) scale(${s*k})`,offset,easing});
 for(const [r,cor,lugares] of flores)forever(piece(tela,{x:-r,y:-r,w:2*r,h:2*r,art:'/assets/scenes/roda-fireworks.webp',css:`background-size:300% 100%;background-position:${cor*50}% 0;`}),[em(lugares[0],.06,0,0),
  ...lugares.flatMap(l=>{const q=l[2]/T;return [em(l,.06,0,q-.0001),em(l,.06,1,q,'cubic-bezier(.1,.7,.25,1)'),em(l,.96,1,q+abre,'ease-in'),em([l[0],l[1]+7,0,l[3]],1,0,q+abre*2.3)];}),em(lugares.at(-1),1,0,1)],T);
}

// Parque Real: a cena é uma pintura só, e pouca coisa se mexe (dono, 27/12: menos cor, menos informação e o mais leve possível). Seis cavalos dão a volta, as lâmpadas do carrossel acendem em duas levas,
// a luz passeia pelas janelas do castelo e, de vez em quando, um estouro abre por trás das torres.
// As medidas (parque.mjs) saem da mesma câmera que pintou a cena: o cavalo passa por trás do tambor e da barra da lona sem descolar deles.
// Cada animação que não para custa um pouco a cada quadro do jogo. Por isso só os cavalos e as lâmpadas têm uma; o resto acontece no passo do relógio, três vezes por segundo, e custa só na hora.
export function parque({piece,forever},tela,{cobre,caixa,barra,miolo,volta,roda,janelas,queda}){
 // Cachoeira da esquerda: o movimento fica recortado só na máscara exata da água (roda-waterfall.webp), sem faixa nem borda na pedra ou no carrossel.
 if(queda){
  const [x,y,w,h]=queda,m="url('/assets/scenes/roda-waterfall.webp') 0 0/100% 100% no-repeat";
  const agua=piece(tela,{x,y,w,h,css:`overflow:hidden;-webkit-mask:${m};mask:${m};`});
  forever(piece(agua,{x:0,y:-h,w,h:h*2,css:'background:radial-gradient(18px 26px at 46% 18%,#ffffffb3,#ffffff00),radial-gradient(22px 34px at 54% 44%,#d6fbffa6,#ffffff00),radial-gradient(20px 30px at 48% 68%,#ffffffb3,#ffffff00),radial-gradient(24px 34px at 52% 92%,#d6fbffa6,#ffffff00);'}),[{transform:'translateY(0px)'},{transform:`translateY(${h}px)`}],2600);
  forever(piece(tela,{x:x+26,y:y+h-30,w:48,h:28,css:'background:radial-gradient(closest-side,#fffaf273,#d2f6ff33 60%,#ffffff00);'}),[{opacity:.35,transform:'scale(.92)'},{opacity:.85,transform:'scale(1.06)'},{opacity:.35,transform:'scale(.92)'}],3600,{easing:'ease-in-out'});
 }
 const quadro=([x,y,a,b])=>({x,y,w:a-x,h:b-y});
 // Fogos: duas flores, ouro e rosa, que se revezam em quatro lugares por trás das torres.
 const flores=[74,56].map((r,cor)=>piece(tela,{x:-r,y:-r,w:2*r,h:2*r,art:'/assets/scenes/roda-sparks.webp',css:`background-size:200% 100%;background-position:${cor*100}% 0;opacity:0;`}));
 const estoura=n=>{const [x,y,s]=[[526,96,1],[618,62,1],[728,74,.82],[552,118,.95]][n%4],em=(k,cai=0)=>`translate(${x}px,${y+cai}px) scale(${s*k})`;
  flores[n%2].animate([{opacity:1,transform:em(.06),easing:'cubic-bezier(.1,.7,.25,1)'},{opacity:1,transform:em(.96),offset:.44,easing:'ease-in'},{opacity:0,transform:em(1,7)}],1900);};
 piece(tela,{...quadro(cobre),art:'/assets/scenes/roda-cover-circus.webp'});
 // Janelas: um halo pequeno por vão, só luz por cima da pintura. Metade começa forte, e uma de cada vez acende ou descansa.
 const halos=janelas.map(([x,y,r],k)=>{const d=r*2.6+6;return piece(tela,{x:x-d,y:y-d,w:2*d,h:2*d,css:`background:radial-gradient(closest-side,#ffd27a73,#ffb04a00);opacity:${k%2};transition:opacity 2.4s ease-in-out;`});});
 luzinhas({piece,forever},tela,roda,.8);
 // Carrossel: quem leva os cavalos é a placa de vídeo, com o sobe e desce já dentro do caminho (cinco por volta). A volta tem 48 rumos, em quatro filas de 12 para a folha caber na placa de vídeo de celular antigo.
 const T=15000,N=volta.length,W=93*863/1080,H=130*863/1080,[X,Y]=caixa,box=piece(tela,{...quadro(caixa),css:'overflow:hidden;'}),largura=barra[2]-barra[0]+miolo[2]-miolo[0];
 const capa=(onde,u,z)=>{const {x,y,w,h}=quadro(onde);piece(box,{x:x-X,y:y-Y,w,h,art:'/assets/scenes/roda-carousel.webp',css:`background-size:${largura}px auto;background-position:${-u}px 0;z-index:${z};`});};
 capa(barra,0,10);capa(miolo,barra[2]-barra[0],5);
 const caminho=[...volta,volta[0]].map(([x,y],q)=>({transform:`translate(${(x-X-W/2).toFixed(2)}px,${(y-Y-H/2+.5-3.1*Math.cos(q/N*Math.PI*10)).toFixed(2)}px)`,offset:q/N}));
 const cavalos=Array.from({length:6},()=>piece(box,{x:0,y:0,w:W,h:H,art:'/assets/scenes/roda-horse.webp',css:'background-size:1200% 400%;'})),[relogio]=cavalos.map((c,k)=>forever(c,caminho,T,{delay:-k*T/6}));
 const vira=()=>{const q=Math.round(relogio.currentTime/T*N);cavalos.forEach(({style},k)=>{const r=(q+k*N/6)%N,rumo=(N-r)%N,perto=Math.cos(r/N*2*Math.PI);style.backgroundPosition=`${rumo%12/11*100}% ${Math.floor(rumo/12)/3*100}%`;style.zIndex=(perto>0?6:4)+Math.round(perto*3);});};
 vira();
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return;
 let n=0;
 const timer=setInterval(()=>{n++;vira();if(n%6===0){const {style}=halos[n/6%halos.length];style.opacity=1-style.opacity;}if(n%19===5)estoura((n-5)/19);},T/N);
 return ()=>clearInterval(timer);
}

// Egito: um grupo só atravessa a tela da esquerda para a direita, pela crista da duna, some atrás da coluna e o deserto fica vazio por um tempo.
// `mais` recebe cada bicho e põe nele o que só aparece de noite.
export function caravana({piece,forever,acted},tela,arte,crista,mais){
 // O pé pisa por 20 px em 62% do passo: andar e passo têm a mesma medida, para ninguém escorregar na areia.
 // Bem menor que a Esfinge, que fica logo atrás. Quem abre a cena vê a Esfinge livre e o grupo já do lado direito.
 const s=.76,W=77.5*s,H=80*s,PASSO=1400,anda=20/.62*s/PASSO,ate=863;
 const turma=[[0,0,3],[16,82*s,9],[16,153*s,1],[0,245*s,12]],fila=turma.at(-1)[1],T=(ate+W+fila)/anda+15000,q=(ate+W)/anda/T;
 const altura=x=>{const i=Math.min(crista.length-2,Math.max(0,crista.findIndex(p=>p[0]>x)-1)),[a,b]=[crista[i],crista[i+1]];return a[1]+(b[1]-a[1])*Math.min(1,Math.max(0,(x-a[0])/(b[0]-a[0])));};
 const caminho=passo(26,t=>{const x=-W+(ate+W)*t,pe=x+W/2;return {transform:`translate(${x.toFixed(1)}px,${(altura(pe)+3-H*.955).toFixed(1)}px) rotate(${(Math.atan((altura(pe+30)-altura(pe-30))/60)*40).toFixed(2)}deg)`,offset:t*q};});
 for(const [quem,atras,pata] of turma){
  const atraso=(atras-742-W)/anda;
  const bicho=piece(tela,{x:0,y:0,w:W,h:H,css:'transform-origin:50% 95.5%;'});
  forever(bicho,[...caminho,{...caminho.at(-1),offset:1}],T,{delay:atraso});
  const pisa=node=>{acted(node,32,Array.from({length:16},(_,k)=>[quem+(k+pata)%16,PASSO/16]));return node;};
  pisa(piece(bicho,{x:0,y:0,w:W,h:H,art:arte}));
  mais?.(bicho,W,H,pisa);
 }
}

// Barco com reflexo que navega no trecho [x0,x1]: w, h e fundo são da figura, s o tamanho, y a linha da água e rota os pontos [momento, x, lado para onde aponta]. denoite(figura) põe por cima o mesmo barco aceso.
function barca({piece,forever},tela,art,w,h,fundo,s,y,[x0,x1],rota,tempo,atraso,denoite){
 const W=w*s,H=h*s,agua=fundo*s,rio=piece(tela,{x:x0,y:y-agua,w:x1-x0,h:agua*1.5,css:'overflow:hidden;'}),casco=piece(rio,{x:0,y:0,w:W,h:agua*1.5});
 forever(casco,rota(W,x1-x0).map(([offset,x,lado])=>({offset,transform:`translateX(${x}px) scaleX(${lado})`})),tempo,{delay:atraso});
 // Reflexo: o mesmo barco de cabeça para baixo, achatado e quase transparente.
 const reflexo=piece(casco,{x:0,y:agua-1,w:W,h:H,art,css:`transform-origin:50% 0;transform:translateY(${agua*.5}px) scaleY(-.5);opacity:.3;-webkit-mask:linear-gradient(#0000,#000 85%);mask:linear-gradient(#0000,#000 85%);`});
 const vela=piece(casco,{x:0,y:0,w:W,h:agua,css:'overflow:hidden;transform-origin:50% 100%;'});
 const figura=piece(vela,{x:0,y:0,w:W,h:H,art});
 denoite?.(figura,reflexo,W,H);
 forever(vela,[{transform:'translateY(1.2px) rotate(-1.6deg)'},{transform:'translateY(-1px) rotate(1.6deg)'}],2300,{easing:'ease-in-out',direction:'alternate',delay:atraso});
}

// Monte Fuji: a Skytree acesa lá longe. O miolo passa do roxo para o azul e volta, as lâmpadas piscam em três levas e a luz vermelha da ponta respira.
export function skytree({piece,forever},tela,{torre:[x,y,w,h],ponta:[u,v],lampadas},azul){
 forever(piece(tela,{x,y,w,h,art:azul}),[{opacity:0,offset:0},{opacity:0,offset:.36},{opacity:1,offset:.5},{opacity:1,offset:.86},{opacity:0,offset:1}],15000,{easing:'ease-in-out'});
 luzinhas({piece,forever},tela,lampadas,.8);
 forever(piece(tela,{x:u-5,y:v-5,w:10,h:10,css:'border-radius:50%;background:radial-gradient(circle,#ffe0e2 0 12%,#ff5264 26%,#ff526400 70%);'}),[{opacity:1},{opacity:.25},{opacity:1}],2600,{easing:'ease-in-out'});
}

// Os dois maneki-neko acenam, um de cada vez. Cada passo da pata é um remendo por cima da cena (transparente onde nada mudou), por isso o gato está
// inteiro mesmo com a vida desligada. O que ele segura faz parte da cena e nunca some; só o koban brilha e a bola de cristal acende devagar.
export function gatos({piece,forever},tela,{aceno,koban,cristal,medida},artes){
 const vai=Array.from({length:13},(_,k)=>k+1),volta=[...vai.slice(0,-1)].reverse(),desce=[[0,130],...vai.map(k=>[k,k===13?110:38]),...volta.map(k=>[k,38])];
 const roteiro=[...desce,...desce,[0,1300]],T=roteiro.reduce((n,[,ms])=>n+ms,0);
 for(const [lado,atraso] of [['e',-200],['d',-200-T/2]]){const [x,y,w,h]=aceno[lado];folha({piece,forever},tela,{x,y,w,h,art:artes[lado]},14,roteiro,{delay:atraso});}
 const luz=([x,y],raio,css)=>piece(tela,{x:x-raio*medida,y:y-raio*medida,w:2*raio*medida,h:2*raio*medida,css});
 forever(luz(koban,7.5,'background:radial-gradient(circle,#fffbe0 0 7%,#ffe9a090 14%,#ffe08a00 46%),linear-gradient(#fff6cc00,#fff6cce6 50%,#fff6cc00) center/2px 100% no-repeat,linear-gradient(90deg,#fff6cc00,#fff6cce6 50%,#fff6cc00) center/100% 2px no-repeat;'),
  [{opacity:0,transform:'scale(.3)',offset:0},{opacity:1,transform:'scale(1) rotate(20deg)',offset:.07},{opacity:0,transform:'scale(.4) rotate(48deg)',offset:.15},{opacity:0,transform:'scale(.3)',offset:1}],7400,{delay:-3000});
 forever(luz(cristal,17,'border-radius:50%;background:radial-gradient(circle,#ffffffb0 0 10%,#a9d4ff90 32%,#7f9cff00 68%);'),[{opacity:0},{opacity:.95},{opacity:0}],5200,{easing:'ease-in-out',delay:-1900});
}

// Tsurus de papel, brancos e pequenos: cinco saem de trás do placar, passam por trás do King e sobem por cima do Fuji; quando eles somem, vem um par.
export function tsurus({piece,forever},tela,arte){
 const rota=[[50,122],[125,166],[212,184],[320,174],[430,150],[500,118],[565,76],[625,50],[690,34],[770,16]],T=26000,q=.72,passa=T*q/720;
 for(const [k,[atras,dy,s,bate]] of [[0,0,1,74],[50,-16,.88,82],[70,14,.94,78],[126,-7,.84,88],[152,15,.88,80],[430,-4,.94,84],[478,12,.86,76]].entries()){
  const W=48*s,H=W*72/88,ave=piece(tela,{x:0,y:0,w:W,h:H});
  forever(ave,[...rota.map(([x,y],i)=>({transform:`translate(${(x-W/2).toFixed(1)}px,${(y+dy*(i&&i<9?1:.4)-H/2).toFixed(1)}px) scale(${(1-.26*Math.max(0,i-5)/4).toFixed(3)})`,opacity:i===0||i===9?0:1,offset:i/9*q})),{opacity:0,transform:'translate(770px,16px)',offset:1}],T,{delay:atras*passa-9400-T});
  // Bate as asas umas vezes e plana um pouco, cada um no seu compasso.
  folha({piece,forever},ave,{x:0,y:0,w:W,h:H,art:arte},12,[...Array.from({length:36},(_,i)=>[i%12,bate]),[0,90],[11,90],[10,700+k*110],[11,90]],{delay:-k*830});
 }
}

// A água ao fundo do Fuji, do Rio e de Sydney anda também (dono, 30/12: "água sem se mexer não existe"). Os números são os de arte/luz/tira.py.
// O endereço da imagem vai escrito inteiro: a montagem troca o nome dela no site e não enxerga endereço feito de pedaços.
const TIRAS={fuji:[51,811,394,492,'/assets/scenes/roda-agua-fuji.webp'],rio:[57,806,339,420,'/assets/scenes/roda-agua-rio.webp'],sydney:[48,815,402,494,'/assets/scenes/roda-agua-sydney.webp']};
export function tira(tools,tela,lugar,jeito={}){
 const [x0,x1,topo,base,art]=TIRAS[lugar],alta=base-topo;
 mar(tools,tela,{lados:[x0,x1],topo,base,fuga:topo-380,borda:5,vento:.6,crista:.42,recorte:[art,[.5,1]],fontes:{dia:[[art,topo,alta*2,x0,x1-x0]]},...jeito});
}

// De vez em quando um peixinho pula entre o King e o gato da direita, pequeno e discreto; às vezes é outro, no sentido contrário.
export function peixes({piece,forever},tela,carpa){
 for(const [x,y,s,alto,longe,sentido,tempo,atraso] of [[588,424,.27,20,26,1,14000,-13300],[628,427,.22,15,20,-1,23000,-15000]]){
  const J=1080,q=J/tempo,W=92*s,H=64*s,sobe=alto+H;
  const poca=piece(tela,{x:Math.min(x,x+longe*sentido)-W,y:y-sobe,w:longe+2*W,h:sobe,css:'overflow:hidden;'}),x0=sentido>0?W:longe+W;
  const nado=piece(poca,{x:x0-W/2,y:sobe-H/2,w:W,h:H});
  piece(nado,{x:0,y:0,w:W,h:H,art:carpa,css:sentido>0?'transform:scaleX(-1);':''});
  const fora=t=>`translate(${(longe*sentido*t).toFixed(1)}px,${(H*.75-(alto+H*.25)*4*t*(1-t)).toFixed(1)}px) rotate(${(sentido*(-50+100*t)).toFixed(1)}deg)`;
  forever(nado,[...passo(12,t=>({transform:fora(t),offset:t*q})),{transform:fora(1),offset:1}],tempo,{delay:atraso});
  // Um anel na água na saída e outro na volta.
  for(const quando of [0,J-60]){
   const de=quando/tempo+.0001,ate=(quando+1500)/tempo,w=78*s,px=x+(quando?longe*sentido:0);
   forever(piece(tela,{x:px-w/2,y:y-w*.09,w,h:w*.18,css:'border-radius:50%;border:1.2px solid #ffffffc8;box-sizing:border-box;'}),
    [{opacity:0,transform:'scale(.2)',offset:0},{opacity:0,transform:'scale(.2)',offset:de},{opacity:.9,transform:'scale(.35)',offset:de+.0001},{opacity:0,transform:'scale(1)',offset:ate},{opacity:0,transform:'scale(1)',offset:1}],tempo,{delay:atraso});
  }
 }
}

// Muralha: três monges treinam juntos no mirante, longe e pequenos (os dos lados seguem o do meio com um instante de atraso). As lanternas acesas das casinhas
// respiram, cada uma no seu tempo, e na torre da direita o panda come: mastiga, leva o bambu à boca, morde e desce. O bambu nunca sai da pata dele.
export function muralha({piece,forever},tela,{lanternas,panda:[x,y,w,h],bandeiras},kata,monge,urso,pano){
 const T=kata.reduce((n,[,ms])=>n+ms,0);
 for(const [lado,atraso] of [[-1,130],[1,210],[0,0]])folha({piece,forever},tela,{x:512.6+lado*34.4,y:136.3,w:34.8,h:41.7,art:monge},19,kata,{delay:atraso-T});
 for(const [k,[u,v]] of lanternas.entries())forever(piece(tela,{x:u-32,y:v-32,w:64,h:64,css:'border-radius:50%;background:radial-gradient(circle,#ffd65ae6 0 3%,#ff8a1cb0 10%,#ff2e0a78 20%,#ff2e0a34 30%,#ff7a2a28 38%,#ff7a2a00 62%);'}),
  [{opacity:0},{opacity:1},{opacity:0}],2600+k%4*410,{easing:'ease-in-out',delay:-k*1130});
 // As duas bandeiras do dragão, uma em cada parede e viradas uma para a outra, balançam presas nos varões, que estão pintados na cena.
 for(const [k,[bx,by,bw,bh]] of bandeiras.entries())forever(piece(piece(tela,{x:bx,y:by,w:bw,h:bh,css:k?'':'transform:scaleX(-1);'}),{x:0,y:0,w:bw,h:bh,art:pano,css:'transform-origin:50% 0;'}),[{transform:'skewX(-2.6deg) scaleY(.985)'},{transform:'skewX(.4deg)',offset:.55},{transform:'skewX(2.6deg) scaleY(.985)'}],2300,{easing:'ease-in-out',direction:'alternate',delay:-k*900});
 const mastiga=[1,2,3,4].map(k=>[k,105]),sobe=[5,6,7,8,9].map(k=>[k,60]),morde=[[10,130],[11,110],[10,130],[9,90]];
 folha({piece,forever},tela,{x,y,w,h,art:urso},13,[[0,500],...mastiga,...mastiga,...mastiga,[12,130],[0,260],...sobe,...morde,...morde,...morde,...[...sobe].reverse(),...mastiga,...mastiga,[0,200],[12,130]]);
}

// Taj Mahal: de tempos em tempos um cometa sai de trás do placar, cruza o céu da esquerda e some atrás do King.
export function cometa({piece,forever},tela,arte){
 const T=17000,VOO=2600/T,W=208,H=44,de=[40,176],ate=[330,262],rumo=Math.atan2(ate[1]-de[1],ate[0]-de[0])*180/Math.PI;      // de e ate: onde a cabeça começa e acaba
 const ceu=piece(tela,{x:52,y:150,w:288,h:170,css:'overflow:hidden;'}),onde=([x,y])=>`translate(${x-52-W*.88}px,${y-150-H/2}px) rotate(${rumo.toFixed(1)}deg)`;
 forever(piece(ceu,{x:0,y:0,w:W,h:H,art:arte,css:'transform-origin:88% 50%;'}),
  [{opacity:0,transform:onde(de),offset:0},{opacity:1,offset:VOO*.14},{opacity:1,offset:VOO*.8},{opacity:0,transform:onde(ate),offset:VOO},{opacity:0,transform:onde(ate),offset:1}],T,{delay:3200-T});
}

// Taj Mahal visto do rio (dono, 25/12). As lamparinas do muro tremem em três levas, dois barcos descem o rio e as de flores vão com a corrente, de coluna a coluna, por trás do King e da roda.
export function rioDoTaj(tools,tela,{barco,lamparina,chamas}){
 const {piece,forever}=tools,X=51,L=761;
 mar(tools,tela,{lados:[X,X+L],topo:505,fuga:484,vento:.75,fontes:{noite:[['/assets/scenes/roda-agua-taj-mahal.webp',505,911,X,L]]}});
 for(let g=0;g<3;g++)forever(piece(tela,{x:50,y:468,w:763,h:34,art:chamas,css:`background-size:300% 100%;background-position:${g*50}% 0;`}),[{opacity:1},{opacity:.2},{opacity:.85},{opacity:.35},{opacity:1}],3700,{easing:'ease-in-out',delay:-g*1230});
 const solta=([y,T,sai])=>{
  const s=.5+(y-505)/190,W=30*s,H=46*s,area=piece(tela,{x:X,y:y-H*.68,w:L,h:H+6,css:'overflow:hidden;will-change:auto;'}),vai=piece(area,{x:0,y:0,w:W,h:H});
  forever(vai,[{transform:`translateX(${-W}px)`},{transform:`translateX(${L}px)`}],T,{delay:-sai*T});
  forever(piece(vai,{x:0,y:2,w:W,h:H,art:lamparina}),[{transform:'translateY(-1.2px) rotate(-2.5deg)'},{transform:'translateY(1.4px) rotate(2.5deg)'}],1700+T/90,{easing:'ease-in-out',direction:'alternate',delay:-sai*9000});
 };
 for(const l of [[517,170000,.07],[518,170000,.91],[526,150000,.13]])solta(l);
 for(const k of [0,.5])barca(tools,tela,barco,112,48,35,.8,552,[X,X+L],(W,l)=>[[0,-W,1],[1,l,1]],76000,-76000*(k+.06));
 for(const l of [[566,130000,.02],[574,118000,.95],[588,108000,.05],[602,100000,.9]])solta(l);
}

// Cidades pintadas: Londres (dono, 27/12: "faça Londres com imagem") e Nova York (dono, 28/12: "faça Nova York assim como fez Londres"). Cada hora do dia é uma pintura de gerador de imagem, todas feitas em cima da mesma
// (arte/londres e arte/nova-york). De trás para a frente: as nuvens do sol e o que passa na frente delas, as horas, as peças de cada lugar e a chuva.
// O dia inteiro (dono, 27/12): sol manso, sol forte, uma nuvem que passa, sol dourado, pôr do sol, noite, chuva, amanhece e sol de novo. Quem abre a cena vê sol.
// Folha grande de imagem ocupa memória de vídeo mesmo transparente, e quando ela acaba o celular solta pedaços da tela e redesenha: a tela pisca (dono, 25/12). Por isso nunca há mais de duas horas em
// cena: cada uma entra por cima da anterior, que só sai depois de coberta, e o sol volta quando a última some. São [milissegundos, quanto se vê]: primeiro a pintura, depois a cor lisa que cobre o piso.
const DIA=108000,CHOVE=[72200,74200,82600,85200],LUZES=[[40500,0],[46500,1],[88000,1],[93500,0]],HORAS={
 noon:[[[8000,0],[13000,1],[18000,1],[22000,.35],[23000,.35],[27000,.9],[29000,.9],[34000,0]]],
 dusk:[[[36000,0],[42000,1],[58000,1],[58001,0]],[[36000,0],[42000,1],[52000,1],[58000,0]]],
 night:[[[52000,0],[58000,1],[72000,1],[72001,0]],[[52000,0],[58000,1],[67000,1],[72000,0]]],
 storm:[[[67000,0],[72000,1],[93000,1],[93001,0]],[[67000,0],[72000,1],[87000,1],[93000,0]]],
 dawn:[[[87000,0],[93000,1],[97500,1],[107000,0]]],
};
// No Egito não chove (dono, 29/12): a noite vai direto até o amanhecer.
const {storm:_,...SEM_CHUVA}={...HORAS,night:[[[52000,0],[58000,1],[93000,1],[93001,0]],[[52000,0],[58000,1],[87000,1],[93000,0]]]};
const passa=(forever,node,pontos)=>{forever(node,[[0,0],...pontos,[DIA,0]].map(([ms,opacity])=>({opacity,offset:ms/DIA,easing:'ease-in-out'})),DIA);return node;};
// Quanto se vê de uma hora num instante, na mesma curva da animação.
const quanto=(pontos,t)=>{let [a,x]=[0,0];for(const [b,y] of [...pontos,[DIA,0]]){if(t<=b){const k=(t-a)/(b-a||1);return x+(y-x)*k*k*(3-2*k);}[a,x]=[b,y];}return 0;};
const veste=async(nos,art)=>{const im=new Image();im.src=art;try{await im.decode();for(const node of nos){node.style.backgroundImage=`url("${art}")`;node.dataset.pronta=1;}}catch{}};
// pecas({chegam,vazia,acende}) monta o que é só daquele lugar, por cima das horas, e devolve o que só aparece com as luzes acesas, o que só aparece com elas apagadas e o que olha o relógio da cena.
function cidade(tools,tela,arte,{nuvens,frente,degrau,piso,agua:temAgua},pecas){
 const horas=arte.storm?HORAS:SEM_CHUVA,{piece,forever}=tools,vazia=pai=>piece(pai,{x:0,y:0,w:0,h:0,css:'will-change:auto;'}),chegam=[];
 const recorte=(pai,folha,[W,H],[u,v,w,h],x,y,s=1,css='')=>piece(pai,{x,y,w:w*s,h:h*s,art:folha,css:`background-size:${W*s}px ${H*s}px;background-position:${-u*s}px ${-v*s}px;${css}`});
 // O piso só muda de cor, porque cor lisa não ocupa memória de vídeo. Ele começa no terceiro aro de luz; atrás do aro o chão do lugar continua (dono, 30/12), numa folha por hora (arte/luz/chao.py), com os pés dos pilares na mesma luz.
 const cores=Object.entries(horas).map(([nome,[pintura,cor=pintura]])=>passa(forever,piece(tela,{x:0,y:1362,w:863,h:464,css:`background:${piso[nome]};`}),cor));
 // Os círculos do piso são luz (dono, 29/12). Com sol ela já está na pintura (arte/luz/aros.py); do pôr do sol ao amanhecer, a cor da hora passava por cima e apagava tudo. Esta folha é o próprio piso aceso, só até onde a luz chega: entra e sai junto com a cor.
 const aros=passa(forever,piece(tela,{x:0,y:1350,w:863,h:473}),[...horas.dusk[0].slice(0,2),...horas.dawn[0].slice(-2)]);
 const hora=nome=>{
  const [pintura]=horas[nome],qual=Object.keys(horas).indexOf(nome),chao=passa(forever,piece(tela,{x:0,y:893,w:863,h:524}),pintura),folha=passa(forever,piece(tela,{x:0,y:0,w:863,h:degrau}),pintura);
  chegam.push([[folha],arte[nome]],[[chao],arte[nome+'Chao']]);
  return {nome,pintura,nos:[cores[qual],chao,folha],pinturas:[chao,folha],de:pintura[0][0]-1500,cheia:pintura[1][0]+300,sai:pintura.at(-2)[0]-1500,ate:pintura.at(-1)[0]+300,vem:false};
 };
 const forte=hora('noon'),sol=vazia(tela);
 // Cada nuvem é uma peça pequena que atravessa o céu devagar, da esquerda para a direita. Uma faixa de céu inteira ocupava 5 MB de memória de vídeo.
 const ceu=piece(sol,{x:0,y:0,w:863,h:436,css:'overflow:hidden;will-change:auto;'});
 for(const [qual,y,s,T,sai,luz] of nuvens.voo){
  const peca=nuvens.pecas[qual],W=peca[2]*s;
  forever(recorte(ceu,arte.nuvens,nuvens.folha,peca,-W,y,s,`opacity:${luz};`),[{transform:'translateX(0)'},{transform:`translateX(${863+W}px)`}],T,{delay:-sai*T});
 }
 for(const peca of frente.pecas)recorte(sol,arte.frente,frente.folha,peca,peca[0],peca[1],1,'will-change:auto;');
 const naFrente=frente.pecas.map(peca=>passa(forever,recorte(sol,'',frente.folha,peca,peca[0],peca[1]),horas.noon[0]));
 for(const lista of [forte.nos,forte.pinturas])lista.push(...naFrente);
 chegam.push([naFrente,arte.frenteForte]);
 const resto=['dusk','night','storm','dawn'].filter(nome=>horas[nome]).map(hora),[tarde]=resto,manha=resto.at(-1);
 chegam.push([[aros],arte.aros]);
 // Água (dono, 30/12: "água sem se mexer não existe"): anda por cima das pinturas da hora, do horizonte ao terceiro aro, e por baixo de barco, janela e chuva.
 if(temAgua)mar(tools,tela,{...temAgua,
  fontes:Object.fromEntries([['sol',[[arte.sol,0,1823]]],...Object.keys(horas).map(nome=>[nome,[[arte[nome],0,degrau],[arte[nome+'Chao'],893,524]]])]),
  agora(){
   const t=agora();let de='sol',para='',m=0;
   for(const h of [forte,...resto])if(h.vem&&t>h.de&&t<h.ate){const q=quanto(h.pintura,t);if(q>.999){de=h.nome;para='';m=0;}else if(q>0){para=h.nome;m=q;}}
   return [de,para,m,arte.storm&&tarde.vem?quanto(CHOVE.map((ms,k)=>[ms,k%3?1:0]),t):0,[forte,...resto].find(h=>h.vem&&t>h.de-5000&&t<h.cheia)?.nome];
  }});
 // Peça que passa na frente do que se mexe e muda de luz com a pintura: uma folha com o desenho dela no sol manso e em cada hora, lado a lado.
 const porHora=(art,[x,y,w,h],fila,filas)=>{
  const quantas=Object.keys(horas).length+1,nos=['',...Object.keys(horas)].map((nome,k)=>{
   const node=piece(tela,{x,y,w,h,css:`background-size:${quantas*100}% ${filas*100}%;background-position:${k/(quantas-1)*100}% ${filas>1?fila/(filas-1)*100:0}%;`});
   if(!nome)return node;
   passa(forever,node,horas[nome][0]);
   const momento=nome==='noon'?forte:resto[k-2];
   momento.nos.push(node);momento.pinturas.push(node);return node;
  });
  chegam.push([nos,art]);return nos;
 };
 const {luzes=[],apagadas=[],olha}=pecas({chegam,vazia,porHora,acende:pai=>passa(forever,vazia(pai),LUZES)});
 const relogioDoDia=forte.pinturas[0].getAnimations()[0],agora=()=>(relogioDoDia.currentTime||0)%DIA,agua=arte.storm?chuva(tools,tela,agora):()=>{};
 // Uma imagem de cada vez, depois que o jogo abriu.
 const espera=setTimeout(async()=>{for(const [nos,art] of chegam){if(!nos[0].isConnected)return;await veste(nos,art);}},2400);
 const cena=()=>{
  const t=agora(),mostra=(node,sim)=>{const d=sim?'':'none';if(node.style.display!==d)node.style.display=d;},pronta=h=>h.pinturas.every(node=>node.dataset.pronta);
  // Sem a pintura carregada (internet lenta) a hora não entra nesta volta, e o dia só escurece com todas as que faltam em mãos: até lá continua sol.
  if(t<forte.de||t>forte.ate)forte.vem=pronta(forte);
  if(t<tarde.de||t>manha.ate){const vem=resto.every(pronta);for(const h of resto)h.vem=vem;}
  for(const h of [forte,...resto])for(const node of h.nos)mostra(node,h.vem&&t>h.de&&t<h.ate);
  mostra(sol,!tarde.vem||t<tarde.cheia||t>manha.sai);
  mostra(aros,tarde.vem&&t>tarde.de&&t<manha.ate);
  for(const node of luzes)mostra(node,tarde.vem&&t>LUZES[0][0]-1500&&t<LUZES[3][0]+300);
  for(const node of apagadas)mostra(node,!tarde.vem||t<LUZES[1][0]||t>LUZES[2][0]-300);
  agua(tarde.vem&&t>CHOVE[0]-200&&t<CHOVE[3]+200);
  olha?.(t,tarde.vem);
 };
 cena();
 const passo=matchMedia('(prefers-reduced-motion:reduce)').matches?0:setInterval(cena,200);
 // Que horas são na cidade: a que se vê, a que está entrando e quanto dela já se vê. É por aqui que o Rico Robot pega a luz do lugar (rico-luz.mjs).
 const diz=()=>{const t=agora();let de='sol',para='',m=0;for(const h of [forte,...resto])if(h.vem&&t>h.de&&t<h.ate){const q=quanto(h.pintura,t);if(q>.999){de=h.nome;para='';m=0;}else if(q>0){para=h.nome;m=q;}}return [de,para,m];};
 globalThis.KingRicoHora=diz;
 return ()=>{if(globalThis.KingRicoHora===diz)delete globalThis.KingRicoHora;clearInterval(passo);clearTimeout(espera);agua(false);};
}

// Londres: a roda-gigante, as luzes dela e do 30 St Mary Axe e os ponteiros do Big Ben.
const LONDRES_ARTE={nuvens:'/assets/scenes/roda-clouds.webp',frente:'/assets/scenes/roda-cover-london.webp',frenteForte:'/assets/scenes/roda-cover-london-noon.webp',roda:'/assets/scenes/roda-eye.webp',
 acesa:'/assets/scenes/roda-eye-lit.webp',neon:'/assets/scenes/roda-neon.webp',predio:'/assets/scenes/roda-gherkin.webp',
 aros:'/assets/scenes/roda-aros-london.webp',noon:'/assets/scenes/roda-london-noon.webp',dusk:'/assets/scenes/roda-london-dusk.webp',night:'/assets/scenes/roda-london-night.webp',storm:'/assets/scenes/roda-london-storm.webp',dawn:'/assets/scenes/roda-london-dawn.webp',
 noonChao:'/assets/scenes/roda-chao-london-noon.webp',duskChao:'/assets/scenes/roda-chao-london-dusk.webp',nightChao:'/assets/scenes/roda-chao-london-night.webp',stormChao:'/assets/scenes/roda-chao-london-storm.webp',dawnChao:'/assets/scenes/roda-chao-london-dawn.webp'};
export function londres(tools,tela,{roda:[rx,ry,lado,clarao,telhado],predio,relogio,...medidas}){
 const {piece,forever}=tools,arte=LONDRES_ARTE;
 return cidade(tools,tela,arte,medidas,({chegam,vazia,acende})=>{
  // O London Eye (arte/londres/roda.py) fica lá no fundo da cidade (dono, 27/12). Aro, cabos e cabines giram, uma volta por minuto, atrás dos prédios baixos; as pernas estão pintadas na cena.
  const longe=piece(tela,{x:rx-clarao/2,y:ry-clarao/2,w:clarao,h:telhado-ry+clarao/2,css:'overflow:hidden;will-change:auto;'}),gira=(pai,art,tam,volta,T)=>{
   const peca=piece(pai,{x:(clarao-tam)/2,y:(clarao-tam)/2,w:tam,h:tam,art});forever(peca,[{transform:'rotate(0deg)'},{transform:`rotate(${volta}deg)`}],T);return peca;
  };
  const deDia=gira(longe,arte.roda,lado,360,60000);
  // Com sol a roda fica apagada (dono, 25/12). Quando escurece acendem as cabines, em âmbar, o tubo de neon do aro, com as cores correndo em volta dela, e o 30 St Mary Axe.
  const aro=[acende(longe),acende(longe)],luzes=[...aro,acende(tela)];
  chegam.push([[gira(aro[0],'',clarao,360,60000)],arte.acesa],[[gira(aro[1],'',clarao,-360,22000)],arte.neon]);
  // No prédio são três folhas do mesmo desenho, uma um pouco depois da outra: a claridade sobe devagar por ele, sem nada apagar.
  const [bx,by,bw,bh]=predio;
  chegam.push([[0,1,2].map(k=>{const peca=piece(luzes[2],{x:bx,y:by,w:bw,h:bh,css:`background-size:300% 100%;background-position:${k*50}% 0;`});forever(peca,[{opacity:1},{opacity:.62},{opacity:1}],7200,{easing:'ease-in-out',delay:-k*2400});return peca;}),arte.predio]);
  ponteiros(tools,tela,relogio);
  return {luzes,apagadas:[deDia]};
 });
}
// Nova York (dono, 28/12: "Faça nova york assim como fez Londres"): o porto pintado (arte/nova-york), com os dois barquinhos que já iam e voltavam entre a coluna e a roda, onde sobra rio.
// Quando escurece acendem as janelas, a coroa do Empire State, a tocha e os barcos. `ceu` olha o relógio da cena: é ele que solta os fogos, só de noite.
const NOVA_YORK_ARTE={sol:'/assets/scenes/roda-new-york.webp',nuvens:'/assets/scenes/roda-clouds.webp',frente:'/assets/scenes/roda-cover-new-york.webp',frenteForte:'/assets/scenes/roda-cover-new-york-noon.webp',
 janelas:'/assets/scenes/roda-lights-new-york.webp',coroa:'/assets/scenes/roda-empire.webp',colunas:'/assets/scenes/roda-pillar-lit.webp',barco:'/assets/scenes/roda-boat.webp',barcoAceso:'/assets/scenes/roda-boat-lit.webp',balsa:'/assets/scenes/roda-ferry.webp',balsaAcesa:'/assets/scenes/roda-ferry-lit.webp',
 aros:'/assets/scenes/roda-aros-new-york.webp',noon:'/assets/scenes/roda-new-york-noon.webp',dusk:'/assets/scenes/roda-new-york-dusk.webp',night:'/assets/scenes/roda-new-york-night.webp',storm:'/assets/scenes/roda-new-york-storm.webp',dawn:'/assets/scenes/roda-new-york-dawn.webp',
 noonChao:'/assets/scenes/roda-chao-new-york-noon.webp',duskChao:'/assets/scenes/roda-chao-new-york-dusk.webp',nightChao:'/assets/scenes/roda-chao-new-york-night.webp',stormChao:'/assets/scenes/roda-chao-new-york-storm.webp',dawnChao:'/assets/scenes/roda-chao-new-york-dawn.webp'};
export function novaYork(tools,tela,{coroa,janelas,colunas,tocha,barco,balsa,...medidas},ceu){
 const {piece,forever}=tools,arte=NOVA_YORK_ARTE;
 return cidade(tools,tela,arte,{...medidas,agua:{topo:514,fuga:496,vento:1.1}},({chegam,acende})=>{
  const luzes=[acende(tela)],respira=(node,de,ate,tempo,atraso)=>forever(node,[{opacity:de},{opacity:ate},{opacity:de}],tempo,{easing:'ease-in-out',delay:-atraso});
  // As folhas de cada arquivo ficam lado a lado, e cada uma sobe e desce no seu tempo: há sempre janela acendendo e nada pisca.
  const folha=([x,y,w,h],k,quantas,css='')=>piece(luzes[0],{x,y,w,h,css:`background-size:${quantas*100}% 100%;background-position:${k/(quantas-1)*100}% 0;${css}`});
  const [x,y,w,h,direita]=colunas,vidros=[0,1,2].map(k=>folha(janelas,k,3)),lenta='transition:opacity 2.6s ease-in-out;',fuste=[folha([x,y,w,h],0,2,lenta),folha([direita,y,w,h],1,2,'transform:scaleX(-1);'+lenta)];
  vidros.forEach((node,k)=>respira(node,...[[.1,1,11000,0],[1,.15,14000,3000],[.2,1,17000,8000]][k]));
  // Nas colunas, as janelas que ficam acesas já estão na pintura de cada hora; estas são as que acendem e apagam, de nove em nove segundos, uma coluna de cada vez.
  // Elas vão de alto a baixo: respirando sem parar, faziam o celular redesenhar a tela inteira a cada quadro.
  let vez=-1;
  const colunasMudam=t=>{const agora=Math.floor(t/9000);if(agora===vez)return;vez=agora;fuste.forEach((node,l)=>{node.style.opacity=(agora+l>>1)%2?0:1;});};
  // A coroa do Empire State está pintada em branco dourado; de vez em quando ela passa ao azul, volta e passa ao vermelho.
  const cores=[0,1].map(k=>folha(coroa,k,2));
  cores.forEach((node,k)=>forever(node,[0,k?0:.9,0,k?.9:0,0].map(opacity=>({opacity,easing:'ease-in-out'})),26000));
  chegam.push([vidros,arte.janelas],[fuste,arte.colunas],[cores,arte.coroa]);
  const [tx,ty,raio]=tocha;
  respira(piece(luzes[0],{x:tx-raio,y:ty-raio,w:raio*2,h:raio*2,css:'background:radial-gradient(closest-side,#ffd978b8,#ffb43a52 38%,#ff9a1f00);'}),.95,.6,3400,0);
  // Os barcos de noite são os mesmos, acesos, por cima dos de dia.
  const navega=([w,h,fundo,s,y,trecho],dia,noite,rota,tempo,atraso)=>barca(tools,tela,dia,w,h,fundo,s,y,trecho,rota,tempo,atraso,(figura,reflexo,W,H)=>chegam.push([[figura,reflexo].map(node=>{
   const luz=acende(node),peca=piece(luz,{x:0,y:0,w:W,h:H});luzes.push(luz);return peca;}),noite]));
  navega(barco,arte.barco,arte.barcoAceso,W=>[[0,-W,1],[.47,195,1],[.5,205,-1],[.97,-W,-1],[1,-W,1]],36000,-7000);
  navega(balsa,arte.balsa,arte.balsaAcesa,(W,L)=>[[0,L,1],[.48,150,1],[.52,150,1],[1,L,1]],44000,-5000);
  return {luzes,olha:(t,noite)=>{colunasMudam(t);ceu(t,noite);}};
 });
}
// Paris (dono, 30/12: "Precisa fazer paris com o estilo de londres, nova york"): a mesma cena que tinha nota 10, pintada em seis horas (arte/paris).
// Na rua passam um 2CV vermelho, na pista de cá, e um ônibus antigo, na de lá: na França se anda pela direita, então quem está perto vai para a direita e quem está longe, para a esquerda.
// Quando escurece os carros acendem os faróis, o farol da ponta da Torre gira e, por alguns segundos, ela cintila, como a de verdade faz de hora em hora.
const PARIS_ARTE={nuvens:'/assets/scenes/roda-clouds.webp',frente:'/assets/scenes/roda-cover-paris.webp',frenteForte:'/assets/scenes/roda-cover-paris-noon.webp',
 bandeira:'/assets/scenes/roda-france.webp',bandeiraNoite:'/assets/scenes/roda-france-lit.webp',carros:'/assets/scenes/roda-cars.webp',carrosAcesos:'/assets/scenes/roda-cars-lit.webp',postes:'/assets/scenes/roda-lamp-hours.webp',janela:'/assets/scenes/roda-lights-paris.webp',
 aros:'/assets/scenes/roda-aros-paris.webp',noon:'/assets/scenes/roda-paris-noon.webp',dusk:'/assets/scenes/roda-paris-dusk.webp',night:'/assets/scenes/roda-paris-night.webp',storm:'/assets/scenes/roda-paris-storm.webp',dawn:'/assets/scenes/roda-paris-dawn.webp',
 noonChao:'/assets/scenes/roda-chao-paris-noon.webp',duskChao:'/assets/scenes/roda-chao-paris-dusk.webp',nightChao:'/assets/scenes/roda-chao-paris-night.webp',stormChao:'/assets/scenes/roda-chao-paris-storm.webp',dawnChao:'/assets/scenes/roda-chao-paris-dawn.webp'};
export function parisDoDia(tools,tela,{bandeira,rua,carros,postes,farol,faiscas,janelas,...medidas}){
 const {piece,forever}=tools,arte=PARIS_ARTE;
 return cidade(tools,tela,arte,medidas,({chegam,acende,porHora,vazia})=>{
  // A bandeira pende no vão do Arco; de noite é a mesma, na luz dourada que sai de lá.
  const [bx,by,bw,bh]=bandeira,balanca=(onde,art)=>folha(tools,onde,{x:bx,y:by,w:bw,h:bh,art},24,Array.from({length:24},(_,k)=>[k,96]));
  balanca(tela,arte.bandeira);
  const luzes=[acende(tela)],tira=balanca(luzes[0],'');
  chegam.push([[tira],arte.bandeiraNoite]);
  // As janelas das casas do fundo que estavam apagadas acendem e apagam sem pressa, algumas de cada vez.
  const vidros=janelas.map(([x,y,w,h])=>piece(luzes[0],{x,y,w,h,css:'will-change:auto;transition:opacity 1.8s ease-in-out;'}));
  chegam.push([vidros,arte.janela]);
  // Farol na ponta da Torre: dois fachos opostos que giram; de lado são compridos, de frente viram brilho. Ele passa por trás das folhas dos cantos.
  const ceu=piece(luzes[0],{x:0,y:0,w:863,h:150,css:'overflow:hidden;-webkit-mask:linear-gradient(90deg,#0000 120px,#000 300px,#000 650px,#0000 800px);mask:linear-gradient(90deg,#0000 120px,#000 300px,#000 650px,#0000 800px);'});
  const lampada=piece(ceu,{x:farol[0],y:farol[1],w:0,h:0}),volta=(n,f)=>passo(n,k=>({...f(k*Math.PI*2),offset:k}));
  forever(piece(lampada,{x:-620,y:-46,w:1240,h:92,css:'background:linear-gradient(90deg,#fff2b000,#fff2b038 26%,#fff6ccc8 50%,#fff2b038 74%,#fff2b000);clip-path:polygon(0 0,50% 47%,100% 0,100% 100%,50% 53%,0 100%);'}),
   volta(24,a=>({transform:`rotate(${(-5*Math.cos(a)).toFixed(2)}deg) scaleX(${Math.cos(a).toFixed(4)})`})),11000);
  forever(piece(lampada,{x:-26,y:-26,w:52,h:52,css:'border-radius:50%;background:radial-gradient(circle,#fffbe0 0 10%,#ffe9a0a0 28%,#ffe08a00 70%);'}),volta(12,a=>({transform:`scale(${(.55+.5*Math.sin(a)**2).toFixed(3)})`})),11000);
  // As faíscas da Torre: pontos brancos em quatro levas, cada uma acesa por um instante, como as de verdade. Douradas, sumiam no dourado dela. Fora da hora a folha nem existe na memória.
  const brilho=vazia(luzes[0]);brilho.style.transition='opacity 1.2s';
  luzinhas(tools,brilho,faiscas,2.1,{centro:'#fff',halo:'#ffffffc0',passo:420,quadros:[{opacity:0},{opacity:1,offset:.18},{opacity:0,offset:.44},{opacity:0}]});
  // Os carros correm por trás dos postes e das fachadas. São desenhos lado a lado numa folha só; os de noite entram por cima, com farol aceso.
  const [rx,ry,rw,rh]=rua,pista=piece(tela,{x:rx,y:ry,w:rw,h:rh,css:'overflow:hidden;will-change:auto;'}),acesos=[];
  for(const {folha:[W,H],corte:[u,v,w,h],y,lado,tempo,anda,atraso,facho:[fx,fy]} of carros){
   const veste=`background-size:${W}px ${H}px;background-position:${-u}px ${-v}px;`,carro=piece(pista,{x:0,y:y-h-ry,w,h,art:arte.carros,css:veste}),[de,ate]=lado>0?[-w-60,rw+10]:[rw+60,-w-10];
   forever(carro,[{transform:`translateX(${de}px)`,offset:0},{transform:`translateX(${ate}px)`,offset:anda},{transform:`translateX(${ate}px)`,offset:1}],tempo,{delay:-atraso});
   const luz=acende(carro);luzes.push(luz);
   piece(luz,{x:lado>0?fx:fx-72,y:fy-9,w:72,h:30,css:`will-change:auto;background:linear-gradient(${lado>0?90:270}deg,#ffeeb09c,#ffe9a000);clip-path:polygon(${lado>0?'0 20%,100% 0,100% 100%,0 40%':'100% 20%,0 0,0 100%,100% 40%'});`});
   acesos.push(piece(luz,{x:0,y:0,w,h,css:'will-change:auto;'+veste}));
  }
  chegam.push([acesos,arte.carrosAcesos]);
  postes.forEach((caixa,k)=>porHora(arte.postes,caixa,k,postes.length));
  let vez=-1;
  return {luzes,olha:(t,noite)=>{
   const cintila=noite&&t>59000&&t<66500;if(brilho.style.display!==(cintila?'':'none'))brilho.style.display=cintila?'':'none';
   const agora=Math.floor(t/3500);if(agora===vez)return;vez=agora;vidros.forEach((node,k)=>{node.style.opacity=(agora+k*5)%7<4?1:0;});
  }};
 });
}
// Egito (dono, 29/12: "refazer o egito aos moldes de londres e nova york que estão muito bons (no egito não chove)"): Gizé pintada em cinco horas (arte/egito), com a arrumação que já tinha nota 9.
// A caravana e as tochas são as de antes. De noite as pirâmides são iluminadas do chão e a luz muda de cor devagar, como no espetáculo de som e luz que existe lá.
const EGITO_ARTE={nuvens:'/assets/scenes/roda-clouds.webp',frente:'/assets/scenes/roda-cover-egypt.webp',frenteForte:'/assets/scenes/roda-cover-egypt-noon.webp',
 caravana:'/assets/scenes/roda-caravan.webp',caravanaNoite:'/assets/scenes/roda-caravan-night.webp',show:'/assets/scenes/roda-lights-egypt.webp',tacas:'/assets/scenes/roda-torch-hours.webp',
 aros:'/assets/scenes/roda-aros-egypt.webp',noon:'/assets/scenes/roda-egypt-noon.webp',dusk:'/assets/scenes/roda-egypt-dusk.webp',night:'/assets/scenes/roda-egypt-night.webp',dawn:'/assets/scenes/roda-egypt-dawn.webp',
 noonChao:'/assets/scenes/roda-chao-egypt-noon.webp',duskChao:'/assets/scenes/roda-chao-egypt-dusk.webp',nightChao:'/assets/scenes/roda-chao-egypt-night.webp',dawnChao:'/assets/scenes/roda-chao-egypt-dawn.webp'};
export function egito(tools,tela,{crista,show,tacas,fogo,ponta,estrelas,...medidas}){
 const {piece,forever,acted}=tools,arte=EGITO_ARTE,brilho=(cor,meio)=>`background:radial-gradient(closest-side,${cor} 0,${meio} 45%,#ff7a1a00);`;
 return cidade(tools,tela,arte,medidas,({chegam,acende,porHora})=>{
  const luzes=[acende(tela)],respira=(node,de,ate,tempo,atraso)=>forever(node,[{opacity:de},{opacity:ate},{opacity:de}],tempo,{easing:'ease-in-out',delay:-atraso});
  // A noite já está pintada com holofote dourado; de vez em quando ele passa ao azul, volta e passa ao esmeralda.
  // É uma peça só: ela troca de cor enquanto está apagada, porque duas do tamanho das pirâmides pesariam em dobro na memória do celular.
  const [x,y,w,h]=show,cor=piece(luzes[0],{x,y,w,h,css:'background-size:200% 100%;'}),passam=13000;
  forever(cor,[0,.9,0].map(opacity=>({opacity,easing:'ease-in-out'})),passam);
  const relogio=cor.getAnimations()[0],troca=()=>{const qual=`${Math.floor((relogio?.currentTime||0)/passam)%2*100}% 0px`;if(cor.style.backgroundPosition!==qual)cor.style.backgroundPosition=qual;};
  chegam.push([[cor],arte.show]);
  estrelas.forEach(([ex,ey,r],k)=>respira(piece(luzes[0],{x:ex-r,y:ey-r,w:2*r,h:2*r,css:'background:radial-gradient(closest-side,#fff,#cfe0ff80 30%,#cfe0ff00);'}),.15,1,2600+k*730,k*900));
  // A caravana cruza a crista da duna, de coluna a coluna. De noite os bichos são os mesmos, no escuro, e o guia leva uma lanterna.
  const duna=piece(tela,{x:52,y:290,w:759,h:200,css:'overflow:hidden;will-change:auto;'}),noite=[];
  caravana(tools,piece(duna,{x:-52,y:-290,w:0,h:0,css:'will-change:auto;'}),arte.caravana,crista,(bicho,W,H,pisa)=>{
   const luz=acende(bicho);luzes.push(luz);
   if(!noite.length)piece(luz,{x:W*.5-34,y:H*.42-34,w:68,h:68,css:brilho('#ffcf6ab0','#ff9a2a45')});
   noite.push(pisa(piece(luz,{x:0,y:0,w:W,h:H})));
  });
  chegam.push([noite,arte.caravanaNoite]);
  // As tochas: a taça e o braço passam na frente da caravana, em cada hora com a luz dela; a chama é a de sempre, e de noite clareia mais em volta.
  tacas.forEach((caixa,k)=>porHora(arte.tacas,caixa,k,tacas.length));
  fogo.forEach(([fx,fy],k)=>{
   const delay=-430*k;
   respira(piece(luzes[0],{x:fx-150,y:fy-190,w:300,h:300,css:brilho('#ffb84a70','#ff8a2a30')}),1,.72,2300,700*k);
   forever(piece(tela,{x:fx-80,y:fy-118,w:160,h:160,css:'background:radial-gradient(circle,#ffb84a8c,#ff8a2a40 40%,#ff7a1a00 70%);'}),[{opacity:.7,transform:'scale(.94)'},{opacity:1,transform:'scale(1.05)'},{opacity:.78,transform:'scale(.98)'},{opacity:.7,transform:'scale(.94)'}],1300,{delay});
   acted(piece(tela,{x:fx-28,y:fy-82,w:56,h:88,art:'/assets/scenes/life-flame.webp'}),12,Array.from({length:12},(_,q)=>[q,85]),{delay});
  });
  // De vez em quando, um brilho na ponta de ouro da pirâmide.
  forever(piece(tela,{x:ponta[0]-40,y:ponta[1]-40,w:80,h:80,css:'background:radial-gradient(circle,#fffbe0 0 7%,#ffe9a090 14%,#ffe08a00 46%),linear-gradient(#fff6cc00,#fff6cce6 50%,#fff6cc00) center/3px 100% no-repeat,linear-gradient(90deg,#fff6cc00,#fff6cce6 50%,#fff6cc00) center/100% 3px no-repeat;'}),
   [{opacity:0,transform:'scale(.3) rotate(0deg)',offset:0},{opacity:1,transform:'scale(1) rotate(28deg)',offset:.12},{opacity:0,transform:'scale(.4) rotate(60deg)',offset:.26},{opacity:0,transform:'scale(.3) rotate(0deg)',offset:1}],5600);
  return {luzes,olha:troca};
 });
}
// O Big Ben anda: doze pulos por volta, e o das horas acompanha.
function ponteiros({piece,forever},tela,[x,y,r]){
 const eixo=piece(tela,{x,y,w:0,h:0}),ponteiro=(alto,largo)=>piece(eixo,{x:-largo/2,y:-alto,w:largo,h:alto+r*.18,css:`background:#2a2148;border-radius:${largo}px;transform-origin:50% ${alto}px;`});
 const hora=ponteiro(r*.52,r*.16),minuto=ponteiro(r*.82,r*.115),pulos=[];
 piece(eixo,{x:-r*.13,y:-r*.13,w:r*.26,h:r*.26,css:'border-radius:50%;background:#2a2148;'});
 for(let k=0;k<12;k++)pulos.push({transform:`rotate(${k*30}deg)`,offset:k/12,easing:'linear'},{transform:`rotate(${k*30}deg)`,offset:(k+.72)/12,easing:'cubic-bezier(.5,0,.3,1.6)'});
 forever(minuto,[...pulos,{transform:'rotate(360deg)',offset:1}],21600,{delay:-3600});
 forever(hora,[{transform:'rotate(300deg)'},{transform:'rotate(660deg)'}],21600*12);
}

// Chuva: cada gota nasce num lugar sorteado, cai inclinada, bate no chão e recomeça noutro. Nada se repete no mesmo ponto: folha de chuva que dava a volta três vezes por segundo parecia pisca-pisca (dono, 25/12).
function chuva({piece},tela,agora){
 const W=863,H=600,FINO=.8,INCLINA=Math.tan(Math.PI/15),sorte=(a,b)=>a+Math.random()*(b-a);
 // quantas, velocidade, comprimento, largura, força, até onde caem
 const LEVAS=[[104,560,30,1.3,.34,[446,500]],[56,860,50,1.9,.5,[486,590]]];
 const tela2=document.createElement('canvas'),c=tela2.getContext('2d'),caixa=piece(tela,{x:0,y:0,w:W,h:H,css:'display:none;'});
 tela2.style.cssText='position:absolute;inset:0;width:100%;height:100%;';caixa.append(tela2);
 let raf=0,antes=0,gotas=null,pingos=[];
 const nasce=([,v,l,,,chao],y)=>{const perto=sorte(.62,1);return {x:sorte(-H*INCLINA,W),y,v:v*sorte(.9,1.1),l:l*perto,chao:sorte(...chao)};};
 function risca(agoraMs){
  raf=requestAnimationFrame(risca);
  if(agoraMs-antes<14)return;
  const dt=Math.min(.05,(agoraMs-antes)/1000),t=agora(),forca=Math.max(0,Math.min(1,(t-CHOVE[0])/(CHOVE[1]-CHOVE[0]),(CHOVE[3]-t)/(CHOVE[3]-CHOVE[2])));
  antes=agoraMs;
  c.setTransform(FINO,0,0,FINO,0,0);c.clearRect(0,0,W,H);c.strokeStyle='#eef5ff';c.lineCap='round';
  for(const [k,leva] of LEVAS.entries()){
   for(const g of gotas[k]){
    g.y+=g.v*dt;g.x+=g.v*dt*INCLINA;
    if(g.y>g.chao){if((g.x<230||g.x>640)&&g.chao>470&&pingos.length<9)pingos.push([g.x,g.chao,0]);Object.assign(g,nasce(leva,sorte(-90,-10)));}
   }
   for(const [parte,luz] of [[1,.45],[.5,.8]]){                // a ponta de baixo é a gota, a de cima some
    c.globalAlpha=leva[4]*luz*forca*1.25;c.lineWidth=leva[3];c.beginPath();
    for(const g of gotas[k]){c.moveTo(g.x-g.l*parte*INCLINA,g.y-g.l*parte);c.lineTo(g.x,g.y);}
    c.stroke();
   }
  }
  c.lineWidth=1.4;
  pingos=pingos.filter(p=>(p[2]+=dt/.42)<1);
  for(const [x,y,q] of pingos){c.globalAlpha=(1-q)*.75*forca;c.beginPath();c.ellipse(x,y,2+9*q,.7+2.8*q,0,0,7);c.stroke();}
 }
 return chove=>{
  if(chove===!!raf)return;
  caixa.style.display=chove?'':'none';
  if(chove){tela2.width=W*FINO;tela2.height=H*FINO;gotas=LEVAS.map(l=>Array.from({length:l[0]},()=>nasce(l,sorte(-90,l[5][0]))));pingos=[];antes=performance.now();raf=requestAnimationFrame(risca);}
  else{cancelAnimationFrame(raf);raf=0;tela2.width=tela2.height=0;}      // devolve a memória
 };
}
// As lâmpadas do pinheiro e dos cordões de Moscou e as do carrossel do parque piscam em levas, sem pressa. Cada leva é uma peça só, com um brilho por lâmpada; pontos é [x, y, leva].
export function luzinhas({piece,forever},tela,pontos,tam=1,{centro='#fffbe0',halo='#ffcf5cb0',passo:vez=1100,quadros=[{opacity:1},{opacity:0},{opacity:1}]}={}){
 // A bolinha que carrega as luzes fica logo acima delas: presa no canto da tela, cada folha ocupava na memória de vídeo tudo o que há entre o canto e a última luz.
 const d=2*tam,n=Math.max(...pontos.map(p=>p[2]))+1,xs=pontos.map(p=>p[0]),X=Math.round((Math.min(...xs)+Math.max(...xs))/2),Y=Math.floor(Math.min(...pontos.map(p=>p[1])))-9;
 const luz=(x,y,[borra,cresce],cor)=>`${+(x-X-tam).toFixed(1)}px ${+(y-Y-tam).toFixed(1)}px ${borra*tam}px ${cresce*tam}px ${cor}`;
 for(let k=0;k<n;k++)forever(piece(tela,{x:X,y:Y,w:d,h:d,css:`border-radius:50%;box-shadow:${pontos.filter(p=>p[2]===k).map(([x,y])=>luz(x,y,[1,.8],centro)+','+luz(x,y,[6,2.4],halo)).join()};`}),
  quadros,vez*n,{easing:'ease-in-out',delay:-k*vez});
}

// Moscou: neve mansa riscada floco a floco numa tela só. Cada um nasce num lugar sorteado, balança, pousa na praça e recomeça noutro; os de longe são menores e mais lentos.
// As duas folhas de neve da prévia cobriam a tela inteira e somavam 18 MB de memória de vídeo; em Londres, camada assim fazia a tela piscar (dono, 25/12).
export function neve({piece},tela){
 const W=863,H=880,FINO=.8,sorte=(a,b)=>a+Math.random()*(b-a);
 // quantos, velocidade, raio, força, onde pousam
 const LEVAS=[[62,[24,34],[1.2,2.1],.8,[476,505]],[40,[42,58],[2.3,3.9],.95,[540,H]]];
 const folha=document.createElement('canvas'),c=folha.getContext('2d'),floco=document.createElement('canvas'),f=floco.getContext('2d');
 folha.width=W*FINO;folha.height=H*FINO;folha.style.cssText='position:absolute;inset:0;width:100%;height:100%;';piece(tela,{x:0,y:0,w:W,h:H}).append(folha);
 floco.width=floco.height=32;const g=f.createRadialGradient(16,16,2,16,16,16);g.addColorStop(0,'#fff');g.addColorStop(.55,'#fffffff0');g.addColorStop(1,'#ffffff00');f.fillStyle=g;f.fillRect(0,0,32,32);
 const nasce=([,v,r,luz,chao],y)=>({x:sorte(-10,W+10),y,v:sorte(...v),r:sorte(...r),luz,chao:sorte(...chao),fase:sorte(0,6.3),vai:sorte(5,13)});
 const flocos=LEVAS.flatMap(l=>Array.from({length:l[0]},()=>({l,...nasce(l,sorte(-20,l[4][0]))})));
 let raf=0,antes=0;
 function desenha(dt){
  c.setTransform(FINO,0,0,FINO,0,0);c.clearRect(0,0,W,H);
  for(const p of flocos){
   p.y+=p.v*dt;if(p.y>p.chao)Object.assign(p,nasce(p.l,-8));
   const d=p.r*2.6;c.globalAlpha=p.luz*Math.min(1,(p.chao-p.y)/22);c.drawImage(floco,p.x+Math.sin(p.y/46+p.fase)*p.vai-d/2,p.y-d/2,d,d);
  }
 }
 desenha(0);
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return ()=>{};
 const passo=t=>{raf=requestAnimationFrame(passo);if(t-antes<14)return;desenha(Math.min(.05,(t-antes)/1000));antes=t;};
 raf=requestAnimationFrame(passo);
 return ()=>{cancelAnimationFrame(raf);folha.width=folha.height=0;};      // devolve a memória
}
// As cúpulas da catedral giram no próprio eixo, como exaustor eólico no vento (dono, 25/12): as da esquerda para um lado, as da direita para o outro, cada uma no seu passo. A torre embaixo fica parada.
// Tudo sai numa tela pequena, do tamanho da faixa das cúpulas, na mesma medida da pintura. O desenho de cada uma se repete várias vezes por volta, então poucos quadros dão a volta inteira.
export function cupulas({piece},tela,lista,arte){
 if(matchMedia('(prefers-reduced-motion:reduce)').matches)return ()=>{};      // a pintura já tem as cúpulas paradas
 const VOLTA={ouro:3600,vermelha:4800,azul:5100,verde:4300,laranja:4600,turquesa:4200,rosa:4500},RAJADA=9000;      // milissegundos por volta, e de uma rajada de vento à outra
 const X=Math.min(...lista.map(c=>c[1])),Y=Math.min(...lista.map(c=>c[2])),W=Math.max(...lista.map(c=>c[1]+c[3]))-X,H=Math.max(...lista.map(c=>c[2]+c[4]))-Y;
 const folha=document.createElement('canvas'),c=folha.getContext('2d');
 folha.width=W;folha.height=H;folha.style.cssText='position:absolute;inset:0;width:100%;height:100%;';piece(tela,{x:X,y:Y,w:W,h:H}).append(folha);
 let raf=0,fim=false,antes='',ultimo=0;
 Promise.all(lista.map(async([nome,x,y,w,h,n,parte])=>{const im=new Image();im.src=arte[nome];await im.decode();return {im,x:x-X,y:y-Y,w,h,n,T:VOLTA[nome]*parte};})).then(todas=>{
  let t0=0;
  const passo=t=>{
   raf=requestAnimationFrame(passo);t0||=t;
   if(t-ultimo<30)return;                                     // 30 vezes por segundo bastam
   ultimo=t;
   const volta=(t-t0)/RAJADA*2*Math.PI,vento=t-t0+.45*RAJADA/(2*Math.PI)*Math.sin(volta);      // o vento aperta e afrouxa: de meia velocidade a uma e meia, sem nunca parar
   const quadros=todas.map(({n,T})=>Math.floor(vento/T*n)%n),agora=quadros.join();
   if(agora===antes)return;
   antes=agora;c.clearRect(0,0,W,H);
   for(const [k,{im,x,y,w,h}] of todas.entries())c.drawImage(im,quadros[k]*w,0,w,h,x,y,w,h);
  };
  if(!fim)raf=requestAnimationFrame(passo);
 }).catch(()=>{});                                            // sem as folhas (internet ruim) as cúpulas ficam paradas, como na pintura
 return ()=>{fim=true;cancelAnimationFrame(raf);folha.width=folha.height=0;};
}
// O relógio da torre Spasskaya anda no passo do Big Ben: a volta dos minutos leva 21,6 s, e o ponteiro das horas acompanha. Começa às 13 h, que é a hora de Moscou quando em Londres são 10.
export function relogio({piece,forever},tela,[x,y]){
 const eixo=piece(tela,{x,y,w:0,h:0}),ponteiro=(alto,largo)=>piece(eixo,{x:-largo/2,y:-alto,w:largo,h:alto+2.4,css:`background:#ffe7a8;border-radius:${largo}px;transform-origin:50% ${alto}px;`});
 const hora=ponteiro(7.8,3),minuto=ponteiro(12,2.3);
 piece(eixo,{x:-2.2,y:-2.2,w:4.4,h:4.4,css:'border-radius:50%;background:#ffe7a8;'});
 forever(minuto,[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],21600);
 forever(hora,[{transform:'rotate(30deg)'},{transform:'rotate(390deg)'}],21600*12);
}
// As estrelas de rubi das duas torres do Kremlin brilham devagar, uma de cada vez.
export function estrelas({piece,forever},tela){
 for(const [k,[x,y,d]] of [[761,201,58],[101,225,52]].entries())forever(piece(tela,{x:x-d/2,y:y-d/2,w:d,h:d,css:'border-radius:50%;background:radial-gradient(circle,#ffd0d6b0 0,#ff3a5670 26%,#ff3a5600 68%);'}),[{opacity:.15},{opacity:.95},{opacity:.15}],4600,{easing:'ease-in-out',delay:-k*2300});
}

// Daqui para baixo, os seis lugares que só o teste tem: Rio, Mediterrâneo, Dubai, Sydney, Lua e Espaço.
// Bando que segue uma rota [[x,y]…], cada ave com o seu atraso (em pixels), desvio, tamanho e compasso; q é a parte da volta em que elas estão na tela.
function revoada({piece,forever},tela,arte,[fw,fh,n],rota,turma,T,q,comeca){
 const longe=rota.slice(1).map(([x,y],i)=>Math.hypot(x-rota[i][0],y-rota[i][1])),total=longe.reduce((a,b)=>a+b),anda=T*q/total;
 for(const [k,[atras,dy,s,bate]] of turma.entries()){
  const W=fw*s,H=fh*s,ave=piece(tela,{x:0,y:0,w:W,h:H});let foi=0;
  const pontos=rota.map(([x,y],i)=>{foi+=i?longe[i-1]:0;return {transform:`translate(${(x-W/2).toFixed(1)}px,${(y+dy-H/2).toFixed(1)}px)`,offset:foi/total*q};});
  forever(ave,[...pontos,{...pontos.at(-1),offset:1}],T,{delay:atras*anda-comeca-T});
  // Bate as asas umas vezes e plana de asa aberta.
  folha({piece,forever},ave,{x:0,y:0,w:W,h:H,art:arte},n,[...Array.from({length:n*2},(_,i)=>[i%n,bate]),[0,bate],[1,bate],[2,900+k*170],[1,bate],[0,bate]],{delay:-k*690});
 }
}

// Rio: dois bondinhos viajam ao mesmo tempo entre as estações do Morro da Urca e do Pão de Açúcar, um subindo e o outro descendo, como os de verdade; o bonde amarelo
// corre em cima dos Arcos, da coluna até sumir atrás do King; na praia a espuma vai e vem e a bandeira tremula; de vez em quando uma asa-delta passa na frente do Corcovado.
function rio(tools,tela,{cabo:[[x0,y0],[x1,y1]],trilho:[[a,b],[c,d]],mastro:[u,v],espuma:[ex,ey,ew,eh]}){
 const {piece,forever}=tools,suave=t=>t*t*(3-2*t),T=21000,viagem=.42;
 tira(tools,tela,'rio');
 for(const [atras,W] of [[1,29],[0,34]]){
  const H=W*95/110,no=t=>`translate(${(x0+(x1-x0)*t).toFixed(2)}px,${(y0+(y1-y0)*t+9*t*(1-t)-7.5*atras).toFixed(2)}px)`,lugar=t=>no(.06+.86*suave(t)),cabine=piece(tela,{x:0,y:0,w:0,h:0});
  forever(cabine,[...passo(16,t=>({transform:lugar(t),offset:viagem*t})),...passo(16,t=>({transform:lugar(1-t),offset:.5+viagem*t})),{transform:lugar(0),offset:1}],T,{delay:-T*(.17+.5*atras)});
  forever(piece(cabine,{x:-W/2,y:-1.4,w:W,h:H,art:'/assets/scenes/roda-cablecar.webp',css:'transform-origin:50% 5%;'}),[{transform:'rotate(-2.4deg)'},{transform:'rotate(2.4deg)'}],1900,{easing:'ease-in-out',direction:'alternate',delay:-700*atras});
 }
 // O bonde corre dentro de uma faixa que vai da coluna até atrás do King e acaba na mureta dos Arcos: ela esconde o pé das rodas.
 const L=c-a,h=40,w=62,alto=w*100/220,faixa=piece(tela,{x:a,y:b-h+1.6,w:L,h,css:`overflow:hidden;transform-origin:0 100%;transform:rotate(${(Math.atan((d-b)/L)*180/Math.PI).toFixed(3)}deg);`});
 const trem=piece(faixa,{x:0,y:h-alto*.955,w,h:alto}),em=k=>`translateX(${k}px)`;
 forever(trem,[{transform:em(-w-4),offset:0},{transform:em(L+4),offset:.42},{transform:em(L+4),offset:.5},{transform:em(-w-4),offset:.92},{transform:em(-w-4),offset:1}],23600,{delay:-2600});
 forever(piece(trem,{x:0,y:0,w,h:alto,art:'/assets/scenes/roda-tram.webp'}),[{transform:'translateY(0)'},{transform:'translateY(-.7px)'},{transform:'translateY(0)'}],760);
 folha(tools,tela,{x:u,y:v,w:39.6,h:28.6,art:'/assets/scenes/roda-flag-brazil.webp'},12,Array.from({length:12},(_,i)=>[i,96]));
 // A onda chega depressa na areia e volta devagar.
 forever(piece(tela,{x:ex,y:ey,w:ew,h:eh,art:'/assets/scenes/roda-foam.webp'}),[{transform:'translateY(-2px)',easing:'ease-out'},{transform:'translateY(5.5px)',offset:.38,easing:'ease-in-out'},{transform:'translateY(-2px)'}],5600);
 // A asa-delta sai de trás do King e some atrás da coluna da direita.
 const ceu=piece(tela,{x:430,y:190,w:377,h:170,css:'overflow:hidden;'}),asa=piece(ceu,{x:0,y:0,w:36,h:20.6}),voo=[[0,66],[92,76],[176,70],[262,90],[330,84],[380,96]];
 forever(asa,[...voo.map(([x,y],i)=>({transform:`translate(${x}px,${y}px) rotate(${[2,5,-4,6,-3,4][i]}deg)`,offset:i/5*.42,easing:'ease-in-out'})),{transform:'translate(380px,96px) rotate(4deg)',offset:1}],26000,{delay:-24500});
 piece(asa,{x:0,y:0,w:36,h:20.6,art:'/assets/scenes/roda-glider.webp'});
}

// Mediterrâneo: a bandeira da Itália no alto do Coliseu e a da Grécia ao lado do Partenon, um veleiro de cada lado na água do cais e um bando de gaivotas de um lado ao outro.
function mediterraneo(tools,tela,{italia:[a,b],grecia:[c,d]}){
 mar(tools,tela,{lados:[51,812],topo:491,fuga:470,fontes:{sol:[['/assets/scenes/roda-agua-mediterranean.webp',491,925,51,761]]}});
 for(const [k,[x,y,art]] of [[a,b,'/assets/scenes/roda-flag-italy.webp'],[c,d,'/assets/scenes/roda-flag-greece.webp']].entries())folha(tools,tela,{x,y,w:39.6,h:28.6,art},12,Array.from({length:12},(_,i)=>[i,96]),{delay:-k*430});
 const vela='/assets/scenes/roda-sail.webp';
 barca(tools,tela,vela,84,90,83,.8,541,[52,420],W=>[[0,-W,1],[.44,190,1],[.5,190,-1],[.94,-W,-1],[1,-W,1]],41000,-9000);
 barca(tools,tela,vela,84,90,83,.72,529,[440,811],(W,L)=>[[0,L,-1],[.44,130,-1],[.5,130,1],[.94,L,1],[1,L,-1]],47000,-9500);
 revoada(tools,tela,'/assets/scenes/roda-gull.webp',[80,68,12],[[34,236],[150,200],[280,186],[430,168],[560,142],[680,118],[800,80],[900,48]],[[0,0,.42,70],[46,-15,.36,76],[70,13,.38,73]],27000,.66,8200);
}

// Dubai: holofotes varrem o céu e fogos estouram atrás dos prédios; uma onda de luz sobe o Burj Khalifa e no fim ele pisca inteiro; o hotel em vela muda de cor, como o de verdade;
// as fontes do lago dançam em fila; e as lâmpadas do hotel do arco e das colunas correm, como letreiro de cassino.
function dubai({piece,forever,coberta},tela,{torre:[x,y,w,h],vela,jatos,lago,colunas}){
 for(const [k,[u,v,s,de,ate,ms]] of [[118,372,.92,-26,6,9400],[238,392,.95,-6,30,11200],[556,410,1,-34,-6,10300],[748,404,.9,4,30,12600]].entries())
  forever(piece(tela,{x:u-45*s,y:v-420*s,w:90*s,h:420*s,art:'/assets/scenes/roda-beam.webp',css:'transform-origin:50% 100%;'}),[{transform:`rotate(${de}deg)`},{transform:`rotate(${ate}deg)`}],ms,{easing:'ease-in-out',direction:'alternate',delay:-k*3100});
 fogos({piece,forever},tela,15000,[[92,0,[[500,84,900]]],[58,2,[[744,196,1900]]],[62,1,[[438,46,2700]]],[76,2,[[552,132,4300]]],[56,0,[[240,184,5000]]],[50,1,[[742,190,6300]]]]);
 coberta(tela,'dubai','/assets/scenes/roda-cover-dubai.webp');
 mar({piece},tela,{lados:[63,800],topo:509,fuga:488,vento:.8,crista:1.2,fontes:{noite:[['/assets/scenes/roda-dubai.webp',0,1823]]}});
 // A onda: uma janela sobe pelo prédio e o prédio aceso, dentro dela, desce o mesmo tanto, por isso fica parado no lugar.
 const faixa=170,onda=9000,anda=[{offset:0,k:0},{offset:.34,k:1},{offset:1,k:1}],desce=k=>h-(h+faixa)*k,art='/assets/scenes/roda-tower.webp';
 const janela=piece(tela,{x,y,w,h:faixa,css:'overflow:hidden;-webkit-mask:linear-gradient(#0000,#000 45%,#000 62%,#0000);mask:linear-gradient(#0000,#000 45%,#000 62%,#0000);'});
 forever(janela,anda.map(({offset,k})=>({offset,transform:`translateY(${desce(k)}px)`})),onda);
 forever(piece(janela,{x:0,y:0,w,h,art}),anda.map(({offset,k})=>({offset,transform:`translateY(${-desce(k)}px)`})),onda);
 forever(piece(tela,{x,y,w,h,art}),[[0,0],[.36,0],[.42,1],[.5,.25],[.58,1],[.66,.25],[.74,1],[.9,0],[1,0]].map(([offset,opacity])=>({offset,opacity})),onda);
 // O vidro da vela passa de azul a rosa, a turquesa e volta.
 {const [x,y,w,h]=vela;for(const cor of [0,1])forever(piece(tela,{x,y,w,h,art:'/assets/scenes/roda-glass.webp',css:`background-size:200% 100%;background-position:${cor*100}% 0;`}),
  [[0,0],[.16+.36*cor,0],[.26+.36*cor,1],[.46+.36*cor,1],[.56+.36*cor,0],[1,0]].map(([offset,opacity])=>({offset,opacity})),16000);}
 // Fontes do lago: jatos finos em fila. A onda corre de uma ponta à outra da tela, por trás da roda; depois todos baixam, sobem juntos e se alternam. Turquesa na frente do hotel de ouro, ouro na frente da vela azul.
 const tempos=48,passa=(u,x,n)=>u<.5?.62+.36*Math.sin(2*Math.PI*(8*u-x/130)):u<.58?.3:u<.67?1.04:u<.87?(n%2===(u<.77?0:1)?.98:.45):.62;
 for(const [lado,xs] of jatos.entries())for(const [n,u] of xs.entries()){
  const cru=Array.from({length:tempos},(_,k)=>passa(k/tempos,u,n)),alto=k=>[1,3,4,3,1].reduce((s,p,d)=>s+p*cru[(k+d-2+tempos)%tempos],0)/12;
  forever(piece(tela,{x:u-13.5,y:lago-92,w:27,h:95,art:'/assets/scenes/roda-fountain.webp',css:`background-size:200% 100%;background-position:${lado?0:100}% 0;transform-origin:50% 97%;`}),
   Array.from({length:tempos+1},(_,k)=>({offset:k/tempos,transform:`scale(${(.78+.22*alto(k%tempos)).toFixed(3)},${alto(k%tempos).toFixed(3)})`})),12000);
 }
 // Letreiro: em cada fila, uma lâmpada de cada três está no auge, e o auge anda. As lâmpadas vêm prontas em imagem (arte/letreiro.py), em recortes justos: desenhadas uma a uma, travavam a abertura.
 const pisca=(node,g,k)=>forever(node,[{opacity:1,offset:0},{opacity:.05,offset:.36},{opacity:.05,offset:.64},{opacity:1,offset:1}],k?1500:1900,{delay:g*(k?500:633)-2000});
 // Da altura da roda para baixo a coluna fica acesa e parada: quase nada dela aparece ali.
 const leva=(g,w,h,art)=>({w,h,art,css:`background-size:300% 100%;background-position:${g*50}% 0;`});
 for(let g=0;g<3;g++){
  for(const lado of [0,1]){
   const coluna=piece(tela,{x:0,y:0,w:863,h:0,css:lado?'transform:scaleX(-1);will-change:auto;':'will-change:auto;'}),reta=colunas[0].filter(p=>p[1]>200&&p[1]<700&&p[2]===g),[u,v]=reta.at(-1);
   pisca(piece(coluna,{x:u-10,y:v-9.5,w:20,h:57*reta.length,art:'/assets/scenes/roda-bulb.webp',css:'background-size:20px 57px;background-repeat:repeat-y;'}),g,1);
   pisca(piece(coluna,{x:32,y:0,...leva(g,136,212,'/assets/scenes/roda-bulbs-arch.webp')}),g,1);
  }
  pisca(piece(tela,{x:56,y:256,...leva(g,288,216,'/assets/scenes/roda-bulbs-hotel.webp')}),g,0);
 }
}

// Sydney: três cangurus atravessam a margem pulando, da coluna esquerda até a direita, por trás da mãe, da roda e da placa, e depois dois voltam; a mãe, parada mais perto,
// mexe a orelha, vira o rosto para quem joga e pisca, e o filhote espia da bolsa. Na baía passam um veleiro e a balsa verde, que cruza a tela inteira, e as gaivotas cruzam o céu.
const PULO=[18,.36,28.5];                                               // quadros da folha, parte do pulo com o pé no chão e quanto ele recua nela: é o que casa passo e chão
function sydney(tools,tela,{mae:[x,y,w,h],placa:[px,py,pw,ph],remendo:[a,b,c,d]}){
 const {piece,forever}=tools,[n,apoio,recua]=PULO,T=19200,[X0,X1]=[48,815],L=X1-X0;
 // A mãe está pintada no fundo. Com a cena viva, o chão e a água cobrem a pintura, e quem aparece é a que se mexe.
 piece(tela,{x:a,y:b,w:c-a,h:d-b,art:'/assets/scenes/roda-roo-patch.webp'});
 tira(tools,tela,'sydney');
 barca(tools,tela,'/assets/scenes/roda-sail.webp',84,90,83,.36,421,[X0,430],W=>[[0,-W,1],[.9,350,1],[1,350,1]],52000,-21000);
 barca(tools,tela,'/assets/scenes/roda-greenferry.webp',124,68,64,1.2,456,[X0,X1],(W,L)=>[[0,L,1],[.46,-W,1],[.5,-W,1],[.96,L,1],[1,L,1]],62000,-3000);
 const pista=piece(tela,{x:X0,y:360,w:L,h:190,css:'overflow:hidden;'});
 // [tamanho, duração do pulo, linha do chão, em que pulo sai, em que pulo volta (0: não volta)]: três vão e dois voltam. T é múltiplo da duração do pulo, para o pé casar com o chão também na volta.
 for(const [s,ms,chao,sai,volta] of [[1.2,600,506,3,18],[.85,480,508,6,24],[1.35,640,511,1,0]]){
  const W=96*s,H=80*s,salto=recua/apoio*s,voltas=Math.ceil((L+W)/salto),em=(k,lado)=>({transform:`translate(${(k*voltas*salto-W).toFixed(2)}px,${(chao-360-78*s).toFixed(2)}px) scaleX(${lado})`}),
   pulos=`steps(${voltas*n},end)`,para='steps(1,end)',q=k=>k*ms/T;
  const bicho=piece(pista,{x:0,y:0,w:W,h:H});
  // Anda aos passinhos, um por quadro: o pé que está no chão não escorrega.
  forever(bicho,[{...em(0,1),offset:0,easing:para},{...em(0,1),offset:q(sai),easing:pulos},{...em(1,1),offset:q(sai+voltas),easing:para},...volta?[{...em(1,-1),offset:q(volta),easing:pulos},{...em(0,-1),offset:q(volta+voltas),easing:para}]:[],{...em(0,1),offset:1}],T);
  // A sombra fica no chão e encolhe enquanto ele está no ar.
  forever(piece(bicho,{x:W*.3,y:74.5*s,w:W*.5,h:7*s,css:'border-radius:50%;background:radial-gradient(closest-side,#7a2f1ab0,#7a2f1a00);'}),[{transform:'scale(1)',opacity:1,offset:0},{transform:'scale(1)',opacity:1,offset:apoio},{transform:'scale(.6)',opacity:.45,offset:(1+apoio)/2},{transform:'scale(1)',opacity:1,offset:1}],ms);
  folha(tools,bicho,{x:0,y:0,w:W,h:H,art:'/assets/scenes/roda-roo-hop.webp'},n,Array.from({length:n},(_,k)=>[k,ms/n]));
 }
 piece(tela,{x:px,y:py,w:pw,h:ph,art:'/assets/scenes/roda-roo-sign.webp'});      // a placa e a mãe ficam na frente de quem passa
 const orelha=(k,j)=>[[k,70],[j,130],[k,70]];
 folha(tools,tela,{x,y,w,h,art:'/assets/scenes/roda-roo-mum.webp'},11,[[0,1400],[1,90],[2,1500],...orelha(3,4),[2,800],[7,110],[8,1200],[9,130],[8,230],[9,130],[8,1200],[7,110],[2,900],[1,100],[0,1400],[10,130],[0,900],...orelha(5,6),[0,220],...orelha(5,6),[0,1100]]);
 const ceu=piece(tela,{x:X0,y:0,w:L,h:360,css:'overflow:hidden;'});
 revoada(tools,ceu,'/assets/scenes/roda-gull.webp',[80,68,12],[[-60,214],[102,226],[242,214],[382,180],[522,158],[652,150],[752,112],[852,70]],[[0,0,.4,72],[52,16,.35,78]],29000,.62,9800);
}

// Lua: a Terra gira devagar, o jipe sai de trás de uma coluna, some atrás da outra e volta pela mesma trilha, e o astronauta pula duas vezes batendo continência para a bandeira, como na Apollo 16.
const SOBE='cubic-bezier(.333,.667,.667,1)',DESCE='cubic-bezier(.333,0,.667,.333)';      // a parábola exata de quem pula sem ar
function lua(tools,tela,{globo:[gx,gy,r],volta,meridiano,jipe:[chao,k],farol:[fx,fy],pulador:[px,py,pk]}){
 const {piece,forever}=tools,[X0,X1]=[57,806],L=X1-X0,D=2*r;
 const disco=piece(tela,{x:gx-r,y:gy-r,w:D,h:D,css:'overflow:hidden;border-radius:50%;isolation:isolate;'}),GIRO=72000,comeca=1-((meridiano+180)/360*volta-r)/volta;
 forever(piece(disco,{x:0,y:0,w:volta+D,h:D,art:'/assets/scenes/roda-earth.webp'}),[{transform:`translateX(${-volta}px)`},{transform:'translateX(0px)'}],GIRO,{delay:-comeca*GIRO});
 piece(disco,{x:0,y:0,w:D,h:D,art:'/assets/scenes/roda-earth-shade.webp',css:'will-change:auto;'});
 // A luz do módulo: acende, apaga e espera.
 forever(piece(tela,{x:fx-11,y:fy-11,w:22,h:22,css:'will-change:opacity;border-radius:50%;background:radial-gradient(closest-side,#fff 0 14%,#ff5a3c 26%,#ff3a2a66 46%,#ff3a2a00);'}),[{opacity:0,offset:0},{opacity:1,offset:.06},{opacity:1,offset:.2},{opacity:0,offset:.3},{opacity:0,offset:1}],2200);
 // O jipe: 4,2 m de recorte, rodas a 1 e 3,3 m da beira. Cada volta da roda anda o tanto certo de chão.
 const W=4.2*k,H=2.9*k,pista=piece(tela,{x:X0,y:chao-H-6,w:L,h:H+16,css:'overflow:hidden;'}),T=46000,anda=.4,passo=(L+W+60)/(anda*T),uma=Math.PI*2*.43*k/passo;
 const x=(q,lado,offset)=>({transform:`translateX(${q}px) scaleX(${lado})`,offset,easing:offset===anda||offset===.5+anda?'steps(1,end)':'linear'});
 const carro=piece(pista,{x:0,y:6,w:W,h:H});
 forever(carro,[x(-W-30,1,0),x(L+30,1,anda),x(L+30,-1,.5),x(-W-30,-1,.5+anda),x(-W-30,1,1)],T,{delay:-1500});
 piece(carro,{x:W*.04,y:H-5,w:W*.9,h:9,css:'will-change:auto;border-radius:50%;background:radial-gradient(closest-side,#433c86b8,#433c8600);'});
 folha(tools,carro,{x:k*.86-46,y:H-28,w:52,h:30,art:'/assets/scenes/roda-moondust.webp'},8,Array.from({length:8},(_,q)=>[q,95]));
 const salta=piece(carro,{x:0,y:0,w:W,h:H});
 forever(salta,[{transform:'translateY(.6px) rotate(-.7deg)'},{transform:'translateY(-1.8px) rotate(.8deg)'}],820,{easing:'ease-in-out',direction:'alternate'});
 for(const m of [1,3.3])forever(piece(carro,{x:(m-.45)*k,y:H-.88*k,w:.9*k,h:.9*k,art:'/assets/scenes/roda-rover-wheel.webp'}),[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],uma);
 piece(salta,{x:0,y:0,w:W,h:H,art:'/assets/scenes/roda-rover.webp',css:'will-change:auto;'});
 // O astronauta: a sombra fica no chão e encolhe enquanto ele está no ar.
 const w=1.84*pk,h=2.3*pk,alto=.8*pk,pulo=1500,P=14000,em=[600,600+pulo*1.12];
 const onde=(par,ar)=>[{...par,offset:0},...em.flatMap(t=>[{...par,offset:t/P,easing:SOBE},{...ar,offset:(t+pulo/2)/P,easing:DESCE},{...par,offset:(t+pulo)/P}]),{...par,offset:1}];
 forever(piece(tela,{x:px-13,y:py-4,w:30,h:7,css:'border-radius:50%;background:radial-gradient(closest-side,#433c86c8,#433c8600);'}),onde({transform:'scale(1)',opacity:1},{transform:'scale(.62)',opacity:.5}),P);
 forever(piece(tela,{x:px-1.02*pk,y:py-h,w,h,art:'/assets/scenes/roda-astronaut.webp'}),onde({transform:'translateY(0px)'},{transform:`translateY(${-alto}px)`}),P);
}

// Espaço: o foguete liga, sobe, some no alto da tela e volta a pousar na mesma base, como os de hoje; Titã cruza na frente dos anéis de Saturno; o Sol bate de vez em quando
// nos painéis da estação e a luz sobe pelos tubos das colunas.
function espaco(tools,tela,{base:[bx,by],altura,vaga:[vx0,vy0,vx1,vy1],estacao:[ex,ey,ew],saturno:{centro:[sx,sy],r,torto}}){
 const {piece,forever}=tools,[X0,X1]=[57,806],k=altura/10,T=30000,DEMORA={delay:-7200};
 const LIGA=11500,SOBE_=12700,FORA=15900,DESCE_=20600,POUSA=24400,APAGA=24800,q=(t,par,easing='linear')=>({...par,offset:t/T,easing});
 // O foguete pintado some embaixo do pedaço de céu e base sem ele; o que voa entra no mesmo lugar.
 piece(tela,{x:vx0,y:vy0,w:vx1-vx0,h:vy1-vy0,art:'/assets/scenes/roda-rocket-patch.webp',css:'will-change:auto;'});
 // Titã cruza de coluna a coluna na frente dos anéis, bem acima do bico do foguete, e volta por trás do planeta, sem aparecer.
 const a=r*2.06,g=torto*Math.PI/180,N=48,CRUZA=.62,ceu=piece(tela,{x:X0,y:sy-150,w:X1-X0,h:300,css:'overflow:hidden;will-change:auto;'});
 forever(piece(ceu,{x:-12,y:-12,w:24,h:24,art:'/assets/scenes/roda-titan.webp'}),[...Array.from({length:N+1},(_,i)=>{
  const f=Math.PI*(1-i/N),X=a*Math.cos(f),Y=a*Math.sin(f)*.1;
  return {transform:`translate(${(sx+X*Math.cos(g)-Y*Math.sin(g)-X0).toFixed(1)}px,${(X*Math.sin(g)+Y*Math.cos(g)+150).toFixed(1)}px)`,offset:i/N*CRUZA,...(i===N&&{easing:'steps(1,end)'})};
 }),{transform:'translate(-60px,60px)',offset:1}],54000,{delay:-9000});
 forever(piece(tela,{x:ex-ew/2,y:ey-ew*39/116,w:ew,h:ew*78/116,art:'/assets/scenes/roda-station-glint.webp',css:'will-change:opacity;'}),[{opacity:0,offset:0},{opacity:.9,offset:.06},{opacity:0,offset:.16},{opacity:0,offset:1}],9000,{easing:'ease-in-out',delay:-6500});
 for(const x of [24.5,863-36.5]){
  const tubo=piece(tela,{x,y:0,w:12,h:1280,css:'overflow:hidden;will-change:auto;'});
  forever(piece(tubo,{x:0,y:0,w:12,h:170,css:'background:linear-gradient(#ffffff00,#ffffffe6 22%,#ffffff66 50%,#ffffff00);'}),[{transform:'translateY(1286px)'},{transform:'translateY(-180px)'}],6600);
 }
 const pisca=piece(tela,{x:bx-84,y:by-24,w:168,h:48,css:'will-change:opacity;'});
 forever(pisca,[q(0,{opacity:0},'steps(1,end)'),q(LIGA-1800,{opacity:1},'steps(1,end)'),q(SOBE_+1500,{opacity:0},'steps(1,end)'),q(DESCE_,{opacity:1},'steps(1,end)'),q(APAGA,{opacity:0},'steps(1,end)'),q(T,{opacity:0})],T,DEMORA);
 forever(piece(pisca,{x:0,y:0,w:168,h:48,art:'/assets/scenes/roda-pad-lights.webp',css:'will-change:opacity;'}),[{opacity:.1},{opacity:1}],380,{easing:'ease-in-out',direction:'alternate'});
 // A sombra dele na base: encolhe e clareia enquanto sobe.
 const voa=(x0,x1,topo)=>[q(0,x0),q(SOBE_,x0,DESCE),q(FORA,x1,'steps(1,end)'),q(DESCE_,topo??x1,SOBE),q(POUSA,x0),q(T,x0)];
 forever(piece(tela,{x:bx-58,y:by-8,w:116,h:18,css:'border-radius:50%;background:radial-gradient(closest-side,#120a50c8,#120a5000);'}),voa({transform:'scale(1)',opacity:1},{transform:'scale(.3)',opacity:0}),T,DEMORA);
 const vapor=piece(tela,{x:X0,y:by-130,w:X1-X0,h:150,css:'overflow:hidden;will-change:auto;'}),bafo=(t,l)=>[q(t,{opacity:0,transform:`translateX(0px) scale(${l*.25},.25)`},'cubic-bezier(.2,.7,.4,1)'),q(t+600,{opacity:.96,transform:`translateX(${l*30}px) scale(${l*.8},.8)`}),q(t+1500,{opacity:.8,transform:`translateX(${l*48}px) scale(${l*1.05},1.05)`}),q(t+2300,{opacity:0,transform:`translateX(${l*62}px) scale(${l*1.3},1.3)`})];
 for(const l of [-1,1])forever(piece(vapor,{x:bx-X0-60,y:78,w:120,h:60,art:'/assets/scenes/roda-rocket-smoke.webp',css:'transform-origin:50% 90%;'}),[q(0,{opacity:0}),...bafo(LIGA,l),...bafo(POUSA-700,l),q(T,{opacity:0})],T,DEMORA);
 const nave=piece(tela,{x:bx-3.7*k,y:by+1-10.3*k,w:7.4*k,h:10.4*k}),longe=-(by+140);
 forever(nave,voa({transform:'translateY(0px)'},{transform:`translateY(${longe}px)`}),T,DEMORA);
 const fogo=piece(nave,{x:3.7*k-20,y:9.5*k,w:40,h:94,css:'transform-origin:50% 0;'}),chama=(x,y,o=1)=>({transform:`scale(${x},${y})`,opacity:o});
 forever(fogo,[q(0,chama(.5,0,0)),q(LIGA,chama(.5,0,0)),q(LIGA+250,chama(.9,.2)),q(SOBE_,chama(1,.3)),q(SOBE_+1100,chama(1,1)),q(FORA,chama(1,1)),q(DESCE_,chama(1,1)),q(POUSA-900,chama(1,.8)),q(POUSA,chama(.9,.22)),q(APAGA,chama(.5,0,0)),q(T,chama(.5,0,0))],T,DEMORA);
 forever(piece(fogo,{x:0,y:0,w:40,h:94,art:'/assets/scenes/roda-rocket-fire.webp',css:'transform-origin:50% 0;'}),[{transform:'scale(1,1)'},{transform:'scale(.88,1.1)'},{transform:'scale(1.05,.94)'},{transform:'scale(.94,1.04)'}],260);
 piece(nave,{x:0,y:0,w:7.4*k,h:10.4*k,art:'/assets/scenes/roda-rocket.webp',css:'will-change:auto;'});
}

// Os lugares que só o teste tem, prontos para entrar na lista de place-life.mjs.
export const novos=(tools,onde)=>({
 rio:{build:tela=>rio(tools,tela,onde.rio),art:['/assets/scenes/roda-agua-rio.webp','/assets/scenes/roda-cablecar.webp','/assets/scenes/roda-tram.webp','/assets/scenes/roda-flag-brazil.webp','/assets/scenes/roda-glider.webp','/assets/scenes/roda-foam.webp']},
 mediterranean:{build:tela=>mediterraneo(tools,tela,onde.mediterranean),art:['/assets/scenes/roda-agua-mediterranean.webp','/assets/scenes/roda-flag-italy.webp','/assets/scenes/roda-flag-greece.webp','/assets/scenes/roda-sail.webp','/assets/scenes/roda-gull.webp']},
 dubai:{build:tela=>dubai(tools,tela,onde.dubai),art:['/assets/scenes/roda-beam.webp','/assets/scenes/roda-fireworks.webp','/assets/scenes/roda-cover-dubai.webp','/assets/scenes/roda-tower.webp','/assets/scenes/roda-fountain.webp','/assets/scenes/roda-bulb.webp','/assets/scenes/roda-bulbs-arch.webp','/assets/scenes/roda-bulbs-hotel.webp','/assets/scenes/roda-glass.webp']},
 sydney:{build:tela=>sydney(tools,tela,onde.sydney),art:['/assets/scenes/roda-agua-sydney.webp','/assets/scenes/roda-sail.webp','/assets/scenes/roda-roo-patch.webp','/assets/scenes/roda-roo-hop.webp','/assets/scenes/roda-roo-mum.webp','/assets/scenes/roda-roo-sign.webp','/assets/scenes/roda-greenferry.webp','/assets/scenes/roda-gull.webp']},
 moon:{build:tela=>lua(tools,tela,onde.moon),art:['/assets/scenes/roda-earth.webp','/assets/scenes/roda-earth-shade.webp','/assets/scenes/roda-rover.webp','/assets/scenes/roda-rover-wheel.webp','/assets/scenes/roda-moondust.webp','/assets/scenes/roda-astronaut.webp']},
 space:{build:tela=>espaco(tools,tela,onde.space),art:['/assets/scenes/roda-titan.webp','/assets/scenes/roda-station-glint.webp','/assets/scenes/roda-rocket-patch.webp','/assets/scenes/roda-pad-lights.webp','/assets/scenes/roda-rocket-smoke.webp','/assets/scenes/roda-rocket-fire.webp','/assets/scenes/roda-rocket.webp']}
});
