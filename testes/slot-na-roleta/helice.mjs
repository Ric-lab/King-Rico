// TESTE · o giro da roda como o de um fidget spinner (dono, 26/12: "vem rápido e aí inverte o lado").
// Quem gira rápido demais para o olho engana: o desenho vem para a frente, vira um borrão, inverte, anda devagar para trás e só volta ao lado certo quando freia.
// No jogo a ilusão é desenhada, e por isso aparece igual em tela de 60 ou de 120 quadros. Ela não decide nada: a parada continua no valor que a carteira confirmou.
const SOBE=220,VIRA=500,CHEIA=.62,PICO=.9,VOLTA=.86,RECUO=140;
const liso=(a,b,x)=>{const u=Math.min(1,Math.max(0,(x-a)/(b-a)));return u*u*(3-2*u);};
// Velocidade que o olho vê, em graus por ms, com a roda solta há t ms.
export function aparente(t){
 if(t<SOBE)return CHEIA*t/SOBE;
 if(t<VIRA)return CHEIA+(PICO-CHEIA)*(t-SOBE)/(VIRA-SOBE);
 // Virou: volta rápido, perde força e fica quase parada, balançando, enquanto a rodada não chama a freada.
 const d=t-VIRA;return -.66*Math.exp(-d/330)-.09*Math.cos(d/800);
}
// Borrão de 0 a 1: os números somem quando não dá mais para ler.
export const borrao=t=>liso(110,260,t);
// Freada: se o desenho está andando para trás, ele acelera nesse sentido, inverte de novo e para girando para a frente, no vão escolhido.
export function freada(angulo,t,agora,vao){
 const v=aparente(t),ms=t<VIRA?0:RECUO,meio=angulo+(v-VOLTA)/2*ms,ida=ms?VOLTA:Math.max(.2,v),n=vao(meio);
 return {...n,t:agora,de:angulo,v,ms,meio,ida,fim:2*(n.to-meio)/ida};
}
export function freando(f,agora){
 const t=agora-f.t;
 if(t<f.ms)return {angulo:f.de+f.v*t-(VOLTA+f.v)*t*t/(2*f.ms),borrao:1};
 const u=Math.min(1,(t-f.ms)/f.fim);
 return {angulo:u<1?f.meio+(f.to-f.meio)*u*(2-u):f.to,borrao:liso(.3,.58,f.ida*(1-u)),parou:u>=1};
}
// O borrão é a própria roda arrastada no sentido do giro, pronta numa imagem só: girar continua custando pouco no celular.
export function vulto(roda){
 const L=512,tela=document.createElement('canvas');tela.width=tela.height=L;tela.className='tr-vulto';
 const pinta=async()=>{
  // Safari e Firefox só põem um SVG no canvas quando ele diz a própria largura e altura.
  const disco=new Image();await new Promise((ok,erro)=>{disco.onload=ok;disco.onerror=erro;disco.src=getComputedStyle(roda).backgroundImage.slice(5,-2).replace('%3Csvg%20',`%3Csvg%20width%3D%22${L}%22%20height%3D%22${L}%22%20`);});
  const folha=()=>{const c=document.createElement('canvas');c.width=c.height=L;const x=c.getContext('2d');x.translate(L/2,L/2);return x;};
  const poe=(x,de,graus,alfa=1)=>{x.save();x.globalAlpha=alfa;x.rotate(graus*Math.PI/180);x.drawImage(de,-L/2,-L/2,L,L);x.restore();};
  // Média de um arco: cada passada soma a folha com ela mesma girada pela metade do passo anterior.
  const arrasta=(de,arco)=>{for(let g=arco/2;g>.4;g/=2){const x=folha();poe(x,de,-g/2);poe(x,de,g/2,.5);de=x.canvas;}return de;};
  const cor=folha();poe(cor,disco,0);
  // Cada número vira um risco claro no lugar dele: são os doze riscos que o olho segue e vê andar para trás.
  const riscos=folha(),primeiro=roda.querySelector('span>b'),k=L/roda.offsetWidth,raio=-(primeiro.offsetTop+primeiro.offsetHeight/2)*k;
  riscos.lineCap='round';riscos.lineWidth=13*k;riscos.strokeStyle='#fff6cf';
  for(let i=0;i<12;i++){const g=(i*30-90)*Math.PI/180,a=3.5*Math.PI/180;riscos.beginPath();riscos.arc(0,0,raio,g-a,g+a);riscos.stroke();}
  const fim=tela.getContext('2d');fim.translate(L/2,L/2);poe(fim,arrasta(cor.canvas,9),0);poe(fim,arrasta(cor.canvas,360),0,.12);poe(fim,arrasta(riscos.canvas,9),0,.9);
  roda.append(tela);pronto=true;
 };
 let pronto=false,antes=0;(window.requestIdleCallback||setTimeout)(()=>pinta().catch(()=>{}));
 return n=>{if(!pronto||n===antes)return;antes=n;tela.style.opacity=n;tela.style.visibility=n?'visible':'hidden';};
}
