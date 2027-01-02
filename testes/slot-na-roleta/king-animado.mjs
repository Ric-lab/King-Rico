// TESTE · King animado (dono, 30/12: "Sim, coloca o king animado no teste da roleta"). É o King aprovado, cortado em peças e movido por código (testes/king-em-camadas).
// Desde a V-139 quem abre é o Rico Robot (rico-robot.mjs, dono, 01/01/2027: "ponha ele no jogo"); os dois King continuam na aba Escolhas.
// Quem manda nos três continua sendo KingRico.dc.html: humor, embalo e parada das fitas saem de lá. Aqui fica só quem desenha, no lugar das 12 imagens, e a troca entre eles pela aba Escolhas.
// Qual abre se decide em ui/loading.js, antes de baixar qualquer imagem: html[data-king] é rico, animado ou antes. Sem WebGL ou sem a folha, fica o King de antes. Com menos movimento ligado no aparelho o Rico só muda de cara e de cor.
import {criaKing,VISTA} from './king-camadas.mjs';
import dados from './king-pecas.mjs';
import {criaRico,VISTA as VISTA_RICO} from './rico-robot.mjs';
import pecasRico from './rico-pecas.mjs';
import {giro,puxou} from './vaivem.mjs';

const CHAVE='kingRico.teste.personagem',FOLHA='/assets/scenes/roda-king.webp',FOLHA_RICO='/assets/scenes/roda-rico-robot.webp',CRISTAL='/assets/scenes/roda-rico-cristal.webp',VOLUME='/assets/scenes/roda-rico-volume.webp',NADA=()=>{};
// A joia do cajado e a da coroa no desenho parado: dali saem os raios verde e azul (royal-beam.mjs).
const JOIA={green:['cajado',140.8,212],blue:['coroa',321,103.6]};
// Milésimos entre um quadro e outro. Parado ou só olhando as fitas, 30 quadros por segundo bastam e sobra aparelho para as fitas; reagindo, 60. Se a conta de um quadro passar de 5 ms, ele fica nos 30.
const MANSO=30,VIVO=10,PESADO=5;
// O que ele faz quando uma reação acaba e a cena continua: volta a olhar as fitas, ou rói a unha enquanto o vilão não vai embora.
const SEGUE={root:'root',surprise:'unha'};

const imagem=async src=>{const img=new Image();img.src=new URL(src,document.baseURI);await img.decode();return img;},kits={};
const baixa=qual=>kits[qual]??=(qual==='rico'?Promise.all([imagem(FOLHA_RICO),imagem(CRISTAL),imagem(VOLUME)]).then(([img,cristal,volume])=>({dados:pecasRico,img,cristal,volume})):imagem(FOLHA).then(img=>({dados,img}))).catch(e=>{delete kits[qual];throw e;});

// Rico Robot: uma tela atrás da roda (tronco e cabeça) e outra na frente (braços). ESCALA é quanto um ponto da pintura mede no palco; X e Y, a distância do centro da roda até o canto dela.
const ESCALA=.20455,X=-143.97,Y=-359.32;
function poeRico(dono,kit,calmo){
 const raiz=document.documentElement,roda=document.querySelector('.park-circus-stage .kr-wheel'),palco=roda.closest('.park-circus-stage');
 const telas=['tras','frente'].map(qual=>{
  const [x,y,w,h]=VISTA_RICO[qual],c=document.createElement('canvas');c.className='tr-rico tr-rico-'+qual;
  c.style.cssText=`left:calc(var(--tr-x) + ${(X+x*ESCALA).toFixed(2)}px);top:calc(var(--tr-y) + ${(Y+y*ESCALA).toFixed(2)}px);width:${(w*ESCALA).toFixed(2)}px;height:${(h*ESCALA).toFixed(2)}px;transform-origin:${((723.5-x)*ESCALA).toFixed(1)}px ${((770-y)*ESCALA).toFixed(1)}px`;
  return c;
 }),[tras,frente]=telas;
 tras.setAttribute('role','img');tras.setAttribute('aria-label','Rico Robot');frente.setAttribute('aria-hidden','true');
 const rico=criaRico(tras,frente,kit,{calmo});if(!rico)throw Error('sem WebGL');
 roda.before(tras);roda.after(frente);raiz.dataset.king='rico';
 let antes=0,custo=0,medir=performance.now()+1500,olhou=0,lugar='',saiu=giro.n,pula=NADA,torta=0;const disco=roda.querySelector('.park-wheel'),maquina=roda.querySelector('.park-wheel-machine'),borda=roda.querySelector('.park-wheel-rim');
 // O aro nas medidas da pintura dele, para o corte dos braços bater com a beira da roda no tamanho que ela tem agora.
 const acha=()=>{const a=borda.getBoundingClientRect(),b=frente.getBoundingClientRect(),[x,y,w]=VISTA_RICO.frente,k=w/b.width;rico.aro(x+(a.x+a.width/2-b.x)*k,y+(a.y+a.height/2-b.y)*k,a.width/2*k);};
 // A luz do pelo é a da cidade que está atrás dele, na hora que ela mostra. Ao abrir já vem certa; depois, cada troca é macia.
 const cena=document.querySelector('.park-circus-scene'),ilumina=primeira=>{lugar=[cena?.dataset.place||'circus',...(globalThis.KingRicoHora?.()||[])];rico.cidade(...lugar.concat(['sol','',0].slice(lugar.length-1)),primeira);};
 function mede(){
  const k=palco.getBoundingClientRect().width/palco.offsetWidth*Math.min(3,devicePixelRatio||1);if(!(k>0))return;
  telas.forEach((c,i)=>{const [,,vw,vh]=VISTA_RICO[i?'frente':'tras'],w=Math.round(vw*ESCALA*k);if(Math.abs(w-c.width)>1){c.width=w;c.height=Math.round(w*vh/vw);}});
 }
 const motor={
  get humor(){return rico.humor;},get cor(){return rico.cor;},get lugar(){return lugar;},telas,
  play:m=>rico.play(m),reelStop:c=>rico.reelStop(c),suspense:(v,d)=>rico.suspense(v,d),pinta:(cor,ms)=>rico.pinta(cor,ms),
  // SPIN: ele agarra o aro na hora do toque. Enquanto segura, a roda vai com as mãos (o que elas puxaram some depois, no meio do giro) e a slot espera (tr-empurra).
  empurra(f){pula=f||NADA;if(rico.parado){pula();return;}rico.empurra();palco.classList.add('tr-empurra');},
  // A luz da joia e a do escudo saem do rosto dele (dono, 01/01): o meio da bola de cristal, acompanhando a cabeça.
  joia(){const [x,y]=rico.ponto(),r=tras.getBoundingClientRect();return [r.x+x*r.width,r.y+y*r.height];},
  quadro(agora){
   const passou=agora-antes;if(passou<(custo>PESADO||rico.calmo?MANSO:VIVO))return;
   antes=agora;const t=performance.now();if(agora<medir||!antes)mede();if(t-olhou>180){ilumina(!olhou);olhou=t;}
   Object.assign(rico.tom,dono.tom);if(giro.n!==saiu){saiu=giro.n;rico.larga((agora-passou-giro.em)/1000);}rico.girando=maquina.classList.contains('is-spinning');rico.avanca(passou/1000);if(rico.passando)acha();rico.desenha();frente.classList.toggle('tr-rico-sob',rico.atras);
   if(!rico.segura&&palco.classList.contains('tr-empurra')){palco.classList.remove('tr-empurra');pula();pula=NADA;}
   if(rico.torta!==torta){torta=rico.torta;if(rico.segura)puxou(torta);disco.style.rotate=torta?torta.toFixed(2)+'deg':'';}
   custo+=(performance.now()-t-custo)*.05;
  }
 };
 const cresce=()=>{medir=performance.now()+1500;},cai=()=>{dono.motor=null;raiz.dataset.king='antes';},volta=()=>globalThis.KingRicoAnimado?.escolhe('rico',false);
 addEventListener('resize',cresce);for(const c of telas){c.addEventListener('webglcontextlost',cai);c.addEventListener('webglcontextrestored',volta);}
 rico.passou=()=>antes?performance.now()-antes:0;mede();motor.play(dono.humor());dono.motor=motor;
 return ()=>{removeEventListener('resize',cresce);for(const c of telas){c.removeEventListener('webglcontextlost',cai);c.removeEventListener('webglcontextrestored',volta);}if(dono.motor===motor)dono.motor=null;palco.classList.remove('tr-empurra');disco.style.rotate='';telas.forEach(c=>c.remove());rico.solta();};
}

function poe(dono,kit){
 const raiz=document.documentElement,lugar=document.querySelector('[data-king-player] [data-k=registration]'),palco=lugar.closest('.park-circus-stage'),c=document.createElement('canvas'),[vx,vy,vw,vh]=VISTA;
 c.className='tr-king';c.setAttribute('role','img');c.setAttribute('aria-label','King Rico');
 c.style.cssText=`left:${vx/6.4}%;top:${vy/6.4}%;width:${vw/6.4}%;height:${vh/6.4}%`;
 const king=criaKing(c,kit);if(!king)throw Error('sem WebGL');
 lugar.append(c);raiz.dataset.king='animado';
 let antes=0,custo=0,vez=0,razao=0,medir=performance.now()+1500;
 // Pontos de verdade da tela, medidos na abertura e quando a tela muda de tamanho. Os pulinhos (zoom.mjs) não refazem a conta.
 function mede(){
  const largo=palco.getBoundingClientRect().width;if(!largo)return;
  razao||=c.getBoundingClientRect().width/largo;const w=Math.round(largo*razao*Math.min(3,devicePixelRatio||1));
  if(w&&Math.abs(w-c.width)>1){c.width=w;c.height=Math.round(w*vh/vw);}
 }
 const motor={
  get humor(){return king.humor;},
  // Voltar ao parado espera a reação acabar. A unha na boca se corta: o susto já passou.
  play(m){king.play(m,m==='idle'&&king.humor==='unha');},
  reelStop(coluna){king.reelStop(coluna);},
  // A última fita vai chegar com duas peças iguais já paradas: ora ele se debruça sobre ela, ora rói a unha. Com dois vilões, sempre a unha.
  // `dura` é quanto a fita demora. No ritmo rápido é menos de um segundo, e ele se apressa para dar a primeira mordida (1,12 s no passo normal) antes de ela parar.
  suspense(vilao,dura){king.play(vilao||vez++%2?'unha':'quase');king.pressa=Math.min(1.6,Math.max(1,1120/(dura+100)));},
  joia(tom){const [x,y]=king.ponto(...JOIA[tom]),r=c.getBoundingClientRect();return [r.x+(x-vx)/vw*r.width,r.y+(y-vy)/vh*r.height];},
  quadro(agora){
   const passou=agora-antes;if(passou<(custo>PESADO||king.calmo||king.humor==='root'?MANSO:VIVO))return;
   antes=agora;const t=performance.now();if(agora<medir||!razao)mede();
   Object.assign(king.tom,dono.tom);king.segue=SEGUE[dono.humor()];king.avanca(passou/1000);king.desenha();
   custo+=(performance.now()-t-custo)*.05;
  }
 };
 const cresce=()=>{medir=performance.now()+1500;},cai=()=>{dono.motor=null;raiz.dataset.king='antes';},volta=()=>{dono.motor=motor;raiz.dataset.king='animado';};
 // Celular que volta do fundo pode ter perdido a placa de vídeo: até ela voltar, fica o King de antes.
 addEventListener('resize',cresce);c.addEventListener('webglcontextlost',cai);c.addEventListener('webglcontextrestored',volta);
 motor.play(dono.humor());dono.motor=motor;
 return ()=>{removeEventListener('resize',cresce);c.removeEventListener('webglcontextlost',cai);c.removeEventListener('webglcontextrestored',volta);if(dono.motor===motor)dono.motor=null;c.remove();c.getContext('webgl')?.getExtension('WEBGL_lose_context')?.loseContext();};
}

export function installKing(){
 const raiz=document.documentElement,parado=matchMedia('(prefers-reduced-motion: reduce)');let pedido=0,solta=NADA;
 async function entra(qual){
  const meu=++pedido;
  try{
   if(qual==='animado'&&parado.matches){raiz.dataset.king='antes';return 'O aparelho está com menos movimento ligado. Fica o King de antes.';}
   const kit=await baixa(qual);if(meu!==pedido||!globalThis.KingRico)return '';
   solta();solta=NADA;solta=qual==='rico'?poeRico(globalThis.KingRico,kit,parado.matches):poe(globalThis.KingRico,kit);return '';
  }catch(e){console.warn('Personagem:',e);if(meu===pedido)raiz.dataset.king='antes';return 'Ele não abriu neste aparelho. Fica o King de antes.';}
 }
 // As 12 imagens só chegam para quem escolhe o de antes. Enquanto não chegam, o outro fica na tela.
 async function sai(){
  const meu=++pedido;await Promise.all([...document.querySelectorAll('[data-king-player] [data-f]')].map(n=>{const i=new Image();i.src=n.src;return i.decode().catch(NADA);}));
  if(meu!==pedido)return;raiz.dataset.king='antes';solta();solta=NADA;
 }
 const abre=()=>{const qual=raiz.dataset.king;if(qual!=='antes')entra(qual);};
 // O King pode montar depois desta tela (celular lento): quem chegar por último liga os dois.
 addEventListener('king-rico',abre);if(globalThis.KingRico)abre();
 // Aba Escolhas. Devolve o motivo quando não dá para trocar.
 let some;
 globalThis.KingRicoAnimado={qual:()=>raiz.dataset.king,async escolhe(qual,guarda=true){if(guarda)try{localStorage.setItem(CHAVE,qual);}catch{}if(qual==='antes'){await sai();return '';}return globalThis.KingRico?.motor&&raiz.dataset.king===qual?'':entra(qual);},
  // Ver uma cor e uma cara sem esperar a sorte. Não gira nem paga.
  mostra(humor,cor){const k=globalThis.KingRico;k.play(humor);k.motor?.pinta?.(cor);clearTimeout(some);some=setTimeout(()=>{if(k.humor()===humor)k.play('idle');},2600);}};
}
