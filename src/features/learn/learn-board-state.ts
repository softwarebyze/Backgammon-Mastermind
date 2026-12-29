import type { BoardDice } from '@/features/game/components/board/board-dice-layout';
import type { GameState } from '@/lib/game/types';
import type { LessonCubeVisual, LessonMatchHud } from '@/lib/learn/curriculum';

import { createMatch, scoreMatchGame } from '@/lib/game/match';

export function attachCubeToState(state: GameState, cube?: LessonCubeVisual, matchHud?: LessonMatchHud): GameState {
  if (!cube) {
    return state;
  }
  return scoreMatchGame({
    ...state,
    match: {
      ...createMatch(matchHud?.target ?? 0),
      score: { white: matchHud?.you ?? 0, black: matchHud?.opponent ?? 0 },
      crawford: Boolean(cube.unavailable),
      crawfordPlayed: Boolean(matchHud?.postCrawford),
      cube: { value: cube.value, owner: cube.owner ?? 'center' },
      pendingOffer: cube.pendingOffer ?? null,
    },
  });
}

export function buildLearnBoardDice(
  state: GameState,
  displayStyle: BoardDice['displayStyle'],
  { openingRoll = false, animateRoll = false } = {},
): BoardDice | null {
  if (state.dice[0] === 0 && state.dice[1] === 0) {
    return null;
  }
  const [white, black] = state.dice;
  const emphasis = white === black ? null : white > black ? 0 : 1;
  return {
    dice: state.dice,
    remainingDice: state.remainingDice,
    player: state.currentPlayer,
    displayStyle,
    animateRoll,
    opening: openingRoll ? { dice: state.dice, emphasis } : null,
  };
}
