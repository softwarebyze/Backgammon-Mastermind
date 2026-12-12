import type { SageCubeContext } from './cube-context';
// TypeScript API for the bgsage engine.
//
// The structural types below mirror Backgammon Mastermind's
// src/lib/game/types.ts (Player, BoardPoint, Move, GameState). They are
// declared locally so this module doesn't depend on the host app; the app's
// GameState and Move are assignable to these.
import { requireNativeModule } from 'expo-modules-core';
import { Platform } from 'react-native';
import { encodeCubeContext } from './cube-context';
import { rankCandidates } from './rank-candidates';
import * as webEngine from './web-engine';

export type { SageCubeContext } from './cube-context';

export type SagePlayer = 'white' | 'black';
export type SageBoardPoint = { player: SagePlayer | null; count: number };
export type SageGameState = {
  /** Index 0 unused; indices 1..24 are the board points. */
  points: SageBoardPoint[];
  bar: Record<SagePlayer, number>;
  currentPlayer: SagePlayer;
  dice: [number, number];
  remainingDice: number[];
};
/** from: 0 = bar, 1..24 = point. to: 1..24 = point, 25 = bear off. */
export type SageMove = { from: number; to: number; dieIndex: number };

export class SageEngineError extends Error {}

// Lazily resolved so that importing this module never throws when the native
// side isn't linked (e.g. Expo Go) — only actual engine calls fail. Callers
// then offer no hint.
//
// Platform routing:
//   iOS / Android -> the Expo native module (Swift/Kotlin -> C ABI).
//   web           -> the WebAssembly build, lazy-loaded by ./web-engine
//                    (~13MB of weights download on first use).
//                    Static import on purpose: import() splits it into a web
//                    chunk that Expo probes before loading, which reports
//                    "Requiring unknown module" as a fatal error (#353).
// Positional on purpose: these match the native module's AsyncFunction args.
type SageEngineApi = {
  // eslint-disable-next-line max-params -- Mirrors the shared native analysis boundary.
  analyzePosition: (board: number[], dice: number[], ply: number, context: number[], operation: number) => Promise<string>;
  // eslint-disable-next-line max-params
  analyzeCheckers: (board: number[], die1: number, die2: number, ply: number) => Promise<string>;
  // eslint-disable-next-line max-params
  analyzeCube: (board: number[], cubeValue: number, cubeOwner: number, ply: number) => Promise<string>;
};

let cachedApi: SageEngineApi | null = null;
async function engineApi(): Promise<SageEngineApi> {
  if (cachedApi)
    return cachedApi;
  if (Platform.OS === 'web') {
    cachedApi = {
      analyzePosition: webEngine.analyzePosition,
      analyzeCheckers: webEngine.analyzeCheckers,
      analyzeCube: webEngine.analyzeCube,
    };
    return cachedApi;
  }
  try {
    cachedApi = requireNativeModule('Bgsage') as SageEngineApi;
  }
  catch (e) {
    throw new SageEngineError(`Bgsage native module is not linked: ${String(e)}`);
  }
  return cachedApi;
}

// ---- board conversion: Mastermind <-> bgsage player-on-roll 26-array ----
function sageIdx(appPoint: number, p: SagePlayer): number {
  return p === 'white' ? appPoint : 25 - appPoint;
}
function appPoint(sage: number, p: SagePlayer): number {
  return p === 'white' ? sage : 25 - sage;
}

/** Mastermind GameState -> bgsage board[26] (index 0 = opp bar, 25 = my bar). */
export function gameStateToSageBoard(state: SageGameState): number[] {
  const P = state.currentPlayer;
  const opp: SagePlayer = P === 'white' ? 'black' : 'white';
  const b = Array.from({ length: 26 }, () => 0);
  for (let i = 1; i <= 24; i++) {
    const pt = state.points[i];
    if (!pt || !pt.player || pt.count === 0)
      continue;
    b[sageIdx(i, P)] = pt.player === P ? pt.count : -pt.count;
  }
  b[25] = state.bar[P];
  b[0] = state.bar[opp];
  return b;
}

// ---- move decomposition: engine's resulting board -> individual moves ----
type RawMove = { from: number; to: number; die: number };
function boardEq(a: number[], b: number[]): boolean {
  for (let i = 0; i < 26; i++) {
    if (a[i] !== b[i])
      return false;
  }
  return true;
}
function singleMoves(w: number[], d: number): { from: number; to: number }[] {
  const moves: { from: number; to: number }[] = [];
  const fromBar = w[25] > 0;
  let allHome = !fromBar;
  for (let k = 7; k <= 24 && allHome; k++) {
    if (w[k] > 0)
      allHome = false;
  }
  const sources: number[] = fromBar ? [25] : [];
  if (!fromBar) {
    for (let i = 1; i <= 24; i++) {
      if (w[i] > 0)
        sources.push(i);
    }
  }
  for (const from of sources) {
    if (from === 25) {
      const to = 25 - d;
      if (w[to] >= -1)
        moves.push({ from, to });
    }
    else {
      const to = from - d;
      if (to >= 1) {
        if (w[to] >= -1)
          moves.push({ from, to });
      }
      else if (allHome && from <= d) {
        let higher = false;
        for (let k = from + 1; k <= 24; k++) {
          if (w[k] > 0) {
            higher = true;
            break;
          }
        }
        if (from === d || !higher)
          moves.push({ from, to: 0 });
      }
    }
  }
  return moves;
}
function applySingle(w: number[], m: { from: number; to: number }): number[] {
  const n = w.slice();
  n[m.from]--;
  if (m.to !== 0) {
    if (n[m.to] === -1) {
      n[m.to] = 1;
      n[0]++;
    }
    else {
      n[m.to]++;
    }
  }
  return n;
}

/**
 * Recover the player-on-roll moves that turn `oldB` into `newB`.
 * Boards are bgsage 26-arrays (index 0 = opponent bar, 25 = player bar,
 * 0 as a move destination = bear off). Returns null when no legal sequence
 * of `dice` reaches the end board.
 */
export function decomposePlayerOnRollBoard(
  oldB: number[],
  newB: number[],
  dice: number[],
): RawMove[] | null {
  const orders
    = dice.length === 2 && dice[0] !== dice[1] ? [[dice[0], dice[1]], [dice[1], dice[0]]] : [dice.slice()];
  // A board can match before every playable die is spent (3/off vs 3/2 2/off
  // with 4-1 at the end of a bear-off); keep the sequence that plays the most dice.
  let best: RawMove[] | null = null;
  for (const order of orders) {
    let nodes = 0;
    const dfs = (w: number[], di: number, seq: RawMove[]): boolean => {
      // Longer sequences win. A one-die bear-off can match for either die of a
      // non-double; the rules require the higher die when both are legal.
      const higherSingle = best !== null && best.length === 1 && seq.length === 1 && seq[0].die > best[0].die;
      if (boardEq(w, newB) && (!best || seq.length > best.length || higherSingle)) {
        best = seq;
        if (seq.length === order.length)
          return true;
      }
      if (di >= order.length || ++nodes > 300000)
        return false;
      const cands = singleMoves(w, order[di]);
      if (cands.length === 0)
        return dfs(w, di + 1, seq);
      for (const m of cands) {
        if (dfs(applySingle(w, m), di + 1, seq.concat([{ from: m.from, to: m.to, die: order[di] }])))
          return true;
      }
      return false;
    };
    if (dfs(oldB.slice(), 0, []))
      return best;
  }
  return best;
}

// ---- public API ----
export type SageTurnCandidate = {
  /** Resulting board (bgsage 26-array, player-on-roll perspective). */
  board: number[];
  /** Cubeless equity for the player on roll after this candidate. */
  equity: number;
};

export type SageTurnPlan = {
  /** Best full-turn move sequence, Mastermind-style (dieIndex into state.remainingDice). */
  moves: SageMove[];
  /** Cubeless equity of the best move for the player on roll. */
  equity: number;
  /** Every legal candidate's resulting board + equity, best first. */
  candidates: SageTurnCandidate[];
};

/**
 * The move sequence that turns the position on roll into `target`, one of the
 * boards a plan listed as a candidate. Mastermind-style moves, with dieIndex
 * into state.remainingDice. Throws SageEngineError when no sequence of these
 * dice reaches it.
 */
export function sageMovesToBoard(state: SageGameState, target: number[]): SageMove[] {
  const P = state.currentPlayer;
  const board = gameStateToSageBoard(state);
  const [d1, d2] = state.dice;
  const dice = d1 === d2 ? [d1, d1, d1, d1] : [d1, d2];
  const seq = decomposePlayerOnRollBoard(board, target, dice);
  if (!seq)
    throw new SageEngineError('could not decompose sage result into moves');
  const used = Array.from({ length: state.remainingDice.length }, () => false);
  return seq.map((m) => {
    const j = state.remainingDice.findIndex((v, k) => !used[k] && v === m.die);
    if (j === -1)
      throw new SageEngineError('die mismatch while mapping sage move');
    used[j] = true;
    return {
      from: m.from === 25 ? 0 : appPoint(m.from, P),
      to: m.to === 0 ? 25 : appPoint(m.to, P),
      dieIndex: j,
    };
  });
}

/**
 * Ask the engine for the full checker-play turn, with equities. Returns the
 * best move sequence plus every candidate's resulting board and equity
 * (best first) — the candidate list powers tutor-mode blunder detection
 * (equity loss of the played move vs the engine's best).
 * Throws SageEngineError when the engine is unavailable or its output can't
 * be decomposed. Callers offer no hint and the tutor stays silent.
 */
export async function planSageTurnFull(state: SageGameState, ply: 1 | 2 = 2, context?: SageCubeContext): Promise<SageTurnPlan> {
  const board = gameStateToSageBoard(state);
  const [d1, d2] = state.dice;
  let raw: string;
  try {
    const api = await engineApi();
    raw = context
      ? await api.analyzePosition(board, [d1, d2], ply, encodeCubeContext(context), 0)
      : await api.analyzeCheckers(board, d1, d2, ply);
  }
  catch (e) {
    throw new SageEngineError(`sage analyzeCheckers failed: ${String(e)}`);
  }
  const json = JSON.parse(raw);
  if (json.error || !json.moves || json.moves.length === 0) {
    throw new SageEngineError(`sage returned no moves: ${json.error ?? String(raw).slice(0, 120)}`);
  }
  const candidates = rankCandidates(json.moves.map(
    (m: { board: number[]; cubeless_equity: number; equity: number }) => ({
      board: m.board,
      equity: Number(context ? m.equity : m.cubeless_equity),
    }),
  ));
  // Use cube-aware equity when context exists. Lessons without a cube retain
  // cubeless evaluation. Hint and Tutor always use the same candidate ranking.
  const moves = sageMovesToBoard(state, candidates[0].board);
  return { moves, equity: candidates[0].equity, candidates };
}

/**
 * Ask the engine for the full checker-play turn. Returns Mastermind-style
 * Moves (with dieIndex into state.remainingDice) ready to animate.
 * Throws SageEngineError when the engine is unavailable or its output can't
 * be decomposed. Callers offer no hint.
 */
export async function planSageTurn(state: SageGameState, ply: 1 | 2 = 2): Promise<SageMove[]> {
  return (await planSageTurnFull(state, ply)).moves;
}

export type SageCubeVerdict = {
  action: string;
  shouldDouble: boolean;
  shouldTake: boolean;
  shouldBeaver: boolean;
  equityNoDouble: number;
  equityDoubleTake: number;
  equityDoublePass: number;
};

/**
 * Cube decision for the player on roll. cubeOwner: 0 = centered, 1 = player
 * on roll owns the cube, 2 = opponent owns it. (Mastermind has no doubling
 * cube decisions with the same context as checker analysis.)
 */
// Positional on purpose: cubeValue, cubeOwner, and ply match the native module.
// eslint-disable-next-line max-params
export async function sageCubeDecision(
  state: SageGameState,
  cubeValue: number,
  cubeOwner: 0 | 1 | 2,
  ply: 1 | 2 = 2,
  context?: SageCubeContext,
): Promise<SageCubeVerdict> {
  const board = gameStateToSageBoard(state);
  const api = await engineApi();
  const raw: string = context
    ? await api.analyzePosition(board, [0, 0], ply, encodeCubeContext(context), 1)
    : await api.analyzeCube(board, cubeValue, cubeOwner, ply);
  const j = JSON.parse(raw);
  if (j.error)
    throw new SageEngineError(`sage cube failed: ${j.error}`);
  if (typeof j.should_double !== 'boolean' || typeof j.should_take !== 'boolean' || typeof j.is_beaver !== 'boolean'
    || ![j.equity_nd, j.equity_dt, j.equity_dp].every(Number.isFinite)) {
    throw new SageEngineError('sage returned invalid cube analysis');
  }
  return {
    action: j.optimal_action ?? 'unknown',
    shouldDouble: !!j.should_double,
    shouldTake: j.should_take,
    shouldBeaver: j.is_beaver,
    equityNoDouble: +j.equity_nd,
    equityDoubleTake: +j.equity_dt,
    equityDoublePass: +j.equity_dp,
  };
}

export async function preparePositionAnalysis() {
  if (Platform.OS === 'web')
    await webEngine.prepareWebAnalysis();
}
