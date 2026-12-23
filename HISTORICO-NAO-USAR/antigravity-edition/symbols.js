/**
 * Axo Treasure — Assets 3D de alta definição dos 10 símbolos dos rolos
 * 100% arte 3D glossy estilo Pixar/Supercell (WebP com transparência limpa)
 */

export const SYMBOL_ASSETS = {
  pearl:   './assets/sym-pearl.webp',
  coin:    './assets/sym-coin.webp',
  crystal: './assets/sym-crystal.webp',
  crown:   './assets/sym-crown.webp',
  chest:   './assets/sym-chest.webp',
  shield:  './assets/sym-shield.webp',
  wheel:   './assets/sym-wheel.webp',
  krag:    './assets/villain-krag.webp',
  vex:     './assets/villain-vex.webp',
  jawz:    './assets/villain-jawz.webp',
};

export const VILLAIN_ASSETS = {
  krag: './assets/villain-krag.webp',
  vex:  './assets/villain-vex.webp',
  jawz: './assets/villain-jawz.webp',
};

export function renderSymbolMarkup(symId) {
  const src = SYMBOL_ASSETS[symId];
  if (!src) return '';
  if (VILLAIN_ASSETS[symId]) {
    return `
      <div class="sym-art sym-villain sym-villain--${symId}">
        <img src="${src}" alt="${symId}" draggable="false" />
      </div>`;
  }
  return `
    <div class="sym-art sym-item sym-item--${symId}">
      <img src="${src}" alt="${symId}" draggable="false" />
    </div>`;
}
