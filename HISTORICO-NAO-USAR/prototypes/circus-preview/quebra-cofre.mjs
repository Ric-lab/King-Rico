// HISTÓRICO. NÃO USAR. Quebra-cofre: a quinta joia abria um cofrinho e cinco disparos de canhão pagavam o prêmio.
// Saiu da prévia em 23/12/2026, trocado pela troca de peças do King (docs/JOGO-ATUAL.md).
// Recortes do código como era, só para saber que existiu. Este arquivo não é carregado por nada.

// ===== royal-art.mjs
// Artwork local to the preview. The same jewel and crown appear on the shot and cannon.
const gold='<linearGradient id="g" x2="0" y2="1"><stop stop-color="#fffbd1"/><stop offset=".28" stop-color="#ffce3c"/><stop offset=".64" stop-color="#ed7505"/><stop offset="1" stop-color="#ffdf59"/></linearGradient>';
const crown='<path d="M-29 -15L-14 -5 0 -23 14 -5 29 -15 21 14H-21Z" fill="url(#g)" stroke="#a4450a" stroke-width="3"/><path d="M-19 7H19" stroke="#fff0a2" stroke-width="3"/><path d="M0 -12L6 -4 0 3 -6 -4Z" fill="#ff2556"/>';
// Joia de troca: a peça dos rolos, do contador e do voo. A bola ficou só no canhão do cofrinho.
export const gem='/assets/symbols/gem-swap-emerald-v1.webp';
export const ball='/assets/symbols/royal-shot.webp';
export const pig=`<svg viewBox="0 0 300 240" role="img" aria-label="Cofrinho real"><defs>${gold}
<radialGradient id="pink" cx=".35" cy=".23" r=".8"><stop stop-color="#fff6ee"/><stop offset=".4" stop-color="#ffb4cf"/><stop offset=".8" stop-color="#fd5589"/><stop offset="1" stop-color="#a61559"/></radialGradient></defs>
<ellipse cx="150" cy="219" rx="105" ry="12" fill="#150327" opacity=".65"/>
<g stroke="#870f49" stroke-width="5" fill="url(#pink)">
<path d="M248 134C300 145 277 96 263 111S273 142 292 105" fill="none" stroke="#ff78ad" stroke-width="8"/>
<rect x="73" y="176" width="42" height="43" rx="13"/><rect x="183" y="176" width="42" height="43" rx="13"/>
<ellipse cx="150" cy="127" rx="112" ry="85"/>
<path d="M61 94Q15 1 103 60M239 94Q285 1 197 60"/>
<ellipse cx="150" cy="147" rx="49" ry="33"/></g>
<g transform="translate(150 42) scale(1.47)">${crown}</g>
${[97,203].map(x=>`<ellipse cx="${x}" cy="111" rx="11" ry="16" fill="#420e39"/><circle cx="${x-3}" cy="105" r="5" fill="white"/>`).join('')}
<ellipse cx="132" cy="147" rx="8" ry="12" fill="#a01f56"/><ellipse cx="168" cy="147" rx="8" ry="12" fill="#a01f56"/>
<path d="M70 97Q78 78 94 76" stroke="white" opacity=".8" stroke-width="7" stroke-linecap="round" fill="none"/>
<g stroke="#6e1340" stroke-width="4" fill="none" stroke-linejoin="round">
${['M150 210l12-17-13-8 9-10','M155 189l33-5 8-14 25 1','M189 181l20-26 17 2 34-26','M151 195l-33-5-11-17-28 2-6-24-31-5'].map(d=>`<path class="fracture" opacity="0" d="${d}"/>`).join('')}</g></svg>`;

// ===== royal-ui.mjs
export const bonusInfo={label:'Balas do quebra-cofre',title:'Quebra-cofre',icon:gem,image:ball,
 text:['Cada trinca vale uma bala. Junte 5 e dispare no cofrinho para ganhar moedas.','Garantido custa 5× a aposta e garante uma trinca. O prêmio pode ser menor que o custo.']};
export function openPig(fc,w,request,close,finish){
 const el=document.createElement('div');
 el.className='kr-cofre';el.setAttribute('role','dialog');el.setAttribute('aria-label','Quebra-cofre');
 el.innerHTML=`<section>QUEBRA-COFRE REAL${pig}<strong></strong><div class="kr-cannon"><img alt="" src="${ball}"><i></i></div><button>DISPARAR</button></section>`;
 document.body.append(el);
 const btn=el.querySelector('button'),target=el.querySelector('svg'),barrel=el.querySelector('i'),score=el.querySelector('strong');
 let shots=w.shots,prize=w.result?.extraUnits;
 function paint(){
  el.querySelectorAll('.fracture').forEach((n,i)=>n.setAttribute('opacity',i<shots?1:0));
  score.textContent=shots===5?'+'+money(prize/100)+' MOEDAS':'● '.repeat(5-shots)+'○ '.repeat(shots);
  if(shots>0&&shots<5)score.textContent+='  +'+money(Math.floor(w.baseUnits/10)*shots/100);
  if(shots===5){btn.textContent='RECEBER';target.style.opacity='0';barrel.style.visibility='hidden';score.style.fontSize='1.4em';score.style.translate='0 -10vh'}
 }
 paint();btn.focus();
 btn.onclick=async()=>{
  if(btn.disabled)return;
  btn.disabled=true;
  try{
   if(shots===5){
    await close();el.remove();finish();return;
   }
   const result=await request(w.id,shots+1);
   shots=result.shots;prize=result.prizeUnits;
   sound(fc,88,.32);fc.hap('lastStop');
   animate(barrel,[{translate:'0 0'},{translate:'0 20px'},{translate:'0 0'}],320);
   animate(el.querySelector('img'),[{opacity:1},{opacity:1,translate:'0 -22vh',scale:.6}],220);
   await wait(reduced()?0:215);
   sound(fc,480+shots*75);paint();
   animate(target,shots===5?[{scale:1,opacity:1},{scale:1.32,filter:'brightness(3)'},{scale:.2,opacity:0}]:[{rotate:'-6deg'},{rotate:'5deg'},{rotate:'0deg'}],390);
   if(shots===5){
    for(let i=0;i<22&&!reduced();i++){
     const coin=document.createElement('b'),a=i*Math.PI*2/22;
     coin.textContent='♛';
     coin.style.cssText='position:absolute;top:39%;left:47%;pointer-events:none;border-radius:50%;background:#ffb800;color:#b04a06;border:3px solid #fff294;width:32px;height:32px;text-shadow:none';
     el.append(coin);
     animate(coin,[{scale:0},{translate:Math.cos(a)*17+'vh '+Math.sin(a)*16+'vh',offset:.45},{translate:Math.cos(a)*24+'vh 47vh',rotate:'540deg',opacity:0}],920);
     setTimeout(()=>coin.remove(),910);
    }
    fc.sfxCoins();fc.kingSet('cheer')}
   await wait(390);
  }catch(e){score.textContent=e.message}
  finally{btn.disabled=false}
 };
}

// ===== wallet-client.js
/*
Cloud.openBonus=(fc,w,finish)=>openPig(fc,w,(wheelId,shot)=>call({action:'fire',wheelId,shot,requestId:id()}),()=>call({action:'wheel-close',wheelId:w.id,requestId:id()}),finish);
*/
// ===== model.mjs
/*
  }else if(data.action==='fire'){
   const w=park.wheel;
   if(!w||w.id!==data.wheelId||w.shots!==data.shot-1||w.shots>=5)fail('Disparo inválido.');
   w.shots++;
   result={shots:w.shots};
   if(w.shots===5){
    const extra=parkRules.bonus(park,w.id,rng);
    p.balanceUnits+=extra;p.revision++;recordBonus(park,extra);
    result.prizeUnits=extra;
   }
  }else if(data.action==='wheel-close'){
   if(!park.wheel?.result||park.wheel.id!==data.wheelId)fail('Conclua os disparos primeiro.');
   park.wheel=null;result={};
*/
// ===== royal.css
/*
 .kr-cofre{position:fixed;inset:0;z-index:99997;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 39%,#9d47d4,#28064dfc 62%,#100623);font:900 25px/1.1 'Baloo 2',sans-serif;text-align:center;color:#fff2a2;text-shadow:0 3px #862350}
 .kr-cofre section{width:min(94vw,51vh,430px);display:grid;justify-items:center;gap:1vh}
 .kr-cofre svg{width:93%;filter:drop-shadow(0 0 20px #ffb3dc70)}
 .kr-cofre button{min-width:75%;font:inherit;color:#591041;border:3px solid #fff2b6;padding:14px;border-radius:40px;background:linear-gradient(#ffed78,#ff9b13);box-shadow:0 6px #b84309}
 .kr-cofre button:disabled{filter:saturate(.6)}
 .kr-cannon{width:100%;height:16vh;position:relative;display:grid;justify-items:center;align-items:end}
 .kr-cannon i{position:relative;width:25%;height:76%;background:linear-gradient(90deg,#18073f,#a085ff 32%,#5623a9 60%,#1f063d);border-radius:12% 12% 35% 35%;border-block:1.5vh solid #ffbe28;box-shadow:0 6px #85274c}
 .kr-cannon i:before{content:'♛';position:absolute;inset:15% 0;color:#ffe06d;font-size:5vh}
 .kr-cannon i:after{content:'';position:absolute;inset:-2.5vh -12% auto;height:2vh;background:#210831;border:5px solid #ffdc64;border-radius:50%}
 .kr-cannon img{position:absolute;height:7vh;bottom:75%;opacity:0}
*/
