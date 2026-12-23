// Troca de peças: o giro parou sem prêmio e há joia guardada. As duas peças que fazem a trinca acendem em verde,
// com a joia pulsando entre elas. Um toque em qualquer lugar dos rolos e o King usa o cetro: elas trocam de lugar.
// A carteira (swap.mjs) já escolheu e pagou a troca; aqui só se mostra. Girar de novo guarda a joia.
import {gem} from './royal-art.mjs';
import {record} from '../../ui/park/motion.js';

// Milissegundos, sempre em tempo real, também no turbo: é o momento em que o jogador mandou no jogo.
const FLY=380,SWEEP=430,HIT=130,CROSS=560,REST=150;
// Ponta do cetro no desenho do King (400 × 400), nas poses em pé.
const HEAD=[.2175,.3775];
// Onde a joia fica, em casas: no meio das duas peças, sem nunca tapar o centro de outra.
export function spot(a,b){
 const [ax,ay,bx,by]=[a%3,Math.floor(a/3),b%3,Math.floor(b/3)],x=(ax+bx)/2,y=(ay+by)/2;
 if(x%1||y%1)return [x,y];
 if(ax===bx)return [x+(x===2?-.5:.5),y];
 if(ay===by)return [x,y+(y===2?-.5:.5)];
 return [x+.5,(by-ay)*(bx-ax)>0?y-.5:y+.5];
}

export function installSwap(fc,{cloud,stage,cells,kit,coins,reduced}){
 const {middle,piece,lift,front,fit,run}=kit,later=ms=>new Promise(resolve=>setTimeout(resolve,ms)),end={fill:'both'};
 const body=stage.querySelector('.park-mascot [data-k=body]'),glow=document.createElement('i'),counter=()=>stage.querySelector('.park-key-count-wheel');
 glow.className='kr-scepter';glow.setAttribute('aria-hidden','true');body?.append(glow);
 let live=null,busy=false;
 const at=([x,y])=>{const o=middle(0),w=middle(8);return [o[0]+(w[0]-o[0])*x/2,o[1]+(w[1]-o[1])*y/2,1];};
 const blocked=()=>fc.state.spinning||fc.state.queued||fc._spinQueued||fc._cloudRequest||fc.state.feature||fc.state.auto||fc.state.showWin||fc.state.menu||fc.state.pays;

 function hide(){
  if(!live||busy)return;
  live.layer.remove();for(const {i} of live.parts)cells[i].classList.remove('kr-out');
  stage.classList.remove('kr-can-swap');live=null;
 }
 function offer(o){
  hide();if(busy||blocked())return;
  const layer=document.createElement('div'),me={o,layer};layer.className='kr-trio kr-offer';
  const [a,b]=[middle(o.a),middle(o.b)],g=at(spot(o.a,o.b)),bend=[2*g[0]-(a[0]+b[0])/2,2*g[1]-(a[1]+b[1])/2];
  layer.innerHTML=`<svg class="kr-lane" aria-hidden="true"><path d="M${a[0]} ${a[1]}Q${bend[0]} ${bend[1]} ${b[0]} ${b[1]}"/></svg>`;
  me.parts=[o.a,o.b].map((i,k)=>{
   const orb=piece('kr-orb kr-green',middle(i),layer),light=lift(i,layer,()=>{if(live===me)cells[i].classList.add('kr-out');});
   run(orb,[{scale:.6,opacity:0},{scale:1.02,opacity:1,offset:.6},{scale:1}],260);
   // As duas se chamam: um passinho na direção da joia, de cada vez.
   const p=middle(i),dx=(g[0]-p[0])*.09,dy=(g[1]-p[1])*.09;
   run(light,[{transform:'none'},{transform:`translate(${dx}px,${dy}px) scale(1.05)`,offset:.18},{transform:'none',offset:.36},{transform:'none'}],1500,{iterations:Infinity,delay:300+k*170,easing:'ease-in-out',fill:'none'});
   return {i,orb,light};
  });
  // Todo o vidro dos rolos é o botão; a joia só mostra onde olhar.
  const all=document.createElement('button');all.type='button';all.className='kr-swap';all.setAttribute('aria-label','Usar uma joia: o King troca duas peças e faz a trinca');
  all.onclick=use;layer.append(all);
  const jewel=piece('kr-jewel',g,layer);jewel.innerHTML=`<img alt="" src="${gem}">`;
  // As setas da joia apontam para as duas peças.
  jewel.firstChild.style.rotate=Math.atan((b[1]-a[1])/(b[0]-a[0]))+'rad';
  run(jewel,[{scale:.25,opacity:0},{scale:1.22,opacity:1,offset:.6},{scale:1}],320);
  me.jewel=jewel;live=me;fit();front.append(layer);stage.classList.add('kr-can-swap');
  coins.offer();fc.kingSet('happy');record(fc,'swap:offer',{cells:[o.a,o.b]});
 }
 function head(){
  const r=body.getBoundingClientRect();return [r.x+r.width*HEAD[0],r.y+r.height*HEAD[1]];
 }
 // Facho do cetro varrendo os rolos. Centro na ponta do cetro; pequeno e ampliado para não pesar na memória.
 function sweep([x,y],size){
  const beam=document.createElement('i');beam.className='kr-sweep';beam.style.cssText=`left:${x}px;top:${y}px;--k:${size/180}`;document.body.append(beam);
  beam.animate([{rotate:'188deg',opacity:0},{rotate:'176deg',opacity:1,offset:.12},{rotate:'126deg',opacity:1,offset:.78},{rotate:'112deg',opacity:0}],{duration:SWEEP,easing:'cubic-bezier(.35,0,.5,1)',fill:'both'}).finished.catch(()=>{}).then(()=>beam.remove());
 }
 function sparks(p,layer,n=9){
  for(let k=0;k<n;k++){
   const s=piece('kr-spark kr-green',p,layer),a=k*Math.PI*2/n+.2,far=58+k%3*16;
   run(s,[{transform:'scale(1.2)'},{transform:`translate(${Math.cos(a)*far}px,${Math.sin(a)*far}px) scale(.2)`,opacity:0}],430,end);
  }
 }
 async function use(){
  if(!live||busy||blocked())return;
  busy=true;const {o,layer,parts,jewel}=live,still=reduced();let reply;
  fc._cloudRequest=true;fc.setState({spinning:true,winCells:[],winLines:[],winDim:false,winCalm:true});
  try{reply=await cloud.swap(o.id);}
  catch(e){busy=false;hide();fc._cloudRequest=false;fc.setState({spinning:false});cloud.error(e);return;}
  fc._cloudRequest=false;fc._cloudSpin=reply;
  const x=reply.outcome,scale=stage.getBoundingClientRect().width/stage.offsetWidth||1;
  record(fc,'swap:start',{cells:[o.a,o.b]});stage.classList.remove('kr-can-swap');layer.querySelector('.kr-swap').remove();
  fc.setState({peaches:x.peaches,balance:reply.balanceDebited},()=>fc._parkRefresh?.());fc.hap?.('spinPress');
  run(counter(),[{scale:1},{scale:.86},{scale:1}],240,{fill:'none'});
  for(const {light} of parts)light.getAnimations().forEach(n=>n.cancel());
  if(still){
   jewel.remove();layer.querySelector('.kr-lane').remove();await later(260);
  }else{
   // 1. A joia salta para a ponta do cetro enquanto o King levanta o braço.
   coins.swap();fc.kingSet('tap');
   run(layer.querySelector('.kr-lane'),[{opacity:1},{opacity:0}],160,end);
   const from=jewel.getBoundingClientRect(),fly=document.createElement('img'),w=from.width;
   fly.src=gem;fly.alt='';fly.className='kr-jewel-fly';fly.style.cssText=`left:${from.x}px;top:${from.y}px;width:${w}px;height:${w}px`;document.body.append(fly);jewel.remove();
   const t0=performance.now(),sx=from.x+w/2,sy=from.y+w/2;
   // O alvo se mexe com o King: a cada quadro a joia mira a ponta do cetro de agora.
   await new Promise(resolve=>{
    const tick=()=>{
     const u=Math.min(1,(performance.now()-t0)/FLY),e=u<.16?-.06*Math.sin(u/.16*Math.PI):Math.pow((u-.16)/.84,1.7),[hx,hy]=head(),s=1+.3*Math.sin(Math.min(1,u*1.6)*Math.PI)-.62*u;
     fly.style.transform=`translate(${(hx-sx)*e-34*scale*Math.sin(Math.PI*u)}px,${(hy-sy)*e}px) rotate(${360*u*u}deg) scale(${s})`;
     if(u<1&&!document.hidden)requestAnimationFrame(tick);else resolve();
    };
    requestAnimationFrame(tick);setTimeout(resolve,FLY+400);
   });
   fly.remove();
   // 2. O cetro acende e o facho verde varre os rolos.
   record(fc,'swap:cast');coins.cast();fc.hap?.('impact');
   const [hx,hy]=head(),spark=document.createElement('i');spark.className='kr-cast';spark.style.cssText=`left:${hx}px;top:${hy}px;transform:scale(${scale})`;document.body.append(spark);
   spark.animate([{scale:.3,opacity:1},{scale:1,opacity:1,offset:.35},{scale:1.35,opacity:0}],{duration:420,easing:'ease-out',fill:'both'}).finished.catch(()=>{}).then(()=>spark.remove());
   sweep([hx,hy],520*scale);
   await later(HIT);
   // A tela redesenha as casas quando o giro trava: sem isto, a peça antiga aparecia por baixo da que voa.
   for(const i of [o.a,o.b])cells[i].classList.add('kr-out');
   // 3. As duas peças sobem e se cruzam, cada uma por um lado.
   const [p,q]=[middle(o.a),middle(o.b)],dx=q[0]-p[0],dy=q[1]-p[1],far=Math.hypot(dx,dy),side=.3*Math.min(1,150/far);
   parts.forEach((part,k)=>{
    const s=k?-1:1,frames=Array.from({length:13},(_,n)=>{
     const u=n/12,e=u*u*(3-2*u),h=Math.sin(Math.PI*u),move=`translate(${s*(dx*e-dy*side*h)}px,${s*(dy*e+dx*side*h)-16*h}px)`;
     return {light:{transform:`${move} rotate(${s*9*Math.sin(2*Math.PI*u)}deg) scale(${1+.3*h})`},orb:{transform:`${move} scale(${1+.16*h})`}};
    });
    part.light.style.zIndex=k?2:3;
    run(part.light,frames.map(f=>f.light),CROSS,{...end,easing:'linear'});run(part.orb,frames.map(f=>f.orb),CROSS,{...end,easing:'linear'});
   });
   await later(CROSS);
   coins.land();fc.hap?.('lastStop');for(const i of [o.a,o.b])sparks(middle(i),layer);
  }
  record(fc,'swap:land');fc.setState({grid:x.grid.slice()});
  await new Promise(resolve=>{requestAnimationFrame(()=>requestAnimationFrame(resolve));setTimeout(resolve,120);});
  // A peça bate, amassa e assenta enquanto o medalhão verde se apaga por baixo dela.
  for(const {i,light,orb} of parts){
   if(!still)cells[i].classList.add('kr-out');
   const [w,h]=light.style.scale.split(' ').map(Number);
   run(light,[{scale:`${w*1.1} ${h*.88}`},{scale:`${w*.96} ${h*1.06}`,offset:.5},{scale:`${w} ${h}`}],REST,end);run(orb,[{opacity:1},{opacity:0}],REST,end);
  }
  await later(REST);
  for(const {i,light,orb} of parts){cells[i].classList.remove('kr-out');light.remove();orb.remove();}
  setTimeout(()=>layer.remove(),320);live=null;busy=false;
  // Daqui em diante é uma trinca comum: medalhões, cascata, visor e moedas.
  fc.payout(x.res,reply.bet);
 }
 // O contador da joia também troca; sem troca à vista ele abre a explicação de sempre.
 stage.addEventListener('click',e=>{if(live&&!busy&&e.target.closest('.park-key-count-wheel')){e.stopPropagation();e.preventDefault();use();}},true);
 const spin=fc.spin;fc.spin=(...args)=>{if(busy)return;const r=spin(...args);if(fc._spinQueued||fc.state.auto)hide();return r;};
 return {offer,hide,use,get live(){return !!live;},get busy(){return busy;},sync(){if(live&&!busy&&blocked()&&!fc.state.menu&&!fc.state.pays)hide();}};
}
