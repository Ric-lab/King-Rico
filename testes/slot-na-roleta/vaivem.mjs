// TESTE · o vai e vem da roda no giro (dono, 26/12): "gira, gira revés (mais tempo), gira (rapidinho para parar)".
// A roda é a de sempre, com os números nítidos; só o movimento muda, e as viradas são curtas para ela nunca parecer parar no meio.
// Ele não decide nada: a parada continua no vão do valor que a carteira confirmou.
const SOBE=110,VIRA=380,VIRADA=130,VAI=2.1,VOLTA=-2;
// Graus que faltam, no mínimo, quando ela arranca para parar: pouco mais de uma volta.
export const FOLGA=400;
// Com o Rico Robot, quem põe a roda para girar são as mãos dele (dono, 01/01/2027: "o efeito dele empurrar a roleta precisa melhorar").
// No toque ele agarra o aro e puxa a roda para trás; quando o jogo responde, leva a roda com as mãos por MAOS.ms, até MAOS.leva graus, e só então ela dispara sozinha.
// No automático a resposta já está pronta e não há espera: aí o puxão (MAOS.recuo ms) entra no próprio caminho da roda.
export const MAOS={puxa:-12,recuo:130,ms:190,leva:27,curva:2.3};
let E=0,D=MAOS.ms,R=0,puxada=0;
// Quanto as mãos já puxaram a roda antes de ela sair (rico-robot.mjs diz), e por quantos ms elas ainda a levam.
export const puxou=v=>{puxada=v;},ate=()=>D;
// Quantos graus as mãos já levaram a roda, t ms depois de ela sair.
export function maos(t){const p=D-MAOS.ms;if(t<p){const q=1-Math.max(0,t)/p;return R*(1-q*q);}return R+MAOS.leva*Math.min(1,Math.max(0,t-p)/MAOS.ms)**MAOS.curva;}
export const giro={n:0,em:-1e9}; // quantas vezes a roda já saiu, e quando
export function larga(comMaos,agora){const falta=comMaos&&puxada>MAOS.puxa/2;R=falta?MAOS.puxa-puxada:0;D=MAOS.ms+(falta?MAOS.recuo:0);E=comMaos?D:0;puxada=0;giro.n++;giro.em=agora;}
// Com as mãos a ida solta é mais curta: o revés começa quase na mesma hora de antes e continua sendo a parte mais longa.
const arranca=()=>E?{v0:MAOS.leva*MAOS.curva/MAOS.ms,a0:R+MAOS.leva,sobe:80,vira:VIRA-MAOS.ms+40}:{v0:0,a0:0,sobe:SOBE,vira:VIRA};
// Velocidade em graus por ms, com a roda solta há t ms: gira, vira e fica no revés até a hora de parar, mesmo que a rodada demore.
export function solta(t){
 const {v0,sobe,vira}=arranca();
 if(t<E){const p=D-MAOS.ms;return t<p?2*R*(1-t/p)/p:v0*((t-p)/MAOS.ms)**(MAOS.curva-1);}
 t-=E;
 if(t<sobe)return v0+(VAI-v0)*t/sobe;
 if(t<vira)return VAI;
 return VAI+(VOLTA-VAI)*Math.min(1,(t-vira)/VIRADA);
}
// Quantos graus ela já andou nesse tempo. Sai do relógio, e não dos quadros: em celular lento o vai e vem tem o mesmo tamanho.
export function percurso(t){
 const {v0,a0,sobe,vira}=arranca();
 if(t<E)return maos(t);
 t-=E;
 if(t<sobe)return a0+v0*t+(VAI-v0)*t*t/(2*sobe);
 const ida=a0+(v0+VAI)/2*sobe+VAI*(Math.min(t,vira)-sobe),u=Math.min(VIRADA,Math.max(0,t-vira));
 return ida+VAI*u+(VOLTA-VAI)*u*u/(2*VIRADA)+VOLTA*Math.max(0,t-vira-VIRADA);
}
// Parada: de onde estiver, no revés ou não, ela vira, arranca para a frente e para no vão escolhido.
export function freada({angulo,v},agora,vao){
 const ms=VIRADA*(VAI-v)/(VAI-VOLTA),meio=angulo+(v+VAI)/2*ms,n=vao(meio);
 return {...n,t:agora,de:angulo,v,ms,meio,fim:2*(n.to-meio)/VAI};
}
export function freando(f,agora){
 const t=agora-f.t;
 if(t<f.ms)return {angulo:f.de+f.v*t+(VAI-f.v)*t*t/(2*f.ms),v:f.v+(VAI-f.v)*t/f.ms};
 const u=Math.min(1,(t-f.ms)/f.fim);
 return {angulo:u<1?f.meio+(f.to-f.meio)*u*(2-u):f.to,v:VAI*(1-u),parou:u>=1};
}
