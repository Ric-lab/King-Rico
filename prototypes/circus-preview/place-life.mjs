// Um movimento por lugar, e só um: devagar, atrás da máquina, sem disputar atenção com os rolos.
// Tudo é medido no quadro da arte (863 × 1823) e estica junto com ela.
// Caminhos por extenso: o empacotador do Pages e a busca por arte órfã leem estes textos.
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

function circus(frame){
 // Trapezista: vai e vem devagar, e as pernas chegam um pouco antes do corpo.
 const time=4200,parts=24,swing=q=>Math.cos(q/parts*Math.PI*2);
 const pivot=piece(frame,{x:462,y:-150,w:0,h:0});
 for(const x of [-19.8,18])piece(pivot,{x,y:0,w:1.8,h:200,css:'background:#ffe6b0;'});
 acted(piece(pivot,{x:-59,y:196,w:118,h:118,art:'/assets/scenes/life-trapeze.webp'}),7,Array.from({length:parts},(_,q)=>[Math.round(3+3*swing(q+2)),time/parts]));
 forever(pivot,Array.from({length:parts+1},(_,q)=>({transform:`rotate(${(-12*swing(q)).toFixed(3)}deg)`,offset:q/parts})),time);
}

function egypt(frame){
 // Três camelos seguem a crista da duna, da direita para a esquerda.
 const crest=[[800,181],[740,178],[650,179],[560,184],[480,197],[400,212],[330,219]];
 for(let k=0;k<3;k++){
  const camel=piece(frame,{x:-29,y:-43,w:58,h:44,art:'/assets/scenes/life-camel.webp',css:'background-size:800% 100%;'});
  forever(camel,crest.map(([x,y])=>({transform:`translate(${x}px,${y}px)`,offset:(800-x)/470})),46000,{delay:-9000-k*6200});
  forever(camel,[{backgroundPosition:'0% 0'},{backgroundPosition:'114.2857% 0'}],1500,{easing:'steps(8)',delay:-k*430});
 }
}

function paris(frame){
 // Farol na ponta da torre: dois fachos opostos que giram; de lado são compridos, de frente viram brilho.
 // A luz some antes das árvores dos cantos, que ficam na frente da torre.
 const sky=piece(frame,{x:0,y:0,w:W,h:140,css:'-webkit-mask:linear-gradient(90deg,#0000 60px,#000 260px,#000 716px,#0000 780px);mask:linear-gradient(90deg,#0000 60px,#000 260px,#000 716px,#0000 780px);'});
 const lamp=piece(sky,{x:628,y:41,w:0,h:0});
 const turn=Array.from({length:25},(_,i)=>{const a=i/24*Math.PI*2;return {transform:`rotate(${(-5*Math.cos(a)).toFixed(2)}deg) scaleX(${Math.cos(a).toFixed(4)})`,offset:i/24};});
 const beams=piece(lamp,{x:-640,y:-46,w:1280,h:92,css:'background:linear-gradient(90deg,#fff2b000,#fff2b04d 26%,#fff6cce6 50%,#fff2b04d 74%,#fff2b000);clip-path:polygon(0 0,50% 47%,100% 0,100% 100%,50% 53%,0 100%);'});
 forever(beams,turn,11000);
 const glow=piece(lamp,{x:-34,y:-34,w:68,h:68,css:'border-radius:50%;background:radial-gradient(circle,#fffbe0 0 12%,#ffe9a0b0 28%,#ffe08a00 70%);'});
 forever(glow,Array.from({length:13},(_,i)=>{const a=i/12*Math.PI*2;return {transform:`scale(${(.62+.5*Math.sin(a)**2).toFixed(3)})`,opacity:(.7+.3*Math.sin(a)**2).toFixed(3),offset:i/12};}),11000);
}

function fuji(frame){
 // Fumaça mansa saindo da cratera, levada pelo vento.
 for(let k=0;k<5;k++)forever(piece(frame,{x:505-44,y:80-44,w:88,h:88,art:'/assets/scenes/life-smoke.webp'}),[
  {transform:'translate(0,14px) scale(.25)',opacity:0,offset:0},
  {transform:'translate(5px,-6px) scale(.5)',opacity:1,offset:.16},
  {transform:'translate(36px,-36px) scale(1)',opacity:.8,offset:.55},
  {transform:'translate(98px,-64px) scale(1.55)',opacity:0,offset:1}],10500,{delay:-k*2100});
}

// Guarda, dois socos, garça e chute, com pausa em cada golpe.
const KATA=Array.from({length:19},(_,k)=>[k,({0:900,3:460,6:460,10:1100,13:420})[k]||85]);
function greatWall(frame){
 // Monge treinando no mirante, a pedido do dono; ao fundo, um bando pequeno cruza o céu de vez em quando.
 acted(piece(frame,{x:446,y:63,w:98,h:89,art:'/assets/scenes/life-monk.webp'}),19,KATA);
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
}

function london(frame){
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

// Mastiga, olha para o jogador, mexe a orelha, volta e abaixa o pescoço.
const GRAZE=[[0,1500],[1,170],[2,170],[3,170],[1,170],[2,170],[3,170],[0,900],[4,110],[5,110],[6,110],[7,1300],[8,190],[7,220],[8,190],[7,900],[9,190],[7,190],[9,190],[7,700],[6,110],[5,110],[4,110],[0,900],[10,220],[11,1400],[10,220]];
function machuPicchu(frame){
 acted(piece(frame,{x:437,y:79,w:81,h:81,art:'/assets/scenes/life-llama.webp'}),12,GRAZE);
}

// Fogos de verdade: sobem, estouram e caem, um de cada vez, longe da estátua.
export const BURSTS=[[492,62,58,'#ffb52e','#fff0a8'],[150,40,60,'#ff4f9a','#ffc4dc'],[742,40,50,'#38d6ff','#d4f8ff'],[352,36,52,'#7dff8a','#e4ffd8'],[500,92,50,'#c46bff','#f0d4ff'],[96,130,46,'#ffb52e','#fff0a8']];
function newYork(frame){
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
 return ()=>cancelAnimationFrame(raf);
}

export const LIFE={
 circus:{build:circus,art:['/assets/scenes/life-trapeze.webp']},
 egypt:{build:egypt,art:['/assets/scenes/life-camel.webp']},
 paris:{build:paris,art:[]},
 'new-york':{build:newYork,art:[]},
 fuji:{build:fuji,art:['/assets/scenes/life-smoke.webp']},
 'great-wall':{build:greatWall,art:['/assets/scenes/life-monk.webp']},
 'taj-mahal':{build:tajMahal,art:['/assets/scenes/life-lantern.webp']},
 london:{build:london,art:[]},
 'machu-picchu':{build:machuPicchu,art:['/assets/scenes/life-llama.webp']}};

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
   old?.remove();
   for(const a of layer.getAnimations({subtree:true}))a.pause();
   return;
  }
  layer.animate([{opacity:0},{opacity:1}],{duration:650,easing:'ease-in-out'});
  if(old)old.animate([{opacity:1},{opacity:0}],{duration:300,fill:'forwards'}).finished.finally(()=>old.remove());
 };
}
