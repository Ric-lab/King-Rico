// TESTE · o vai e vem da roda no giro (dono, 26/12): "gira, gira revés (mais tempo), gira (rapidinho para parar)".
// A roda é a de sempre, com os números nítidos; só o movimento muda, e as viradas são curtas para ela nunca parecer parar no meio.
// Ele não decide nada: a parada continua no vão do valor que a carteira confirmou.
const SOBE=110,VIRA=380,VIRADA=130,VAI=2.1,VOLTA=-2;
// Graus que faltam, no mínimo, quando ela arranca para parar: pouco mais de uma volta.
export const FOLGA=400;
// Velocidade em graus por ms, com a roda solta há t ms: gira, vira e fica no revés até a hora de parar, mesmo que a rodada demore.
export function solta(t){
 if(t<SOBE)return VAI*t/SOBE;
 if(t<VIRA)return VAI;
 return VAI+(VOLTA-VAI)*Math.min(1,(t-VIRA)/VIRADA);
}
// Quantos graus ela já andou nesse tempo. Sai do relógio, e não dos quadros: em celular lento o vai e vem tem o mesmo tamanho.
export function percurso(t){
 if(t<SOBE)return VAI*t*t/(2*SOBE);
 const ida=VAI*(Math.min(t,VIRA)-SOBE/2),u=Math.min(VIRADA,Math.max(0,t-VIRA));
 return ida+VAI*u+(VOLTA-VAI)*u*u/(2*VIRADA)+VOLTA*Math.max(0,t-VIRA-VIRADA);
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
