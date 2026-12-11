/**
 * Axo Treasure — Antigravity Edition v2
 * Motor com regras fiéis + polimento AAA:
 * - Grade 3×3 (colunas ×1, horizontais ×2, diagonais ×3, tela cheia ×150)
 * - 5 símbolos pagantes 3D (0.2, 0.5, 1.5, 2.5, 5.0)
 * - Escudo Aegis (0..5): defende Krag e Jawz (se houver roletas); NUNCA defende Vex.
 *   Quebra o vilão central e REAVALIA a grade (pode formar linha premiada transversal!).
 * - Roda de Atlântida (0..5): base calculada pela média das 5 apostas coletadas;
 *   5ª ficha garante prêmio em moedas na grade inicial.
 * - Dado dos 3 Vilões com face 0..5 (0 = escapou!), distribuição justa 0..N para Vex/Jawz,
 *   e 1 golpe do Krag por unidade sorteada.
 * - Detecção de antecipação (suspense no 3º rolo quando 2 símbolos especiais/vilões alinham).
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
  krag:    { id: 'krag',    name: 'Krag',            kind: 'villain', pay: 0,   color: '#ff3b30', target: 'coins',   defendable: true  },
  vex:     { id: 'vex',     name: 'Vex',             kind: 'villain', pay: 0,   color: '#00d47e', target: 'shields', defendable: false },
  jawz:    { id: 'jawz',    name: 'Jawz',            kind: 'villain', pay: 0,   color: '#0095ff', target: 'wheels',  defendable: true  },
};

export const CASH_IDS = ['pearl', 'coin', 'crystal', 'crown', 'chest'];
export const ALL_SYMBOL_IDS = Object.keys(SYMBOLS);

export const LINES = [
  { id: 'c0', cells: [0, 3, 6], dir: 'col',  mult: 1 },
  { id: 'c1', cells: [1, 4, 7], dir: 'col',  mult: 1 },
  { id: 'c2', cells: [2, 5, 8], dir: 'col',  mult: 1 },
  { id: 'r0', cells: [0, 1, 2], dir: 'row',  mult: 2 },
  { id: 'r1', cells: [3, 4, 5], dir: 'row',  mult: 2 },
  { id: 'r2', cells: [6, 7, 8], dir: 'row',  mult: 2 },
  { id: 'd0', cells: [0, 4, 8], dir: 'diag', mult: 3 },
  { id: 'd1', cells: [2, 4, 6], dir: 'diag', mult: 3 },
];

export const FULL_SCREEN_MULT = 150;
export const MAX_SHIELDS = 5;
export const MAX_WHEELS = 5;

export const WHEEL_SLICES = [
  { mult: 5,   color: '#1890ff', accent: '#7ce0ff', label: '5×',   weight: 26 },
  { mult: 8,   color: '#00c478', accent: '#7affc2', label: '8×',   weight: 22 },
  { mult: 10,  color: '#ff8c00', accent: '#ffd37a', label: '10×',  weight: 18 },
  { mult: 15,  color: '#9b42ff', accent: '#dfb5ff', label: '15×',  weight: 13 },
  { mult: 20,  color: '#ff2f7a', accent: '#ff9ec0', label: '20×',  weight: 9  },
  { mult: 35,  color: '#ff4426', accent: '#ffaa8a', label: '35×',  weight: 6  },
  { mult: 50,  color: '#00cfba', accent: '#9effef', label: '50×',  weight: 4  },
  { mult: 100, color: '#ffc400', accent: '#fff2a6', label: '100×', weight: 2  },
];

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

/**
 * Detecta se as colunas 0 e 1 já têm 2 símbolos de alto valor, especial ou vilão alinhados
 * para ativar o feixe de antecipação (suspense) na coluna 2!
 */
export function detectAnticipation(grid) {
  const exciting = new Set(['chest', 'crown', 'shield', 'wheel', 'krag', 'vex', 'jawz']);
  // Checa linhas horizontais e diagonais nos 2 primeiros rolos (col 0 e col 1)
  const pairs = [
    [0, 1], [3, 4], [6, 7], // horizontais
    [0, 4], [6, 4],         // diagonais
  ];
  for (const [a, b] of pairs) {
    if (grid[a] && grid[a] === grid[b] && exciting.has(grid[a])) {
      return {
        active: true,
        symbol: grid[a],
        isVillain: SYMBOLS[grid[a]].kind === 'villain',
      };
    }
  }
  return { active: false, symbol: null, isVillain: false };
}

function fillNonWinning(grid, avoidSet = new Set()) {
  const pool = CASH_IDS.filter((id) => !avoidSet.has(id));
  for (let i = 0; i < 9; i++) {
    if (!grid[i]) {
      let picked = pool[Math.floor(Math.random() * pool.length)];
      for (let attempt = 0; attempt < 8; attempt++) {
        const cand = pool[(Math.floor(Math.random() * pool.length) + attempt) % pool.length];
        grid[i] = cand;
        if (evaluateGrid(grid, 1).wins.length === 0) { picked = cand; break; }
      }
      grid[i] = picked;
    }
  }
  return grid;
}

export function generateSpin({ bet, shields, wheels, force = 'auto' }) {
  let grid = Array(9).fill(null);

  if (force === 'fullscreen') {
    grid = Array(9).fill('chest');
  } else if (force === 'superwin') {
    grid = [
      'chest', 'crown', 'chest',
      'chest', 'chest', 'chest',
      'chest', 'crown', 'chest',
    ];
  } else if (force === 'bigwin') {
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
    // 5ª roleta garante prêmio em moedas na grade inicial (linha 0: moedas)
    grid = [
      'coin',  'coin',  'coin',
      'wheel', 'wheel', 'wheel',
      'crown', 'pearl', 'crystal',
    ];
  } else if (force === 'krag' || force === 'vex' || force === 'jawz') {
    // Coloca coluna central com potencial de formar prêmio se defendido!
    grid = [
      'pearl', 'crystal', 'coin',
      force,   force,     force,
      'crown', 'crystal', 'pearl',
    ];
  } else {
    const roll = Math.random();
    if (roll < 0.085) {
      const v = VILLAIN_IDS[Math.floor(Math.random() * VILLAIN_IDS.length)];
      const line = LINES[3 + Math.floor(Math.random() * 3)];
      line.cells.forEach((idx) => { grid[idx] = v; });
      fillNonWinning(grid, new Set([v]));
    } else if (roll < 0.15) {
      const sp = Math.random() < 0.5 ? 'shield' : 'wheel';
      const line = LINES[3 + Math.floor(Math.random() * 3)];
      line.cells.forEach((idx) => { grid[idx] = sp; });
      fillNonWinning(grid, new Set([sp]));
    } else {
      for (let i = 0; i < 9; i++) {
        grid[i] = pickWeighted(BASE_WEIGHTS);
      }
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

  let evaluation = evaluateGrid(grid, bet);

  // Regra da 5ª roleta: garante linha mínima pagante se a grade não premiou moedas
  const willReachWheel5 = (wheels + evaluation.wheelsWon >= MAX_WHEELS) || force === 'wheel_full';
  if (willReachWheel5 && evaluation.totalCash === 0 && !evaluation.villainHit) {
    const wheelCells = new Set(evaluation.wins.flatMap((w) => w.cells));
    for (const row of [[0,1,2], [6,7,8]]) {
      if (row.every((idx) => !wheelCells.has(idx))) {
        row.forEach((idx) => { grid[idx] = 'coin'; });
        evaluation = evaluateGrid(grid, bet);
        break;
      }
    }
  }

  // Checa defesa por escudo:
  // - Krag: defende se shields > 0
  // - Jawz: defende se shields > 0 E wheels > 0 (sem roletas não consome escudo!)
  // - Vex: NUNCA defende
  let defended = false;
  let defenseReplacement = null;
  let postDefenseGrid = null;
  let postDefenseEval = null;

  if (evaluation.villainHit) {
    const vId = evaluation.villainHit.villain;
    const vInfo = SYMBOLS[vId];
    const hasTargetStock = vId === 'jawz' ? wheels > 0 : true;
    if (vInfo.defendable && shields > 0 && hasTargetStock) {
      defended = true;
      const midCell = evaluation.villainHit.line.cells[1];
      const replacementSym = 'crystal';
      defenseReplacement = { cell: midCell, newSymbol: replacementSym };
      postDefenseGrid = [...grid];
      postDefenseGrid[midCell] = replacementSym;
      postDefenseEval = evaluateGrid(postDefenseGrid, bet);
    }
  }

  return {
    grid,
    evaluation,
    anticipation: detectAnticipation(grid),
    defended,
    defenseReplacement,
    postDefenseGrid,
    postDefenseEval,
    forceWheelFull: force === 'wheel_full',
  };
}

/**
 * Monta as 6 faces do dado com a regra real 0..N (incluindo ZERO para escapar!)
 */
function buildResourceDiceValues(stock) {
  const n = Math.min(5, Math.max(1, stock));
  if (n === 5) return [0, 1, 2, 3, 4, 5];
  if (n === 1) return [0, 0, 0, 1, 1, 1];
  if (n === 2) return [0, 0, 1, 1, 2, 2];
  // Para N=3 (0,1,2,3) ou N=4 (0,1,2,3,4): todos aparecem 1× e extras variam aleatoriamente
  const base = Array.from({ length: n + 1 }, (_, i) => i);
  const pool = [...base];
  while (base.length < 6) {
    const pick = pool.splice(Math.floor(Math.random() * pool.length), 1)[0];
    base.push(pick);
  }
  return base.sort((a, b) => a - b);
}

export function buildDiceSetup(villainId, { bet, balance, shields, wheels }) {
  if (villainId === 'krag') {
    if (balance <= 0) {
      return { villain: 'krag', skipReason: 'Cofre vazio!', faces: [], rolledFace: { value: 0, units: 0 } };
    }
    const unitsList = [0, 1, 2, 3, 4, 5];
    const faces = unitsList.map((u) => {
      const val = roundCoins(Math.min(balance, bet * u));
      return {
        face: u,
        units: u,
        value: val,
        label: u === 0 ? '0' : formatCoinsShort(val),
        isZero: u === 0,
      };
    });
    const rolledIdx = Math.floor(Math.random() * 6);
    return {
      villain: 'krag',
      title: 'KRAG',
      feltColor: '#f24329',
      feltDark: '#8f130d',
      pipIcon: 'coin',
      faces,
      rolledIndex: rolledIdx,
      rolledFace: faces[rolledIdx],
      skipReason: null,
    };
  }

  if (villainId === 'vex') {
    if (shields <= 0) {
      return { villain: 'vex', skipReason: 'Sem escudos!', faces: [], rolledFace: { value: 0, units: 0 } };
    }
    const vals = buildResourceDiceValues(Math.min(4, shields));
    const faces = vals.map((u) => ({
      face: u,
      units: u,
      value: u,
      label: u === 0 ? '0' : `-${u}`,
      isZero: u === 0,
    }));
    const rolledIdx = Math.floor(Math.random() * 6);
    return {
      villain: 'vex',
      title: 'VEX',
      feltColor: '#06ba6b',
      feltDark: '#045733',
      pipIcon: 'shield',
      faces,
      rolledIndex: rolledIdx,
      rolledFace: faces[rolledIdx],
      skipReason: null,
    };
  }

  // jawz
  if (wheels <= 0) {
    return { villain: 'jawz', skipReason: 'Sem roletas!', faces: [], rolledFace: { value: 0, units: 0 } };
  }
  const vals = buildResourceDiceValues(wheels);
  const faces = vals.map((u) => ({
    face: u,
    units: u,
    value: u,
    label: u === 0 ? '0' : `-${u}`,
    isZero: u === 0,
  }));
  const rolledIdx = Math.floor(Math.random() * 6);
  return {
    villain: 'jawz',
    title: 'JAWZ',
    feltColor: '#1288ff',
    feltDark: '#073c85',
    pipIcon: 'wheel',
    faces,
    rolledIndex: rolledIdx,
    rolledFace: faces[rolledIdx],
    skipReason: null,
  };
}

export function spinWheelPrize(baseBet) {
  const entries = WHEEL_SLICES.map((s, idx) => [idx, s.weight]);
  const index = pickWeighted(entries);
  const slice = WHEEL_SLICES[index];
  const payout = roundCoins(baseBet * slice.mult);
  return {
    index,
    slice,
    baseBet,
    payout,
    tier: classifyWin(payout, baseBet),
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
