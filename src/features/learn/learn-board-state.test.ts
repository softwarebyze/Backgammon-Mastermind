import { createPositionState } from '@/lib/game/create-position';

import { attachCubeToState, buildLearnBoardDice } from './learn-board-state';

it('keeps a Crawford example locked with the displayed score', () => {
  const state = attachCubeToState(
    createPositionState({ useStandardSetup: true }),
    { value: 1, unavailable: true },
    { you: 4, opponent: 2, target: 5, crawford: true },
  );
  expect(state.match).toMatchObject({
    crawford: true,
    score: { white: 4, black: 2 },
    cube: { value: 1, owner: 'center' },
  });
});

it('shows no dice before the roll and sends opening dice to both sides', () => {
  expect(buildLearnBoardDice(createPositionState(), 'dots')).toBeNull();
  const opening = createPositionState({ useStandardSetup: true, dice: [5, 2] });
  expect(buildLearnBoardDice(opening, 'numbers', { openingRoll: true })?.opening).toEqual({
    dice: [5, 2],
    emphasis: 0,
  });
});
