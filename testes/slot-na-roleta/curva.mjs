// TESTE · a volta ao mundo inteira, simulada no motor do jogo: 15 cenas, cada uma com o seu ritmo de passaportes, a sua conta e o seu preço (ver PASSAPORTE.md).
//   node testes/slot-na-roleta/montar.mjs && node testes/slot-na-roleta/curva.mjs [aposta=10] [jogadores=2] [saldo inicial=5000] [semente=1]
// O sorteio dos passaportes ainda não existe no jogo: aqui ele é um contador à parte, por cima dos giros de verdade.
import {randomUUID} from 'node:crypto';
const jogo=new URL('../../work/slot-na-roleta/jogo/',import.meta.url),{createPreview}=await import(new URL('prototypes/circus-preview/model.mjs',jogo)),{veterano}=await import(new URL('tests/helpers/veterano.mjs',jogo));
const [,,aposta='10',quantos='2',inicio='5000',semente='1']=process.argv,bet=+aposta,HORA=554; // giros por hora no automático, medidos no jogo no ar (6,5 s cada)
// De quantos em quantos giros sai uma trinca de passaportes, quantos carimbos faltam e quanto custa a viagem que sai desta cena.
export const CENAS=[[21,34,1,100],[23,39,6,300],[21,34,20,800],[28,46,30,1500],[33,56,50,3000],[42,69,60,5000],[47,80,70,6500],[52,86,80,8000],[55,93,90,10000],[58,97,100,11500],[60,101,110,13000],[59,98,120,14000],[59,99,130,15000],[59,99,140,17000],[58,97,150,0]];
let s=+semente*7919+13;const rng=()=>((s=Math.imul(s,1664525)+1013904223>>>0)/4294967296),act=(action,x)=>({action,requestId:randomUUID(),...x});
const meio=v=>{const q=[...v].sort((a,b)=>a-b);return q.length%2?q[q.length>>1]:(q[q.length/2-1]+q[q.length/2])/2;},T=[];
for(let j=0;j<+quantos;j++){
 let m=createPreview(veterano(+inicio*100),rng),saldo=+inicio,zerou=0,festa=0,max=0;const cenas=[];
 for(const [a,b,carimbos,preco] of CENAS){
  const vao=()=>a+Math.floor(rng()*(b-a+1));let tem=0,falta=vao(),giros=0,espera=0;
  for(;;){
   let e;giros++;
   try{e=await m.run(act('spin',{game:'circus',bet,freeSpinId:m.state().cloverFreeSpinId}));}
   catch(x){if(!/insuf/i.test(x.message))throw x;zerou++;saldo=1000;await m.run(act('previewBalance',{balanceUnits:saldo*100}));continue;} // zerou: entra o presente do dia
   if(e.outcome.offer)e=await m.run(act('swap',{spinId:e.outcome.offer.id}));
   festa+=e.outcome.scene==='festa';max+=e.outcome.scene==='max';saldo=e.player.balance;
   if(--falta<=0){tem++;falta=vao();}
   if(tem<carimbos||m.state().cloverFreeSpinId)continue;
   if(saldo<preco+20*bet){espera++;continue;} // A viagem só acende quando sobra moeda para mais 20 giros.
   saldo-=preco;await m.run(act('previewBalance',{balanceUnits:Math.round(saldo*100)}));
   // Pagar baixa o saldo. Sem recomeçar a onda do diretor, ele lê a compra como azar e fica no modo de saldo baixo.
   const st=m.exportState(),agora=Math.round(saldo*100);st.park.director={...st.park.director,phase:'sobe',anchor:agora,last:agora,dry:0};m=createPreview(st,rng);break;
  }
  cenas.push({horas:giros/HORA,espera,saldo});
 }
 T.push({cenas,zerou,festa,max});
}
console.log(`aposta ${aposta}, começa com ${inicio}, ${T.length} jogador(es)`);
CENAS.forEach(([,,n,p],i)=>{const v=T.map(t=>t.cenas[i]);console.log(`cena ${String(i+1).padStart(2)}: ${meio(v.map(c=>c.horas)).toFixed(2).padStart(6)} h | ${String(n).padStart(3)} carimbos | preço ${String(p).padStart(5)} | esperou moeda ${Math.max(...v.map(c=>c.espera))} giros | ficou com ${Math.round(meio(v.map(c=>c.saldo)))}`);});
T.forEach((t,i)=>console.log(`jogador ${i+1}: ${t.cenas.reduce((n,c)=>n+c.horas,0).toFixed(1)} h, zerou ${t.zerou} vez(es), festa ${t.festa}, MAX ${t.max}`));
