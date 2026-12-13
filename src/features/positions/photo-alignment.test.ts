import type { BoardCalibration, BoardObservation } from '@/lib/board-vision/types';
import { fitBoardToViewport } from '@/features/game/hooks/use-board-dimensions';
import { alignPhotoBoard } from './photo-alignment';

it('fits the pitch of stacked checkers and leaves uncertain readings alone', () => {
  const d = fitBoardToViewport(358, 390, { extraHeight: 36, checkerCap: 64 });
  const crop: BoardCalibration = { barRatio: 0.08, corners: [{ x: 0, y: 0 }, { x: 600, y: 0 }, { x: 600, y: 500 }, { x: 0, y: 500 }] };
  const reading: BoardObservation = { reviewRequired: true, points: [], bar: { white: 0, black: 0 }, checkers: [] };
  expect(alignPhotoBoard(d, crop, reading)).toBe(d);
  for (const y of [21, 63, 105, 147])
    reading.checkers.push({ point: 13, player: 'white', center: { x: 23, y }, radiusX: 21, radiusY: 21, support: 1 });
  const aligned = alignPhotoBoard(d, crop, reading);
  expect(aligned.boardHeight).toBeLessThan(d.boardHeight);
  expect((aligned.checkerSize - 2) / aligned.boardHeight).toBeCloseTo(42 / 500, 2);
  expect(aligned.boardOuterHeight).toBe(aligned.boardHeight + 2 * d.boardFrameWidth);
});
