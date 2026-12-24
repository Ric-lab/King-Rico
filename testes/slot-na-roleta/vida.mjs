// TESTE · o que se mexe só nos fundos da slot redonda: barquinhos, lago do Fuji, pavão, ônibus e a bandeira de Paris.
// Tudo medido no quadro da arte (863 × 1823). place-life.mjs empresta as ferramentas: {piece, forever, acted}.
const passo=(n,f)=>Array.from({length:n+1},(_,i)=>f(i/n));

// Nova York: dois barquinhos vão e voltam entre a coluna e a roda, onde sobra rio, e outros dois cruzam embaixo, perto de quem joga.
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
 const cruza=lado=>(W,L)=>lado>0?[[0,-W,1],[1,L,1]]:[[0,L,1],[1,-W,1]];
 barca(barco,84,90,84,.86,507,[57,420],W=>[[0,-W,1],[.47,195,1],[.5,205,-1],[.97,-W,-1],[1,-W,1]],36000,-7000);
 barca(balsa,124,66,59,.76,516,[440,806],(W,L)=>[[0,L,1],[.48,150,1],[.52,150,1],[1,L,1]],44000,-5000);
 barca(balsa,124,66,59,1,1262,[70,793],cruza(-1),58000,-7000);
 barca(barco,84,90,84,1.15,1294,[70,793],cruza(1),62000,-9000);
}

const VAZIO=20;                                              // último quadro da folha do esguicho: nada
// Monte Fuji: carpas pulam em arco e uma baleia aparece, sopra a água para cima e mergulha.
export function lago({piece,forever,acted},tela,carpa,baleia,esguicho){
 const anel=(x,y,w,tempo,de,ate,atraso)=>forever(piece(tela,{x:x-w/2,y:y-w*.09,w,h:w*.18,css:'border-radius:50%;border:2px solid #ffffffd0;box-sizing:border-box;'}),
  [{opacity:0,transform:'scale(.15)',offset:0},{opacity:0,transform:'scale(.15)',offset:Math.max(0,de-.0001)},{opacity:.9,transform:'scale(.3)',offset:de},{opacity:0,transform:'scale(1)',offset:ate},{opacity:0,transform:'scale(1)',offset:1}],tempo,{delay:atraso});
 for(const [x,y,s,alto,longe,sentido,tempo,atraso] of [[196,1294,.92,74,112,-1,8200,-7600],[684,1290,.92,74,112,1,10400,-4300],[284,446,.5,44,62,-1,9300,-6100],[606,452,.52,46,58,1,14000,-5000]]){
  const J=1180,q=J/tempo,W=92*s,H=64*s,sobe=alto+H;
  const poca=piece(tela,{x:Math.min(x,x+longe*sentido)-W,y:y-sobe,w:longe+2*W,h:sobe,css:'overflow:hidden;'}),x0=sentido>0?W:longe+W;
  const nado=piece(poca,{x:x0-W/2,y:sobe-H/2,w:W,h:H});
  piece(nado,{x:0,y:0,w:W,h:H,art:carpa,css:sentido>0?'transform:scaleX(-1);':''});
  const fora=t=>`translate(${(longe*sentido*t).toFixed(1)}px,${(H*.75-(alto+H*.25)*4*t*(1-t)).toFixed(1)}px) rotate(${(sentido*(-50+100*t)).toFixed(1)}deg)`;
  forever(nado,[...passo(12,t=>({transform:fora(t),offset:t*q})),{transform:fora(1),offset:1}],tempo,{delay:atraso});
  // Respingo e anel na saída e na volta para a água.
  const F=64*s,pingo=[3,5,7,9,11,13,15,17].map(k=>[k,55]),gasto=440;
  for(const [k,quando] of [[0,90],[1,J-90]]){
   acted(piece(tela,{x:x+longe*sentido*k-F/2,y:y-F*.95,w:F,h:F,art:esguicho}),VAZIO+1,[...(quando?[[VAZIO,quando]]:[]),...pingo,[VAZIO,tempo-gasto-quando]],{delay:atraso});
   anel(x+longe*sentido*k,y,86*s,tempo,quando/tempo+.001,(quando+1500)/tempo,atraso);
  }
 }
 const T=14000,s=1.12,linha=520,esq=612,baia=piece(tela,{x:598,y:320,w:208,h:linha-320,css:'overflow:hidden;'});
 const pose=(y,g)=>`translateY(${y}px) rotate(${g}deg) scaleX(-1)`;
 forever(piece(baia,{x:esq-598,y:linha-320-82*s,w:172*s,h:112*s,art:baleia,css:'transform-origin:52% 76%;'}),
  [[0,118,-14],[.05,118,-14],[.15,-5,-6],[.2,3,0],[.28,-1,-1.5],[.36,3,.5],[.44,-1,-1],[.5,2,2],[.62,124,24],[1,124,24]].map(([offset,y,g])=>({transform:pose(y,g),offset,easing:'ease-in-out'})),T,{delay:-1500});
 const F=116*1.04,sopro=Array.from({length:VAZIO},(_,k)=>[k,115]);
 acted(piece(tela,{x:esq+124*s-F/2,y:linha-55*s-F*.955,w:F,h:F,art:esguicho}),VAZIO+1,[[VAZIO,T*.2],...sopro,[VAZIO,T*.8-VAZIO*115]],{delay:-1500});
 for(const k of [0,1])forever(piece(tela,{x:esq+8,y:linha-12,w:184,h:24,css:'border-radius:50%;border:2px solid #ffffffc0;box-sizing:border-box;'}),
  [[0,0,.5],[.08,0,.5],[.13,.9,.72],[.3,.35,1],[.301,.8,.72],[.5,.25,1.02],[.56,.9,.7],[.72,0,1.12],[1,0,1.12]].map(([offset,opacity,z])=>({opacity,transform:`scale(${z})`,offset})),T,{delay:-1500-k*420});
}

// Taj Mahal: o pavão respira, abre um pouco mais o leque e, de vez em quando, treme as penas.
export function pavao({piece,forever},onde,leque,corpo){
 const ave=piece(onde,{x:0,y:0,w:260,h:192.5}),aberto=(x,y,g)=>({transform:`scale(${x},${y}) rotate(${g}deg)`});
 const treme=Array.from({length:14},(_,i)=>({...aberto(1.015,1.01,i%2?.9:-.9),offset:.66+i*.012}));
 forever(piece(ave,{x:0,y:0,w:260,h:192.5,art:leque,css:'transform-origin:50% 68%;'}),
  [{...aberto(.9,.94,-1.5),offset:0},{...aberto(1,1,1.2),offset:.3},{...aberto(.95,.97,-.8),offset:.5},{...aberto(1.015,1.01,0),offset:.64},...treme,{...aberto(1,1,0),offset:.84},{...aberto(.9,.94,-1.5),offset:1}].map(f=>({...f,easing:'ease-in-out'})),9800);
 forever(piece(ave,{x:0,y:0,w:260,h:192.5,art:corpo,css:'transform-origin:50% 99%;'}),[{transform:'rotate(-1.4deg) scaleY(.992)'},{transform:'rotate(1.6deg) scaleY(1.006)'}],3300,{easing:'ease-in-out',direction:'alternate'});
}

// Londres: dois ônibus vermelhos cruzam a avenida do rio, cada um na sua mão; as torres da ponte escondem as pontas do caminho.
export function onibus({piece,forever},tela,art){
 const s=.8,W=108*s,H=64*s,larga=725;
 for(const [chao,lado,atraso] of [[471,1,-3200],[475,-1,-18950]]){
  const rua=piece(tela,{x:69,y:chao-H,w:larga,h:H,css:'overflow:hidden;'}),carro=piece(rua,{x:0,y:H-59.7*s,w:W,h:H}),em=x=>`translateX(${x}px) scaleX(${lado})`,ate=lado>0?larga:-W;
  forever(carro,[{transform:em(lado>0?-W:larga),offset:0},{transform:em(ate),offset:.94},{transform:em(ate),offset:1}],21000,{delay:atraso});
  forever(piece(carro,{x:0,y:0,w:W,h:H,art}),[{transform:'translateY(.5px)'},{transform:'translateY(-.6px)'}],210,{easing:'ease-in-out',direction:'alternate'});
 }
}

// Paris: a bandeira da França pendurada no vão do Arco do Triunfo, como nos dias de festa.
export function bandeira({piece,forever},tela,[x,y,w,h]){
 const pano=piece(tela,{x,y,w,h,css:'transform-origin:50% 0;overflow:hidden;background:linear-gradient(90deg,#2b4ec4 33.4%,#fff8ee 33.4% 66.7%,#e4283e 66.7%);'});
 forever(pano,[{transform:'skewX(-4deg)'},{transform:'skewX(4deg)'}],2700,{easing:'ease-in-out',direction:'alternate'});
 forever(piece(pano,{x:-w,y:0,w:w*3,h,css:'background:repeating-linear-gradient(96deg,#0000 0 12%,#1a104030 18%,#0000 25%,#ffffff40 31%,#0000 33.33%);'}),[{transform:'translateX(0)'},{transform:`translateX(${w}px)`}],5200);
}
