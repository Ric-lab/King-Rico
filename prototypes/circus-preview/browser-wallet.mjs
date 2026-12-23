import {createPreview,compact} from './model.mjs';
const KEY='kingRico.cascata.v1',networkFetch=globalThis.fetch.bind(globalThis);
let tail=Promise.resolve();
// Giros montados. O seletor do menu (🎯) vale até trocar ou recarregar; ?demo=nome vale para o primeiro giro.
// Símbolos: 0 diamante · 2 moeda · 5 escudo · 6 coroa · 8 baú · 10 capa · 11 bala · 12 Tony · 13 Tucker · 14 Ray.
const trio=s=>{const f=[0,2,6,8,10].filter(x=>x!==s);return [s,s,s,f[0],f[1],f[2],f[3],f[0],f[1]];};
const SCENES={
 cape:{grid:trio(10)},coin:{grid:trio(2)},diamond:{grid:trio(0)},crown:{grid:trio(6)},chest:{grid:trio(8)},
 tony:{villain:'tony'},tucker:{villain:'tucker'},ray:{villain:'ray'},
 cedar:{grid:trio(5)},'full-clover':{grid:trio(5),shields:5},
 'wheel-one':{grid:trio(11)},wheel:{grid:trio(11),shots:4},
 goodluck:{grid:trio(10),luck:true},
 bigwin:{grid:[8,8,8,8,8,8,0,2,6],spinX:5},spacewin:{grid:Array(9).fill(8)},
 lose:{grid:[0,2,6,8,10,0,2,6,8]}
};
let firstScene=SCENES[new URLSearchParams(location.search).get('demo')]||null,forced=null;
const PICKS=[
 ['cape','Capa',"/assets/symbols-v7.webp|1200% 100%|0.000% 50%"],['coin','Moeda',"/assets/symbols-v7.webp|1200% 100%|54.545% 50%"],
 ['diamond','Diamante',"/assets/symbols-v7.webp|1200% 100%|72.727% 50%"],['crown','Coroa',"/assets/symbols-v7.webp|1200% 100%|63.636% 50%"],
 ['chest','Tesouro','/assets/symbols/treasure-chest-v2.webp|contain|50% 50%'],['tony','Tony Tiger','/assets/tony/head.webp|contain|50% 50%'],
 ['tucker','Tucker Toucan','/assets/tucker/head.webp|contain|50% 50%'],['ray','Ray Raccoon','/assets/ray/head-v1.webp|contain|50% 50%'],
 ['cedar','Escudo','/assets/symbols/shield-defense-blue-cross-v1.webp|contain|50% 50%'],['full-clover','Escudos cheios','/assets/symbols/shield-defense-blue-cross-v1.webp|contain|50% 50%'],
 ['wheel-one','Trinca de balas','/assets/symbols/royal-shot.webp|contain|50% 50%'],['wheel','Completar 5 balas','/assets/symbols/royal-shot.webp|contain|50% 50%'],
 ['goodluck','Good Luck (barra cheia)','/assets/machine/meter-bolt-rainbow-v1.webp|contain|50% 50%'],['bigwin','Big win',''],
 ['spacewin','Super win',''],['lose','Sem trinca','']];
function badge(){let b=document.getElementById('kr-preview-pick');if(!forced){b?.remove();return;}if(!b){b=document.createElement('button');b.id='kr-preview-pick';b.type='button';b.onclick=openPicker;b.style.cssText='position:fixed;left:50%;bottom:10px;transform:translateX(-50%);z-index:99998;padding:8px 16px;border:0;border-radius:999px;font:800 15px/1 Baloo\\ 2,system-ui,sans-serif;color:#4a1a00;background:linear-gradient(180deg,#fff1a8,#f0a018);box-shadow:0 3px 0 #8a4a05,0 6px 14px #0006';document.body.append(b);}b.textContent='🎯 '+(PICKS.find(p=>p[0]===forced)?.[1]||forced)+' · trocar';}
function openPicker(){document.getElementById('kr-preview-picker')?.remove();const o=document.createElement('div');o.id='kr-preview-picker';o.setAttribute('role','dialog');
 o.style.cssText='position:fixed;inset:0;z-index:99999;display:flex;align-items:center;justify-content:center;background:rgba(12,2,24,.88);font-family:Baloo\\ 2,system-ui,sans-serif';
 const card=document.createElement('div');card.style.cssText='width:min(92vw,420px);padding:16px;max-height:calc(100dvh - 24px);overflow-y:auto;border-radius:22px;background:linear-gradient(180deg,#5a1a86,#2a0846);box-shadow:0 0 0 3px #f0b41f,0 16px 40px #000a;display:flex;flex-direction:column;gap:12px';
 card.innerHTML='<div style="text-align:center;font-weight:800;font-size:18px;letter-spacing:1px;color:#ffd257">PRÓXIMOS GIROS (PRÉVIA)</div>';
 const scene=document.querySelector('.park-circus-scene');
 if(scene){
  const choices=document.createElement('div');
  choices.style.cssText='display:flex;gap:6px;margin:10px 0';
  for(const [key,label] of [['','Fase '+(scene.dataset.phase||1)],['circus','Circo Real'],['egypt','Egito']]){
   const btn=document.createElement('button');
   btn.type='button';btn.textContent=label;
   btn.setAttribute('aria-pressed',String((scene.dataset.testScene||'')===key));
   btn.style.cssText='flex:1;padding:10px 2px;border:1px solid #ffd16a;color:white;font-weight:800;border-radius:12px;background:'+(btn.getAttribute('aria-pressed')==='true'?'#007663':'#391461');
   btn.onclick=()=>{scene.dataset.testScene=key;scene.dispatchEvent(new Event('kr-scenery'));o.remove()};
   choices.append(btn);
  }
  card.append(choices);
 }
 const form=document.createElement('form');form.style.cssText='display:grid;grid-template-columns:1fr auto;gap:8px;color:#fff3c4';
 form.innerHTML='<label for="kr-preview-balance" style="grid-column:1/-1;font-weight:800">Saldo de teste</label><input id="kr-preview-balance" name="balance" inputmode="decimal" aria-label="Saldo de teste" style="min-width:0;padding:10px;border-radius:10px;border:2px solid #d9a630;font:inherit;font-weight:700;font-size:18px;color:#4a1a00;background:#fff9e8"><button type="submit" style="border:0;border-radius:10px;padding:8px;color:#4a1a00;background:#ffd257;font-weight:800">APLICAR SALDO</button><output aria-live="polite" style="grid-column:1/-1;font-size:13px"></output>';
 const input=form.elements.balance,status=form.querySelector('output'),apply=form.querySelector('button');
 input.value=Number(globalThis.KingRicoCloud?.player?.balance||0).toLocaleString('pt-BR',{minimumFractionDigits:2,maximumFractionDigits:2});
 form.onsubmit=async e=>{e.preventDefault();const units=parseBalance(input.value),fc=globalThis.__fc;
  if(units==null){status.textContent='Digite um saldo válido, de 0 a 10 bilhões.';return;}
  if(fc?.cloudBusy?.()||fc?._parkCollecting){status.textContent='Conclua a jogada antes de trocar o saldo.';return;}
  apply.disabled=true;try{await globalThis.KingRicoCloud.previewBalance(units);status.textContent='Saldo aplicado. Feche e teste o jogo.';}catch(error){status.textContent=error.message;}finally{apply.disabled=false;}
 };card.append(form);
 const cameoGroup=document.createElement('section');cameoGroup.style.cssText='display:grid;grid-template-columns:repeat(3,1fr);gap:8px';
 const cameoTitle=document.createElement('div');cameoTitle.textContent='APARIÇÕES NO CENÁRIO';cameoTitle.style.cssText='grid-column:1/-1;text-align:center;color:#ffd257;font-size:14px;font-weight:800';cameoGroup.append(cameoTitle);
 for(const [kind,label,src]of [['tony','Tony','/assets/tony/head.webp'],['ray','Ray','/assets/ray/head-v1.webp'],['tucker','Tucker','/assets/tucker/head.webp']]){
  const b=document.createElement('button');b.type='button';b.dataset.cameoTest=kind;b.setAttribute('aria-label','Testar '+label+' no cenário');
  b.style.cssText='display:flex;align-items:center;justify-content:center;gap:5px;padding:8px 3px;border:1.5px solid #ffd25788;border-radius:12px;background:#ffffff19;color:#fff3c4;font:inherit;font-weight:800';
  const img=document.createElement('img');img.src=src;img.alt='';img.style.cssText='width:30px;height:30px;object-fit:contain';b.append(img,document.createTextNode(label));
  b.onclick=()=>{const fc=globalThis.__fc;
   if(fc?.cloudBusy?.()||fc?._parkCollecting){status.textContent='Conclua a jogada antes de testar a aparição.';return;}
   if(matchMedia('(prefers-reduced-motion: reduce)').matches){status.textContent='Ative as animações do aparelho para testar as aparições.';return;}
   fc?.setState({menu:false,pays:false},()=>{if(fc._parkShowSceneryCameo?.(kind))o.remove();else status.textContent='Aguarde o carregamento dos personagens e tente novamente.';});
  };cameoGroup.append(b);
 }card.append(cameoGroup);
 const g=document.createElement('div');g.style.cssText='display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px';
 const mk=(id,label,img,off)=>{const b=document.createElement('button');b.type='button';const on=forced===id;b.disabled=!!off;
  b.style.cssText='display:flex;flex-direction:column;align-items:center;gap:4px;padding:8px 2px;border:0;border-radius:14px;cursor:pointer;color:#fff3c4;font-weight:800;font-size:13px;line-height:1.1;font-family:inherit;background:'+(on?'linear-gradient(180deg,#fff1a8,#f0a018)':'rgba(255,255,255,.1)')+';box-shadow:inset 0 0 0 2px '+(on?'#fff':'rgba(255,210,87,.35)')+';opacity:'+(off?.4:1)+(on?';color:#4a1a00':'');
  if(img){const [u,sz,pos]=img.split('|');const i=document.createElement('div');i.style.cssText='width:44px;height:44px;background:url('+u+') no-repeat;background-size:'+sz+';background-position:'+pos;b.append(i);}
  else{const i=document.createElement('div');i.style.cssText='width:44px;height:44px;display:flex;align-items:center;justify-content:center;font-size:26px';i.textContent=id==='lose'?'✕':id==='wheel'?'◎':id==='random'?'🎲':'★';b.append(i);}
  b.append(document.createTextNode(label+(off?' (em breve)':'')));b.onclick=()=>{forced=id==='random'?null:id;o.remove();badge();};g.append(b);};
 mk('random','Aleatório','');PICKS.forEach(p=>mk(...p));card.append(g);
 const ok=document.createElement('button');ok.type='button';ok.textContent='FECHAR';ok.style.cssText='align-self:center;padding:10px 40px;border:0;border-radius:999px;font-weight:800;font-size:18px;font-family:inherit;color:#4a1a00;background:linear-gradient(180deg,#ffe27a,#f0a018);box-shadow:0 4px 0 #8a4a05;cursor:pointer';ok.onclick=()=>o.remove();card.append(ok);
 o.onclick=e=>{if(e.target===o)o.remove();};o.append(card);document.body.append(o);}
globalThis.KingRicoPreviewPicker=openPicker;
// Prévia: ?saldo=999999999.99 ou ?saldo=999.999.999,99 define o saldo local uma vez por carregamento.
function parseBalance(raw){
 const value=String(raw).trim();if(!/^[\d.,]+$/.test(value))return null;
 const normalized=value.includes(',')?value.replace(/\./g,'').replace(',','.'): /^\d{1,3}(\.\d{3})+$/.test(value)?value.replace(/\./g,''):value;
 const units=Math.round(Number(normalized)*100);return Number.isSafeInteger(units)&&units>=0&&units<=1e12?units:null;
}
// Um aparelho antigo ainda pode ter o salvo da versão anterior ocupando espaço: solta os recibos dele, nunca o saldo.
function persist(state){
 const text=JSON.stringify(state);
 try{localStorage.setItem(KEY,text);return;}catch{}
 try{const old='kingRico.parque.mobile-preview.v1',other=localStorage.getItem(old);if(other)localStorage.setItem(old,JSON.stringify(compact(JSON.parse(other))));}catch{}
 try{localStorage.setItem(KEY,text);}catch{throw Error('O celular está sem espaço para salvar o jogo. Nenhuma moeda foi gasta.');}
}
let saldoUnits=parseBalance(new URLSearchParams(location.search).get('saldo')||'');
async function execute(data){
 let saved;try{saved=JSON.parse(localStorage.getItem(KEY)||'null');}catch{}
 if(saldoUnits!=null){saved=saved||{};const rec=(saved.records||[]).find(r=>r[0]==='players/preview');if(rec)rec[1].balanceUnits=saldoUnits;else saved.initialBalanceUnits=saldoUnits;saldoUnits=null;}
 const spin=data.action==='spin'&&data.game==='circus',mode=forced;
 // KingRicoForce monta um único giro nos testes: {grid,refill,spinX,villain,shields,shots,luck}.
 if(spin){const force=globalThis.KingRicoForce||SCENES[mode]||firstScene;if(force)data.force=force;}
 const model=createPreview(saved||{});
 try{
  const result=await model.run(data);
  if(data.force){globalThis.KingRicoForce=firstScene=null;}
  // Escudos cheios monta uma vez: o próximo giro é o grátis que ele acabou de abrir.
  if(spin&&mode==='full-clover'){forced=null;badge();}
  persist(model.exportState());
  return new Response(JSON.stringify(result),{status:200,headers:{'Content-Type':'application/json'}});
 }catch(e){return new Response(JSON.stringify({error:e.message}),{status:400,headers:{'Content-Type':'application/json'}});}
}
globalThis.fetch=(url,options={})=>{
 const target=new URL(typeof url==='string'?url:url.url,location.href);
 if(target.origin!==location.origin||target.pathname!=='/api/play')return networkFetch(url,options);
 const data=JSON.parse(options.body||'{}');
 if(navigator.locks?.request)return navigator.locks.request(KEY,()=>execute(data));
 const op=tail.then(()=>execute(data));tail=op.catch(()=>{});return op;
};
