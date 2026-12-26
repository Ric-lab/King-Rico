// TESTE · o vai e vem da roda no giro (dono, 26/12): ela gira rápido, vira o lado num estalo, volta na mesma pressa, vira de novo e para.
// A roda é a de sempre, com os números nítidos; só o movimento muda. Quem dá a sensação de velocidade é a virada curta: ela nunca parece frear no meio.
// Ele não decide nada: a parada continua no vão do valor que a carteira confirmou.
const SOBE=140,VAI=1.05,VOLTA=-.9;
// Graus que faltam, no mínimo, quando ela começa a parar: quase uma volta, para a chegada não ser seca.
export const FOLGA=300;
// O ciclo depois da arrancada: [ms, graus por ms]. Se a rodada demora, ele se repete.
const CICLO=[[0,VAI],[340,VAI],[450,VOLTA],[880,VOLTA],[990,VAI],[1450,VAI]],FIM=CICLO.at(-1)[0];
const trecho=t=>{const i=CICLO.findIndex(([a],k)=>k&&t<=a),[a,v]=CICLO[i-1],[b,w]=CICLO[i];return {i,u:t-a,v,k:(w-v)/(b-a)};};
const area=t=>{const {i,u,v,k}=trecho(t);let s=v*u+k*u*u/2;for(let j=1;j<i;j++)s+=(CICLO[j][0]-CICLO[j-1][0])*(CICLO[j][1]+CICLO[j-1][1])/2;return s;},VOLTA_INTEIRA=area(FIM);
// Velocidade com a roda solta há t ms.
export function solta(t){
 if(t<SOBE)return VAI*t/SOBE;
 const {u,v,k}=trecho((t-SOBE)%FIM);return v+k*u;
}
// Quantos graus ela já andou nesse tempo. Sai do relógio, e não dos quadros: em celular lento o vai e vem tem o mesmo tamanho.
export function percurso(t){
 if(t<SOBE)return VAI*t*t/(2*SOBE);
 return VAI*SOBE/2+Math.floor((t-SOBE)/FIM)*VOLTA_INTEIRA+area((t-SOBE)%FIM);
}
// Freada: de onde estiver, para trás ou para a frente, ela retoma o embalo e para no vão escolhido.
export function freada({angulo,v},agora,vao){
 const ms=56*(VAI-v),meio=angulo+(v+VAI)/2*ms,n=vao(meio);
 return {...n,t:agora,de:angulo,v,ms,meio,fim:2*(n.to-meio)/VAI};
}
export function freando(f,agora){
 const t=agora-f.t;
 if(t<f.ms)return {angulo:f.de+f.v*t+(VAI-f.v)*t*t/(2*f.ms),v:f.v+(VAI-f.v)*t/f.ms};
 const u=Math.min(1,(t-f.ms)/f.fim);
 return {angulo:u<1?f.meio+(f.to-f.meio)*u*(2-u):f.to,v:VAI*(1-u),parou:u>=1};
}
