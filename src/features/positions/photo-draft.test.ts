import { newPosition } from '@/lib/positions/position';
import { photoDraftPosition, photoTotals, transformPhotoDraft } from './photo-draft';

it('rotates each point by 180 degrees in the board coordinate system', () => {
  const draft = { ...newPosition(true), conflicts: [1, 13] };
  draft.points[1] = { player: 'white', count: 3 };
  draft.points[13] = { player: 'black', count: 2 };
  draft.bar = { white: 1, black: 2 };
  const result = transformPhotoDraft(draft, 'rotate');
  expect(result.points[13]).toEqual(draft.points[1]);
  expect(result.points[1]).toEqual(draft.points[13]);
  expect(result.conflicts).toEqual([13, 1]);
  expect(result.bar).toEqual(draft.bar);
  expect(transformPhotoDraft(result, 'rotate').points).toEqual(draft.points);
  expect(draft.points[1]).toEqual({ player: 'white', count: 3 });
});

it('mirrors columns within a row and swaps ownership without changing locations', () => {
  const draft = { ...newPosition(true), conflicts: [1] };
  draft.points[1] = { player: 'white', count: 3 };
  draft.points[13] = { player: 'black', count: 2 };
  draft.bar = { white: 1, black: 2 };
  const mirrored = transformPhotoDraft(draft, 'mirror');
  expect(mirrored.points[12]).toEqual(draft.points[1]);
  expect(mirrored.points[24]).toEqual(draft.points[13]);
  expect(mirrored.conflicts).toEqual([12]);
  const swapped = transformPhotoDraft(draft, 'colors');
  expect(swapped.points[1]).toEqual({ player: 'black', count: 3 });
  expect(swapped.bar).toEqual({ white: 2, black: 1 });
  expect(swapped.conflicts).toEqual([1]);
});

it('requires review, preserves checker totals and never infers roll or match settings', () => {
  const draft = newPosition();
  expect(() => photoDraftPosition(draft, 'black', false)).toThrow();
  expect(photoTotals(draft)).toEqual({ white: 15, black: 15 });
  const position = photoDraftPosition(draft, 'black', true);
  expect(position.currentPlayer).toBe('black');
  expect(position.context.turnOwner).toBe('black');
  expect(position.dice).toEqual([0, 0]);
  expect(position.borneOff).toEqual({ white: 0, black: 0 });
});

it('rejects impossible totals, empty readings and unresolved mixed-color points', () => {
  const draft = newPosition();
  expect(() => photoDraftPosition({ ...draft, conflicts: [6] }, 'white', true)).toThrow();
  expect(() => photoDraftPosition(newPosition(true), 'white', true)).toThrow();
  draft.bar.white = 1;
  expect(() => photoDraftPosition(draft, 'white', true)).toThrow();
});
