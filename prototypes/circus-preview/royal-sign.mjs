// "SUPER ×2", "MEGA ×5" e "MAX ×10" sobre a grade vazia, logo depois da explosão. O prêmio já veio confirmado; aqui só se mostra.
// Cada letra entra com a sua nota (royal-coins.mjs). O ×N mergulha no visor e o número cresce na frente do jogador.
// Tempos em milissegundos depois do estouro. O dono precisa ver: tempo real também no turbo.
// word: centro, altura e inclinação de cada letra, em casas. size e two: célula da letra e do ×N, em casas.
// drop: altura do centro do ×N, em casas.
export const SIGN={
 2:{name:'SUPER',art:'super',size:1.34,two:1.8,drop:.66,letter:70,first:60,number:460,hold:1250,dive:340,
  word:[[-1.05,.09,-6],[-.52,.02,-3],[.01,0,0],[.52,.02,3],[1.02,.09,6]]},
 // MEGA e MAX esperam o segundo estouro e ficam mais tempo no palco.
 5:{name:'MEGA',art:'mega',size:1.44,two:2.1,drop:.72,letter:90,first:380,number:960,hold:2150,dive:380,
  word:[[-.93,.06,-6],[-.28,0,-2],[.33,0,2],[.99,.06,6]]},
 10:{name:'MAX',art:'max',size:1.72,two:2.6,drop:.76,letter:130,first:380,number:1000,hold:2600,dive:420,
  word:[[-.83,.05,-6],[.09,0,0],[.91,.05,6]]}
};
for(const s of Object.values(SIGN))new Image().src=`/assets/machine/${s.art}-letters.webp`;

export function installSign(target,reduced){
 return function sign(stand,times,{dive,land}){
  const s=SIGN[times],m=stand.getBoundingClientRect(),el=document.createElement('div'),still=reduced();
  el.className='kr-sign';el.dataset.times=times;el.setAttribute('aria-hidden','true');
  el.style.cssText=`left:${m.x+m.width/2}px;top:${m.y+m.height/2}px;font-size:${m.width}px;--art:url('/assets/machine/${s.art}-letters.webp');--n:${s.word.length};--size:${s.size}em;--two:${s.two}em;--drop:${s.drop}em`;
  el.innerHTML='<u></u>'+s.word.map(([x,y],k)=>`<i style="--d:${k};--x:${x}em;--y:${y-.46}em"></i>`).join('')+'<b></b>';
  document.body.append(el);
  const [rays,...letters]=el.children,two=letters.pop(),later=ms=>new Promise(resolve=>setTimeout(resolve,ms));
  const run=(node,frames,duration,more)=>still?null:node.animate(frames,{duration,easing:'ease-out',fill:'both',...more});
  const tilt=k=>` rotate(${s.word[k][2]}deg)`;
  letters.forEach((n,k)=>{
   n.style.transform=tilt(k);
   run(n,[{transform:'translateY(-.9em) scale(2)'+tilt(k),opacity:0},{transform:'translateY(.04em) scale(.86)'+tilt(k),opacity:1,offset:.5},{transform:'scale(1.12)'+tilt(k),offset:.76},{transform:tilt(k)}],300,{delay:s.first+k*s.letter});
   // Uma onda passa pelas letras quando o ×N bate; no MEGA e no MAX ela passa duas vezes.
   for(let wave=0;wave<(times>=5?2:1);wave++)run(n,[{translate:'0 0'},{translate:'0 -.13em',offset:.45},{translate:'0 0'}],280,{delay:s.number+300+wave*520+k*55,fill:'none'});
  });
  run(rays,[{opacity:0,scale:.3},{opacity:1,scale:1,rotate:'8deg',offset:.25},{opacity:1,scale:1.06,rotate:'34deg'}],s.hold,{easing:'linear'});
  // Nasce pequeno e transparente, não em escala 0: de 0, o navegador guarda a arte em 1 ponto e mostra um quadrado esticado.
  run(two,[{transform:'scale(.25) rotate(-24deg)',opacity:0},{transform:'scale(.6) rotate(-14deg)',opacity:1,offset:.16},{transform:'scale(1.38) rotate(7deg)',offset:.58},{transform:'scale(.94)',offset:.8},{transform:'scale(1)'}],340,{delay:s.number});
  run(two,[{scale:1},{scale:1.1},{scale:1}],330,{delay:s.number+420,fill:'none',iterations:times>=5?2:1});
  const shown=later(s.hold);
  const landed=shown.then(async()=>{
   if(!still){
    dive();
    letters.forEach((n,k)=>run(n,[{transform:tilt(k),opacity:1},{transform:'translateY(-.25em) scale(1.08)'+tilt(k),opacity:1,offset:.35},{transform:'translateY(.1em) scale(.2)'+tilt(k),opacity:0}],240,{delay:k*18}));
    run(rays,[{opacity:1},{opacity:0,scale:.6}],240);
    const a=two.getBoundingClientRect(),b=target.getBoundingClientRect(),x=b.x+b.width/2-a.x-a.width/2,y=b.y+b.height/2-a.y-a.height/2;
    run(two,[{transform:'scale(1)'},{transform:'translateY(-.12em) scale(1.22)',offset:.3,easing:'ease-in'},{transform:`translate(${x}px,${y}px) scale(.34)`}],s.dive);
    await later(s.dive);
   }
   el.remove();land();
  });
  return {shown,landed};
 };
}
