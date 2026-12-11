/**
 * Coral Crown — Antigravity Edition
 * Motor de jogo fiel à dinâmica do King Rico Circus v7:
 * - Grade 3×3 (8 linhas: 3 colunas ×1, 3 horizontais ×2, 2 diagonais ×3, tela cheia ×150)
 * - 5 símbolos pagantes (0.2, 0.5, 1.5, 2.5, 5.0)
 * - Escudo (0..5): defende Krag (moedas) e Jawz (roletas); NUNCA defende Vex (escudos)
 * - Roleta (0..5): ao atingir 5/5 dispara Roda de Atlântida em tela cheia
 * - 3 Vilões com dado interativo (Krag/moedas, Vex/escudos 1–4, Jawz/roletas)
 * - Classificação WIN (<20×), BIG WIN (20×–34.9×), SUPER WIN (≥35×)
 */

export const BETS = [0.5, 1, 2, 5, 10, 25, 50, 100];

export const SYMBOLS = {
  pearl:   { id: 'pearl',   name: 'Concha Pérola',   kind: 'cash',    pay: 0.2, color: '#ff9ec7' },
  coin:    { id: 'coin',    name: 'Moeda Atlante',   kind: 'cash',    pay: 0.5, color: '#ffd24c' },
  crystal: { id: 'crystal', name: 'Cristal Marinho', kind: 'cash',    pay: 1.5, color: '#2ef2ff' },
  crown:   { id: 'crown',   name: 'Coroa de Coral',  kind: 'cash',    pay: 2.5, color: '#ff7058' },
  chest:   { id: 'chest',   name: 'Baú Abissal',     kind: 'cash',    pay: 5.0, color: '#ffb800' },
  shield:  { id: 'shield',  name: 'Escudo Aegis',    kind: 'special', pay: 0,   color: '#46f0d2' },
  wheel:   { id: 'wheel',   name: 'Roda Atlante',    kind: 'special', pay: 0,   color: '#c46bff' },
  krag:    { id: 'krag',    name: 'Krag',            kind: 'villain', pay: 0,   color: '#ff3b30', target: 'coins',  defendable: true  },
  vex:     { id: 'vex',     name: 'Vex',             kind: 'villain', pay: 0,   color: '#00d47e', target: 'shields', defendable: false },
  jawz:    { id: 'jawz',    name: 'Jawz',            kind: 'villain', pay: 0,   color: '#0095ff', target: 'wheels', defendable: true  },
};

export const CASH_IDS = ['pearl', 'coin', 'crystal', 'crown', 'chest'];
export const ALL_SYMBOL_IDS = Object.keys(SYMBOLS);

export const LINES = [
  // Colunas (×1)
  { id: 'c0', cells: [0, 3, 6], dir: 'col', mult: 1 },
  { id: 'c1', cells: [1, 4, 7], dir: 'col', mult: 1 },
  { id: 'c2', cells: [2, 5, 8], dir: 'col', mult: 1 },
  // Horizontais (×2)
  { id: 'r0', cells: [0, 1, 2], dir: 'row', mult: 2 },
  { id: 'r1', cells: [3, 4, 5], dir: 'row', mult: 2 },
  { id: 'r2', cells: [6, 7, 8], dir: 'row', mult: 2 },
  // Diagonais (×3)
  { id: 'd0', cells: [0, 4, 8], dir: 'diag', mult: 3 },
  { id: 'd1', cells: [2, 4, 6], dir: 'diag', mult: 3 },
];

export const FULL_SCREEN_MULT = 150;
export const MAX_SHIELDS = 5;
export const MAX_WHEELS = 5;

export const WHEEL_SLICES = [
  { mult: 5,   color: '#18a8ff', accent: '#7ce0ff', label: '5×',   weight: 26 },
  { mult: 8,   color: '#00c97d', accent: '#7affc2', label: '8×',   weight: 22 },
  { mult: 10,  color: '#ff9500', accent: '#ffd37a', label: '10×',  weight: 18 },
  { mult: 15,  color: '#a84dff', accent: '#dfb5ff', label: '15×',  weight: 13 },
  { mult: 20,  color: '#ff3b7f', accent: '#ff9ec0', label: '20×',  weight: 9  },
  { mult: 35,  color: '#ff4d2e', accent: '#ffaa8a', label: '35×',  weight: 6  },
  { mult: 50,  color: '#00d9c0', accent: '#9effef', label: '50×',  weight: 4  },
  { mult: 100, color: '#ffc400', accent: '#fff2a6', label: '100×', weight: 2  },
];

// Pesos base dos símbolos para sorteio natural (RTP ~97-98% somando linhas + roleta + vilões)
const BASE_WEIGHTS = [
  ['pearl',   28],
  ['coin',    23],
  ['crystal', 16],
  ['crown',   11],
  ['chest',   7],
  ['shield',  6.5],
  ['wheel',   6.5],
];

const VILLAIN_IDS = ['krag', 'vex', 'jawz'];

function pickWeighted(entries) {
  const total = entries.reduce((s, [, w]) => s + w, 0);
  let r = Math.random() * total;
  for (const [val, w] of entries) {
    r -= w;
    if (r <= 0) return val;
  }
  return entries[entries.length - 1][0];
}

export function roundCoins(v) {
  return Math.round(v * 100) / 100;
}

export function classifyWin(amount, bet) {
  if (amount <= 0 || bet <= 0) return 'none';
  const ratio = amount / bet;
  if (ratio >= 35) return 'super';
  if (ratio >= 20) return 'big';
  return 'win';
}

export function evaluateGrid(grid, bet) {
  const wins = [];
  let totalCash = 0;
  let shieldsWon = 0;
  let wheelsWon = 0;
  let villainHit = null;

  // Tela cheia de símbolo pagante
  const first = grid[0];
  const isFullCash = SYMBOLS[first]?.kind === 'cash' && grid.every((id) => id === first);
  if (isFullCash) {
    const payout = roundCoins(bet * FULL_SCREEN_MULT);
    return {
      fullScreen: true,
      fullSymbol: first,
      wins: [{ id: 'full', cells: [0,1,2,3,4,5,6,7,8], symbol: first, dir: 'full', mult: FULL_SCREEN_MULT, payout }],
      totalCash: payout,
      shieldsWon: 0,
      wheelsWon: 0,
      villainHit: null,
      tier: classifyWin(payout, bet),
    };
  }

  for (const line of LINES) {
    const [a, b, c] = line.cells;
    const symId = grid[a];
    if (symId && symId === grid[b] && symId === grid[c]) {
      const sym = SYMBOLS[symId];
      if (!sym) continue;
      if (sym.kind === 'cash') {
        const payout = roundCoins(bet * sym.pay * line.mult);
        totalCash = roundCoins(totalCash + payout);
        wins.push({ ...line, symbol: symId, payout });
      } else if (symId === 'shield') {
        shieldsWon += 1;
        wins.push({ ...line, symbol: symId, payout: 0 });
      } else if (symId === 'wheel') {
        wheelsWon += 1;
        wins.push({ ...line, symbol: symId, payout: 0 });
      } else if (sym.kind === 'villain' && !villainHit) {
        villainHit = { villain: symId, line };
        wins.push({ ...line, symbol: symId, payout: 0 });
      }
    }
  }

  return {
    fullScreen: false,
    fullSymbol: null,
    wins,
    totalCash,
    shieldsWon,
    wheelsWon,
    villainHit,
    tier: classifyWin(totalCash, bet),
  };
}

function fillNonWinning(grid, avoidSet = new Set()) {
  const pool = CASH_IDS.filter((id) => !avoidSet.has(id));
  for (let i = 0; i < 9; i++) {
    if (!grid[i]) {
      // escolhe símbolo evitando criar trincas acidentais
      let picked = pool[Math.floor(Math.random() * pool.length)];
      for (let attempt = 0; attempt < 8; attempt++) {
        const cand = pool[(Math.floor(Math.random() * pool.length) + attempt) % pool.length];
        grid[i] = cand;
        const ev = evaluateGrid(grid, 1);
        if (ev.wins.length === 0) { picked = cand; break; }
      }
      grid[i] = picked;
    }
  }
  return grid;
}

/**
 * Gera uma grade para o próximo giro (natural ou forçada pelo seletor de demonstração 🎯)
 */
export function generateSpin({ bet, shields, wheels, force = 'auto' }) {
  let grid = Array(9).fill(null);

  if (force === 'fullscreen') {
    const sym = 'chest';
    grid = Array(9).fill(sym);
  } else if (force === 'superwin') {
    // Duas diagonais + linha central de Baú/Coroa (>= 35×)
    grid = [
      'chest', 'crown', 'chest',
      'chest', 'chest', 'chest',
      'chest', 'crown', 'chest',
    ];
  } else if (force === 'bigwin') {
    // Diagonal de Baú (15×) + linha horizontal de Coroa (5×) + coluna = ~25×
    grid = [
      'chest', 'crown', 'pearl',
      'coin',  'chest', 'crystal',
      'crown', 'crown', 'chest',
    ];
    // Ajustar para garantir >= 20× e < 35×:
    // r0: chest(5)*2=10 + d0: chest(5)*3=15 => 25×!
    grid = [
      'chest', 'chest', 'chest',
      'coin',  'chest', 'pearl',
      'crown', 'crystal', 'chest',
    ];
  } else if (force === 'win') {
    grid = [
      'pearl',   'coin',    'crystal',
      'crystal', 'crystal', 'crystal',
      'coin',    'pearl',   'crown',
    ];
  } else if (force === 'shield') {
    grid = [
      'pearl',  'coin',   'crown',
      'shield', 'shield', 'shield',
      'crystal','pearl',  'coin',
    ];
  } else if (force === 'wheel' || force === 'wheel_full') {
    grid = [
      'coin',  'pearl', 'crystal',
      'wheel', 'wheel', 'wheel',
      'crown', 'coin',  'pearl',
    ];
  } else if (force === 'krag' || force === 'vex' || force === 'jawz') {
    grid = [
      'pearl', 'coin', 'crystal',
      force,   force,  force,
      'crown', 'pearl','coin',
    ];
  } else {
    // Giro natural
    const roll = Math.random();
    if (roll < 0.085) {
      // Ataque de vilão (8.5%)
      const v = VILLAIN_IDS[Math.floor(Math.random() * VILLAIN_IDS.length)];
      const line = LINES[3 + Math.floor(Math.random() * 3)]; // linha horizontal para leitura clara
      line.cells.forEach((idx) => { grid[idx] = v; });
      fillNonWinning(grid, new Set([v]));
    } else if (roll < 0.145) {
      // Trinca de escudo ou roleta (6%)
      const sp = Math.random() < 0.5 ? 'shield' : 'wheel';
      const line = LINES[Math.floor(Math.random() * 6)];
      line.cells.forEach((idx) => { grid[idx] = sp; });
      fillNonWinning(grid, new Set([sp]));
    } else {
      // Sorteio orgânico de símbolos + possível vilão avulso para suspense
      for (let i = 0; i < 9; i++) {
        grid[i] = pickWeighted(BASE_WEIGHTS);
      }
      // 25% de chance de colocar 1 ou 2 vilões avulsos em posições que não estraguem prêmio
      if (Math.random() < 0.28) {
        const evCheck = evaluateGrid(grid, bet);
        const protectedCells = new Set(evCheck.wins.flatMap((w) => w.cells));
        const free = [0,1,2,3,4,5,6,7,8].filter((i) => !protectedCells.has(i));
        if (free.length >= 2) {
          const v = VILLAIN_IDS[Math.floor(Math.random() * VILLAIN_IDS.length)];
          const count = Math.random() < 0.35 ? 2 : 1;
          for (let k = 0; k < count && free.length > 0; k++) {
            const pickIdx = free.splice(Math.floor(Math.random() * free.length), 1)[0];
            grid[pickIdx] = v;
          }
        }
      }
    }
  }

  const evaluation = evaluateGrid(grid, bet);

  // Checa defesa por escudo contra Krag / Jawz (NUNCA contra Vex)
  let defended = false;
  let defenseReplacement = null;
  if (evaluation.villainHit) {
    const vInfo = SYMBOLS[evaluation.villainHit.villain];
    if (vInfo.defendable && shields > 0) {
      defended = true;
      // Escudo quebra o vilão central da trinca e coloca uma Moeda/Cristal de bônus
      const midCell = evaluation.villainHit.line.cells[1];
      defenseReplacement = { cell: midCell, newSymbol: 'crystal' };
    }
  }

  return {
    grid,
    evaluation,
    defended,
    defenseReplacement,
    forceWheelFull: force === 'wheel_full',
  };
}

/**
 * Calcula faces e resultado do dado de cada vilão
 */
export function buildDiceSetup(villainId, { bet, balance, shields, wheels }) {
  if (villainId === 'krag') {
    // Rouba moedas: 6 faces = 1×, 2×, 3×, 4×, 5×, 6× da aposta (limitado ao saldo)
    const mults = [1, 2, 3, 4, 5, 6];
    const faces = mults.map((m) => ({
      face: m,
      value: roundCoins(Math.min(balance, bet * m)),
      label: formatCoinsShort(Math.min(balance, bet * m)),
      pips: m,
    }));
    const rolledIdx = Math.floor(Math.random() * 6);
    return {
      villain: 'krag',
      title: 'Krag ataca seu tesouro!',
      subtitle: 'Arraste o dado para rolar',
      feltColor: '#e8382e',
      feltDark: '#8a1414',
      pipIcon: 'coin',
      faces,
      rolledIndex: rolledIdx,
      rolledFace: faces[rolledIdx],
      skipReason: balance <= 0 ? 'Cofre vazio!' : null,
    };
  }

  if (villainId === 'vex') {
    // Rouba de 1 a 4 escudos (limitado ao estoque atual) — NUNCA defendido
    if (shields <= 0) {
      return { villain: 'vex', skipReason: 'Sem escudos para Vex roubar!', faces: [], rolledFace: { value: 0 } };
    }
    const maxSteal = Math.min(4, shields);
    const faces = Array.from({ length: 6 }, (_, i) => {
      const val = (i % maxSteal) + 1;
      return { face: i + 1, value: val, label: `-${val}`, pips: val };
    });
    const rolledIdx = Math.floor(Math.random() * 6);
    return {
      villain: 'vex',
      title: 'Vex quer seus Escudos!',
      subtitle: 'Arraste o dado para rolar',
      feltColor: '#06b569',
      feltDark: '#055e38',
      pipIcon: 'shield',
      faces,
      rolledIndex: rolledIdx,
      rolledFace: faces[rolledIdx],
      skipReason: null,
    };
  }

  // jawz: rouba fichas de roleta (1..estoque)
  if (wheels <= 0) {
    return { villain: 'jawz', skipReason: 'Sem fichas de roleta para Jawz!', faces: [], rolledFace: { value: 0 } };
  }
  const maxSteal = Math.min(4, wheels);
  const faces = Array.from({ length: 6 }, (_, i) => {
    const val = (i % maxSteal) + 1;
    return { face: i + 1, value: val, label: `-${val}`, pips: val };
  });
  const rolledIdx = Math.floor(Math.random() * 6);
  return {
    villain: 'jawz',
    title: 'Jawz mira sua Roleta!',
    subtitle: 'Arraste o dado para rolar',
    feltColor: '#1285f5',
    feltDark: '#0a3f82',
    pipIcon: 'wheel',
    faces,
    rolledIndex: rolledIdx,
    rolledFace: faces[rolledIdx],
    skipReason: null,
  };
}

export function spinWheelPrize(bet) {
  const entries = WHEEL_SLICES.map((s, idx) => [idx, s.weight]);
  const index = pickWeighted(entries);
  const slice = WHEEL_SLICES[index];
  const payout = roundCoins(bet * slice.mult);
  return {
    index,
    slice,
    payout,
    tier: classifyWin(payout, bet),
  };
}

export function formatCoins(v) {
  return Number(v || 0).toLocaleString('pt-BR', {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function formatCoinsShort(v) {
  if (v >= 1000) return `${(v / 1000).toFixed(1).replace('.0', '')}k`;
  return Number.isInteger(v) ? String(v) : v.toFixed(2).replace('.', ',');
}
