// Keep modelling inputs and superseded exports in Git, outside the web payload.
// Exact paths only. New assets, including dynamic ones, ship by default.
const sourceOnly = new Set([
  'assets/models/tex', 'assets/models/procedural.js',
  'assets/models/king-rico.glb', 'assets/models/king-rico-anim.glb',
  'assets/models/happeach-claw.glb',
  ...['candy','clover','coin','crown','curtain','drum','gem','peach','peach-game','scepter','tent','wild']
    .map(name=>'assets/models/sym-'+name+'.glb'),
  'assets/king-rico/fw6',
  'assets/stage-hd.png', 'assets/symbols-v6.png', 'assets/symbols-v7.png',
  'assets/machine/prize-thin-draft.png',
]);
export const previewAsset = file => !sourceOnly.has(file);
