import type { BoardObservation } from '../../src/lib/board-vision/types';
import type { GameState } from '../../src/lib/game/types';
import { createPositionState } from '../../src/lib/game/create-position';
import { reconcileObservedTurn } from './reconcile';

function board(whitePoint: number): GameState {
  return createPositionState({ placements: [{ point: whitePoint, player: 'white', count: 1 }, { point: 24, player: 'black', count: 15 }], borneOff: { white: 14 }, mode: 'vs-human' });
}
function observation(state: GameState): BoardObservation {
  return { points: state.points, bar: state.bar, checkers: [], reviewRequired: true };
}

it('retains both legal move orders rather than inventing a path from a final image', () => {
  const result = reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: observation(board(3)) });
  expect(result.status).toBe('ambiguous');
  expect(result.candidates.map(c => c.moves.map(m => [m.from, m.to]))).toEqual([
    [[6, 5], [5, 3]],
    [[6, 4], [4, 3]],
  ]);
  expect(result.reviewRequired).toBe(true);
});

it('rejects a stable intermediate position that has not used the complete legal roll', () => {
  expect(reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: observation(board(5)) }).status).toBe('no-legal-match');
});

it('derives bearoff from legal play and enforces the higher-die rule', () => {
  const target = board(2);
  target.points[2] = { player: null, count: 0 };
  const result = reconcileObservedTurn({ before: board(2), dice: [1, 2], observation: observation(target) });
  // Both dice can be used via 2→1→off, so spending only the 2 is illegal.
  expect(result.status).toBe('unique');
  expect(result.candidates[0]!.moves.map(m => m.die)).toEqual([1, 2]);
  expect(result.candidates[0]!.after.borneOff.white).toBe(15);
  expect(target.borneOff.white).toBe(14);
});

it('rejects an apparent disappearance that cannot be a legal bearoff', () => {
  const target = board(6);
  target.points[6] = { player: null, count: 0 };
  expect(reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: observation(target) }).status).toBe('no-legal-match');
});

it('returns search-limit instead of treating incomplete search as certainty', () => {
  const result = reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: observation(board(3)), maxNodes: 1 });
  expect(result.status).toBe('search-limit');
  expect(result.reviewRequired).toBe(true);
});

it('rejects conflicting and malformed detections before enumerating moves', () => {
  const seen = observation(board(3));
  seen.conflicts = [3];
  expect(reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: seen }).status).toBe('invalid-observation');
  seen.conflicts = [];
  seen.bar.white = -1;
  expect(reconcileObservedTurn({ before: board(6), dice: [1, 2], observation: seen }).status).toBe('invalid-observation');
});

it('requires an explicitly known roll and a turn-start state', () => {
  expect(() => reconcileObservedTurn({ before: board(6), dice: [0, 2], observation: observation(board(3)) })).toThrow('known valid roll');
  const before = board(6);
  before.phase = 'moving';
  expect(() => reconcileObservedTurn({ before, dice: [1, 2], observation: observation(board(3)) })).toThrow('confirmed position');
});

it('reconciles a hit from the bar followed by all four double moves', () => {
  const before = createPositionState({ placements: [{ point: 21, player: 'black', count: 1 }, { point: 24, player: 'black', count: 14 }], bar: { white: 1 }, borneOff: { white: 14 } });
  const after = createPositionState({ placements: [{ point: 9, player: 'white', count: 1 }, { point: 24, player: 'black', count: 14 }], bar: { black: 1 }, borneOff: { white: 14 } });
  const result = reconcileObservedTurn({ before, dice: [4, 4], observation: observation(after) });
  expect(result.status).toBe('unique');
  expect(result.candidates[0]!.moves.map(m => [m.from, m.to])).toEqual([[0, 21], [21, 17], [17, 13], [13, 9]]);
  expect(result.candidates[0]!.after.bar.black).toBe(1);
  expect(result.candidates[0]!.after.currentPlayer).toBe('black');
});

it('represents a confirmed blocked roll as a pass rather than a fabricated checker move', () => {
  const before = createPositionState({ placements: [{ point: 24, player: 'black', count: 2 }, { point: 23, player: 'black', count: 2 }, { point: 20, player: 'black', count: 11 }], bar: { white: 1 }, borneOff: { white: 14 } });
  const result = reconcileObservedTurn({ before, dice: [1, 2], observation: observation(before) });
  expect(result.status).toBe('unique');
  expect(result.candidates[0]!.moves).toEqual([]);
  expect(result.candidates[0]!.after.currentPlayer).toBe('black');
});

it('uses an observed intermediate board to distinguish otherwise identical final positions', () => {
  const input = { before: board(6), dice: [1, 2] as [number, number], observation: observation(board(3)) };
  const result = reconcileObservedTurn({ ...input, checkpoints: [observation(board(4))] });
  expect(result.status).toBe('unique');
  expect(result.candidates[0]!.moves.map(m => m.to)).toEqual([4, 3]);
  expect(reconcileObservedTurn({ ...input, checkpoints: [observation(board(3))] }).status).toBe('no-legal-match');
  expect(reconcileObservedTurn({ ...input, checkpoints: [observation(board(4)), observation(board(5))] }).status).toBe('no-legal-match');
});
