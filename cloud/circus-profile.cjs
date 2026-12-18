'use strict';
// Versioned Circus economy v3. Multipliers are per TOTAL stake, not per payline.
// Calibrate the complete park (including wheel and Happeach), never this table alone.
const VERSION=3, TARGET_COIN_RTP=.80;
const PEACH_P=.005,FEATURE_MIN=20;
const PAY_SCALE=1.28;
const PAYS=[6.7,.4,.8,3.9,1.5,9,13.5,25,34,90].map((pay,i)=>i===1||i===2?pay:Number((pay*PAY_SCALE).toFixed(3)));
// New v5 table. Keep the live v3/v4 table above for saved receipts and older clients.
// Atlas indices stay stable: scepter (5) is inactive; its artwork is preserved.
const PAYS_V5=Object.freeze([2.5,.4,.8,1.2,5,0,10,15,20,25]);
const {tier}=require('./prize-tier.cjs');

// V6 keeps atlas IDs; tickets now pay coins, clover is protection, controller reserved.
const PAYS_V6=Object.freeze([1.2,0,.8,0,0,0,2.5,10,5,0,.4,0,0,0,0,0]);
const WEIGHTS_V6=Object.freeze([9,0,12,0,0,0,7,5,6,0,70,0,0,0,0,4]); // 15 = controle (3 em linha abre um jogo)
const CEDAR_P=.12,PEACH_P_V6=.015,WHEEL_SHARE_V6=.20,BAR_P1_V6=.12,BAR_P2_V6=0;
const FEATURE_HIT_V6=.29; // Low wins are real; full grids carry the feature mean, not a 20x floor.
// V7: 5 universal cash symbols (10=Capa 0.2, 2=Moeda 0.5, 0=Diamante 1.5, 6=Coroa 2.5, 8=Tesouro 5.0),
// directional line multipliers (coluna *1, linha *2, diagonal *3) and 98% target RTP.
const PAYS_V7=Object.freeze([1.5,0,.5,0,0,0,2.5,0,5,0,.2,0,0,0,0,0]);
const WEIGHTS_V7=Object.freeze([9,0,15,0,0,0,7,0,5,0,78,0,0,0,0,4]);
const LINE_MULTS_V7=Object.freeze([2,2,2,3,3,1,1,1]);
const TARGET_RTP_V7=.98;
// V8 removes controller (15) and trims Capa concentration (78->70, Moeda 15->17)
// so gross return stays near ~101.5% instead of ~109%, letting Tony appear ~3x less often at 98% RTP.
const WEIGHTS_V8=Object.freeze([9,0,17,0,0,0,7,0,5,0,70,0,0,0,0,0]);
// V9 (prévia, 18/12): mais variedade visual sem o saldo andar mais. Cada giro sorteia
// 3 dos 5 símbolos pagantes (pesos SEL), as casas usam INNER dentro desse trio e os
// prêmios ficam próximos (capa 0,3 · moeda 0,5 · diamante 0,7 · coroa 1 · baú 1,5).
const PAYS_V9=Object.freeze([.7,0,.5,0,0,0,1,0,1.5,0,.3,0,0,0,0,0]);
const WEIGHTS_V9=Object.freeze([20,0,25,0,0,0,15,0,10,0,30,0,0,0,0,0]); // sorteio do trio
const INNER_V9=Object.freeze([1,0,1.1,0,0,0,1,0,1,0,1.25,0,0,0,0,0]); // peso de cada casa dentro do trio
const SET_SIZE_V9=3,SUSPENSE_P_V9=.15,RES_P_V9=.008;
module.exports={PAYS_V9,WEIGHTS_V9,INNER_V9,SET_SIZE_V9,SUSPENSE_P_V9,RES_P_V9,WEIGHTS_V8,FEATURE_HIT_V6,PAYS_V6,WEIGHTS_V6,PAYS_V7,WEIGHTS_V7,LINE_MULTS_V7,TARGET_RTP_V7,CEDAR_P,PEACH_P_V6,WHEEL_SHARE_V6,BAR_P1_V6,BAR_P2_V6,VERSION,TARGET_COIN_RTP,PEACH_P,FEATURE_MIN,PAYS,PAYS_V5,tier};
