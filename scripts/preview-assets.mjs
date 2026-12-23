// Mestres em PNG da arte atual ficam no Git, fora do que o jogador baixa.
// Só caminhos exatos. Arte nova entra por padrão.
const sourceOnly = new Set([
  'assets/symbols-v7.png',
]);
export const previewAsset = file => !sourceOnly.has(file);
