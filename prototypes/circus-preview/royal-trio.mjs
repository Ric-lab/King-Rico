// Trinca premiada. Estudo quadro a quadro em docs/ESTUDO-VFX-TRINCA.md.
// O papel dos rolos é claro e as outras casas não escurecem (pedido do dono):
// o contraste vem de um medalhão rosa de circo atrás de cada peça premiada. Festivo, nunca escuro.
const PAD=34,SCALE=2;

export function installTrio({cells,reduced}){
 const images=new Map(),halos=new Map(),reels=cells[0].parentElement;
 // A luz e a peça premiada ficam numa camada na frente da moldura e sem recorte:
 // dentro dos rolos, a borda da máquina cortava o brilho das casas de canto (pedido do dono).
 const front=document.createElement('div');
 front.className='kr-front';front.setAttribute('aria-hidden','true');
 reels.parentElement.querySelector('.park-reel-frame').after(front);
 for(const link of document.querySelectorAll('link[data-reel-preload]'))picture(link.href);
 function picture(url){
  if(!images.has(url)){const i=new Image();i.src=url;images.set(url,i);}
  return images.get(url);
 }
 // A peça com o contorno de luz: a silhueta dela borrada em camadas. Desenhado uma vez por símbolo.
 function halo(symbol,shown){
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
   if(!halos.has(key)){
    const shape=document.createElement('canvas'),s=shape.getContext('2d');
    shape.width=canvas.width;shape.height=canvas.height;s.scale(SCALE,SCALE);s.translate(PAD,PAD);
    s.beginPath();s.rect(0,0,w,h);s.clip();s.drawImage(image,...place,...size);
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

 const PAPER=['#ff3f9e','#ffd21f','#27c4ff','#8b45ff','#3ddc84','#ff7a1a'];
 function confetti(winners){
  const box=document.createElement('div'),each=Math.max(4,Math.floor(36/winners.length));let k=0;
  box.className='kr-confete';box.setAttribute('aria-hidden','true');
  for(const i of winners)for(let n=0;n<each;n++,k++){
   const paper=piece('',middle(i),box),angle=-Math.PI/2+(n/(each-1)-.5)*2.6+(Math.random()-.5)*.4,force=70+Math.random()*80;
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
 return function ignite(winners,lines){
  const still=reduced(),layer=document.createElement('div'),parts=[];
  let gone=false;
  layer.className='kr-trio';layer.setAttribute('aria-hidden','true');
  const run=(node,frames,duration,more)=>still?null:node.animate(frames,{duration,easing:'ease-out',fill:'backwards',...more});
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
   const cell=cells[part.i],symbol=cell.firstElementChild,light=halo(symbol,()=>{if(!gone)cell.classList.add('kr-out');});
   light.style.left=cell.offsetLeft+symbol.offsetLeft-PAD+'px';light.style.top=cell.offsetTop+symbol.offsetTop-PAD+'px';light.style.translate=`var(--kr-x${part.i%3},0)`;
   // Mesmo tamanho e mesma curva que a peça tem no rolo, para ela não pular ao vir para a frente.
   const bent=getComputedStyle(symbol),own=numbers(bent.scale),around=numbers(getComputedStyle(cell).scale);
   light.style.scale=own[0]*around[0]+' '+own[1]*around[1];light.style.rotate=bent.rotate;
   layer.append(light);part.light=light;
   run(part.flash,[{opacity:1,scale:.8},{opacity:1,scale:1,offset:.38},{opacity:0,scale:1.02}],210);
   run(part.ring,[{opacity:0,scale:.86},{opacity:1,scale:.96,offset:.16},{opacity:.85,scale:1,offset:.42},{opacity:0,scale:1.02}],560);
   if(cell.dataset.boost)piece('kr-tag',[cell.offsetLeft+cell.offsetWidth,cell.offsetTop,part.i%3],layer).textContent=cell.dataset.boost;
   run(light,[{transform:'scale(1)'},{transform:'scale(1.12)',offset:.4},{transform:'scale(1)'}],230,{fill:'both'});
  }
  const box=getComputedStyle(reels);
  for(const k of ['left','top','width','height','transform','transformOrigin'])front.style[k]=box[k];
  front.append(layer);
  if(!still)confetti(winners);
  // stay: a peça continua na casa (escudo). Nas outras ela some e dá lugar à próxima.
  return (pace,stay=false)=>{
   // Desenho que chegasse depois daqui esconderia a peça nova da casa.
   gone=true;
   const back=()=>{if(stay)for(const {i} of parts)cells[i].classList.remove('kr-out');layer.remove();};
   if(still){back();return;}
   for(const {i,orb,light,ring,flash} of parts){
    sparks(middle(i),layer,pace);
    run(flash,[{opacity:0,scale:.7},{opacity:1,scale:1,offset:.3},{opacity:0,scale:.5}],260*pace);
    run(ring,[{opacity:1,scale:.8},{opacity:0,scale:1.02}],420*pace);
    run(light,[{transform:'scale(1)'},{transform:'scale(1.12)',offset:.3},stay?{transform:'scale(1)'}:{transform:'scale(.1)',opacity:0}],360*pace,{fill:'both'});
    run(orb,[{scale:1},{scale:1.02,offset:.3},{scale:0}],280*pace,{fill:'both'});
   }
   for(const beam of layer.querySelectorAll('.kr-beam'))run(beam,[{opacity:1},{opacity:0}],110,{fill:'both'});
   setTimeout(back,430*pace);
  };
 };
}
