'use strict';
// Números da slot atual. Os prêmios são em apostas, por linha.
// Símbolos: 0 diamante · 2 moeda · 5 escudo · 6 coroa · 8 baú · 10 capa · 11 bala · 12 Tony · 13 Tucker · 14 Ray.
const PAYS=Object.freeze([.7,0,.5,0,0,0,1,0,1.5,0,.3,0,0,0,0]);
// Cada giro sorteia 3 dos 5 símbolos pagantes (WEIGHTS) e as casas usam INNER dentro desse trio.
const WEIGHTS=Object.freeze([20,0,25,0,0,0,15,0,10,0,30,0,0,0,0]);
const INNER=Object.freeze([1,0,1.1,0,0,0,1,0,1,0,1.25,0,0,0,0]);
const SET_SIZE=3;
// Linhas valem 2×, diagonais 3×, colunas 1× (ordem de engine.ALL_LINES).
const LINE_MULTS=Object.freeze([2,2,2,3,3,1,1,1]);
const SHOT_P=.015,SHIELD_P=.12,SUSPENSE_P=.15;
const FEATURE_HIT=.29; // chance de cada casa travar no Good Luck
const {tier}=require('./prize-tier.cjs');
module.exports={PAYS,WEIGHTS,INNER,SET_SIZE,LINE_MULTS,SHOT_P,SHIELD_P,SUSPENSE_P,FEATURE_HIT,tier};
