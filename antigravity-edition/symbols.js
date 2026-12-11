/**
 * Coral Crown — Arte de alta definição dos 10 símbolos dos rolos
 * 5 símbolos pagantes + Escudo + Roleta em SVG glossy multicamadas
 * 3 vilões usando as artes exclusivas WebP recortadas com moldura temática
 */

export const SYMBOL_SVGS = {
  pearl: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <radialGradient id="sp-shell" cx="50%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#ffd9ea"/>
          <stop offset="55%" stop-color="#ff7ab8"/>
          <stop offset="100%" stop-color="#b8296d"/>
        </radialGradient>
        <radialGradient id="sp-pearl" cx="35%" cy="30%" r="70%">
          <stop offset="0%" stop-color="#ffffff"/>
          <stop offset="45%" stop-color="#fff4e0"/>
          <stop offset="85%" stop-color="#e5d0f2"/>
          <stop offset="100%" stop-color="#b99bd6"/>
        </radialGradient>
      </defs>
      <path d="M16 74 C12 42, 34 20, 60 18 C86 20, 108 42, 104 74 C98 88, 82 96, 60 98 C38 96, 22 88, 16 74 Z" fill="url(#sp-shell)" stroke="#ffe599" stroke-width="3.5"/>
      <path d="M60 20 L60 94 M38 25 L48 92 M82 25 L72 92 M24 44 L36 86 M96 44 L84 86" stroke="#ffaad0" stroke-width="2.5" stroke-linecap="round" opacity="0.7"/>
      <ellipse cx="60" cy="86" rx="34" ry="12" fill="#8f1d56" opacity="0.65"/>
      <circle cx="60" cy="68" r="22" fill="url(#sp-pearl)" stroke="#fff" stroke-width="2"/>
      <ellipse cx="52" cy="59" rx="7" ry="4.5" fill="#fff" opacity="0.92" transform="rotate(-24 52 59)"/>
      <circle cx="71" cy="75" r="2.5" fill="#fff" opacity="0.6"/>
    </svg>`,

  coin: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="sc-rim" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fff3a8"/>
          <stop offset="45%" stop-color="#ffbe26"/>
          <stop offset="100%" stop-color="#c97100"/>
        </linearGradient>
        <radialGradient id="sc-face" cx="35%" cy="30%" r="75%">
          <stop offset="0%" stop-color="#ffea75"/>
          <stop offset="60%" stop-color="#f5a616"/>
          <stop offset="100%" stop-color="#b55d00"/>
        </radialGradient>
      </defs>
      <circle cx="60" cy="62" r="45" fill="#8f4500"/>
      <circle cx="60" cy="58" r="45" fill="url(#sc-rim)" stroke="#fff4ba" stroke-width="3"/>
      <circle cx="60" cy="58" r="36" fill="url(#sc-face)" stroke="#ffe27a" stroke-width="2.5"/>
      <path d="M60 32 L60 82 M45 45 C45 58, 52 62, 60 62 C68 62, 75 58, 75 45 M60 32 L54 41 M60 32 L66 41 M45 45 L41 51 M75 45 L79 51" fill="none" stroke="#fff7c2" stroke-width="5.5" stroke-linecap="round" stroke-linejoin="round"/>
      <ellipse cx="44" cy="38" rx="12" ry="5" fill="#fff" opacity="0.55" transform="rotate(-32 44 38)"/>
    </svg>`,

  crystal: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="scr-a" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#c4ffff"/>
          <stop offset="45%" stop-color="#1fe4ff"/>
          <stop offset="100%" stop-color="#0073b8"/>
        </linearGradient>
        <linearGradient id="scr-b" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#7efcff"/>
          <stop offset="100%" stop-color="#005299"/>
        </linearGradient>
      </defs>
      <polygon points="60,12 96,42 84,104 36,104 24,42" fill="url(#scr-a)" stroke="#d9ffff" stroke-width="3" stroke-linejoin="round"/>
      <polygon points="60,12 78,44 60,104 42,44" fill="url(#scr-b)" opacity="0.72"/>
      <polygon points="60,12 96,42 78,44" fill="#e0ffff" opacity="0.78"/>
      <polygon points="60,12 24,42 42,44" fill="#99f6ff" opacity="0.65"/>
      <polygon points="42,44 78,44 60,104" fill="#00b4e6" opacity="0.45"/>
      <path d="M36 30 L40 20 L44 30 L54 34 L44 38 L40 48 L36 38 L26 34 Z" fill="#ffffff" opacity="0.92"/>
    </svg>`,

  crown: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="sco-g" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#fff299"/>
          <stop offset="50%" stop-color="#ffb81c"/>
          <stop offset="100%" stop-color="#c96800"/>
        </linearGradient>
        <radialGradient id="sco-r" cx="40%" cy="35%" r="65%">
          <stop offset="0%" stop-color="#ff99a8"/>
          <stop offset="55%" stop-color="#ff2450"/>
          <stop offset="100%" stop-color="#8c0020"/>
        </radialGradient>
      </defs>
      <path d="M18 82 L12 36 L40 56 L60 22 L80 56 L108 36 L102 82 Z" fill="url(#sco-g)" stroke="#fff3b0" stroke-width="3.2" stroke-linejoin="round"/>
      <rect x="18" y="80" width="84" height="16" rx="7" fill="url(#sco-g)" stroke="#fff3b0" stroke-width="3"/>
      <circle cx="12" cy="34" r="6" fill="#ffe77a" stroke="#fff" stroke-width="1.5"/>
      <circle cx="60" cy="20" r="7.5" fill="#ffe77a" stroke="#fff" stroke-width="1.8"/>
      <circle cx="108" cy="34" r="6" fill="#ffe77a" stroke="#fff" stroke-width="1.5"/>
      <polygon points="60,46 71,62 60,76 49,62" fill="url(#sco-r)" stroke="#ffd6de" stroke-width="2"/>
      <circle cx="36" cy="88" r="4.5" fill="#32f5ff"/>
      <circle cx="60" cy="88" r="5" fill="#ff3b6b"/>
      <circle cx="84" cy="88" r="4.5" fill="#32f5ff"/>
    </svg>`,

  chest: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="sch-w" x1="0%" y1="0%" x2="0%" y2="100%">
          <stop offset="0%" stop-color="#b85d1e"/>
          <stop offset="100%" stop-color="#5c2609"/>
        </linearGradient>
        <linearGradient id="sch-g" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fff4a3"/>
          <stop offset="50%" stop-color="#ffba1a"/>
          <stop offset="100%" stop-color="#b86200"/>
        </linearGradient>
      </defs>
      <path d="M18 52 C18 26, 102 26, 102 52 Z" fill="url(#sch-w)" stroke="url(#sch-g)" stroke-width="5"/>
      <ellipse cx="60" cy="54" rx="38" ry="12" fill="#ffe866"/>
      <circle cx="42" cy="50" r="7" fill="#ffd02b" stroke="#fff5b8" stroke-width="1.5"/>
      <circle cx="56" cy="46" r="8" fill="#2ef2ff" stroke="#d9ffff" stroke-width="1.5"/>
      <circle cx="72" cy="48" r="7.5" fill="#ff3b6b" stroke="#ffd6e0" stroke-width="1.5"/>
      <circle cx="82" cy="53" r="6" fill="#ffd02b" stroke="#fff5b8" stroke-width="1.5"/>
      <rect x="16" y="54" width="88" height="46" rx="9" fill="url(#sch-w)" stroke="url(#sch-g)" stroke-width="5.5"/>
      <rect x="16" y="66" width="88" height="9" fill="url(#sch-g)"/>
      <rect x="49" y="56" width="22" height="24" rx="6" fill="url(#sch-g)" stroke="#fff7c2" stroke-width="2"/>
      <circle cx="60" cy="68" r="4" fill="#592200"/>
    </svg>`,

  shield: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="ssh-bg" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#8cffea"/>
          <stop offset="48%" stop-color="#00cfa8"/>
          <stop offset="100%" stop-color="#006b7d"/>
        </linearGradient>
        <linearGradient id="ssh-rim" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fff5b5"/>
          <stop offset="50%" stop-color="#ffc229"/>
          <stop offset="100%" stop-color="#b86b00"/>
        </linearGradient>
      </defs>
      <path d="M60 12 L100 28 V60 C100 84, 80 100, 60 108 C40 100, 20 84, 20 60 V28 Z" fill="url(#ssh-bg)" stroke="url(#ssh-rim)" stroke-width="7" stroke-linejoin="round"/>
      <path d="M60 22 L90 34 V59 C90 78, 74 91, 60 98 C46 91, 30 78, 30 59 V34 Z" fill="none" stroke="#d4fff7" stroke-width="2.5" opacity="0.8"/>
      <circle cx="60" cy="57" r="15" fill="#fff7e6" stroke="#ffc933" stroke-width="3"/>
      <ellipse cx="55" cy="52" rx="5" ry="3.2" fill="#fff" opacity="0.95" transform="rotate(-25 55 52)"/>
    </svg>`,

  wheel: `
    <svg viewBox="0 0 120 120" class="sym-svg" aria-hidden="true">
      <defs>
        <linearGradient id="swh-g" x1="0%" y1="0%" x2="100%" y2="100%">
          <stop offset="0%" stop-color="#fff3a8"/>
          <stop offset="50%" stop-color="#ffbe26"/>
          <stop offset="100%" stop-color="#b86200"/>
        </linearGradient>
      </defs>
      <circle cx="60" cy="60" r="46" fill="url(#swh-g)"/>
      <g transform="translate(60,60)">
        <path d="M0,0 L0,-38 A38,38 0 0,1 26.8,-26.8 Z" fill="#18a8ff"/>
        <path d="M0,0 L26.8,-26.8 A38,38 0 0,1 38,0 Z" fill="#00c97d"/>
        <path d="M0,0 L38,0 A38,38 0 0,1 26.8,26.8 Z" fill="#ff9500"/>
        <path d="M0,0 L26.8,26.8 A38,38 0 0,1 0,38 Z" fill="#a84dff"/>
        <path d="M0,0 L0,38 A38,38 0 0,1 -26.8,26.8 Z" fill="#ff3b7f"/>
        <path d="M0,0 L-26.8,26.8 A38,38 0 0,1 -38,0 Z" fill="#ff4d2e"/>
        <path d="M0,0 L-38,0 A38,38 0 0,1 -26.8,-26.8 Z" fill="#00d9c0"/>
        <path d="M0,0 L-26.8,-26.8 A38,38 0 0,1 0,-38 Z" fill="#ffc400"/>
      </g>
      <circle cx="60" cy="60" r="39" fill="none" stroke="url(#swh-g)" stroke-width="7"/>
      <circle cx="60" cy="60" r="12" fill="url(#swh-g)" stroke="#fff7cc" stroke-width="2.5"/>
      <polygon points="60,8 53,21 67,21" fill="#ff3b5c" stroke="#fff" stroke-width="2"/>
    </svg>`,
};

export const VILLAIN_ASSETS = {
  krag: './assets/villain-krag.webp',
  vex:  './assets/villain-vex.webp',
  jawz: './assets/villain-jawz.webp',
};

export function renderSymbolMarkup(symId) {
  if (VILLAIN_ASSETS[symId]) {
    return `
      <div class="sym-villain sym-villain--${symId}">
        <img src="${VILLAIN_ASSETS[symId]}" alt="${symId}" draggable="false" />
      </div>`;
  }
  return SYMBOL_SVGS[symId] || '';
}
