// Prêmio do bônus: as moedas saem do visor e entram no saldo de uma vez só.
import {record} from './motion.js';
export function flyMultipliedPrize(fc,w,flight,player){
 const total=fc.state.balPending||0;let ended=false,timer;
 const finish=()=>{if(ended)return;ended=true;clearTimeout(timer);fc._cfRun=false;fc._cf?.draw([]);fc._parkPrizeOrigin=false;fc._parkCollecting=false;fc._parkWheelVisible=false;fc.setState({balPending:0});record(fc,'bonus-coins:done',{amount:total});flight?.done();fc._cloudDeferred=player();fc.applyCloudPlayer();};
 fc._parkPrizeOrigin=true;record(fc,'bonus-coins:start',{amount:total,originY:196});
 timer=setTimeout(finish,6500);
 try{fc._parkOriginalFly(total,finish);}catch{finish();}
}
