// Raios do King. Verde, da joia do cetro: a troca de peças. Azul, da joia da coroa: o escudo em ação (pedido do dono).
// Os dois são a mesma luz: um clarão na joia e um facho que varre os rolos, preso nela enquanto o King se mexe.
// Onde fica cada joia no desenho do King, nas poses em pé. O giro do verde é fixo, em graus: 180 é para baixo.
const JEWEL={green:[.2200,.3312],blue:[.5016,.1618]},OVER=[188,176,126,112];
// O azul mira: vem do outro lado e para em cima do escudo, em AIM ms, junto com o impacto.
export const AIM=350;
export function installBeam(stage){
 // O King pode montar depois desta tela (celular lento), então é procurado na hora. Guardar a referência travava a troca.
 function spot(tone){
  const r=(stage.querySelector('.park-mascot [data-k=body]')||stage.querySelector('.park-mascot')).getBoundingClientRect(),[x,y]=JEWEL[tone];
  return [r.x+r.width*x,r.y+r.height*y];
 }
 // Centro na joia; o facho é pequeno e ampliado para não pesar na memória. `target` é o ponto da tela onde ele para.
 function shine(tone,target){
  const [x,y]=spot(tone),scale=stage.getBoundingClientRect().width/stage.offsetWidth||1,nodes=['kr-cast','kr-sweep'].map(name=>{
   const n=document.createElement('i');n.className=name+' kr-'+tone;n.setAttribute('aria-hidden','true');document.body.append(n);return n;
  }),[spark,beam]=nodes,place=([x,y])=>{for(const n of nodes){n.style.left=x+'px';n.style.top=y+'px';}};
  // O rastro do facho fica atrás do movimento: quando ele vem da direita, o desenho é espelhado.
  let turn=OVER,ms=430,stop=.78,k=520*scale/180;
  if(target){
   const aim=Math.atan2(target[0]-x,y-target[1])*180/Math.PI,to=aim<0?aim+360:aim,side=to>184?-1:1;
   turn=[to+72*side,to+62*side,to,to];ms=520;stop=AIM/ms;beam.style.scale=`${k*side} ${k}`;
  }
  beam.style.setProperty('--k',k);place([x,y]);
  const gone=n=>n.finished.catch(()=>{}).then(()=>n.effect.target.remove());
  gone(spark.animate([{transform:`scale(${.3*scale})`,opacity:1},{transform:`scale(${scale})`,opacity:1,offset:.35},{transform:`scale(${1.35*scale})`,opacity:0}],{duration:420,easing:'ease-out',fill:'both'}));
  gone(beam.animate(turn.map((r,i)=>({rotate:r+'deg',opacity:i%3?1:0,offset:[0,.12,stop,1][i]})),{duration:ms,easing:target?'linear':'cubic-bezier(.35,0,.5,1)',fill:'both'}));
  const follow=()=>{if(!beam.isConnected)return;place(spot(tone));requestAnimationFrame(follow);};requestAnimationFrame(follow);
 }
 return {spot,shine};
}
