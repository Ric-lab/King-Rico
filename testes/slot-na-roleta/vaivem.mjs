// TESTE · o vai e vem da roda no giro (dono, 26/12): ela vai rápido, freia, volta para trás e segue para a frente até parar.
// A roda é a de sempre, com os números nítidos; só o movimento muda, e sem solavanco: a velocidade nunca dá salto.
// Ele não decide nada: a parada continua no vão do valor que a carteira confirmou.
const SOBE=220,RETO=300,CHEIA=.62,CICLO=1250,MEDIA=.1,CHEGA=.7,VIRADA=230;
// Velocidade em graus por ms, com a roda solta há t ms. Se a rodada demora, ela continua indo e voltando.
export function solta(t){
 if(t<SOBE)return CHEIA*t/SOBE;
 if(t<RETO)return CHEIA;
 return MEDIA+(CHEIA-MEDIA)*Math.cos((t-RETO)/CICLO*2*Math.PI);
}
// Quantos graus ela já andou nesse tempo. Sai do relógio, e não dos quadros: em celular lento o vai e vem tem o mesmo tamanho.
export function percurso(t){
 if(t<SOBE)return CHEIA*t*t/(2*SOBE);
 if(t<RETO)return CHEIA*(t-SOBE/2);
 return CHEIA*(RETO-SOBE/2)+MEDIA*(t-RETO)+(CHEIA-MEDIA)*CICLO/(2*Math.PI)*Math.sin((t-RETO)/CICLO*2*Math.PI);
}
// Freada: de onde estiver, para trás ou para a frente, ela retoma o embalo e para no vão escolhido.
export function freada({angulo,v},agora,vao){
 const ms=VIRADA*(CHEGA-v),meio=angulo+(v+CHEGA)/2*ms,n=vao(meio);
 return {...n,t:agora,de:angulo,v,ms,meio,fim:2*(n.to-meio)/CHEGA};
}
export function freando(f,agora){
 const t=agora-f.t;
 if(t<f.ms)return {angulo:f.de+f.v*t+(CHEGA-f.v)*t*t/(2*f.ms),v:f.v+(CHEGA-f.v)*t/f.ms};
 const u=Math.min(1,(t-f.ms)/f.fim);
 return {angulo:u<1?f.meio+(f.to-f.meio)*u*(2-u):f.to,v:CHEGA*(1-u),parou:u>=1};
}
