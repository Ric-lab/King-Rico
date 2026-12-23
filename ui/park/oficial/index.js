// Entrada da VERSÃO OFICIAL (conta Google). A prévia não carrega esta pasta.
import {openWheel} from './roleta.js';
import '../index.js';
const Cloud=window.KingRicoCloud;
Cloud.openBonus=openWheel;
Cloud.bonusInfo={label:'Suas roletas',title:'Suas roletas',icon:'/assets/wheel/wheel-symbol-v1.webp',image:'/assets/wheel/wheel-symbol-v1.webp',
 text:['Guarde até 5 roletas.','Ao completar 5, você abre a roleta bônus.']};
// Royal Rico saiu do jogo. Quem ficou com um aberto recebe o que já tinha ganhado e segue jogando.
let settling=false;
Cloud.settleRoyal=async()=>{
 if(settling)return;settling=true;
 try{await Cloud.royalComplete(Cloud.park.royal.id);}catch(e){Cloud.error(e);}
 finally{setTimeout(()=>settling=false,5000);}
};
