// Medalhões da V-101 (e, dela para trás, da V-100), publicadas direto no site em 28/12 pela conta do dono e trazidas sem mudança.
// Medalhão atrás da peça: marquise de ouro com lâmpadas fixas, que só alternam a força, e raios em vermelho rosado na trinca, verde na esmeralda e azul no escudo.
// montar.mjs troca, uma por uma, as regras da prévia por estas.
export const REGRAS=[
[` @media(prefers-reduced-motion:reduce){.kr-knob{transition:none}.kr-orb:after{animation:none}.kr-jewel:before,.kr-jewel img{animation:none!important}}`,
` @media(prefers-reduced-motion:reduce){.kr-knob{transition:none}.kr-jewel:before,.kr-jewel img{animation:none!important}}`],
[` .kr-orb{box-shadow:0 0 16px 3px #ffb52ec0,0 3px 5px #a2400050;background:
  radial-gradient(closest-side,#fffbd8 0 22%,#ffee9ec0 42%,#ffd95a00 68%),
  radial-gradient(closest-side,#0000 83%,#c2186b 84% 86%,#0000 87%),
  radial-gradient(closest-side,#0000 86%,#ffc52e 87% 93%,#ff9a14 98%),
  repeating-conic-gradient(from 11.25deg,#ff2f98 0 22.5deg,#ff86c8 22.5deg 45deg)}
 /* Lâmpadas de marquise correndo no aro. */
 .kr-orb:after{content:'';position:absolute;inset:0;background:url("data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 124 124'><circle cx='119.2' cy='62.0' r='2.2' fill='%23ff8a1c'/><circle cx='114.8' cy='83.9' r='3.3' fill='%23fffbe0'/><circle cx='102.4' cy='102.4' r='2.2' fill='%23ff8a1c'/><circle cx='83.9' cy='114.8' r='3.3' fill='%23fffbe0'/><circle cx='62.0' cy='119.2' r='2.2' fill='%23ff8a1c'/><circle cx='40.1' cy='114.8' r='3.3' fill='%23fffbe0'/><circle cx='21.6' cy='102.4' r='2.2' fill='%23ff8a1c'/><circle cx='9.2' cy='83.9' r='3.3' fill='%23fffbe0'/><circle cx='4.8' cy='62.0' r='2.2' fill='%23ff8a1c'/><circle cx='9.2' cy='40.1' r='3.3' fill='%23fffbe0'/><circle cx='21.6' cy='21.6' r='2.2' fill='%23ff8a1c'/><circle cx='40.1' cy='9.2' r='3.3' fill='%23fffbe0'/><circle cx='62.0' cy='4.8' r='2.2' fill='%23ff8a1c'/><circle cx='83.9' cy='9.2' r='3.3' fill='%23fffbe0'/><circle cx='102.4' cy='21.6' r='2.2' fill='%23ff8a1c'/><circle cx='114.8' cy='40.1' r='3.3' fill='%23fffbe0'/></svg>");animation:krBulbs .36s steps(1) infinite}
 @keyframes krBulbs{50%{rotate:22.5deg}}`,
` /* Marquise de ouro. As lâmpadas ficam fixas, só a intensidade se alterna. */
 .kr-orb{
  --raio:#ff206b;--luz:#ff8db7;--sombra:#bf0b4d;--halo:#ffab2bc7;
  background:
   radial-gradient(closest-side,#0000 82%,var(--sombra) 83%,#7e2a07 84%,#ffe58a 85.5%,#0000 87% 95%,#ffef85 96%,#e77104 98%,#ad460c 99%,#0000 100%),
   linear-gradient(170deg,#ffffff38,#fff0 33% 78%,#ed5c0026),
   radial-gradient(closest-side,#0000 83%,#ffab0e 84%,#ffda4b 87%,#ffae04 91%,#ff9b09 94%,#ff9108 98%),
   radial-gradient(closest-side,#fffed7 12%,#fffaceb0 38%,#fffbd000 70%,#6b001624 82%,#0000 83%),
   repeating-conic-gradient(from 11.25deg,var(--raio) 0deg 22.5deg,var(--luz) 22.5deg 45deg);
  box-shadow:0 2px 3px #8832136e,0 0 15px 2px var(--halo)}
 .kr-orb:before,.kr-orb:after{
  content:'';position:absolute;inset:0;border-radius:50%;background:var(--kr-lamps) center/100% 100% no-repeat;
  --kr-lamps:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='-62 -62 124 124'%3E%3Cdefs%3E%3CradialGradient id='b' cx='.39' cy='.32' r='.65'%3E%3Cstop stop-color='white'/%3E%3Cstop offset='.56' stop-color='%23fffef1'/%3E%3Cstop offset='.86' stop-color='%23fff293'/%3E%3Cstop offset='1' stop-color='%23ffbc21'/%3E%3C/radialGradient%3E%3CradialGradient id='g'%3E%3Cstop stop-color='%23fff7ac'/%3E%3Cstop offset='1' stop-color='%23ffec66' stop-opacity='0'/%3E%3C/radialGradient%3E%3Cg id='l'%3E%3Ccircle cy='-56.3' r='7' fill='url(%23g)'/%3E%3Ccircle cy='-56.3' r='3.1' fill='url(%23b)' stroke='%23dc6c0b' stroke-width='.65'/%3E%3C/g%3E%3C/defs%3E%3Cuse href='%23l' transform='rotate(0)'/%3E%3Cuse href='%23l' transform='rotate(45)'/%3E%3Cuse href='%23l' transform='rotate(90)'/%3E%3Cuse href='%23l' transform='rotate(135)'/%3E%3Cuse href='%23l' transform='rotate(180)'/%3E%3Cuse href='%23l' transform='rotate(225)'/%3E%3Cuse href='%23l' transform='rotate(270)'/%3E%3Cuse href='%23l' transform='rotate(315)'/%3E%3C/svg%3E")}
 .kr-orb:after{transform:rotate(22.5deg)}
 @media(prefers-reduced-motion:no-preference){
  .kr-orb:before,.kr-orb:after{animation:krLamps .68s ease-in-out infinite alternate}
  .kr-orb:after{animation-delay:-.68s}}
 @keyframes krLamps{0%,14%{opacity:.42}86%,100%{opacity:1}}
`],
[` .kr-flash{opacity:0;background:radial-gradient(closest-side,#fffde8 0 46%,#fff09a 62%,#ffc21a 82%,#ff8a00 92%,#ff8a0000)}
 .kr-ring{opacity:0;background:radial-gradient(closest-side,#ff7a0000 76%,#ff9a1fcc 86%,#fff2a8 92%,#ff6a00 96%,#ff6a0000)}`,
` .kr-flash{opacity:0;background:radial-gradient(closest-side,#fffacf 20%,#ffdb8ecc 56%,#ff83593d 75%,#ff335000 96%)}
 .kr-ring{opacity:0;background:radial-gradient(closest-side,#ff877000 78%,#ffad8177 89%,#fff6bb 94%,#ff995400 100%)}`],
[` .kr-beam{height:18px;margin-top:-9px;overflow:hidden;border-radius:9px;`,
` .kr-beam{z-index:-1;height:18px;margin-top:-9px;overflow:hidden;border-radius:9px;`],
[` .kr-orb.kr-green{box-shadow:0 0 16px 3px #35ff9ab0,0 3px 5px #00402a50;background:
  radial-gradient(closest-side,#fbfff0 0 22%,#d9ffd9c0 42%,#8dffb500 68%),
  radial-gradient(closest-side,#0000 83%,#046a3a 84% 86%,#0000 87%),
  radial-gradient(closest-side,#0000 86%,#ffc52e 87% 93%,#ff9a14 98%),
  repeating-conic-gradient(from 11.25deg,#12b866 0 22.5deg,#7cf0ae 22.5deg 45deg)}`,
` .kr-orb.kr-green{--raio:#0bbb65;--luz:#77f5ac;--sombra:#006e38;--halo:#1cef8fa8}`],
[` .kr-jewel:before{content:'';position:absolute;inset:-26px;border-radius:50%;background:radial-gradient(closest-side,#f4ffd9 30%,#6bffa8d9 58%,#2dff9100);animation:krCall 1.1s ease-in-out infinite}`,
` .kr-jewel:before{content:'';position:absolute;inset:-26px;border-radius:50%;background:radial-gradient(closest-side,#ecffd7 32%,#39ff9cc9 48%,#12c87a00 80%);animation:krCall 1.1s ease-in-out infinite}`],
[` .kr-orb.kr-blue{box-shadow:0 0 16px 3px #35a8ffb8,0 3px 5px #00204a50;background:
  radial-gradient(closest-side,#f8fdff 0 22%,#d4eeffc0 42%,#8dd0ff00 68%),
  radial-gradient(closest-side,#0000 83%,#08347a 84% 86%,#0000 87%),
  radial-gradient(closest-side,#0000 86%,#ffc52e 87% 93%,#ff9a14 98%),
  repeating-conic-gradient(from 11.25deg,#1470e0 0 22.5deg,#74c0ff 22.5deg 45deg)}`,
` .kr-orb.kr-blue{--raio:#1475e9;--luz:#72caff;--sombra:#092f93;--halo:#25a6ffad}`],
[` .kr-jewel.kr-blue:before{background:radial-gradient(closest-side,#eefaff 30%,#6bbcffd9 58%,#2d95ff00)}`,
` .kr-jewel.kr-blue:before{background:radial-gradient(closest-side,#e4faff 32%,#42adffd9 48%,#247cff00 80%)}`]
];
// Em casas vizinhas na vertical o passo entre centros limita o diâmetro.
export const EMPILHA='function krStacked(cells){return cells.some(i=>cells.includes(i+3))?" kr-stacked":""}';
