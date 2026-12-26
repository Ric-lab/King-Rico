'use strict';
// TESTE · regras do passaporte (dono, 26/12/2026): três passaportes em linha valem um carimbo, os carimbos abrem o visto do próximo
// lugar e as moedas pagam a viagem. Só contas: o desenho fica em passaporte.mjs e o sorteio, em director.mjs.
const PASSE=9,PAGINA=10; // o número da peça e quantos carimbos cabem numa página
const SOBRA=20;          // apostas que têm de sobrar na carteira: sem isto, conta nova zerava ao viajar
const POR_CARIMBO=2;     // apostas que cada carimbo guarda para o prêmio da página
const PRONTOS=13;        // lugares com cena pronta: México e Castelo do King Rico ainda vão ser feitos
// Uma linha por lugar: de quantos em quantos giros cai a trinca, quantos carimbos o visto pede e quanto custa a viagem que sai dali.
// Medido em curva.mjs: a volta inteira leva umas 150 horas, a primeira viagem uns três minutos, e cada uma demora mais que a anterior.
const VOLTA=[[21,34,3,100],[23,39,6,300],[21,34,20,800],[28,46,30,1500],[33,56,50,3000],[40,65,60,5000],[44,75,70,6500],[49,81,80,8000],
 [52,87,90,10000],[55,91,100,11500],[56,95,110,13000],[55,92,120,14000],[55,93,130,15000],[55,93,140,17000],[55,91,150,0]];
const etapa=lugar=>{const [de,ate,carimbos,preco]=VOLTA[Math.max(1,Math.min(VOLTA.length,lugar))-1];return {vao:[de,ate],carimbos,preco};};
// Todo passaporte sai da gráfica com dois carimbos: a primeira viagem pede só mais um, e ensina o caminho inteiro.
const novo=()=>({lugar:1,carimbos:2,banco:0});
const jornada=park=>park.viagem??=novo();
// Em que página e em que vaga cai o carimbo de número n, contando do zero. Depois do visto pronto, as páginas são só de prêmio.
function vaga(n,pede){
 const fora=n>=pede,k=fora?n-pede:n,pagina=Math.floor(k/PAGINA);
 return {pagina,vaga:k%PAGINA,vagas:fora?PAGINA:Math.min(PAGINA,pede-pagina*PAGINA),fora};
}
const agora=v=>vaga(v.carimbos,etapa(v.lugar).carimbos);
// Uma trinca, um carimbo. Página cheia deixa um prêmio esperando: ele só entra quando a tela abre o passaporte.
function carimba(park,stake){
 const v=jornada(park),onde=agora(v);
 v.carimbos++;v.banco+=stake*POR_CARIMBO;
 const cheia=onde.vaga+1===onde.vagas;
 if(cheia){
  v.premio=(v.premio||0)+v.banco;v.banco=0;delete v.levado;
  // A primeira página paga pelo menos a primeira passagem: quem começa viaja sem gastar o que tinha.
  if(v.lugar===1&&!onde.fora)v.premio=Math.max(v.premio,etapa(1).preco*100);
 }
 return {carimbos:v.carimbos,pede:etapa(v.lugar).carimbos,lugar:v.lugar,cheia};
}
// O Tucker leva no máximo um carimbo por página, e nunca de página cheia. No primeiro lugar ele não mexe no passaporte.
const furtavel=park=>{const v=park.viagem;return !!v&&(v.lugar>1||!!v.alvo)&&!v.levado&&agora(v).vaga>0;};
function furta(park){
 const v=park.viagem,{vaga:cheias}=agora(v);
 v.banco=Math.round(v.banco*(cheias-1)/cheias);v.carimbos--;v.levado=true;
}
// O prêmio da página: escudos e joias cheios e as moedas que os carimbos guardaram.
function recebe(p,park,stake){
 const v=jornada(park);if(!v.premio)return null;
 const escudos=5-(park.cedros||0),joias=5-p.peaches,moedas=v.premio;
 p.peachBank={count:5,units:(p.peachBank?.units||0)+joias*stake};p.peaches=5;park.cedros=5;p.balanceUnits+=moedas;delete v.premio;
 return {moedas,escudos,joias};
}
// O que falta para embarcar, na aposta de agora. `falta` é quantas moedas ainda precisam entrar.
function embarque(park,balance,stake){
 const v=jornada(park),e=etapa(v.lugar),custo=e.preco*100;
 return {...e,carimbos:v.carimbos,pede:e.carimbos,destino:v.lugar+1,breve:v.lugar>=PRONTOS,visto:v.carimbos>=e.carimbos,falta:Math.max(0,custo+SOBRA*stake-balance)};
}
const nega=message=>{throw Object.assign(new Error(message),{code:'king-rico/failed-precondition'});};
function viaja(p,park,stake){
 const v=jornada(park);
 if(park.cloverFreeSpinId)nega('Use o giro grátis antes de viajar.');
 const premio=recebe(p,park,stake),e=embarque(park,p.balanceUnits,stake);
 if(!e.visto)nega('Ainda faltam carimbos para essa viagem.');
 if(e.breve)nega('Esse lugar ainda não abriu.');
 if(e.falta)nega('Faltam moedas para essa viagem.');
 p.balanceUnits+=v.banco-e.preco*100; // o que uma página incompleta guardou volta para o dono
 Object.assign(v,{lugar:v.lugar+1,carimbos:0,banco:0});delete v.levado;
 // Pagar baixa o saldo. Sem recomeçar a onda, o diretor lê a compra como azar e o ganho dobra.
 if(park.director)Object.assign(park.director,{phase:'sobe',anchor:p.balanceUnits,last:p.balanceUnits,dry:0});
 return {de:v.lugar-1,para:v.lugar,preco:e.preco,...(premio?{premio}:{})};
}
module.exports={PASSE,PAGINA,SOBRA,POR_CARIMBO,PRONTOS,VOLTA,etapa,novo,jornada,vaga,agora,carimba,furtavel,furta,recebe,embarque,viaja};
