// A cut through the ore deposit. The lower contour follows the excavator base.
export function mineralBank(){
 const gems=[[12,82,.79,-23],[24,86,1.19,11],[35,86,.65,37],[72,59,.62,-28],
  [302,81,.76,-24],[311,85,1.05,14],[385,105,1.25,-16],[391,111,.88,19]];
 const nuggets=[[48,73,5],[54,69,3],[61,73,2],[84,67,3],[99,78,4],[105,74,2],[111,73,2],[133,71,3],
  [215,78,3],[231,80,2],[254,85,5],[264,84,3],[276,90,2],[326,89,5],[337,94,4],[345,90,2],[366,103,6],[373,98,3],[8,106,3],[16,99,2],[38,93,4],[60,86,2],[392,129,4]];
 return `<svg class="forge-bank" aria-hidden="true" viewBox="0 0 400 151" preserveAspectRatio="none">
 <defs>
 <linearGradient id="kr-earth" x2="0" y2="1"><stop stop-color="#391930"/><stop offset=".55" stop-color="#84412e"/><stop offset="1" stop-color="#3b1928"/></linearGradient>
 <linearGradient id="kr-vein" x2=".13" y2="1"><stop stop-color="#ffbc54"/><stop offset=".44" stop-color="#e28237"/><stop offset="1" stop-color="#a54427"/></linearGradient>
 <linearGradient id="kr-gem" x2=".27" y2="1"><stop stop-color="#faffff"/><stop offset=".42" stop-color="#49faff"/><stop offset=".8" stop-color="#00a6dd"/><stop offset="1" stop-color="#145192"/></linearGradient>
 <g id="kr-crystal"><path fill="#563037" d="M-8 2l1-14 6-9 8 8L8 1z"/><path fill="url(#kr-gem)" d="M-6 0v-12l6-8 6 8V0z"/><path fill="#fff" d="M-6-12l6-8-2 10v8z"/><path fill="#118acf" d="M-2-10l8-2V0z"/><path fill="#03d9fc" d="M-2-10L0-20l6 8z"/></g>
 <g id="kr-nugget"><path fill="#773219" d="M-1 .4L-.6-.7.3-1 1-.3.8.6-.4 1z"/><path fill="#ffbf23" d="M-1 0l.4-.85.9-.32.7.7-.4.93-.93.14z"/><path fill="#fff798" d="M-1 0l.4-.85.9-.32.22.55-.8.47z"/></g>
 <g id="kr-flash"><path fill="#fff6ad" d="M0-7Q.5-.8 6 0 .6.3 0 7-.4.5-6 0-.7-.5 0-7"/><circle r="1.55" fill="white"/></g>
 </defs>
 <clipPath id="kr-bank-edge"><path d="M0 0H400V150L382 143 372 132 352 135 333 126 319 126 292 113 262 109 245 100 206 96 194 91 162 94 126 88 92 92 81 98 62 97 43 111 19 115 0 128Z"/></clipPath>
 <g clip-path="url(#kr-bank-edge)">
 <path fill="#271529" d="M0 0H400V150L382 143 372 132 352 135 333 126 319 126 292 113 262 109 245 100 206 96 194 91 162 94 126 88 92 92 81 98 62 97 43 111 19 115 0 128Z"/>
 <path fill="url(#kr-earth)" d="M0 0H400V144L384 137 374 126 354 130 329 119 314 119 295 108 268 103 248 96 219 92 185 87 159 90 127 84 90 88 73 95 58 94 40 106 18 109 0 122Z"/>
 <path fill="#aa5030" d="M0 40Q74 14 199 36T400 48V89Q327 59 260 62Q134 32 0 80Z"/>
 <path fill="url(#kr-vein)" d="M0 58Q45 31 116 37T279 57Q342 58 400 74V95L357 85 321 87 294 75 255 73 217 64 172 58 115 55 90 59 64 58 42 74 0 89Z"/>
 <path fill="#faad51" d="M0 59Q45 30 116 37T279 57Q342 58 400 74L400 80Q355 62 282 62Q214 58 148 46T0 65Z"/>
 <path fill="#653022" d="M0 108L37 91 58 90 81 79 108 84 133 78 178 83 204 80 231 89 260 88 291 97 309 109 339 103 383 120 400 114V142L376 125 352 126 323 115 306 117 294 107 250 97 185 86 155 89 129 84 86 89 67 95 54 94 37 105 14 111 0 121Z"/>
 <path fill="#b96032" d="M2 106L21 90 39 93 28 99ZM74 83L90 67 99 70 95 79ZM129 74L142 66 166 79ZM269 93L290 84 298 99ZM328 105L351 92 375 115ZM386 123L399 114V136Z"/>
 ${gems.map(([x,y,s,a])=>`<use href="#kr-crystal" transform="translate(${x} ${y}) rotate(${a}) scale(${s})"/>`).join('')}
 ${nuggets.map(([x,y,s])=>`<use href="#kr-nugget" transform="translate(${x} ${y}) scale(${s})"/>`).join('')}
 ${[[26,68],[49,72],[100,76],[308,67],[335,94],[383,88],[252,84],[10,105]].map(([x,y],i)=>`<use href="#kr-flash" x="${x}" y="${y}" style="animation-delay:-${i*.79}s"/>`).join('')}
 </g></svg>`;
}
