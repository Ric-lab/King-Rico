// O jogo da prévia na conta Google. As rodadas são as mesmas (prototypes/circus-preview/round.mjs), sem o seletor 🎯
// e sem giro montado; aqui só entra o que o banco precisa para aceitar e guardar cada uma.
import {playOffer,playSpin,updateLevel} from '../prototypes/circus-preview/round.mjs';
import parkEngine from './park.cjs';

// Vai em cada recibo. firestore.rules confere a rodada desta versão em royalSpin, royalSwap e royalPark.
export const VERSION=10;
const fail=message=>{throw Object.assign(new Error(message),{code:'king-rico/resource-exhausted'});};
// Teto das regras do banco, em apostas. Nenhuma rodada normal chega perto; se chegar, nada é debitado e o giro se repete.
export const CAP=2000;
function keep(p,park,{cost,result}){
 const x=result.outcome,stake=Math.round(result.bet*100);
 if(x.winUnits>stake*CAP)fail('Gire de novo. Nenhuma moeda foi gasta.');
 x.slotVersion=VERSION;x.parkVersion=1;
 // A joia de troca não tem valor em moedas. O campo antigo continua porque as regras o exigem inteiro.
 p.peachBank=x.peachBank={count:p.peaches,units:p.peaches*stake};
 updateLevel(park,p.balanceUnits);delete park.nextLevelCoins;
 return {cost,result};
}
export const spin=(p,park,{force,...data},rng=Math.random)=>keep(p,park,playSpin(p,park,data,rng));
export const swap=(p,park,data,rng=Math.random)=>{
 const done=playOffer(p,park,data,rng);
 done.result.outcome.offerId=data.spinId;
 return keep(p,park,done);
};
// O que a tela recebe: contadores salvos mais o nível, que também sobe com recarga e presente.
export const view=(park,player)=>{
 const state={...parkEngine.publicState(park),spins:0};
 return player?updateLevel(state,Math.round(player.balance*100)):state;
};
