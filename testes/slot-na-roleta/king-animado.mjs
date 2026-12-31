// TESTE · King animado (dono, 30/12: "Sim, coloca o king animado no teste da roleta"). É o King aprovado, cortado em peças e movido por código (testes/king-em-camadas).
// Quem manda nele continua sendo KingRico.dc.html: humor, embalo e parada das fitas saem de lá. Aqui fica só quem desenha, no lugar das 12 imagens, e a troca entre os dois pela aba Escolhas.
// Qual dos dois abre se decide em ui/loading.js, antes de baixar qualquer imagem: html[data-king]. Sem WebGL, sem a folha dele ou com menos movimento ligado no aparelho, fica o de antes.
import {criaKing,VISTA} from './king-camadas.mjs';
import dados from './king-pecas.mjs';

const CHAVE='kingRico.teste.king',FOLHA='/assets/scenes/roda-king.webp',NADA=()=>{};
// A joia da coroa no desenho parado: dali saem os raios verde e azul (royal-beam.mjs).
const JOIA=['coroa',321,103.6];
// Milésimos entre um quadro e outro. Parado ou só olhando as fitas, 30 quadros por segundo bastam e sobra aparelho para as fitas; reagindo, 60. Se a conta de um quadro passar de 5 ms, ele fica nos 30.
const MANSO=30,VIVO=10,PESADO=5;
// O que ele faz quando uma reação acaba e a cena continua: volta a olhar as fitas, ou rói a unha enquanto o vilão não vai embora.
const SEGUE={root:'root',surprise:'unha'};
// Momentos que têm uma reação só deles. Quem diz qual é o momento é festa.mjs, em `tom.momento`: item (joia, escudo ou carimbo, sem dinheiro), sequencia (três vitórias seguidas) e maxima (de 10 apostas para cima).
const DELE={item:'punho',sequencia:'plateia',maxima:'danca'},FESTA=new Set(['happy','cheer','dance']);
// Suspense, um jeito de cada vez: debruça sobre a última fita, se esconde atrás da roda e espia por cima dela, rói a unha.
const SUSPENSE=['quase','esconde','unha'];
// O que ele faz quando o jogo pede `m` neste momento. O jogo pede a mesma festa até três vezes no mesmo giro, e a reação do momento acontece uma vez só: depois de feita, vazio.
export function reacao(m,momento,feito){const sua=momento&&FESTA.has(m)&&DELE[momento.nome];return sua?(feito===momento?'':sua):m;}

let folha=null;
const baixa=()=>folha??=(async()=>{const img=new Image();img.src=new URL(FOLHA,document.baseURI);await img.decode();return {dados,img};})().catch(e=>{folha=null;throw e;});

function poe(dono,kit){
 const raiz=document.documentElement,lugar=document.querySelector('[data-king-player] [data-k=registration]'),palco=lugar.closest('.park-circus-stage'),c=document.createElement('canvas'),[vx,vy,vw,vh]=VISTA;
 c.className='tr-king';c.setAttribute('role','img');c.setAttribute('aria-label','King Rico');
 c.style.cssText=`left:${vx/6.4}%;top:${vy/6.4}%;width:${vw/6.4}%;height:${vh/6.4}%`;
 const king=criaKing(c,kit);if(!king)throw Error('sem WebGL');
 lugar.append(c);raiz.dataset.king='animado';
 let antes=0,custo=0,vez=0,feito=null,razao=0,medir=performance.now()+1500;
 // Pontos de verdade da tela, medidos na abertura e quando a tela muda de tamanho. Os pulinhos (zoom.mjs) não refazem a conta.
 function mede(){
  const largo=palco.getBoundingClientRect().width;if(!largo)return;
  razao||=c.getBoundingClientRect().width/largo;const w=Math.round(largo*razao*Math.min(3,devicePixelRatio||1));
  if(w&&Math.abs(w-c.width)>1){c.width=w;c.height=Math.round(w*vh/vw);}
 }
 const motor={
  get humor(){return king.humor;},
  // Voltar ao parado espera a reação acabar. A unha na boca e o esconderijo se cortam: o suspense já passou.
  play(m){
   const faz=reacao(m,dono.tom.momento,feito);if(!faz)return;
   if(faz!==m)feito=dono.tom.momento;king.play(faz,m==='idle'&&(king.humor==='unha'||king.humor==='esconde'));
  },
  // Uma reação pedida pelo nome dela: aba Escolhas e o bocejo da tela parada (festa.mjs).
  mostra(nome){king.play(nome);},
  reelStop(coluna){king.reelStop(coluna);},
  // A última fita vai chegar com duas peças iguais já paradas. Com dois vilões, sempre a unha.
  // `dura` é quanto a fita demora. No ritmo rápido é menos de um segundo, e ele se apressa para dar a primeira mordida ou a primeira espiada (1,12 s no passo normal) antes de ela parar.
  suspense(vilao,dura){king.play(vilao?'unha':SUSPENSE[vez++%3]);king.pressa=Math.min(1.6,Math.max(1,1120/(dura+100)));},
  joia(){const [x,y]=king.ponto(...JOIA),r=c.getBoundingClientRect();return [r.x+(x-vx)/vw*r.width,r.y+(y-vy)/vh*r.height];},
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
 async function entra(){
  const meu=++pedido;
  try{
   if(parado.matches){raiz.dataset.king='antes';return 'O aparelho está com menos movimento ligado. Fica o King de antes.';}
   const kit=await baixa();if(meu!==pedido||!globalThis.KingRico)return '';
   solta();solta=NADA;solta=poe(globalThis.KingRico,kit);return '';
  }catch(e){console.warn('King animado:',e);if(meu===pedido)raiz.dataset.king='antes';return 'O King animado não abriu neste aparelho. Fica o de antes.';}
 }
 // As 12 imagens só chegam para quem escolhe o de antes. Enquanto não chegam, o animado fica na tela.
 async function sai(){
  const meu=++pedido;await Promise.all([...document.querySelectorAll('[data-king-player] [data-f]')].map(n=>{const i=new Image();i.src=n.src;return i.decode().catch(NADA);}));
  if(meu!==pedido)return;raiz.dataset.king='antes';solta();solta=NADA;
 }
 const abre=()=>{if(raiz.dataset.king==='animado')entra();};
 // O King pode montar depois desta tela (celular lento): quem chegar por último liga os dois.
 addEventListener('king-rico',abre);if(globalThis.KingRico)abre();
 // Aba Escolhas. Devolve o motivo quando não dá para trocar.
 globalThis.KingRicoAnimado={qual:()=>raiz.dataset.king,async escolhe(qual){try{localStorage.setItem(CHAVE,qual);}catch{}if(qual==='antes'){await sai();return '';}return globalThis.KingRico?.motor?'':entra();}};
}
