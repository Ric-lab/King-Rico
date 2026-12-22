// Trinca premiada. Estudo quadro a quadro em docs/ESTUDO-VFX-TRINCA.md.
// O papel dos rolos é claro e as outras casas não escurecem (pedido do dono):
// o contraste vem de um medalhão rosa de circo atrás de cada peça premiada. Festivo, nunca escuro.
const PAD=34,SCALE=1.5;

export function installTrio({cells,reduced}){
 const images=new Map(),halos=new Map();
 function picture(url){
  if(!images.has(url)){const i=new Image();i.src=url;images.set(url,i);}
  return images.get(url);
 }
 // Contorno de luz: a silhueta da própria peça, borrada em camadas. Desenhado uma vez por símbolo.
 function halo(symbol){
  const w=symbol.offsetWidth,h=symbol.offsetHeight,canvas=document.createElement('canvas');
  canvas.width=(w+PAD*2)*SCALE;canvas.height=(h+PAD*2)*SCALE;canvas.className='kr-halo';
  canvas.style.cssText='width:'+(w+PAD*2)+'px;height:'+(h+PAD*2)+'px';
  const style=getComputedStyle(symbol),url=style.backgroundImage.match(/url\("?(.+?)"?\)/)?.[1];
  if(!url)return canvas;
  const key=[url,style.backgroundPosition,style.backgroundSize,w,h].join();
  const percent=(text,k)=>parseFloat(text.split(' ')[k]??text)/100;
  const size=[w*percent(style.backgroundSize,0),h*percent(style.backgroundSize,1)];
  const place=[(w-size[0])*percent(style.backgroundPosition,0),(h-size[1])*percent(style.backgroundPosition,1)];
  const image=picture(url),paint=()=>{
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
    halos.set(key,fire);
   }
   canvas.getContext('2d').drawImage(halos.get(key),0,0);
  };
  if(image.complete&&image.naturalWidth)paint();else image.addEventListener('load',paint,{once:true});
  return canvas;
 }
 const middle=i=>[cells[i].offsetLeft+cells[i].offsetWidth/2,cells[i].offsetTop+cells[i].offsetHeight/2];
 function piece(name,[x,y],parent){
  const node=document.createElement('i');node.className=name;node.style.left=x+'px';node.style.top=y+'px';parent.append(node);return node;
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
  cells[0].parentElement.append(box);setTimeout(()=>box.remove(),1220);
 }

 // Acende tudo no mesmo instante, em tempo real: o turbo (ligado de fábrica) só encurta a espera.
 // Devolve a função que estoura as peças.
 return function ignite(winners,lines){
  const still=reduced(),layer=document.createElement('div'),parts=[];
  layer.className='kr-trio';layer.setAttribute('aria-hidden','true');
  const run=(node,frames,duration,more)=>still?null:node.animate(frames,{duration,easing:'ease-out',fill:'backwards',...more});
  for(const i of winners){
   const orb=piece('kr-orb',middle(i),layer);
   run(orb,[{scale:.55},{scale:1.08,offset:.55},{scale:1}],230);
   parts.push({i,orb});
  }
  for(const cellsOfLine of lines){
   const a=middle(cellsOfLine[0]),b=middle(cellsOfLine[2]),length=Math.hypot(b[0]-a[0],b[1]-a[1])+92,angle=Math.atan2(b[1]-a[1],b[0]-a[0]);
   const beam=piece('kr-beam',[(a[0]+b[0])/2,(a[1]+b[1])/2],layer);
   beam.style.width=length+'px';beam.style.marginLeft=-length/2+'px';beam.style.rotate=angle+'rad';
   const pulse=document.createElement('b');beam.append(pulse);
   run(beam,[{opacity:0},{opacity:1}],60);
   run(pulse,[{transform:'translateX(-90px)'},{transform:'translateX('+(length+20)+'px)',offset:.66},{transform:'translateX('+(length+20)+'px)'}],620,{iterations:Infinity,easing:'linear'});
  }
  for(const part of parts){
   const symbol=cells[part.i].firstElementChild,light=halo(symbol),at=middle(part.i);
   light.style.left=cells[part.i].offsetLeft+symbol.offsetLeft-PAD+'px';light.style.top=cells[part.i].offsetTop+symbol.offsetTop-PAD+'px';
   // A peça vem achatada pela curva do rolo; a luz acompanha.
   const bent=getComputedStyle(symbol);light.style.scale=bent.scale;light.style.rotate=bent.rotate;
   layer.append(light);part.light=light;
   part.ring=piece('kr-ring',at,layer);part.flash=piece('kr-flash',at,layer);
   run(part.flash,[{opacity:1,scale:.8},{opacity:1,scale:1,offset:.38},{opacity:0,scale:1.06}],210);
   run(part.ring,[{opacity:0,scale:.86},{opacity:1,scale:.96,offset:.16},{opacity:.85,scale:1.16,offset:.42},{opacity:0,scale:1.42}],560);
   run(light,[{opacity:0},{opacity:1}],150,{delay:70});
   run(light,[{transform:'scale(1)'},{transform:'scale(1.16)',offset:.4},{transform:'scale(1.06)'}],230,{fill:'both'});
   part.pop=run(symbol,[{transform:'scale(1)'},{transform:'scale(1.16)',offset:.4},{transform:'scale(1.06)'}],230,{fill:'both'});
  }
  cells[0].parentElement.append(layer);
  if(!still)confetti(winners);
  return pace=>{
   if(still){layer.remove();return;}
   for(const {orb,light,ring,flash,pop} of parts){
    // A mesma casa recebe a próxima peça: ela não pode herdar esta escala.
    pop.cancel();
    run(flash,[{opacity:0,scale:.7},{opacity:1,scale:1,offset:.3},{opacity:0,scale:.5}],260*pace);
    run(ring,[{opacity:1,scale:.8},{opacity:0,scale:1.5}],420*pace);
    run(light,[{opacity:1},{opacity:0}],120*pace,{fill:'both'});
    run(orb,[{scale:1},{scale:1.1,offset:.3},{scale:0}],280*pace,{fill:'both'});
   }
   for(const beam of layer.querySelectorAll('.kr-beam'))run(beam,[{opacity:1},{opacity:0}],110,{fill:'both'});
   setTimeout(()=>layer.remove(),430*pace);
  };
 };
}
