// TESTE · a volta ao mundo inteira jogada no motor do jogo, com as regras de passaporte.cjs: quanto demora cada lugar, quanta moeda sobra e de quanto em quanto tempo sai um MAX.
//   node testes/slot-na-roleta/montar.mjs && node testes/slot-na-roleta/curva.mjs [aposta=10] [jogadores=2] [saldo inicial=5000] [semente=1]
import {randomUUID} from 'node:crypto';
const jogo=new URL('../../work/slot-na-roleta/jogo/',import.meta.url),traz=async f=>import(new URL(f,jogo)),{createPreview}=await traz('prototypes/circus-preview/model.mjs'),{veterano}=await traz('tests/helpers/veterano.mjs'),passe=(await traz('cloud/passaporte.cjs')).default;
const [,,aposta='10',quantos='2',inicio='5000',semente='1']=process.argv,bet=+aposta,HORA=554; // giros por hora no automático, medidos no jogo no ar (6,5 s cada)
let s=+semente*7919+13;const rng=()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296),act=(action,x)=>({action,requestId:randomUUID(),...x});
const meio=v=>{const q=[...v].sort((a,b)=>a-b);return q.length%2?q[q.length>>1]:(q[q.length/2-1]+q[q.length/2])/2;},T=[];
for(let j=0;j<+quantos;j++){
 let m=createPreview(veterano(+inicio*100),rng),saldo=+inicio,giros=0,ultimo=0;await m.run({action:'state'});
 const t={cenas:[],zerou:0,festa:0,max:0,vao:0,levou:0,barrou:0,ganho:0,vazio:0};
 for(let lugar=1;lugar<=passe.VOLTA.length;lugar++){
  let nesta=0,espera=0;
  for(;;){
   let e;giros++;nesta++;
   try{e=await m.run(act('spin',{game:'circus',bet,freeSpinId:m.state().cloverFreeSpinId}));}
   catch(x){if(!/insuf/i.test(x.message))throw x;t.zerou++;saldo=1000;await m.run(act('previewBalance',{balanceUnits:saldo*100}));continue;} // zerou: entra o presente do dia
   const o=e.outcome;t.festa+=o.scene==='festa';t.vazio+=!o.winUnits;t.levou+=o.tucker?.carimbo||0;t.barrou+=o.defense?.against==='tucker';
   if(o.scene==='max'){t.max++;t.vao=Math.max(t.vao,giros-ultimo);ultimo=giros;}
   if(o.offer)e=await m.run(act('swap',{spinId:o.offer.id}));
   t.ganho+=(e.player.balance-saldo)/bet;saldo=e.player.balance;
   if(o.passaporte?.cheia)saldo=(await m.run(act('pagina',{bet}))).player.balance;
   const q=passe.embarque(m.state(),Math.round(saldo*100),bet*100);
   if(!q.visto||m.state().cloverFreeSpinId)continue;
   if(lugar===passe.VOLTA.length)break;
   if(q.falta){espera++;continue;} // a viagem só acende quando sobra moeda para mais 20 giros
   if(!q.breve){saldo=(await m.run(act('viagem',{bet}))).player.balance;break;}
   // Lugar que ainda não tem cena: a conta segue como se tivesse.
   const st=m.exportState();saldo-=q.preco;const agora=Math.round(saldo*100);Object.assign(st.park.viagem,{lugar:lugar+1,carimbos:0,banco:0});Object.assign(st.park.director,{phase:'sobe',anchor:agora,last:agora,dry:0});st.records.find(r=>r[0]==='players/preview')[1].balanceUnits=agora;m=createPreview(st,rng);break;
  }
  t.cenas.push({horas:nesta/HORA,espera,saldo});
 }
 T.push({...t,giros});
}
console.log(`aposta ${aposta}, começa com ${inicio}, ${T.length} jogador(es)`);
passe.VOLTA.forEach(([,,n,p],i)=>{const v=T.map(t=>t.cenas[i]);console.log(`lugar ${String(i+1).padStart(2)}: ${meio(v.map(c=>c.horas)).toFixed(2).padStart(6)} h | ${String(n).padStart(3)} carimbos | passagem ${String(p).padStart(5)} | esperou moeda ${Math.max(...v.map(c=>c.espera))} giros | ficou com ${Math.round(meio(v.map(c=>c.saldo)))}`);});
T.forEach((t,i)=>console.log(`jogador ${i+1}: ${(t.giros/HORA).toFixed(1)} h, zerou ${t.zerou} vez(es), ganho de ${(t.ganho/t.giros).toFixed(2)} aposta por giro, ${(100*t.vazio/t.giros).toFixed(0)}% sem prêmio, festa ${t.festa}, MAX ${t.max} (um a cada ${(t.giros/HORA/t.max).toFixed(2)} h, maior intervalo ${(t.vao/HORA).toFixed(1)} h), Tucker levou ${t.levou} e o escudo barrou ${t.barrou}`));
