// TESTE · o que se mexe só nos fundos da slot redonda: a caravana do Egito, os barquinhos de Nova York, a Skytree, os maneki-neko, os tsurus e os peixes do Fuji, os monges, as lanternas, a bandeira e o panda da Muralha, o cometa do Taj Mahal, a bandeira de Paris, as nuvens, a chuva, o relógio, as janelas e a roda-gigante acesos e o 30 St Mary Axe de Londres e as luzinhas de Moscou.
// Tudo medido no quadro da arte (863 × 1823). place-life.mjs empresta as ferramentas: {piece, forever, acted}.
const passo=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));
// Folha de n quadros lado a lado que anda por transform: quem troca o quadro é a placa de vídeo, sem repintar a cada passo como em acted.
function folha({piece,forever},onde,{x,y,w,h,art},n,roteiro,mais){
 const T=roteiro.reduce((s,[,ms])=>s+ms,0),tira=piece(piece(onde,{x,y,w,h,css:'overflow:hidden;'}),{x:0,y:0,w:w*n,h,art}),em=k=>`translateX(${(-k*w).toFixed(2)}px)`;
 let t=0;forever(tira,[...roteiro.map(([k,ms])=>{const offset=t/T;t+=ms;return {transform:em(k),offset,easing:'steps(1,end)'};}),{transform:em(roteiro[0][0]),offset:1}],T,mais);
}

// Egito: um grupo só atravessa a tela da esquerda para a direita, pela crista da duna, some atrás da coluna e o deserto fica vazio por um tempo.
export function caravana({piece,forever,acted},tela,arte,crista){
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
  acted(piece(bicho,{x:0,y:0,w:W,h:H,art:arte}),32,Array.from({length:16},(_,k)=>[quem+(k+pata)%16,PASSO/16]));
 }
}

// Nova York: dois barquinhos vão e voltam entre a coluna e a roda, onde sobra rio.
export function barcos({piece,forever},tela,barco,balsa){
 const barca=(art,w,h,fundo,s,y,[x0,x1],rota,tempo,atraso)=>{
  const W=w*s,H=h*s,agua=fundo*s,rio=piece(tela,{x:x0,y:y-agua,w:x1-x0,h:agua*1.5,css:'overflow:hidden;'}),casco=piece(rio,{x:0,y:0,w:W,h:agua*1.5});
  forever(casco,rota(W,x1-x0).map(([offset,x,lado])=>({offset,transform:`translateX(${x}px) scaleX(${lado})`})),tempo,{delay:atraso});
  // Reflexo: o mesmo barco de cabeça para baixo, achatado e quase transparente.
  piece(casco,{x:0,y:agua-1,w:W,h:H,art,css:`transform-origin:50% 0;transform:translateY(${agua*.5}px) scaleY(-.5);opacity:.3;-webkit-mask:linear-gradient(#0000,#000 85%);mask:linear-gradient(#0000,#000 85%);`});
  const vela=piece(casco,{x:0,y:0,w:W,h:agua,css:'overflow:hidden;transform-origin:50% 100%;'});
  piece(vela,{x:0,y:0,w:W,h:H,art});
  forever(vela,[{transform:'translateY(1.2px) rotate(-1.6deg)'},{transform:'translateY(-1px) rotate(1.6deg)'}],2300,{easing:'ease-in-out',direction:'alternate',delay:atraso});
 };
 barca(barco,84,90,84,.86,507,[57,420],W=>[[0,-W,1],[.47,195,1],[.5,205,-1],[.97,-W,-1],[1,-W,1]],36000,-7000);
 barca(balsa,124,66,59,.76,516,[440,806],(W,L)=>[[0,L,1],[.48,150,1],[.52,150,1],[1,L,1]],44000,-5000);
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
export function muralha({piece,forever},tela,{lanternas,panda:[x,y,w,h],bandeira:[bx,by,bw,bh]},kata,monge,urso,pano){
 const T=kata.reduce((n,[,ms])=>n+ms,0);
 for(const [lado,atraso] of [[-1,130],[1,210],[0,0]])folha({piece,forever},tela,{x:512.6+lado*34.4,y:136.3,w:34.8,h:41.7,art:monge},19,kata,{delay:atraso-T});
 for(const [k,[u,v]] of lanternas.entries())forever(piece(tela,{x:u-32,y:v-32,w:64,h:64,css:'border-radius:50%;background:radial-gradient(circle,#ffd65ae6 0 3%,#ff8a1cb0 10%,#ff2e0a78 20%,#ff2e0a34 30%,#ff7a2a28 38%,#ff7a2a00 62%);'}),
  [{opacity:0},{opacity:1},{opacity:0}],2600+k%4*410,{easing:'ease-in-out',delay:-k*1130});
 // A bandeira do dragão balança presa no varão, que está pintado na cena.
 forever(piece(tela,{x:bx,y:by,w:bw,h:bh,art:pano,css:'transform-origin:50% 0;'}),[{transform:'skewX(-2.6deg) scaleY(.985)'},{transform:'skewX(.4deg)',offset:.55},{transform:'skewX(2.6deg) scaleY(.985)'}],2300,{easing:'ease-in-out',direction:'alternate'});
 const mastiga=[1,2,3,4].map(k=>[k,105]),sobe=[5,6,7,8,9].map(k=>[k,60]),morde=[[10,130],[11,110],[10,130],[9,90]];
 folha({piece,forever},tela,{x,y,w,h,art:urso},13,[[0,500],...mastiga,...mastiga,...mastiga,[12,130],[0,260],...sobe,...morde,...morde,...morde,...[...sobe].reverse(),...mastiga,...mastiga,[0,200],[12,130]]);
}

// Taj Mahal: de tempos em tempos um cometa sai de trás do placar, cruza o céu da esquerda e some atrás do King.
export function cometa({piece,forever},tela,arte){
 const T=17000,VOO=2600/T,W=208,H=44,de=[40,142],ate=[500,258],rumo=Math.atan2(ate[1]-de[1],ate[0]-de[0])*180/Math.PI;      // de e ate: onde a cabeça começa e acaba
 const ceu=piece(tela,{x:56,y:84,w:450,h:230,css:'overflow:hidden;'}),onde=([x,y])=>`translate(${x-56-W*.88}px,${y-84-H/2}px) rotate(${rumo.toFixed(1)}deg)`;
 forever(piece(ceu,{x:0,y:0,w:W,h:H,art:arte,css:'transform-origin:88% 50%;'}),
  [{opacity:0,transform:onde(de),offset:0},{opacity:1,offset:VOO*.14},{opacity:1,offset:VOO*.8},{opacity:0,transform:onde(ate),offset:VOO},{opacity:0,transform:onde(ate),offset:1}],T,{delay:3200-T});
}

// Londres: as nuvens atravessam o céu da esquerda para a direita, atrás da roda-gigante e do Big Ben. As de longe são menores, mais claras e mais lentas.
export function nuvens({piece,forever},tela,arte){
 const W=863,H=436;
 for(const [largo,alto,y,tempo,forca,vira,sai] of [[760,338,98,96000,.62,true,.3],[980,436,-14,64000,1,false,.62]]){
  const ceu=piece(tela,{x:0,y:0,w:W,h:H,css:`overflow:hidden;opacity:${forca};${vira?'transform:scaleX(-1);':''}`});
  const tira=piece(ceu,{x:-largo,y,w:W+largo,h:alto,art:arte,css:`background-size:${largo}px ${alto}px;background-repeat:repeat-x;`}),anda=[{transform:'translateX(0)'},{transform:`translateX(${largo}px)`}];
  forever(tira,vira?anda.reverse():anda,tempo,{delay:-sai*tempo});
 }
}

// Londres: de tempos em tempos o tempo vira. O banco de nuvem carregada entra pela esquerda, o céu fica cinza, chove, e ele vai embora pela direita. Quem abre a cena vê sol.
const VIRA=58000,clima=(quando,dentro,fora)=>[0,...quando,VIRA].map((ms,k)=>({...(k===2||k===3?dentro:fora),offset:ms/VIRA,easing:'ease-in-out'}));
export function nublado({piece,forever},tela,arte){
 const ceu=piece(tela,{x:0,y:0,w:863,h:436,css:'overflow:hidden;'});
 forever(piece(ceu,{x:0,y:0,w:863,h:436,css:'background:linear-gradient(#62718c,#93a0b5 48%,#cdd2d9);'}),clima([9000,14500,27500,34000],{opacity:.97},{opacity:0}),VIRA);
 for(const [largo,y,vira,forca,chega,sai] of [[1090,62,-1,.75,7600,27600],[1300,-14,1,1,8000,27000]]){
  const x=(863-largo)/2,em=k=>({transform:`translateX(${k}px)`}),fora=(863+largo)/2+20;
  forever(piece(piece(ceu,{x,y,w:largo,h:largo*280/1300,css:`opacity:${forca};${vira<0?'transform:scaleX(-1);':''}`}),{x:0,y:0,w:largo,h:largo*280/1300,art:arte}),
   [{...em(-fora*vira),offset:0},{...em(-fora*vira),offset:chega/VIRA,easing:'cubic-bezier(.2,.55,.35,1)'},{...em(-45*vira),offset:(chega+7000)/VIRA},{...em(45*vira),offset:sai/VIRA,easing:'cubic-bezier(.65,0,.8,.45)'},{...em(fora*vira),offset:(sai+7500)/VIRA},{...em(fora*vira),offset:1}],VIRA);
 }
}
// A sombra cai sobre os prédios e a rua, e a água por cima de tudo, menos do King e da slot. O piso do jogo fica seco: a chuva se desfaz antes dele.
export function penumbra({piece,forever},tela){
 forever(piece(tela,{x:0,y:0,w:863,h:1100,css:'background:linear-gradient(#1b2850 38%,#1b285000);'}),clima([9500,14500,27500,33500],{opacity:.36},{opacity:0}),VIRA);
}
export function chuva({piece,forever},tela,arte){
 const mascara='linear-gradient(#000 74%,#0000)',area=piece(tela,{x:0,y:0,w:863,h:660,css:`overflow:hidden;-webkit-mask:${mascara};mask:${mascara};`});
 forever(area,clima([13200,15000,27600,29800],{opacity:1},{opacity:0}),VIRA);
 for(const [lado,ms,forca] of [[236,330,.55],[320,360,.95]])
  forever(piece(piece(area,{x:-80,y:-90,w:1024,h:840,css:`transform:rotate(-12deg);opacity:${forca};`}),{x:0,y:-lado,w:1024,h:840+lado,art:arte,css:`background-size:${lado}px ${lado}px;background-repeat:repeat;`}),[{transform:'translateY(0)'},{transform:`translateY(${lado}px)`}],ms);
 // Pingos na calçada e na rua, onde a roda deixa ver.
 for(const [k,[x,y]] of [[74,480],[122,471],[168,484],[92,514],[134,531],[70,549],[676,472],[722,487],[780,474],[754,519],[796,545],[708,506]].entries())
  forever(piece(area,{x:x-11,y:y-3.5,w:22,h:7,css:'border-radius:50%;border:1.6px solid #f3f8ff;box-sizing:border-box;'}),[{opacity:1,transform:'scale(.15)',offset:0},{opacity:0,transform:'scale(1)',offset:.55},{opacity:0,transform:'scale(1)',offset:1}],760+k%5*90,{delay:-k*310});
}
// As pernas de aço da roda-gigante, na frente dela e dos prédios, embaixo da sombra da chuva.
export function pernasDaRoda({piece},esq,art){
 piece(esq,{x:72,y:256,w:124,h:184,art});
}
// Quando o céu fecha, o relógio do Big Ben acende: luz amarela por trás dos dois mostradores. Fica por cima da sombra e por baixo dos ponteiros.
export function relogioAceso({piece,forever},tela,arte){
 forever(piece(tela,{x:620,y:148,w:132,h:132,art:arte}),clima([11200,14200,28400,32400],{opacity:1},{opacity:0}),VIRA);
}
// A roda-gigante (arte/luzes_de_londres.py) fica apagada com sol (dono, 25/12) e acende junto com o relógio quando o céu fecha: o aro vira um tubo de neon só,
// as cabines e os raios ganham luz quente e cada perna um filete. A cópia da roda por baixo das luzes a deixa clara em cima da sombra. Tudo gira junto, uma volta por minuto.
export function rodaAcesa({piece,forever},esq,arte,{neon,cabines,pernas}){
 const acesa=piece(esq,{x:0,y:0,w:0,h:0}),roda=piece(acesa,{x:42,y:176,w:184,h:184}),luz=art=>piece(roda,{x:-24,y:-24,w:232,h:232,art});
 forever(acesa,clima([11200,14200,28400,32400],{opacity:1},{opacity:0}),VIRA);
 piece(roda,{x:0,y:0,w:184,h:184,art:arte});
 forever(roda,[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],60000);
 forever(luz(neon),[{transform:'rotate(0deg)'},{transform:'rotate(-360deg)'}],16000);
 forever(luz(cabines),[{opacity:1},{opacity:.78},{opacity:1}],3200,{easing:'ease-in-out'});
 piece(acesa,{x:72,y:256,w:124,h:184,art:pernas});
}

// O 30 St Mary Axe fica no primeiro plano, no canto esquerdo: passa na frente das luzes da roda-gigante. Quando o céu fecha, entra a versão na sombra, com salas acesas.
export function gherkin({piece,forever},tela,dia,chuva){
 const onde={x:54,y:196,w:90,h:260};
 piece(tela,{...onde,art:dia});
 forever(piece(tela,{...onde,art:chuva}),clima([9500,14500,27500,33500],{opacity:1},{opacity:0}),VIRA);
}
// As janelas do Palácio de Westminster em três grupos, que acendem e apagam cada um no seu tempo. Na chuva acendem todas.
export function janelasAcesas({piece,forever},tela,artes){
 const onde={x:436,y:344,w:232,h:112};
 for(const [k,art] of artes.entries()){
  forever(piece(tela,{...onde,art}),[{opacity:1,offset:0},{opacity:1,offset:.62},{opacity:0,offset:.7},{opacity:0,offset:.9},{opacity:1,offset:1}],[13000,17000,21000][k],{delay:-k*2300});
  forever(piece(tela,{...onde,art}),clima([11200,14200,28400,32400],{opacity:1},{opacity:0}),VIRA);
 }
}

// Paris: a bandeira da França pendurada no vão do Arco do Triunfo. A folha tem 24 passos do mesmo vento e a última emenda na primeira.
export function francesa({piece,forever},tela,arte){
 folha({piece,forever},tela,{x:165,y:354,w:60,h:104,art:arte},24,Array.from({length:24},(_,k)=>[k,96]));
}

// Moscou: as lâmpadas do pinheiro e dos cordões de Ano-Novo piscam em três levas, sem pressa. Cada leva é uma peça só, com um brilho por lâmpada.
export function luzinhas({piece,forever},tela,pontos,tam=1){
 const d=2*tam,luz=(x,y,[borra,cresce],cor)=>`${+(x-tam).toFixed(1)}px ${+(y-tam).toFixed(1)}px ${borra*tam}px ${cresce*tam}px ${cor}`;
 for(let k=0;k<3;k++)forever(piece(tela,{x:0,y:0,w:d,h:d,css:`border-radius:50%;box-shadow:${pontos.filter(p=>p[2]===k).map(([x,y])=>luz(x,y,[1,.8],'#fffbe0')+','+luz(x,y,[6,2.4],'#ffcf5cb0')).join()};`}),
  [{opacity:1},{opacity:0},{opacity:1}],3300,{easing:'ease-in-out',delay:-k*1100});
}
