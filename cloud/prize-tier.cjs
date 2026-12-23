'use strict';
// Presentation tiers use the committed round stake; no wallet or payout rules.
// Os textos não repetem SUPER e MEGA: na tela esses nomes são das trincas ligadas (×2 e ×5).
function tier(amount,bet){
 const ratio=Number.isFinite(amount)&&Number.isFinite(bet)&&bet>0?amount/bet:0;
 return ratio>=50?{id:'super',label:'PRÊMIO GIGANTE',ratio}:ratio>=35?{id:'mega',label:'PRÊMIO ENORME',ratio}:ratio>=20?{id:'big',label:'GRANDE PRÊMIO',ratio}:{id:'regular',label:'',ratio};
}
module.exports={tier};
