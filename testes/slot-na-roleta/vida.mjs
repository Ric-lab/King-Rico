// TESTE · o que se mexe só nos fundos da slot redonda: a caravana do Egito, os barquinhos de Nova York, os peixes do Fuji e as luzinhas de Moscou.
// Tudo medido no quadro da arte (863 × 1823). place-life.mjs empresta as ferramentas: {piece, forever, acted}.
const passo=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));

// Egito: um grupo só atravessa a tela da esquerda para a direita, pela crista da duna, some atrás da coluna e o deserto fica vazio por um tempo.
export function caravana({piece,forever,acted},tela,arte,crista){
 // O pé pisa por 20 px em 62% do passo: andar e passo têm a mesma medida, para ninguém escorregar na areia.
 const s=1.3,W=77.5*s,H=80*s,PASSO=1700,anda=20/.62*s/PASSO,ate=863;
 const turma=[[0,0,3],[16,106,9],[16,199,1],[0,318,12]],fila=turma.at(-1)[1],T=(ate+W+fila)/anda+15000,q=(ate+W)/anda/T;
 const altura=x=>{const i=Math.min(crista.length-2,Math.max(0,crista.findIndex(p=>p[0]>x)-1)),[a,b]=[crista[i],crista[i+1]];return a[1]+(b[1]-a[1])*Math.min(1,Math.max(0,(x-a[0])/(b[0]-a[0])));};
 const caminho=passo(26,t=>{const x=-W+(ate+W)*t,pe=x+W/2;return {transform:`translate(${x.toFixed(1)}px,${(altura(pe)+3-H*.955).toFixed(1)}px) rotate(${(Math.atan((altura(pe+30)-altura(pe-30))/60)*40).toFixed(2)}deg)`,offset:t*q};});
 for(const [quem,atras,pata] of turma){
  let atraso=atras/anda-13000;if(atraso>0)atraso-=T;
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

// Monte Fuji: de vez em quando um peixinho pula do lado direito do lago, pequeno e discreto.
export function peixes({piece,forever},tela,carpa){
 for(const [x,y,s,alto,longe,sentido,tempo,atraso] of [[688,470,.46,34,46,1,12000,-11300],[790,526,.52,38,48,-1,19000,-9500]]){
  const J=1080,q=J/tempo,W=92*s,H=64*s,sobe=alto+H;
  const poca=piece(tela,{x:Math.min(x,x+longe*sentido)-W,y:y-sobe,w:longe+2*W,h:sobe,css:'overflow:hidden;'}),x0=sentido>0?W:longe+W;
  const nado=piece(poca,{x:x0-W/2,y:sobe-H/2,w:W,h:H});
  piece(nado,{x:0,y:0,w:W,h:H,art:carpa,css:sentido>0?'transform:scaleX(-1);':''});
  const fora=t=>`translate(${(longe*sentido*t).toFixed(1)}px,${(H*.75-(alto+H*.25)*4*t*(1-t)).toFixed(1)}px) rotate(${(sentido*(-50+100*t)).toFixed(1)}deg)`;
  forever(nado,[...passo(12,t=>({transform:fora(t),offset:t*q})),{transform:fora(1),offset:1}],tempo,{delay:atraso});
  // Um anel na água na saída e outro na volta.
  for(const quando of [0,J-60]){
   const de=quando/tempo+.0001,ate=(quando+1500)/tempo,w=78*s,px=x+(quando?longe*sentido:0);
   forever(piece(tela,{x:px-w/2,y:y-w*.09,w,h:w*.18,css:'border-radius:50%;border:1.6px solid #ffffffc8;box-sizing:border-box;'}),
    [{opacity:0,transform:'scale(.2)',offset:0},{opacity:0,transform:'scale(.2)',offset:de},{opacity:.9,transform:'scale(.35)',offset:de+.0001},{opacity:0,transform:'scale(1)',offset:ate},{opacity:0,transform:'scale(1)',offset:1}],tempo,{delay:atraso});
  }
 }
}

// Moscou: as luzinhas do pinheiro de Ano-Novo piscam em três levas, sem pressa. Cada leva é uma peça só, com um brilho por lâmpada.
export function luzinhas({piece,forever},tela,pontos){
 for(let k=0;k<3;k++)forever(piece(tela,{x:0,y:0,w:2,h:2,css:`border-radius:50%;box-shadow:${pontos.filter(p=>p[2]===k).map(([x,y])=>`${x-1}px ${y-1}px 1px .8px #fffbe0,${x-1}px ${y-1}px 6px 2.4px #ffcf5cb0`).join()};`}),
  [{opacity:1},{opacity:0},{opacity:1}],3300,{easing:'ease-in-out',delay:-k*1100});
}
