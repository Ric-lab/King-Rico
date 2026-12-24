import {createPreview,compact} from './model.mjs';
import {installPicker} from './test-picker.mjs';
const KEY='kingRico.cascata.v1',networkFetch=globalThis.fetch.bind(globalThis);
let tail=Promise.resolve();
// Giros montados. O seletor do menu (🎯) vale até trocar ou recarregar; ?demo=nome vale para o primeiro giro.
// Símbolos: 0 diamante · 2 moeda · 5 escudo · 6 coroa · 8 baú · 10 capa · 11 joia · 12 Tony · 13 Tucker · 14 Ray.
const trio=s=>{const f=[0,2,6,8,10].filter(x=>x!==s);return [s,s,s,f[0],f[1],f[2],f[3],f[0],f[1]];};
const SCENES={
 cape:{grid:trio(10)},coin:{grid:trio(2)},diamond:{grid:trio(0)},crown:{grid:trio(6)},chest:{grid:trio(8)},
 'shield-tony':{villain:'tony',shields:2},'shield-tucker':{villain:'tucker',shields:2,shots:3},
 tony:{villain:'tony'},tucker:{villain:'tucker'},ray:{villain:'ray'},
 cedar:{grid:trio(5)},'full-clover':{grid:trio(5),shields:5,refill:[0,2,0]},'cedar-chain':{grid:trio(5),shields:2,refill:[8,8,8]},
 'full-gem':{grid:trio(11),shots:5,refill:[0,2,0]},
 'wheel-one':{grid:trio(11)},swap:{grid:[8,2,0,10,8,6,2,8,10],shots:5},'swap-super':{grid:[6,10,6,6,6,2,0,6,2],shots:5},'swap-shield':{grid:[5,5,2,10,6,5,0,8,10],shots:5,shields:2},
 spacewin:{grid:Array(9).fill(8)},max:{grid:Array(9).fill(10)},
 'blast-x':{grid:[6,0,6,2,6,8,6,10,6]},'blast-t':{grid:[2,2,2,0,2,6,8,2,10]},'blast-l':{grid:[8,0,6,8,2,10,8,8,8]},'blast-cross':{grid:[2,0,6,0,0,0,8,0,10]},
 'seven-star':{grid:[6,6,6,2,6,8,6,6,6]},'seven-bar':{grid:[2,0,2,2,2,2,2,8,2]},'seven-u':{grid:[0,6,0,0,2,0,0,0,0]},'seven-ring':{grid:[10,10,10,10,2,10,10,10,10]},
 'swap-after':{grid:[0,0,0,10,8,6,2,8,10],refill:[8,2,0],shots:5},
 lose:{grid:[0,2,6,8,10,0,2,6,8]}
};
let firstScene=SCENES[new URLSearchParams(location.search).get('demo')]||null,forced=null;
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
const badge=installPicker({get:()=>forced,set:id=>{forced=id;},parseBalance});
let saldoUnits=parseBalance(new URLSearchParams(location.search).get('saldo')||'');
async function execute(data){
 let saved;try{saved=JSON.parse(localStorage.getItem(KEY)||'null');}catch{}
 if(saldoUnits!=null){saved=saved||{};const rec=(saved.records||[]).find(r=>r[0]==='players/preview');if(rec)rec[1].balanceUnits=saldoUnits;else saved.initialBalanceUnits=saldoUnits;saldoUnits=null;}
 const spin=data.action==='spin'&&data.game==='circus',mode=forced;
 // KingRicoForce monta um único giro nos testes: {grid,refill,spinX,villain,shields,shots,luck}.
 if(spin){const force=globalThis.KingRicoForce||SCENES[mode]||firstScene;if(force)data.force=force;}
 // Aulas de novo: volta ao primeiro giro, com os contadores cheios.
 if(spin&&mode==='aula'&&saved?.park){saved.park.aula=0;delete saved.park.comecoCheio;}
 const model=createPreview(saved||{});
 try{
  const result=await model.run(data);
  if(data.force){globalThis.KingRicoForce=firstScene=null;}
  // Contador cheio monta uma vez: o próximo giro é o grátis que ele acabou de abrir. As aulas seguem sozinhas no giro seguinte.
  if(spin&&['aula','full-clover','full-gem'].includes(mode)){forced=null;badge();}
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
