// Escolhas (🎯), só da prévia: tela cheia, fundo e o que o próximo giro mostra (dono, 26/12: tudo na mesma aba). Não existe na versão oficial.
// Só entra aqui o que está no jogo de hoje. O que for desligado sai desta lista no mesmo dia.
const strip=x=>['/assets/symbols-v7.webp','1200% 100%',x+'% 50%'],whole=url=>[url,'contain','50% 50%'];
const shield='/assets/symbols/shield-defense-blue-cross-v1.webp',gem='/assets/symbols/gem-swap-emerald-v1.webp';
// Desenho das casas acesas, como na tabela de prêmios.
const dots=on=>whole('"data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 38 38">'+[...Array(9)].map((_,i)=>`<circle cx="${7+i%3*12}" cy="${7+Math.floor(i/3)*12}" r="${on.includes(i)?5.4:3}" fill="${on.includes(i)?'#ffd257':'#ffffff59'}"/>`).join('')+'</svg>')+'"');
const heads={tony:'/assets/tony/head.webp',ray:'/assets/ray/head-v1.webp',tucker:'/assets/tucker/head.webp'};
const GROUPS=[
 ['Primeira vez no jogo',1,[['aula','Aulas do começo',whole(gem)]]],
 ['Trinca',3,[['cape','Capa',strip(0)],['coin','Moeda',strip(54.545)],['diamond','Diamante',strip(72.727)],
  ['crown','Coroa',strip(63.636)],['chest','Tesouro',whole('/assets/symbols/treasure-chest-red-v4.webp')],['lose','Sem trinca']]],
 ['SUPER: 5 ligadas, paga ×2',4,[['blast-x','Em X',dots([0,2,4,6,8])],['blast-t','Em T',dots([0,1,2,4,7])],['blast-l','Em L',dots([0,3,6,7,8])],['blast-cross','Em cruz',dots([1,3,4,5,7])]]],
 ['MEGA: 7 ou 8 ligadas, paga ×5',4,[['seven-star','X e coluna',dots([0,1,2,4,6,7,8])],['seven-bar','X e linha',dots([0,2,3,4,5,6,8])],['seven-u','Em U',dots([0,2,3,5,6,7,8])],['seven-ring','Quadro',dots([0,1,2,3,5,6,7,8])]]],
 ['MAX: as 9 iguais, paga ×10',2,[['max','De capas',dots([0,1,2,3,4,5,6,7,8])],['spacewin','De baús',dots([0,1,2,3,4,5,6,7,8])]]],
 ['Troca de peças com a joia',3,[['swap','Troca',whole(gem)],['swap-after','Depois do prêmio',whole(gem)],['swap-super','Vira SUPER',whole(gem)],['swap-shield','Rende escudo',whole(gem)],['wheel-one','Ganhar joia',whole(gem)],['full-gem','Joias cheias',whole(gem)]]],
 ['Escudo',3,[['cedar','Escudo',whole(shield)],['cedar-chain','Escudo e trinca',whole(shield)],['full-clover','Escudos cheios',whole(shield)],['shield-tony','Barra o Tony',whole(shield)],['shield-tucker','Barra o Tucker',whole(shield)]]],
 ['Vilão ataca',3,[['tony','Tony Tiger',whole(heads.tony)],['tucker','Tucker Toucan',whole(heads.tucker)],['ray','Ray Raccoon',whole(heads.ray)]]]];
const NAMES=Object.fromEntries(GROUPS.flatMap(g=>g[2]).map(([id,label])=>[id,label]));
const CSS=`#kr-preview-picker{position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;background:#0c0218e0;font:800 14px/1.1 'Baloo 2',system-ui,sans-serif;color:#fff3c4}
#kr-preview-picker *{box-sizing:border-box}
#kr-preview-picker .card{width:min(94vw,420px);max-height:calc(100dvh - 20px);display:flex;flex-direction:column;border-radius:22px;background:linear-gradient(#5a1a86,#2a0846);box-shadow:0 0 0 3px #f0b41f,0 16px 40px #000a;overflow:hidden}
#kr-preview-picker .list{overflow-y:auto;padding:12px 14px 4px;display:grid;gap:12px}
#kr-preview-picker h2,#kr-preview-picker h3{margin:0;font:inherit;color:#ffd257}
#kr-preview-picker h2{padding:12px 14px 0;text-align:center;font-size:19px}
#kr-preview-picker h3{font-size:14px;margin-bottom:6px}
#kr-preview-picker .row{display:grid;gap:7px;grid-template-columns:repeat(var(--n),minmax(0,1fr))}
#kr-preview-picker button{font:inherit;color:inherit;cursor:pointer;border:0;border-radius:13px;min-height:44px;padding:6px 3px;background:#ffffff1a;box-shadow:inset 0 0 0 1.5px #ffd25759;display:flex;align-items:center;justify-content:center;gap:6px}
#kr-preview-picker .pic{flex-direction:column;gap:3px}
#kr-preview-picker .pic i{width:38px;height:38px;background-repeat:no-repeat;display:grid;place-items:center;font:800 26px/1 system-ui}
#kr-preview-picker button[aria-pressed=true]{color:#4a1a00;background:linear-gradient(#fff1a8,#f0a018);box-shadow:inset 0 0 0 2px #fff}
#kr-preview-picker .normal,#kr-preview-picker .tela{width:100%;font-size:16px}
#kr-preview-picker .tela{min-height:48px;gap:9px}
#kr-preview-picker .tela svg{width:22px;height:22px;fill:none;stroke:#ffd257;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}
#kr-preview-picker .aviso{margin:8px 2px 0;font-size:15px;line-height:1.35}
#kr-preview-picker .fundo{min-height:0;aspect-ratio:1;padding:0;overflow:hidden;box-shadow:0 0 0 1.5px #ffd25780}
#kr-preview-picker .fundo img{display:block;width:100%;height:100%}
#kr-preview-picker .fundo[aria-pressed=true]{box-shadow:0 0 0 4px #ffdf57}
#kr-preview-picker form{display:grid;grid-template-columns:1fr auto;gap:7px}
#kr-preview-picker input{min-width:0;padding:8px 10px;border-radius:11px;border:2px solid #d9a630;font:inherit;font-size:18px;color:#4a1a00;background:#fff9e8}
#kr-preview-picker form button{color:#4a1a00;background:linear-gradient(#ffe27a,#f0a018);box-shadow:none;padding:6px 14px}
#kr-preview-picker output{grid-column:1/-1;font-size:13px}
#kr-preview-picker .close{margin:10px 14px 14px;font-size:18px;min-height:48px;color:#fff;background:#1274ed;box-shadow:0 4px 0 #0b4a9c}
#kr-preview-pick{position:fixed;left:50%;bottom:10px;transform:translateX(-50%);z-index:99998;min-height:36px;white-space:nowrap;padding:8px 18px;border:0;border-radius:999px;font:800 15px/1 'Baloo 2',system-ui,sans-serif;color:#4a1a00;background:linear-gradient(#fff1a8,#f0a018);box-shadow:0 3px 0 #8a4a05,0 6px 14px #0006}`;
const el=(tag,props={},...kids)=>{const n=Object.assign(document.createElement(tag),props);n.append(...kids);return n;};

export function installPicker({get,set,parseBalance}){
 document.head.append(el('style',{textContent:CSS}));
 function badge(){
  document.getElementById('kr-preview-pick')?.remove();
  if(get())document.body.append(el('button',{id:'kr-preview-pick',type:'button',onclick:open,textContent:'🎯 '+NAMES[get()]+' · trocar'}));
 }
 function open(){
  document.getElementById('kr-preview-picker')?.remove();
  const root=el('div',{id:'kr-preview-picker'}),close=()=>root.remove(),list=el('div',{className:'list'});
  root.setAttribute('role','dialog');root.setAttribute('aria-label','Escolhas');root.onclick=e=>{if(e.target===root)close();};
  const status=el('output',{ariaLive:'polite'}),busy=()=>{const fc=globalThis.__fc;return fc?.cloudBusy?.()||fc?._parkCollecting;};
  const group=(title,n,...buttons)=>{const row=el('div',{className:'row'},...buttons);row.style.setProperty('--n',n);list.append(el('section',{},el('h3',{textContent:title}),row));};
  const button=(label,on,onclick,art,className='')=>{
   const b=el('button',{type:'button',onclick,className});if(on!=null)b.setAttribute('aria-pressed',String(on));
   if(className==='pic'){const i=el('i',{textContent:art?'':'✕'});i.setAttribute('aria-hidden','true');if(art)[i.style.backgroundImage,i.style.backgroundSize,i.style.backgroundPosition]=['url('+art[0]+')',art[1],art[2]];b.append(i);}
   b.append(label);return b;
  };
  const choose=id=>()=>{set(id);close();badge();};
  // Tela cheia: entra e sai. Quando o aparelho não deixa (iPhone), mostra o caminho em vez de não fazer nada. No jogo instalado, que já abre assim, não aparece.
  const app=globalThis.KingRicoApp,tela=app?.snapshot();
  if(tela&&(tela.fullscreen||!tela.displayFullscreen)){
   const aviso=el('p',{className:'aviso',hidden:true}),b=el('button',{type:'button',className:'tela',onclick:async()=>{const texto=await app.toggleFullscreen();if(!texto)return close();aviso.textContent=texto;aviso.hidden=false;}});
   aviso.setAttribute('role','status');
   b.innerHTML=`<svg viewBox="0 0 24 24" aria-hidden="true"><path d="${tela.fullscreen?'M4 9H9V4M20 9H15V4M4 15H9V20M20 15H15V20':'M9 4H4V9M15 4H20V9M9 20H4V15M15 20H20V15'}"/></svg>`;
   b.append(tela.fullscreen?'Sair da tela cheia':'Tela cheia');list.append(el('section',{},b,aviso));
  }
  // Fundo: a mesma escolha do botão ao lado da engrenagem (place-button.mjs).
  const fundos=globalThis.__fc?._fundos;
  if(fundos)group('Fundo',5,...fundos.lista.map(p=>{
   const b=el('button',{type:'button',className:'fundo',ariaLabel:p.name,onclick(){fundos.escolhe(p);close();}},el('img',{src:p.mini,alt:'',draggable:false}));
   b.setAttribute('aria-pressed',String(p===fundos.atual()));return b;
  }));
  const normal=button('Sorteio normal',!get(),choose(null));normal.classList.add('normal');list.append(normal);
  for(const [title,n,items]of GROUPS)group(title,n,...items.map(([id,label,art])=>button(label,get()===id,choose(id),art,'pic')));

  const input=el('input',{id:'kr-preview-balance',name:'balance',inputMode:'decimal',ariaLabel:'Saldo de teste'}),apply=el('button',{type:'submit',textContent:'APLICAR SALDO'});
  input.value=Number(globalThis.KingRicoCloud?.player?.balance||0).toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2});
  const form=el('form',{},input,apply,status);
  form.onsubmit=async e=>{e.preventDefault();const units=parseBalance(input.value);
   if(units==null){status.textContent='Digite um saldo válido, de 0 a 10 bilhões.';return;}
   if(busy()){status.textContent='Conclua a jogada antes de trocar o saldo.';return;}
   apply.disabled=true;
   try{await globalThis.KingRicoCloud.previewBalance(units);status.textContent='Saldo aplicado. Feche e teste o jogo.';}catch(error){status.textContent=error.message;}finally{apply.disabled=false;}
  };
  list.append(el('section',{},el('h3',{textContent:'Saldo de teste'}),form));
  root.append(el('div',{className:'card'},el('h2',{textContent:'Escolhas'}),list,el('button',{type:'button',className:'close',textContent:'FECHAR',onclick:close})));
  document.body.append(root);
 }
 globalThis.KingRicoPreviewPicker=open;
 return badge;
}
