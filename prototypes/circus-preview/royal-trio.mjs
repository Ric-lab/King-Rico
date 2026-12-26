// Trinca premiada. Estudo quadro a quadro em docs/ESTUDO-VFX-TRINCA.md.
// O papel dos rolos é claro e as outras casas não escurecem (pedido do dono):
// o contraste vem de um medalhão rosa de circo atrás de cada peça premiada. Festivo, nunca escuro.
const PAD=34,SCALE=2;
// Explosão, em ms: juntar, inchar e abrir a grade para as nove peças novas caírem.
export const GATHER=300,SWELL=300,CLEAR=330;

// Tira uma cena da tela. Animação sem fim continua viva mesmo fora da página e segura a cena inteira na memória:
// cada trinca, esmeralda e troca de cenário ficava guardada até o jogo fechar. Por isso ela é encerrada antes de sair.
export function solta(cena){
 for(const a of cena.getAnimations({subtree:true}))if(a.effect.getTiming().iterations===Infinity)a.cancel();
 cena.remove();
}

export function installTrio({cells,reduced}){
 const images=new Map(),halos=new Map(),reels=cells[0].parentElement;
 // A luz e a peça premiada ficam numa camada na frente da moldura e sem recorte:
 // dentro dos rolos, a borda da máquina cortava o brilho das casas de canto (pedido do dono).
 const front=document.createElement('div');
 front.className='kr-front'; // As camadas de enfeite se escondem do leitor de tela; o botão da troca, não.
 reels.parentElement.querySelector('.park-reel-frame').after(front);
 for(const link of document.querySelectorAll('link[data-reel-preload]'))picture(link.href);
 function picture(url){
  if(!images.has(url)){
   const i=new Image();i.src=url;images.set(url,i);
   // A folha das peças é grande. Aberta só na hora de desenhar a luz, ela parava a tela uns 0,2 s na primeira trinca: fica aberta desde a entrada, fora da linha principal.
   fetch(url).then(r=>r.blob()).then(createImageBitmap).then(b=>{i.aberta=b;}).catch(()=>{});
  }
  return images.get(url);
 }
 // A peça com o contorno de luz: a silhueta dela borrada em camadas. Desenhado uma vez por símbolo.
 // bare: só a peça. As que a explosão arremessa vão sem luz, porque desenhar várias de uma vez travava o quadro.
 function halo(symbol,shown,bare=false){
  const w=symbol.offsetWidth,h=symbol.offsetHeight,canvas=document.createElement('canvas');
  canvas.width=(w+PAD*2)*SCALE;canvas.height=(h+PAD*2)*SCALE;canvas.className='kr-halo';
  canvas.style.cssText='width:'+(w+PAD*2)+'px;height:'+(h+PAD*2)+'px';
  const style=getComputedStyle(symbol),url=style.backgroundImage.match(/url\("?(.+?)"?\)/)?.[1];
  if(!url)return canvas;
  const key=[url,style.backgroundPosition,style.backgroundSize,w,h].join();
  const percent=(text,k)=>parseFloat(text.split(' ')[k]??text)/100;
  const image=picture(url),paint=()=>{
   // A joia usa altura "auto": sem calcular pela arte, ela sumia de dentro do medalhão.
   const wide=w*percent(style.backgroundSize,0),tall=h*percent(style.backgroundSize,1);
   const size=[wide,Number.isNaN(tall)?wide*image.naturalHeight/image.naturalWidth:tall];
   const place=[(w-size[0])*percent(style.backgroundPosition,0),(h-size[1])*percent(style.backgroundPosition,1)];
   const art=target=>{
    const s=target.getContext('2d');s.scale(SCALE,SCALE);s.translate(PAD,PAD);
    s.beginPath();s.rect(0,0,w,h);s.clip();s.drawImage(image.aberta||image,...place,...size);
   };
   if(bare){art(canvas);return;}
   if(!halos.has(key)){
    const shape=document.createElement('canvas');
    shape.width=canvas.width;shape.height=canvas.height;art(shape);
    const fire=document.createElement('canvas'),f=fire.getContext('2d');
    fire.width=canvas.width;fire.height=canvas.height;
    // Só a sombra cai dentro da tela: sobra a luz, sem a peça.
    const away=canvas.width*2;f.shadowOffsetX=away;
    for(const [color,blur,times] of [['#ffd21f',10,1],['#ffe75c',5,2],['#fffbe0',2.5,4]]){
     f.shadowColor=color;f.shadowBlur=blur*SCALE;
     for(let k=0;k<times;k++)f.drawImage(shape,-away,0);
    }
    f.shadowOffsetX=0;f.shadowOffsetY=4*SCALE;f.shadowBlur=3*SCALE;f.shadowColor='#7a1d4a80';f.drawImage(shape,0,0);
    halos.set(key,fire);
   }
   canvas.getContext('2d').drawImage(halos.get(key),0,0);shown();
  };
  if(image.complete&&image.naturalWidth)paint();else image.addEventListener('load',paint,{once:true});
  return canvas;
 }
 const numbers=scale=>{const [x,y=x]=scale==='none'?[1]:scale.split(' ').map(Number);return [x,y];};
 // A coluna vai junto: o ajuste fino dela (royal-grid.mjs) é o mesmo da casa, senão a luz sai do centro.
 const middle=i=>[cells[i].offsetLeft+cells[i].offsetWidth/2,cells[i].offsetTop+cells[i].offsetHeight/2,i%3];
 function piece(name,[x,y,column],parent){
  const node=document.createElement('i');node.className=name;node.style.left=x+'px';node.style.top=y+'px';node.style.translate=`var(--kr-x${column},0)`;parent.append(node);return node;
 }

 const run=(node,frames,duration,more)=>!node||reduced()?null:node.animate(frames,{duration,easing:'ease-out',fill:'backwards',...more});
 // A camada da frente acompanha os rolos, com o zoom que eles tiverem agora.
 function fit(){
  const box=getComputedStyle(reels);
  for(const k of ['left','top','width','height','transform','transformOrigin'])front.style[k]=box[k];
 }
 // Traz a peça da casa para a frente, no mesmo tamanho e curva que ela tem no rolo, para não pular.
 function lift(i,layer,shown){
  const cell=cells[i],symbol=cell.firstElementChild,light=halo(symbol,shown),bent=getComputedStyle(symbol),own=numbers(bent.scale),around=numbers(getComputedStyle(cell).scale);
  light.style.left=cell.offsetLeft+symbol.offsetLeft-PAD+'px';light.style.top=cell.offsetTop+symbol.offsetTop-PAD+'px';light.style.translate=`var(--kr-x${i%3},0)`;
  light.style.scale=own[0]*around[0]+' '+own[1]*around[1];light.style.rotate=bent.rotate;
  layer.append(light);return light;
 }

 // O selo ×N da casa, por cima do medalhão que a cobre.
 function tag(i,layer){
  const cell=cells[i];if(!cell.dataset.boost)return;
  const node=piece('kr-tag',[cell.offsetLeft+cell.offsetWidth,cell.offsetTop,i%3],layer);node.textContent=node.dataset.boost=cell.dataset.boost;
 }
 const PAPER=['#ff3f9e','#ffd21f','#27c4ff','#8b45ff','#3ddc84','#ff7a1a'];
 function confetti(winners,power=1){
  const box=document.createElement('div'),each=Math.max(4,Math.floor(36*power/winners.length));let k=0;
  box.className='kr-confete';box.setAttribute('aria-hidden','true');
  for(const i of winners)for(let n=0;n<each;n++,k++){
   const paper=piece('',middle(i),box),angle=-Math.PI/2+(n/(each-1)-.5)*2.6+(Math.random()-.5)*.4,force=(70+Math.random()*80)*power;
   const x=Math.cos(angle)*force,y=Math.sin(angle)*force,turn=(Math.random()<.5?-1:1)*(300+Math.random()*400);
   paper.style.background=PAPER[k%PAPER.length];
   paper.animate([{transform:'translate(0,0) scale(.4)',opacity:1,easing:'cubic-bezier(.1,.7,.4,1)'},
    {transform:`translate(${x}px,${y}px) rotate(${turn*.4}deg) scale(1)`,opacity:1,offset:.32,easing:'cubic-bezier(.5,0,.9,.6)'},
    {transform:`translate(${x*1.35}px,${y+190}px) rotate(${turn}deg) scaleX(.4)`,opacity:0}],{duration:950+Math.random()*250,fill:'both'});
  }
  front.append(box);setTimeout(()=>box.remove(),1220);
 }

 function sparks(at,layer,pace){
  for(let k=0;k<8;k++){
   const spark=piece('kr-spark',at,layer),a=k*Math.PI/4;
   spark.animate([{transform:'scale(1)'},{transform:`translate(${Math.cos(a)*70}px,${Math.sin(a)*70}px) scale(.2)`,opacity:0}],{duration:420*pace,easing:'ease-out',fill:'both'});
  }
 }

 // Medalhão, anel e clarão nunca passam de 102%: as casas distam 128 px e, numa linha, os vizinhos acendem juntos.
 // O impacto vem do clarão e da peça, que ainda salta; não de um medalhão por cima do outro.
 // Acende tudo no mesmo instante, em tempo real: o turbo (ligado de fábrica) só encurta a espera.
 // Devolve a função que estoura as peças.
 function ignite(winners,lines){
  const still=reduced(),layer=document.createElement('div'),parts=[];
  let gone=false;
  layer.className='kr-trio';layer.setAttribute('aria-hidden','true');
  for(const i of winners){
   const orb=piece('kr-orb',middle(i),layer);
   run(orb,[{scale:.55},{scale:1.02,offset:.55},{scale:1}],230);
   parts.push({i,orb,ring:piece('kr-ring',middle(i),layer),flash:piece('kr-flash',middle(i),layer)});
  }
  for(const cellsOfLine of lines){
   const a=middle(cellsOfLine[0]),b=middle(cellsOfLine[2]),length=Math.hypot(b[0]-a[0],b[1]-a[1])+92,angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
   const beam=piece('kr-beam',[(a[0]+b[0])/2,(a[1]+b[1])/2,(a[2]+b[2])/2],layer);
   beam.style.width=length+'px';beam.style.marginLeft=-length/2+'px';beam.style.rotate=angle+'rad';
   const pulse=document.createElement('b');beam.append(pulse);
   run(beam,[{opacity:0},{opacity:1}],60);
   run(pulse,[{transform:'translateX(-90px)'},{transform:'translateX('+(length+20)+'px)',offset:.66},{transform:'translateX('+(length+20)+'px)'}],620,{iterations:Infinity,easing:'linear'});
  }
  for(const part of parts){
   const cell=cells[part.i],light=lift(part.i,layer,()=>{if(!gone)cell.classList.add('kr-out');});
   part.light=light;
   run(part.flash,[{opacity:1,scale:.8},{opacity:1,scale:1,offset:.38},{opacity:0,scale:1.02}],210);
   run(part.ring,[{opacity:0,scale:.86},{opacity:1,scale:.96,offset:.16},{opacity:.85,scale:1,offset:.42},{opacity:0,scale:1.02}],560);
   tag(part.i,layer);
   run(light,[{transform:'scale(1)'},{transform:'scale(1.12)',offset:.4},{transform:'scale(1)'}],230,{fill:'both'});
  }
  fit();front.append(layer);
  if(!still)confetti(winners);
  // A peça some e dá lugar à próxima: escudo e joia também.
  const burst=pace=>{
   // Desenho que chegasse depois daqui esconderia a peça nova da casa.
   gone=true;
   const back=()=>solta(layer);
   if(still){back();return;}
   for(const {i,orb,light,ring,flash} of parts){
    sparks(middle(i),layer,pace);
    run(flash,[{opacity:0,scale:.7},{opacity:1,scale:1,offset:.3},{opacity:0,scale:.5}],260*pace);
    run(ring,[{opacity:1,scale:.8},{opacity:0,scale:1.02}],420*pace);
    run(light,[{transform:'scale(1)'},{transform:'scale(1.12)',offset:.3},{transform:'scale(.1)',opacity:0}],360*pace,{fill:'both'});
    run(orb,[{scale:1},{scale:1.02,offset:.3},{scale:0}],280*pace,{fill:'both'});
   }
   for(const beam of layer.querySelectorAll('.kr-beam'))run(beam,[{opacity:1},{opacity:0}],110,{fill:'both'});
   setTimeout(back,430*pace);
  };
  burst.blast=(blast,boom)=>explode(blast,boom);
  return burst;

  // Peças ligadas (SUPER, MEGA e MAX): correm para o cruzamento, uma só incha, pula para o meio e estoura a grade inteira.
  // No MEGA e no MAX elas vêm em redemoinho, a peça incha mais tempo e o estouro é duplo; no MAX, triplo.
  // Sempre no meio: alcança as nove casas por igual e não cobre o King nem o botão.
  // Em tempo real também no turbo: é o momento mais raro da tela e precisa dar tempo de ver.
  async function explode({cells:joined,center,times},boom){
   gone=true;
   if(still){boom();solta(layer);return;}
   const grand=times>=5,gather=grand?460:GATHER,swell=grand?640:SWELL;
   const meet=middle(center),heart=middle(4),jump=[heart[0]-meet[0],heart[1]-meet[1]],hero=parts.find(p=>p.i===center),others=[];
   const later=ms=>new Promise(resolve=>setTimeout(resolve,ms)),end={fill:'both'};
   cells.forEach((cell,i)=>{
    if(joined.includes(i)||i===4)return; // A do meio some debaixo da peça que pulou para lá.
    const own=parts.find(p=>p.i===i)?.light;
    if(own)others.push({i,light:own});
    else{
     const symbol=cell.firstElementChild,light=halo(symbol,null,true);
     light.style.cssText+=`;left:${cell.offsetLeft+symbol.offsetLeft-PAD}px;top:${cell.offsetTop+symbol.offsetTop-PAD}px;translate:var(--kr-x${i%3},0);visibility:hidden`;
     layer.append(light);others.push({i,light});
    }
   });
   for(const {orb,ring,flash} of parts)for(const n of [orb,ring,flash])run(n,[{opacity:1},{opacity:0}],180,end);
   for(const beam of layer.querySelectorAll('.kr-beam'))run(beam,[{opacity:1},{opacity:0}],110,end);
   for(const {i,light} of parts)if(joined.includes(i)&&i!==center){
    const at=middle(i),x=meet[0]-at[0],y=meet[1]-at[1];
    if(grand)run(light,Array.from({length:11},(_,k)=>{
     const u=k/10,a=u*u*Math.PI*1.3,r=(1-u)*(1+.35*Math.sin(u*Math.PI)),c=Math.cos(a)*r,s=Math.sin(a)*r;
     return {transform:`translate(${x-x*c+y*s}px,${y-y*c-x*s}px) scale(${1.1-u*.5})`,opacity:k<10?1:0};
    }),gather,{...end,easing:'ease-in'});
    else run(light,[{transform:'none'},{transform:`translate(${-x*.09}px,${-y*.09}px) scale(1.08)`,offset:.3},{transform:`translate(${x}px,${y}px) scale(.62)`,opacity:1,offset:.94},{transform:`translate(${x}px,${y}px) scale(.5)`,opacity:0}],gather,{...end,easing:'ease-in'});
   }
   const core=piece('kr-core',meet,layer),leap=u=>{const t=Math.min(1,u*1.5),s=t*t*(3-2*t);return `translate(${jump[0]*s}px,${jump[1]*s}px)`;};
   hero.light.style.zIndex=1;
   run(core,[{opacity:0,scale:.3},{opacity:.9,scale:1}],gather,end);
   const shake=[0,1,-1,1,-1,1,-1,1,-1].map((side,k)=>({transform:`${leap(k/8)} scale(${(1.08+k*(grand?.12:.075)).toFixed(3)}) rotate(${side*(2+k*.55)}deg)`,filter:`brightness(${(1+k*.07).toFixed(2)})`}));
   run(hero.light,[{transform:'none'},{transform:'scale(1.08)',filter:'brightness(1)'}],gather,end);
   await later(gather);
   run(hero.light,shake,swell,{...end,easing:'linear'});
   run(core,shake.map((_,k)=>({transform:`${leap(k/8)} scale(${1+k*(grand?.17:.095)})`,opacity:.9+k*.0125})),swell,{...end,easing:'linear'});
   await later(swell);
   boom();hero.light.remove();core.remove();
   cells.forEach(cell=>cell.classList.add('kr-out'));
   run(piece('kr-rays',heart,layer),[{opacity:1,scale:.4},{opacity:1,scale:4.4,rotate:'9deg',offset:.42},{opacity:0,scale:5.6,rotate:'16deg'}],600,end);
   for(const wait of [0,90])run(piece('kr-wave',heart,layer),[{opacity:1,scale:.2},{opacity:1,scale:3.5,offset:.55},{opacity:0,scale:4.8}],540,{...end,delay:wait});
   for(let k=0;k<14;k++){
    const a=k*Math.PI/7+(Math.random()-.5)*.3,far=(k%2?150:205)+Math.random()*40;
    run(piece('kr-puff',heart,layer),[{transform:'scale(.4)'},{transform:`translate(${Math.cos(a)*far*.85}px,${Math.sin(a)*far*.85}px) rotate(${k*31}deg) scale(${k%2?1.8:1.3})`,offset:.36,easing:'ease-in'},{transform:`translate(${Math.cos(a)*far}px,${Math.sin(a)*far-24}px) rotate(${k*31+40}deg) scale(0)`}],460+Math.random()*180,end);
   }
   for(const {i,light} of others){
    const at=middle(i),x=at[0]-heart[0],y=at[1]-heart[1],far=(330+Math.random()*90)/Math.hypot(x,y),turn=(x<0||!x&&i%2?-1:1)*(220+Math.random()*160);
    light.style.visibility='visible';light.style.zIndex=2;
    run(light,[{transform:'none',opacity:1},{transform:`translate(${x*far*.7}px,${y*far*.7-40}px) rotate(${turn*.55}deg) scale(1.18)`,opacity:1,offset:.4,easing:'ease-in'},{transform:`translate(${x*far}px,${y*far+90}px) rotate(${turn}deg) scale(.2)`,opacity:.4}],520,end);
   }
   run(piece('kr-boom',heart,layer),[{opacity:1,scale:.4},{opacity:1,scale:3.2,offset:.2},{opacity:0,scale:4.1}],430,end);
   confetti([4],2);
   // Segundo estouro do MEGA e do MAX: outro clarão, duas ondas largas e mais papel, já de fora da grade.
   if(grand){
    const again={...end,delay:250};
    run(piece('kr-rays',heart,layer),[{opacity:0,scale:.5,rotate:'40deg'},{opacity:1,scale:1,rotate:'38deg',offset:.05},{opacity:1,scale:5.2,rotate:'22deg',offset:.45},{opacity:0,scale:7,rotate:'10deg'}],760,again);
    for(const wait of [250,350,460])run(piece('kr-wave',heart,layer),[{opacity:0,scale:.2},{opacity:1,scale:.5,offset:.05},{opacity:1,scale:4.6,offset:.55},{opacity:0,scale:6.4}],680,{...end,delay:wait});
    run(piece('kr-boom',heart,layer),[{opacity:0,scale:.5},{opacity:1,scale:1,offset:.05},{opacity:1,scale:3.6,offset:.22},{opacity:0,scale:4.8}],520,again);
    setTimeout(()=>confetti([0,2,6,8],2.4),250);
    if(times===10){
     const last={...end,delay:550};
     run(piece('kr-rays',heart,layer),[{opacity:0,scale:.6},{opacity:1,scale:1.2,offset:.05},{opacity:1,scale:6,rotate:'24deg',offset:.45},{opacity:0,scale:8,rotate:'38deg'}],820,last);
     for(const wait of [550,640])run(piece('kr-wave',heart,layer),[{opacity:0,scale:.2},{opacity:1,scale:.6,offset:.05},{opacity:1,scale:5.4,offset:.55},{opacity:0,scale:7.4}],720,{...end,delay:wait});
     run(piece('kr-boom',heart,layer),[{opacity:0,scale:.5},{opacity:1,scale:1.2,offset:.05},{opacity:1,scale:4,offset:.22},{opacity:0,scale:5.4}],560,last);
     setTimeout(()=>confetti([1,3,5,7],2.8),550);
    }
   }
   setTimeout(()=>solta(layer),times===10?1600:grand?1240:720);
   await later(CLEAR);
  }
 }
 return Object.assign(ignite,{kit:{middle,piece,lift,front,fit,run,tag}});
}
