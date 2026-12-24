import {gem,shield} from './royal-art.mjs';
import {installWheel} from './royal-wheel.mjs';
import {installCoins} from './royal-coins.mjs';
import {installTrio} from './royal-trio.mjs';
import {installSign,SIGN} from './royal-sign.mjs';
import {installSwap} from './royal-swap.mjs';
import {installGuard} from './royal-guard.mjs';
import {installPower} from './royal-power.mjs';
import {installBeam} from './royal-beam.mjs';
import {installAula} from './aula.mjs';
import {raise} from './cascade.mjs';
import {installFest} from './royal-fest.mjs';
import {installGrid} from './royal-grid.mjs';
import {installHead} from './royal-head.mjs';
import {PLACES,placeAt,installPlaces} from './places.mjs';
import styles from './royal.css';
import engine from '../../cloud/engine.cjs';
import {record,flyToCounter,counterCue} from '../../ui/park/motion.js';
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const reduced=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
const money=n=>n.toLocaleString('pt-BR',{maximumFractionDigits:2});
const sound=(fc,hz,length=.14)=>{try{fc.pluck(hz,.05,length)}catch{}};
const animate=(node,frames,duration,delay=0)=>node?.animate?.(frames,{duration:reduced()?1:duration,delay:reduced()?0:delay,fill:'backwards',easing:'ease-out'});
export function installRoyal(fc,cloud){
 const stage=document.querySelector('.park-circus-stage');
 const scene=stage.closest('.park-circus-scene');
 const wallet=scene.querySelector('[data-bal]');
 const goal=document.createElement('span');
 goal.className='kr-level';goal.setAttribute('role','progressbar');
 goal.innerHTML='<b></b><i></i><span></span>';
 wallet.append(goal);
 const places=installPlaces(scene);
 let lastLevel=0,lastAmount=-1;
 function paintPhase(){
  const phase=cloud.park?.coinLevel||1;
  scene.dataset.phase=phase;
  places.show(PLACES.find(p=>p.id===scene.dataset.testScene)||placeAt(phase));
  setTimeout(()=>places.warm(placeAt(phase+1)),4000);
 }
 function syncLevel(){
  const level=cloud.park?.coinLevel,target=cloud.park?.nextLevelCoins;
  if(!target)return;
  const amount=fc.shownBalance();
  if(lastLevel!==level){
   if(lastLevel&&(fc.state.spinning||fc.state.feature||fc.state.featLock||fc._cfRun||fc.state.balPending>0||fc.isCeleb()))return;
   if(lastLevel)delete scene.dataset.testScene;
   lastLevel=level;
   paintPhase();
   goal.firstChild.textContent=level;
   goal.lastChild.textContent='/ '+money(target);
   wallet.style.setProperty('--digits',Math.max(11,18-Math.max(0,money(target).length-5))+'px');
   goal.firstChild.style.fontSize=level<100?'17px':level<10000?'12px':'10px';
   goal.setAttribute('aria-valuemax',target);
   goal.setAttribute('aria-label','Nível '+level+' · meta de moedas');
   lastAmount=-1;
  }
  if(amount===lastAmount)return;
  lastAmount=amount;
  goal.style.setProperty('--progress',Math.min(100,100*amount/target)+'%');
  goal.setAttribute('aria-valuenow',Math.min(amount,target));
  goal.setAttribute('aria-valuetext',money(amount)+' de '+money(target)+' moedas');
 }
 scene.addEventListener('kr-scenery',paintPhase);
 const css=document.createElement('style');
 css.textContent=styles;document.documentElement.style.setProperty('--kr-gem','url("'+gem+'")');document.head.append(css);
 const factor=document.createElement('div'),sure=document.createElement('button');
 factor.className='kr-royal kr-factor';factor.innerHTML='<output aria-label="Prêmio"></output>';
 const [right]=factor.children,wheel=installWheel(fc,stage,reduced),coins=installCoins(fc,right,reduced);
 installGrid(stage);installHead(stage);
 // Células de royal-digits.webp e a largura de cada algarismo na fonte.
 const DIGITS='0123456789.,+',ADVANCE=[.606,.393,.522,.518,.602,.522,.558,.482,.56,.558,.238,.243,.545];
 function display(title,amount){
  right.setAttribute("aria-label",title);
  const spoken=document.createElement('span');spoken.textContent=amount;right.replaceChildren(spoken);
  let width=0;
  for(const char of amount){
   const k=DIGITS.indexOf(char);if(k<0)continue;
   const digit=document.createElement('i');digit.style.setProperty('--d',k);digit.style.setProperty('--w',ADVANCE[k]);
   width+=ADVANCE[k];right.append(digit);
  }
  right.style.fontSize=Math.min(46,180/width)+'px';
  factor.toggleAttribute('data-win',amount!=='0');
 }
 display('Prêmio','0');
 // Só o botãozinho mora aqui. O trilho e as letras são da base do SPIN (scripts/spin-base-sure.py).
 sure.innerHTML=`<svg aria-hidden="true" viewBox="0 0 277 195">
  <defs><linearGradient id="krThumb" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".42" stop-color="#fff5af"/><stop offset="1" stop-color="#ffb420"/></linearGradient></defs>
  <g class="kr-knob">
   <ellipse cy="2.6" rx="13.6" ry="13" fill="#12022a" opacity=".5"/>
   <circle r="13.6" fill="url(#krThumb)" stroke="#8b4506" stroke-width="1.6"/>
   <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path class="arrow" d="M-5 -5L0 0L-5 5M2 -5L7 0L2 5" stroke="#802172" stroke-width="3.2"/>
    <path class="tick" d="M-6 0L-2 5L7 -5" stroke="#006548" stroke-width="4"/>
   </g>
  </g>
 </svg>`;

 sure.className='kr-royal kr-sure';sure.type='button';
 stage.append(factor,sure);
 function refresh(){
  syncLevel();
  const free=!!cloud.park?.cloverFreeSpinId;
  // Contou o prêmio e a rodada acabou: o número da roleta para de piscar e o visor volta à cor neutra.
  if(!fc.state.spinning&&!fc.state.balPending&&!fc.isCeleb()){wheel.calm();factor.removeAttribute('data-win');}
  const demo=!!document.getElementById('kr-preview-pick');
  if(demo)cloud.sure=false;
  sure.disabled=!!(demo||fc.state.spinning||fc.state.auto||fc.state.queued||fc.state.feature||fc.isCeleb()||free);
  sure.setAttribute('aria-pressed',String(!!cloud.sure&&!free));
  stage.classList.toggle('kr-paid',!!cloud.sure&&!free);
  const price=money(fc.bet()*5);
  for(const n of stage.querySelectorAll('.park-spin-label'))if(n.dataset.price!==price){
   n.dataset.price=price;n.style.setProperty('--price',(price.length<=3?72:price.length<=5?61:50)+'px');
  }
  const label=free?'GIRO GRÁTIS':money(fc.bet()*5)+' MOEDAS';
  const hint='Garantido · '+label;
  if(sure.title!==hint){sure.title=hint;sure.setAttribute('aria-label',hint)}
 }
 let drag=null;
 function setSure(on){
  if(sure.disabled||!!cloud.sure===on)return;
  cloud.sure=on;refresh();sound(fc,on?880:440);
 }
 sure.onpointerdown=e=>{
  if(sure.disabled||drag||e.button!==0)return;
  sure.setPointerCapture(e.pointerId);
  drag={id:e.pointerId,x:e.clientX,start:cloud.sure?1:0};
 };
 sure.onpointermove=e=>{
  if(drag?.id!==e.pointerId)return;
  const dx=e.clientX-drag.x;
  if(Math.abs(dx)<5&&!sure.hasAttribute('data-drag'))return;
  sure.dataset.drag='';
  drag.value=Math.max(0,Math.min(1,drag.start+dx/(sure.getBoundingClientRect().width*.75)));
  sure.style.setProperty('--slide','calc('+drag.value+' * var(--travel))');
 };
 function finishSlide(e){
  if(drag?.id!==e.pointerId)return;
  const value=drag.value;
  drag=null;delete sure.dataset.drag;sure.style.removeProperty('--slide');
  if(e.type==='pointerup')setSure(value==null?!cloud.sure:value>=.5);
 }
 sure.onpointerup=sure.onpointercancel=sure.onlostpointercapture=finishSlide;
 sure.onclick=e=>{if(!e.detail)setSure(!cloud.sure)};
 refresh();const timer=setInterval(refresh,160);
 window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
 const cells=Array.from({length:9},(_,i)=>stage.querySelector('[data-sym="'+i+'"]').parentElement);
 const zero=()=>{delete factor.dataset.paid;display('Prêmio','0');};
 const clear=()=>{stage.classList.remove('kr-trio-zoom');cells.forEach(c=>{c.classList.remove('kr-mark','kr-hot','kr-out');delete c.dataset.boost;});};
 const start=fc.reelsStart.bind(fc);
 fc.reelsStart=(...args)=>{
  coins.warm();clear();zero();
  // Gira em todo giro comum, também com vilão: parada, ela entregaria a surpresa.
  if(!fc.state.feature)wheel.start();
  return start(...args);
 };
 const ignite=installTrio({cells,reduced}),putSign=installSign(right,reduced),fest=installFest(reduced);
 fc._aula=installAula(stage);
 const {middle}=ignite.kit,beam=installBeam(stage),power=installPower(fc,{stage,cells,kit:ignite.kit,coins,beam,reduced});
 const swap=fc._swap=installSwap(fc,{cloud,stage,middle,power});
 fc._parkGuard=installGuard(fc,{stage,middle,power,beam}); // Chamado por ui/park/defense.js.
 // Uma jogada só, do último rolo às moedas (pedido do dono): trincas, cascatas e a esmeralda somam no mesmo total,
 // o número da roleta multiplica tudo de uma vez e o saldo recebe uma vez, no fim.
 // `won` guarda o que a carteira já confirmou: se um efeito falhar no meio, o prêmio inteiro entra do mesmo jeito.
 async function play(x,won){
  const roll=async y=>{const from=won.steps;won.steps+=y.cascade.steps.length;await show(y.cascade,y,from);};
  await roll(x);
  if(x.offer){
   fc.setState({peaches:x.peaches},()=>fc._parkRefresh?.());
   let y;
   await swap.play(x.offer,x.aula===1,done=>{
    y=done;won.units+=y.cascade.units;won.win=Math.round((won.win+y.res.win)*100)/100;won.grid=y.cascade.grid;won.peaches=y.peaches;
    fc._parkShieldShown=y;
   });
   if(y)await roll(y);
  }
  if(!won.units)return display('Prêmio','0');
  if(x.cascade.spinX>1){wheel.win();await wheel.fly(cells[4],right,coins.multiplier(x.cascade.spinX));}
  // O número bateu no visor: total, última luz, som e moedas no mesmo instante.
  display('TOTAL',money(won.units/100));
  factor.dataset.paid='';
  animate(right,[{scale:.85},{scale:1.14},{scale:1}],460);
  strike(x.cascade.spinX>1);
 }
 // Mostra as trincas de uma cascata. `from` é quantas a jogada já mostrou: depois da esmeralda a contagem e o som continuam subindo.
 async function show(round,x,from){
  const pace=fc.state.turbo ? .58 : 1;
  let depth=from;
  for(const s of round.steps){
   depth++;
   fc.kingSet(depth>1?'cheer':'happy');
   // O visor mostra o valor simples até o ×N do SUPER, MEGA ou MAX cair nele.
   const times=s.blast?.times,sign=SIGN[times];
   display(sign?sign.name:depth===1?'TRINCA':'CASCATA '+depth,'+'+money(s.units/(times||1)/100));
   cells.forEach((c,i)=>c.classList.toggle('kr-hot',s.cells.includes(i)));
   animate(right,[{scale:.9},{scale:1.06},{scale:1}],420);
   // Escudo e joia saem da tela com as outras, e caem peças novas. Com o contador cheio, a trinca vale um giro grátis.
   const armor=s.armor||[],kept=[...s.ammo,...armor],still=kept.flat();
   if(kept.length)display(x.freeSpinAward?'GIRO GRÁTIS':s.ammo.length?'+1 JOIA':'+1 ESCUDO',s.units?'+'+money(s.units/100):'0');
   if(armor.length)record(fc,'clover:celebrate',{cells:[...new Set(armor.flat())]});
   stage.classList.add('kr-trio-zoom');
   const lines=[...s.lines.map(i=>engine.ALL_LINES[i]),...kept],burst=ignite(s.cells,lines);
   coins.trio(depth);
   let doubled;
   if(sign){
    await wait(720*(pace<1?1:1.35));
    const boom=coins.explosion(times),grand=times>=5;
    let shown;
    await burst.blast(s.blast,()=>{
     boom();lamps();quake();fc.kingSet('cheer');coins.sign(sign,times);
     if(grand){sunburst(sign.hold+500);fest(cells[4],times===10?1.6:1);for(const at of times===10?[250,550]:[250])setTimeout(()=>{lamps();quake();},at);}
     shown=putSign(cells[4],times,{dive:coins.dive,land(){
      display(sign.name+' VEZES '+times,'+'+money(s.units/100));coins.hit(true);lamps();fc.hap?.('impact');
      animate(right,[{scale:.8},{scale:1.32,offset:.35},{scale:.96,offset:.7},{scale:1}],520);
     }});
    });
    await shown.shown;doubled=shown.landed.then(()=>wait(420));
   }else{await wait((lines.length>1?1100:900)*(pace<1?1:1.35));burst(pace);}
   stage.classList.remove('kr-trio-zoom');
   // A joia parte no estouro, como o escudo: antes ela voava por cima do medalhão e o escondia.
   const send=(src,line,name)=>{const counter=stage.querySelector('.park-key-count-'+name);return flyToCounter({src,from:cells[line[1]],to:counter,landed:()=>counterCue(fc,counter)}).arrival;};
   const landed=Promise.all([s.ammo.length&&send(gem,s.ammo[0],'wheel'),
    armor.length&&(fc._parkTicketAward?new Promise(done=>fc._parkFlyTickets(done)):send(shield,armor[0],'shield'))]);
   // Na explosão as nove casas passam a valer mais, não só as da trinca.
   for(const i of s.blast?cells.keys():s.cells){
    const c=cells[i];
    if(!s.blast&&still.includes(i))continue;
    c.classList.add('kr-mark');c.dataset.boost='×'+raise(s.marks[i],times);
    if(s.blast&&!reduced())c.animate([{scale:0},{scale:1.5,offset:.6},{scale:1}],{pseudoElement:'::after',duration:300,delay:i*28,fill:'backwards',easing:'ease-out'});
   }
   if(!s.blast){sound(fc,170,.08);await wait(reduced()?80:345*pace);}
   cells.forEach(c=>c.classList.remove('kr-hot'));
   fc.setState({grid:s.next.slice()});
   await new Promise(resolve=>requestAnimationFrame(resolve));
   cells.forEach(c=>c.classList.remove('kr-out'));
   s.from.forEach((src,i)=>{
    if(i!==src)animate(cells[i].firstElementChild,[{translate:'0 '+((src-i)/3*128)+'px',opacity:src<0?0:1},{translate:'0 7px',offset:.78,opacity:1},{translate:'0 0'}],520*pace,s.blast?i%3*70:0);
   });
   await Promise.all([wait(reduced()?160:520*pace+(s.blast?140:0)),landed,doubled]);
   sound(fc,300+depth*40,.07);await wait((s!==round.steps.at(-1)?320:90)*pace);
  }
 }
 // Uma batida só: todas as lâmpadas e um clarão atrás da máquina. Substitui as piscadas nas trincas.
 let struck=false,cash=false;
 const glow=document.createElement('div');glow.className='kr-strike';glow.setAttribute('aria-hidden','true');
 stage.querySelector('.kr-wheel').before(glow);
 function strike(multiplied){
  struck=cash=true;coins.hit(multiplied);lamps();
 }
 // A máquina inteira treme na explosão. Soma ao zoom da trinca, sem trocar a posição dela.
 function quake(){
  if(reduced())return;
  const hits=[[0,0],[-9,7],[8,-6],[-7,-5],[6,5],[-4,3],[3,-2],[-1,1],[0,0]].map(([x,y])=>({transform:`translate(${x}px,${y}px) rotate(${x*.07}deg)`}));
  stage.querySelector('.park-cabinet-body').animate(hits,{duration:460,easing:'ease-out',composite:'add'});
 }
 // Sol de raios girando atrás da máquina e do King enquanto o letreiro do MEGA ou do MAX está no palco.
 function sunburst(ms){
  if(reduced())return;
  const sun=document.createElement('div');sun.className='kr-sun';sun.setAttribute('aria-hidden','true');glow.after(sun);
  sun.animate([{opacity:0,scale:.4},{opacity:1,scale:1,offset:.14},{opacity:1,scale:1.04,offset:.82},{opacity:0,scale:1.15}],{duration:ms,easing:'ease-out',fill:'both'}).finished.catch(()=>{}).then(()=>sun.remove());
  sun.animate([{rotate:'0deg'},{rotate:'70deg'}],{duration:ms});
 }
 function lamps(){
  factor.classList.remove('kr-struck');void factor.offsetWidth;if(!reduced())factor.classList.add('kr-struck');
  if(!reduced())glow.animate([{opacity:0,scale:.7},{opacity:1,scale:1,offset:.16},{opacity:0,scale:1.12}],{duration:620,easing:'ease-out'});
  const lights=fc.buildLights();if(!lights)return;
  for(const b of lights){
   fc.lightStop(b);
   b.dA=b.dim.animate([{opacity:0},{opacity:0}],{duration:1,fill:'forwards'});
   b.gA=b.glow.animate([{opacity:.2},{opacity:1,offset:.12},{opacity:1,offset:.4},{opacity:.35}],{duration:700,easing:'ease-out',fill:'forwards'});
  }
  fc._lightsHeld=true;clearTimeout(fc._flashT);fc._flashT=setTimeout(()=>fc.lightsRest(),900);
 }
 const flash=fc.lightsFlash.bind(fc),bar=fc.barPrize.bind(fc),count=fc.countUp.bind(fc);
 fc.lightsFlash=big=>{if(struck)struck=false;else flash(big);};
 // As moedas contam o prêmio. O contador antigo não aparece aqui, apitava por cima e pesava no voo.
 fc.countUp=total=>{
  if(!cash)return count(total);
  clearInterval(fc.counter);fc.setState({displayWin:total});
 };
 fc.barPrize=(...args)=>{fc._coinLead=cash?0:630;bar(...args);cash=false;};
 // O motor da tela ainda conta até 5 para abrir um bônus. Aqui a joia só fica guardada.
 const plain=fc.payout.bind(fc),payout=(...args)=>{plain(...args);fc._bonusReady=false;};
 const reveal=(res,...args)=>{
  const x=fc._cloudSpin?.outcome,r=x?.cascade;
  const stopped=wheel.stop(r?.spinX||1);
  fc._parkFreeFrom=x?.freeSpinAward?x:null; // A troca põe outro recibo no lugar deste, e o voo do giro grátis precisa saber de onde ele veio.
  struck=cash=false;fc._payLead=undefined;
  if(r&&!r.steps.length)display('Prêmio','0');
  if(!r||!r.steps.length&&!x.offer){
   payout(res,...args);
   return;
  }
  fc._parkShieldShown=x; // O escudo é festejado aqui, dentro da rodada.
  const won={steps:0,units:r.units,win:res.win,grid:r.grid,peaches:x.peaches};
  stopped.then(()=>play(x,won)).catch(console.error).finally(()=>{
   clear();fc.setState({grid:won.grid.slice(),peaches:won.peaches});
   if(won.steps)fc._payLead=0;
   payout({...res,win:won.win,peach:[],lines:[],cells:[]},...args);
   if(won.steps&&!won.units)fc.kingSet('happy'); // Ganhou escudo ou joia: não é giro perdido, o King não fica triste.
  });
 };
 // Vilão barrado: o escudo quebra a trinca dele e põe a peça que fecha a do jogador. Daí em diante é uma rodada comum.
 fc.payout=(res,...args)=>fc._parkDefend(res,()=>reveal(res,...args));
}

export const bonusInfo={label:'Joias de troca',title:'Joias de troca',icon:gem,image:gem,
 text:['Três joias em linha guardam uma. Cabem 5. Com as 5 cheias, outra trinca dá um giro grátis.','No fim das trincas, com prêmio ou sem, a joia troca sozinha duas peças vizinhas e faz mais uma. O prêmio soma na mesma jogada. Pode render até um escudo. Vale uma joia por giro.','Garantido custa 5× a aposta e garante uma trinca. O prêmio pode ser menor que o custo.']};
