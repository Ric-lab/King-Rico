// Artwork local to the preview. The same jewel and crown appear on the shot and cannon.
const gold='<linearGradient id="g" x2="0" y2="1"><stop stop-color="#fffbd1"/><stop offset=".28" stop-color="#ffce3c"/><stop offset=".64" stop-color="#ed7505"/><stop offset="1" stop-color="#ffdf59"/></linearGradient>';
const crown='<path d="M-29 -15L-14 -5 0 -23 14 -5 29 -15 21 14H-21Z" fill="url(#g)" stroke="#a4450a" stroke-width="3"/><path d="M-19 7H19" stroke="#fff0a2" stroke-width="3"/><path d="M0 -12L6 -4 0 3 -6 -4Z" fill="#ff2556"/>';
export const ball='data:image/svg+xml,'+encodeURIComponent(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 128 128"><defs>${gold}<radialGradient id="steel" cx=".33" cy=".2" r=".8"><stop stop-color="#e5f8ff"/><stop offset=".22" stop-color="#768dfc"/><stop offset=".55" stop-color="#372083"/><stop offset=".88" stop-color="#11082c"/><stop offset="1" stop-color="#9351ed"/></radialGradient></defs><circle cx="64" cy="65" r="53" fill="url(#steel)" stroke="#260c43" stroke-width="4"/><g transform="rotate(-14 64 64)"><path d="M13 53Q64 83 115 53L116 70Q64 104 12 70Z" fill="url(#g)" stroke="#893217" stroke-width="2"/><circle cx="64" cy="69" r="30" fill="url(#g)" stroke="#692424" stroke-width="3"/><circle cx="64" cy="69" r="24" fill="#9c1145" stroke="#ffefa0" stroke-width="2"/><g transform="translate(64 70) scale(.69)">${crown}</g><ellipse cx="48" cy="25" rx="14" ry="5" fill="white" opacity=".86"/><path d="M26 92Q57 124 93 99" fill="none" stroke="#996aff" stroke-width="4"/></g></svg>`);
export const pig=`<svg viewBox="0 0 300 240" role="img" aria-label="Cofrinho real"><defs>${gold}
<radialGradient id="pink" cx=".35" cy=".23" r=".8"><stop stop-color="#fff6ee"/><stop offset=".4" stop-color="#ffb4cf"/><stop offset=".8" stop-color="#fd5589"/><stop offset="1" stop-color="#a61559"/></radialGradient></defs>
<ellipse cx="150" cy="219" rx="105" ry="12" fill="#150327" opacity=".65"/>
<g stroke="#870f49" stroke-width="5" fill="url(#pink)">
<path d="M248 134C300 145 277 96 263 111S273 142 292 105" fill="none" stroke="#ff78ad" stroke-width="8"/>
<rect x="73" y="176" width="42" height="43" rx="13"/><rect x="183" y="176" width="42" height="43" rx="13"/>
<ellipse cx="150" cy="127" rx="112" ry="85"/>
<path d="M61 94Q15 1 103 60M239 94Q285 1 197 60"/>
<ellipse cx="150" cy="147" rx="49" ry="33"/></g>
<g transform="translate(150 42) scale(1.47)">${crown}</g>
${[97,203].map(x=>`<ellipse cx="${x}" cy="111" rx="11" ry="16" fill="#420e39"/><circle cx="${x-3}" cy="105" r="5" fill="white"/>`).join('')}
<ellipse cx="132" cy="147" rx="8" ry="12" fill="#a01f56"/><ellipse cx="168" cy="147" rx="8" ry="12" fill="#a01f56"/>
<path d="M70 97Q78 78 94 76" stroke="white" opacity=".8" stroke-width="7" stroke-linecap="round" fill="none"/>
<g stroke="#6e1340" stroke-width="4" fill="none" stroke-linejoin="round">
${['M150 210l12-17-13-8 9-10','M155 189l33-5 8-14 25 1','M189 181l20-26 17 2 34-26','M151 195l-33-5-11-17-28 2-6-24-31-5'].map(d=>`<path class="fracture" opacity="0" d="${d}"/>`).join('')}</g></svg>`;
