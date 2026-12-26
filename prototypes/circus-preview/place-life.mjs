// Movimento de cada lugar: devagar, atrás da máquina, sem disputar atenção com os rolos.
// Tudo é medido no quadro da arte (863 × 1823) e estica junto com ela.
// Caminhos por extenso: o empacotador do Pages e a busca por arte órfã leem estes textos.
import {LIGHTS} from './place-lights.mjs';
import {solta} from './royal-trio.mjs';
const W=863,H=1823;
const still=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;

function piece(parent,{x,y,w,h,art,css=''}){
 const node=document.createElement('i');
 node.style.cssText=`left:${x}px;top:${y}px;width:${w}px;height:${h}px;${art?`background-image:url("${art}");`:''}${css}`;
 parent.append(node);
 return node;
}
const forever=(node,frames,duration,more)=>node.animate(frames,{duration,iterations:Infinity,easing:'linear',...more});
// Folha de quadros lado a lado: roteiro é uma lista [quadro, milissegundos] que se repete.
function acted(node,count,script,more){
 const total=script.reduce((sum,[,ms])=>sum+ms,0),at=k=>`${(k/(count-1)*100).toFixed(4)}% 0`;
 node.style.backgroundSize=`${count*100}% 100%`;
 let past=0;
 const frames=script.map(([k,ms])=>{const offset=past/total;past+=ms;return {backgroundPosition:at(k),offset,easing:'steps(1,end)'};});
 return forever(node,[...frames,{backgroundPosition:at(script[0][0]),offset:1}],total,more);
}

// Janelas: parte começa acesa e, de vez em quando, uma só apaga ou acende, sem pressa e sem compasso.
// Lanterna de papel (recorte largo) não apaga: a luz só respira.
function windows(frame,art,{size:[w,h],list},every,share=.6){
 const lights=list.map(([u,v,lw,lh,x,y])=>piece(frame,{x,y,w:lw,h:lh,art,css:`background-size:${w}px ${h}px;background-position:${-u}px ${-v}px;will-change:auto;transition:opacity 1.6s ease-in-out;`}));
 const paper=(_,i)=>list[i][2]>100,lamps=lights.filter((l,i)=>!paper(l,i));
 lights.filter(paper).forEach((l,i)=>forever(l,[{opacity:1},{opacity:.8},{opacity:.94},{opacity:.76},{opacity:1}],11000,{easing:'ease-in-out',delay:-i*4300}));
 const order=lamps.map((_,i)=>i).sort(()=>Math.random()-.5),full=Math.round(lamps.length*share);
 const lit=order.slice(0,full),dark=order.slice(full);
 for(const i of dark)lamps[i].style.opacity=0;
 if(still())return ()=>{};
 let timer=0;
 // Quem acabou de mudar vai para o fim da fila: a mesma janela não fica piscando.
 const change=()=>{
  const off=lit.length>=full,[from,to]=off?[lit,dark]:[dark,lit],i=from.splice(Math.floor(Math.random()*Math.ceil(from.length*.7)),1)[0];
  lamps[i].style.opacity=off?0:1;to.push(i);
  timer=setTimeout(change,every*(.45+Math.random()*1.1));
 };
 timer=setTimeout(change,every*.6);
 return ()=>clearTimeout(timer);
}

function circus(frame){
 // Carrossel: seis cavalos dão a volta (48 rumos), passam por trás do miolo, e as lâmpadas acendem em três levas.
 const time=15000,parts=24,box=piece(frame,{x:484,y:108,w:240,h:78,css:'overflow:hidden;'});
 const cover=(x,y,w,h,v,z)=>piece(box,{x,y,w,h,art:'/assets/scenes/life-carousel.webp',css:`background-size:240px 96px;background-position:0 ${-v}px;z-index:${z};`});
 cover(0,0,240,15,0,9);cover(86,2,68,76,18,5);
 const lap=Array.from({length:parts+1},(_,q)=>({transform:`translateX(${(78*Math.sin(q/parts*Math.PI*2)).toFixed(2)}px)`,offset:q/parts}));
 for(let k=0;k<6;k++){
  const delay=-k*time/6,seat=piece(box,{x:84,y:0,w:72,h:78});
  forever(seat,lap,time,{delay});
  forever(seat,[{zIndex:7,offset:0},{zIndex:7,offset:.25},{zIndex:2,offset:.25},{zIndex:2,offset:.75},{zIndex:7,offset:.75},{zIndex:7,offset:1}],time,{delay});
  const horse=piece(seat,{x:0,y:4,w:72,h:90,art:'/assets/scenes/life-horse.webp'});
  acted(horse,48,Array.from({length:48},(_,q)=>[(48-q)%48,time/48]),{delay:delay-time/96});
  forever(horse,[{transform:'translateY(-4px)'},{transform:'translateY(5px)'}],1250,{easing:'ease-in-out',direction:'alternate',delay:k%2*-1250});
 }
 for(let k=0;k<3;k++)forever(piece(frame,{x:480,y:36,w:248,h:178,art:'/assets/scenes/life-bulbs.webp',css:`background-size:300% 100%;background-position:${k*50}% 0;`}),
  [{opacity:1},{opacity:.12},{opacity:.12},{opacity:1}],4800,{easing:'ease-in-out',delay:-k*1600});
 // Ao longe, à esquerda, um balão real sobe e desce com a brisa.
 const balloon=piece(frame,{x:70,y:190,w:96,h:140});
 forever(balloon,[{transform:'translateX(-7px)'},{transform:'translateX(8px)'}],13000,{easing:'ease-in-out',direction:'alternate',delay:-5000});
 forever(piece(balloon,{x:0,y:0,w:96,h:140,art:'/assets/scenes/life-balloon.webp',css:'transform-origin:50% 40%;'}),[{transform:'translateY(7px) rotate(-1.4deg)'},{transform:'translateY(-8px) rotate(1.4deg)'}],8200,{easing:'ease-in-out',direction:'alternate',delay:-2600});
}

function egypt(frame){
 // Uma caravana cruza a crista da duna: viajante e carga se revezam. O pé pisa por 20 px em 62% do passo,
 // e a volta tem seis passos certos: não escorrega na areia nem dá pulo na emenda.
 const step=2500,gap=20/.62*3;
 const sand=piece(frame,{x:40,y:186,w:200,h:90,css:'overflow:hidden;'});
 const train=piece(sand,{x:0,y:0,w:0,h:0});
 for(let k=0;k<5;k++)acted(piece(train,{x:198-gap*k,y:6,w:77.5,h:80,art:'/assets/scenes/life-caravan.webp'}),32,Array.from({length:16},(_,q)=>[k%2*16+(q+k%2*7)%16,step/16]));
 forever(train,[{transform:'translateX(0)'},{transform:`translateX(${gap*2}px)`}],step*6);
 piece(frame,{x:40,y:176,w:200,h:114,art:'/assets/scenes/life-cover-egypt-v2.webp'});
 // Archotes acesos nas colunas e, de vez em quando, um brilho na ponta de ouro da pirâmide.
 for(const [x,delay] of [[84,0],[779,-430]]){
  forever(piece(frame,{x:x-80,y:300,w:160,h:160,css:'background:radial-gradient(circle,#ffb84a8c,#ff8a2a40 40%,#ff7a1a00 70%);'}),[{opacity:.7,transform:'scale(.94)'},{opacity:1,transform:'scale(1.05)'},{opacity:.78,transform:'scale(.98)'},{opacity:.7,transform:'scale(.94)'}],1300,{delay});
  acted(piece(frame,{x:x-28,y:334,w:56,h:88,art:'/assets/scenes/life-flame.webp'}),12,Array.from({length:12},(_,k)=>[k,85]),{delay});
 }
 forever(piece(frame,{x:604-34,y:22-34,w:68,h:68,css:'background:radial-gradient(circle,#fffbe0 0 7%,#ffe9a090 14%,#ffe08a00 46%),linear-gradient(#fff6cc00,#fff6cce6 50%,#fff6cc00) center/3px 100% no-repeat,linear-gradient(90deg,#fff6cc00,#fff6cce6 50%,#fff6cc00) center/100% 3px no-repeat;'}),
  [{opacity:0,transform:'scale(.3) rotate(0deg)',offset:0},{opacity:1,transform:'scale(1) rotate(28deg)',offset:.12},{opacity:0,transform:'scale(.4) rotate(60deg)',offset:.26},{opacity:0,transform:'scale(.3) rotate(0deg)',offset:1}],5600);
}

function paris(frame){
 // As pás do moinho vermelho, longe, giram devagar; nas fachadas, as janelas acendem e apagam.
 forever(piece(frame,{x:94,y:182,w:112,h:112,art:'/assets/scenes/life-mill.webp'}),[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],32000);
 const stop=windows(frame,'/assets/scenes/life-lights-paris.webp',LIGHTS.paris,2600,.6);
 // Farol na ponta da torre: dois fachos opostos que giram; de lado são compridos, de frente viram brilho.
 // A luz some antes das árvores dos cantos, que ficam na frente da torre.
 const sky=piece(frame,{x:0,y:0,w:W,h:140,css:'-webkit-mask:linear-gradient(90deg,#0000 60px,#000 260px,#000 716px,#0000 780px);mask:linear-gradient(90deg,#0000 60px,#000 260px,#000 716px,#0000 780px);'});
 const lamp=piece(sky,{x:628,y:41,w:0,h:0});
 const turn=Array.from({length:25},(_,i)=>{const a=i/24*Math.PI*2;return {transform:`rotate(${(-5*Math.cos(a)).toFixed(2)}deg) scaleX(${Math.cos(a).toFixed(4)})`,offset:i/24};});
 const beams=piece(lamp,{x:-640,y:-46,w:1280,h:92,css:'background:linear-gradient(90deg,#fff2b000,#fff2b04d 26%,#fff6cce6 50%,#fff2b04d 74%,#fff2b000);clip-path:polygon(0 0,50% 47%,100% 0,100% 100%,50% 53%,0 100%);'});
 forever(beams,turn,11000);
 const glow=piece(lamp,{x:-34,y:-34,w:68,h:68,css:'border-radius:50%;background:radial-gradient(circle,#fffbe0 0 12%,#ffe9a0b0 28%,#ffe08a00 70%);'});
 forever(glow,Array.from({length:13},(_,i)=>{const a=i/12*Math.PI*2;return {transform:`scale(${(.62+.5*Math.sin(a)**2).toFixed(3)})`,opacity:(.7+.3*Math.sin(a)**2).toFixed(3),offset:i/12};}),11000);
 return stop;
}

function fuji(frame){
 // Fumaça mansa saindo da cratera, levada pelo vento.
 for(let k=0;k<5;k++)forever(piece(frame,{x:505-44,y:80-44,w:88,h:88,art:'/assets/scenes/life-smoke.webp'}),[
  {transform:'translate(0,14px) scale(.25)',opacity:0,offset:0},
  {transform:'translate(5px,-6px) scale(.5)',opacity:1,offset:.16},
  {transform:'translate(36px,-36px) scale(1)',opacity:.8,offset:.55},
  {transform:'translate(98px,-64px) scale(1.55)',opacity:0,offset:1}],10500,{delay:-k*2100});
 return windows(frame,'/assets/scenes/life-lights-fuji.webp',LIGHTS.fuji,3400,.65);
}

// Guarda, dois socos, garça e voadora, com pausa em cada golpe.
const KATA=Array.from({length:19},(_,k)=>[k,({0:900,4:420,6:480,9:1050,11:170,14:380,17:190})[k]||85]);
function greatWall(frame){
 // Monge treinando no mirante, longe e pequeno, a pedido do dono; ao fundo, um bando pequeno cruza o céu de vez em quando.
 acted(piece(frame,{x:465,y:102,w:40,h:48,art:'/assets/scenes/life-monk-v3.webp'}),19,KATA);
 const flock=piece(frame,{x:0,y:0,w:0,h:0});
 for(const [k,[x,y,s]] of [[0,0,1],[30,-13,.86],[34,14,.9],[62,-24,.74],[68,27,.78]].entries()){
  const bird=piece(flock,{x,y,w:30*s,h:15*s,css:'background:url("data:image/svg+xml,%3Csvg xmlns=\'http://www.w3.org/2000/svg\' viewBox=\'0 0 30 15\'%3E%3Cpath d=\'M1 5.500Q8-1 15 8.500Q22-1 29 5.500Q21.500 3.500 15 13Q8.500 3.500 1 5.500Z\' fill=\'%23493a78\'/%3E%3C/svg%3E") center/100% 100%;'});
  forever(bird,[{transform:'scaleY(1)'},{transform:'scaleY(-.55)'},{transform:'scaleY(1)'}],900+k*70,{easing:'ease-in-out',delay:-k*210});
 }
 forever(flock,[{transform:'translate(900px,96px)',offset:0},{transform:'translate(560px,44px)',offset:.32},{transform:'translate(200px,34px)',offset:.62},{transform:'translate(-130px,8px)',offset:.88},{transform:'translate(-130px,8px)',offset:1}],26000,{delay:-7000});
}

function tajMahal(frame){
 // Lanternas de papel subindo na noite; as da esquerda somem atrás do saldo, antes das flores do canto.
 for(const [x,size,time,start,end] of [[92,30,24,.1,96],[158,22,31,.62,96],[404,30,30,.4,-60],[436,20,38,.85,-60]]){
  const lamp=piece(frame,{x,y:0,w:size,h:size*1.4,art:'/assets/scenes/life-lantern.webp'});
  piece(lamp,{x:-size*.8,y:-size*.6,w:size*2.6,h:size*2.6,css:'border-radius:50%;background:radial-gradient(circle,#ffc45a80,#ff9a3000 66%);'});
  forever(lamp,Array.from({length:9},(_,i)=>{const t=i/8;return {transform:`translate(${(9*Math.sin(t*9+x)).toFixed(1)}px,${(330+(end-330)*t).toFixed(1)}px) rotate(${(4*Math.cos(t*9+x)).toFixed(1)}deg)`,opacity:i===0||i===8?0:1,offset:t};}),time*1000,{delay:-start*time*1000});
 }
 return windows(frame,'/assets/scenes/life-lights-taj-mahal.webp',LIGHTS['taj-mahal'],4600,.58);
}

function london(frame){
 // A London Eye gira devagar, atrás das pernas, das nuvens e do pilar.
 const air=piece(frame,{x:40,y:174,w:188,h:176,css:'overflow:hidden;'});
 forever(piece(air,{x:2,y:2,w:184,h:184,art:'/assets/scenes/life-eye.webp'}),[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],60000);
 piece(frame,{x:40,y:174,w:188,h:176,art:'/assets/scenes/life-cover-london.webp'});
 // O relógio do Big Ben anda: doze pulos por volta, e o das horas acompanha.
 const clock=piece(frame,{x:663.5,y:199.5,w:0,h:0});
 const hand=(length,wide)=>piece(clock,{x:-wide/2,y:-length,w:wide,h:length+4,css:`background:#2a2148;border-radius:${wide}px;transform-origin:50% ${length}px;`});
 const hour=hand(11,3.4),minute=hand(17.5,2.6);
 piece(clock,{x:-2.6,y:-2.6,w:5.2,h:5.2,css:'border-radius:50%;background:#2a2148;'});
 const ticks=[];
 for(let k=0;k<12;k++)ticks.push({transform:`rotate(${k*30}deg)`,offset:k/12,easing:'linear'},{transform:`rotate(${k*30}deg)`,offset:(k+.72)/12,easing:'cubic-bezier(.5,0,.3,1.6)'});
 forever(minute,[...ticks,{transform:'rotate(360deg)',offset:1}],21600,{delay:-3600});
 forever(hour,[{transform:'rotate(300deg)'},{transform:'rotate(660deg)'}],21600*12);
}

function moscow(frame){
 // Três sinos balançam no campanário, cada um no seu tempo.
 for(const [x,time,delay] of [[92,3300,-900],[128,3900,-2500],[164,3500,-1700]])
  forever(piece(frame,{x:x-13,y:254,w:26,h:36,art:'/assets/scenes/life-bell.webp',css:'transform-origin:50% 1px;'}),[{transform:'rotate(-13deg)'},{transform:'rotate(13deg)'}],time/2,{easing:'ease-in-out',direction:'alternate',delay});
 piece(frame,{x:76,y:234,w:104,h:68,art:'/assets/scenes/life-cover-moscow.webp'});
 // Neve mansa em duas distâncias, que para no piso, e as janelas da catedral e das torres.
 const stop=windows(frame,'/assets/scenes/life-lights-moscow.webp',LIGHTS.moscow,2600,.6);
 for(const [wide,tall,time,sway,opacity,foot] of [[288,304,21000,9,.7,520],[432,456,17000,-16,.95,1322]]){          // a de longe, só no céu
  const air=piece(frame,{x:0,y:0,w:W,h:foot,css:'overflow:hidden;'});
  const flakes=piece(air,{x:-40,y:-tall,w:W+80,h:foot+tall,art:'/assets/scenes/life-snow.webp',css:`background-size:${wide}px ${tall}px;background-repeat:repeat;background-position:0 0;opacity:${opacity};`});
  forever(flakes,Array.from({length:9},(_,i)=>({transform:`translate(${(sway*Math.sin(i/8*Math.PI*2)).toFixed(1)}px,${(tall*i/8).toFixed(1)}px)`,offset:i/8})),time);
 }
 return stop;
}

// Fogos de verdade: sobem, estouram e caem, um de cada vez, longe da estátua.
export const BURSTS=[[492,62,58,'#ffb52e','#fff0a8'],[150,40,60,'#ff4f9a','#ffc4dc'],[742,40,50,'#38d6ff','#d4f8ff'],[352,36,52,'#7dff8a','#e4ffd8'],[500,92,50,'#c46bff','#f0d4ff'],[96,130,46,'#ffb52e','#fff0a8']];
function newYork(frame){
 const stop=windows(frame,'/assets/scenes/life-lights-new-york.webp',LIGHTS['new-york'],1500,.62);
 const canvas=document.createElement('canvas');
 canvas.width=W;canvas.height=300;canvas.style.cssText='position:absolute;left:0;top:0';
 frame.append(canvas);
 const c=canvas.getContext('2d');
 let raf=0,next=0,turn=0,last=0,shots=[],dirty=false;
 const RISE=900,LIFE=2100;
 function shoot(now){
  const [x,y,r,color,light]=BURSTS[turn++%BURSTS.length];
  const sparks=Array.from({length:44},(_,i)=>{const ring=i<28,a=i*2.39996+Math.random()*.12;return {a,r:r*(ring?.9+Math.random()*.12:.35+Math.random()*.3),light:i%4===0||!ring};});
  shots.push({x,y,color,light,sparks,start:now,from:x+(Math.random()-.5)*26});
 }
 function draw(s,t){
  if(t<RISE){                                                // rojão subindo com rabicho
   const p=1-(1-t/RISE)**2.2,at=q=>[s.from+(s.x-s.from)*q,300+(s.y-300)*q],[x,y]=at(p),[tx,ty]=at(Math.max(0,p-.09));
   const g=c.createLinearGradient(tx,ty,x,y);g.addColorStop(0,s.light+'00');g.addColorStop(1,s.light);
   c.globalAlpha=1;c.strokeStyle=g;c.lineWidth=3;c.beginPath();c.moveTo(tx,ty);c.lineTo(x,y);c.stroke();
   return;
  }
  const q=(t-RISE)/LIFE,open=1-(1-Math.min(1,q*1.5))**3,tail=1-(1-Math.max(0,Math.min(1,q*1.3-.24)))**2,fall=26*q*q,fade=q<.45?1:Math.max(0,1-(q-.45)/.55);
  if(q<.14){                                                 // clarão pequeno, só no miolo
   const g=c.createRadialGradient(s.x,s.y,0,s.x,s.y,26);g.addColorStop(0,s.light);g.addColorStop(1,s.light+'00');
   c.globalAlpha=1-q/.14;c.fillStyle=g;c.fillRect(s.x-26,s.y-26,52,52);
  }
  for(const [k,pick,wide] of [[s.color,false,3.4],[s.light,true,2.6]]){
   c.strokeStyle=c.fillStyle=k;c.lineWidth=wide;c.globalAlpha=fade;c.beginPath();
   const tips=[];
   for(const p of s.sparks){
    if(p.light!==pick)continue;
    const dx=Math.cos(p.a)*p.r,dy=Math.sin(p.a)*p.r,x=s.x+dx*open,y=s.y+dy*open+fall;
    c.moveTo(s.x+dx*tail,s.y+dy*tail+fall*.8);c.lineTo(x,y);tips.push(x,y);
   }
   c.stroke();c.beginPath();
   for(let i=0;i<tips.length;i+=2){c.moveTo(tips[i]+wide,tips[i+1]);c.arc(tips[i],tips[i+1],wide,0,7);}
   c.fill();
  }
 }
 function paint(now){
  c.clearRect(0,0,W,300);
  shots=shots.filter(s=>now-s.start<RISE+LIFE);
  for(const s of shots)draw(s,now-s.start);
 }
 function tick(now){
  raf=requestAnimationFrame(tick);
  if(now-last<30)return;
  if(now-last>1000)next=Math.min(next,now+400);
  last=now;
  if(now>=next){shoot(now);next=now+2300+Math.random()*900;}
  if(shots.length||dirty){paint(now);dirty=shots.length>0;}
 }
 if(still()){shoot(-RISE-700);shoot(-RISE-700);paint(0);}
 else raf=requestAnimationFrame(tick);
 return ()=>{stop();cancelAnimationFrame(raf);};
}

export const LIFE={
 circus:{build:circus,art:['/assets/scenes/life-horse.webp','/assets/scenes/life-carousel.webp','/assets/scenes/life-bulbs.webp','/assets/scenes/life-balloon.webp']},
 egypt:{build:egypt,art:['/assets/scenes/life-flame.webp','/assets/scenes/life-caravan.webp','/assets/scenes/life-cover-egypt-v2.webp']},
 paris:{build:paris,art:['/assets/scenes/life-mill.webp','/assets/scenes/life-lights-paris.webp']},
 'new-york':{build:newYork,art:['/assets/scenes/life-lights-new-york.webp']},
 fuji:{build:fuji,art:['/assets/scenes/life-smoke.webp','/assets/scenes/life-lights-fuji.webp']},
 'great-wall':{build:greatWall,art:['/assets/scenes/life-monk-v3.webp']},
 'taj-mahal':{build:tajMahal,art:['/assets/scenes/life-lantern.webp','/assets/scenes/life-lights-taj-mahal.webp']},
 london:{build:london,art:['/assets/scenes/life-eye.webp','/assets/scenes/life-cover-london.webp']},
 moscow:{build:moscow,art:['/assets/scenes/life-snow.webp','/assets/scenes/life-lights-moscow.webp','/assets/scenes/life-bell.webp','/assets/scenes/life-cover-moscow.webp']}};

export function installLife(ambient){
 let layer=null,stop=null;
 const fit=()=>{if(layer)layer.firstChild.style.transform=`scale(${ambient.clientWidth/W},${ambient.clientHeight/H})`;};
 new ResizeObserver(fit).observe(ambient);
 return function show(id){
  stop?.();stop=null;
  const old=layer;
  layer=document.createElement('div');
  layer.className='kr-life';layer.dataset.life=id;layer.setAttribute('aria-hidden','true');
  layer.append(document.createElement('div'));
  ambient.append(layer);fit();
  stop=LIFE[id].build(layer.firstChild)||null;
  if(still()){                                               // sem movimento: a mesma cena, parada
   if(old)solta(old);
   for(const a of layer.getAnimations({subtree:true}))a.pause();
   return;
  }
  layer.animate([{opacity:0},{opacity:1}],{duration:650,easing:'ease-in-out'});
  if(old)old.animate([{opacity:1},{opacity:0}],{duration:300,fill:'forwards'}).finished.finally(()=>solta(old));
 };
}
