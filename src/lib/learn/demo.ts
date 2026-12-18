import type { GameState, Move } from '@/lib/game/types';
import type { AcceptedMove } from '@/lib/learn/validate-step';

import { applyMove, getLegalMoves } from '@/lib/game/moves';

export function buildLessonDemo(
  initial: GameState,
  planned: readonly AcceptedMove[] = [],
): { before: GameState; after: GameState; move: Move }[] {
  const beats = [];
  let state = initial;
  for (const { from, to } of planned) {
    const move = getLegalMoves(state).find(move => move.from === from && move.to === to);
    if (!move) {
      break;
    }
    const next = applyMove(state, move);
    const after: GameState = next.currentPlayer === state.currentPlayer
      ? next
      : { ...next, currentPlayer: state.currentPlayer, dice: state.dice };
    beats.push({ before: state, after, move });
    state = after;
  }
  return beats;
}
