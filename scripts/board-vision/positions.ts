import type { GameState } from '../../src/lib/game/types';
import { createInitialState } from '../../src/lib/game/constants';
import { applyDiceRoll, applyMove, getLegalMoves, passTurn } from '../../src/lib/game/moves';
import { random } from './geometry';

export type Split = 'train' | 'validation' | 'test';
export type Scenario = 'midgame' | 'standard' | 'bar' | 'bearoff' | 'tall-stack' | 'low-contrast' | 'occlusion';
export type BoardPosition = Pick<GameState, 'points' | 'bar' | 'borneOff' | 'currentPlayer' | 'dice'>;

export function positionKey(p: BoardPosition): string {
  return JSON.stringify([p.points, p.bar, p.borneOff]);
}

/** Content partitioning prevents the SAME board from leaking between splits. */
export function positionSplit(p: BoardPosition): Split {
  let hash = 2166136261;
  for (const character of positionKey(p))
    hash = Math.imul(hash ^ character.charCodeAt(0), 16777619);
  const bucket = (hash >>> 0) % 10;
  return bucket < 7 ? 'train' : bucket < 9 ? 'validation' : 'test';
}

export function simulatePosition(seed: number): BoardPosition {
  const rng = random(seed);
  let state = createInitialState('vs-human');
  state.phase = 'rolling';
  const turns = 8 + Math.floor(rng() * 65);
  let reachedWin = false;
  for (let turn = 0; turn < turns && !reachedWin && !state.winner; turn++) {
    state = applyDiceRoll(state, [1 + Math.floor(rng() * 6), 1 + Math.floor(rng() * 6)]);
    for (let step = 0; step < 4 && state.phase === 'moving'; step++) {
      const moves = getLegalMoves(state);
      if (!moves.length)
        break;
      const next = applyMove(state, moves[Math.floor(rng() * moves.length)]!);
      // Keep benchmark samples playable, including the position immediately before a win.
      if (next.winner) {
        reachedWin = true;
        break;
      }
      state = next;
    }
    if (state.phase === 'no-move')
      state = passTurn(state);
  }
  return { points: state.points, bar: state.bar, borneOff: state.borneOff, currentPlayer: state.currentPlayer, dice: [1 + Math.floor(rng() * 6), 1 + Math.floor(rng() * 6)] };
}

/** Constructed edge-case fixtures are identified as such; they are not game samples. */
export function fixturePosition(scenario: Scenario): BoardPosition {
  const state = createInitialState('vs-human');
  state.dice = [3, 5];
  if (scenario === 'bar') {
    state.points[13]!.count = 3;
    state.points[12]!.count = 4;
    state.bar = { white: 2, black: 1 };
  }
  if (scenario === 'bearoff' || scenario === 'tall-stack') {
    state.points = Array.from({ length: 25 }, () => ({ player: null, count: 0 }));
    if (scenario === 'bearoff') {
      state.points[2] = { player: 'white', count: 3 };
      state.points[5] = { player: 'white', count: 2 };
      state.points[20] = { player: 'black', count: 4 };
      state.points[23] = { player: 'black', count: 2 };
      state.borneOff = { white: 10, black: 9 };
    }
    else {
      state.points[6] = { player: 'white', count: 9 };
      state.points[8] = { player: 'white', count: 6 };
      state.points[19] = { player: 'black', count: 8 };
      state.points[17] = { player: 'black', count: 7 };
    }
  }
  return { points: state.points, bar: state.bar, borneOff: state.borneOff, currentPlayer: state.currentPlayer, dice: state.dice };
}
