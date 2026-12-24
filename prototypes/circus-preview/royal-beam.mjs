// Raios do King. Verde, da joia do cetro: a troca de peças. Azul, da joia da coroa: o escudo em ação (pedido do dono).
// Os dois são a mesma luz: um clarão na joia e um facho que varre os rolos, preso nela enquanto o King se mexe.
// Onde fica cada joia no desenho do King, nas poses em pé, e o giro do facho em graus: 180 é para baixo.
// O cetro fica no canto e varre para um lado; a coroa fica no meio e varre de ponta a ponta.
const JEWEL={green:{at:[.2200,.3312],turn:[188,176,126,112]},blue:{at:[.5016,.1618],turn:[232,220,140,126]}};
export function installBeam(stage){
 // O King pode montar depois desta tela (celular lento), então é procurado na hora. Guardar a referência travava a troca.
 function spot(tone){
  const r=(stage.querySelector('.park-mascot [data-k=body]')||stage.querySelector('.park-mascot')).getBoundingClientRect(),[x,y]=JEWEL[tone].at;
  return [r.x+r.width*x,r.y+r.height*y];
 }
 // Centro na joia; o facho é pequeno e ampliado para não pesar na memória.
 function shine(tone){
  const at=spot(tone),scale=stage.getBoundingClientRect().width/stage.offsetWidth||1,nodes=['kr-cast','kr-sweep'].map(name=>{
   const n=document.createElement('i');n.className=name+' kr-'+tone;n.setAttribute('aria-hidden','true');document.body.append(n);return n;
  }),[spark,beam]=nodes,place=([x,y])=>{for(const n of nodes){n.style.left=x+'px';n.style.top=y+'px';}};
  beam.style.setProperty('--k',520*scale/180);place(at);
  const gone=n=>n.finished.catch(()=>{}).then(()=>n.effect.target.remove());
  gone(spark.animate([{transform:`scale(${.3*scale})`,opacity:1},{transform:`scale(${scale})`,opacity:1,offset:.35},{transform:`scale(${1.35*scale})`,opacity:0}],{duration:420,easing:'ease-out',fill:'both'}));
  gone(beam.animate(JEWEL[tone].turn.map((r,i)=>({rotate:r+'deg',opacity:i%3?1:0,offset:[0,.12,.78,1][i]})),{duration:430,easing:'cubic-bezier(.35,0,.5,1)',fill:'both'}));
  const follow=()=>{if(!beam.isConnected)return;place(spot(tone));requestAnimationFrame(follow);};requestAnimationFrame(follow);
 }
 return {spot,shine};
}
