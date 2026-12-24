// Entrada da VERSÃO OFICIAL (conta Google). A prévia não carrega esta pasta.
// A tela é a da prévia. Daqui só sai o que ficou aberto de versões antigas: a roleta de tela cheia e o Royal Rico.
import {openWheel} from './roleta.js';
import {installRoyal,bonusInfo} from '../../../prototypes/circus-preview/royal-ui.mjs';
import '../index.js';
const Cloud=window.KingRicoCloud;
Cloud.installRoyal=installRoyal;
Cloud.bonusInfo=bonusInfo;
Cloud.openBonus=openWheel;
// Royal Rico saiu do jogo. Quem ficou com um aberto recebe o que já tinha ganhado e segue jogando.
let settling=false;
Cloud.settleRoyal=async()=>{
 if(settling)return;settling=true;
 try{await Cloud.royalComplete(Cloud.park.royal.id);}catch(e){Cloud.error(e);}
 finally{setTimeout(()=>settling=false,5000);}
};
