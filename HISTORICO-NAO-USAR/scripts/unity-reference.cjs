// Execute na raiz da versão web que servirá de referência.
const fs = require('node:fs');
const assert = require('node:assert/strict');
const {createHash} = require('node:crypto');
const engine = require(process.cwd() + '/cloud/engine.cjs');
const version = 9;
const cash = engine.cashIds(version);
const symbols = JSON.parse(fs.readFileSync('ui/park/reel-symbols.json')).symbols.filter(s => s.id !== 15);
const lines = engine.ALL_LINES.map((cells,i) => ({cells, multiplier:engine.lineMultiplier(i,version)}));
const cases = [];
function record(grid, bet) {
  const expected = engine.evaluate(grid, bet, version);
  cases.push({grid,bet,expected});
  return expected;
}
for (const id of cash) {
  for (const [i,line] of lines.entries()) {
    // Nenhum dos outros quatro símbolos ocorre três vezes.
    const others = cash.filter(x => x !== id);
    let next = 0;
    const grid = Array.from({length:9}, (_,k) => line.cells.includes(k) ? id : others[next++ % others.length]);
    for (const bet of [2.5,10]) assert.deepEqual(record(grid,bet).lines,[i]);
  }
  assert.equal(record(Array(9).fill(id),10).full,true);
}
const portrait = [10,2,0,6,8,5,11,12,14];
record(portrait,10);
for (const id of [5,11,12,13,14]) record([0,2,6,id,id,id,8,10,0],10);
const sha256 = file => createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const files = [...new Set(symbols.map(s=>s.source))];
const king = "assets/king-rico/violet-v3/";
files.push(...fs.readdirSync(king).filter(name=>name.endsWith(".webp")).sort().map(name=>king+name));
const reference = {
  version, bets:engine.BETS, lines, portrait, symbols,
  pay:Object.fromEntries(cash.map(id => [id,engine.slotSymbols(version)[id].pay])),
  sha256:Object.fromEntries(files.map(file=>[file,sha256(file)])), cases
};
const file = 'docs/unity/circus-v9.json';
const json = JSON.stringify(reference,null,2)+'\n';
if (process.argv.includes('--check')) {
  assert.ok(fs.readFileSync(file,'utf8') === json, 'Divergência na referência do Circus. Confira antes de atualizar.');
} else if (process.argv.includes('--write')) fs.writeFileSync(file,json);
else process.stdout.write(json);
