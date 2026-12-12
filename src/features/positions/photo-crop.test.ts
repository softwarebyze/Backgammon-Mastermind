import type { BoardCorners } from '@/lib/board-vision/types';
import { cropHandle, dragCrop } from './photo-crop';

const corners: BoardCorners = [{ x: 20, y: 15 }, { x: 180, y: 15 }, { x: 180, y: 150 }, { x: 20, y: 150 }];
const size = { width: 200, height: 180 };

it('fits a box in a single diagonal gesture in either direction', () => {
  for (const [start, end] of [[0, 2], [2, 0], [3, 1]] as const)
    expect(dragCrop({ corners, handle: { kind: 'draw' }, start: corners[start] }, corners[end], size)).toEqual(corners);
  expect(dragCrop({ corners, handle: { kind: 'draw' }, start: corners[0] }, corners[1], size)).toBeUndefined();
});

it('moves an edge together and clamps it at the image boundary', () => {
  const start = { x: 101, y: 22 };
  expect(dragCrop({ corners, handle: cropHandle(corners, start, 1), start }, { x: 140, y: -10 }, size))
    .toEqual([{ x: 20, y: 0 }, { x: 180, y: 0 }, corners[2], corners[3]]);
});

it('keeps the grab offset on a corner and rejects a crossed outline', () => {
  const start = { x: 24, y: 19 };
  const handle = cropHandle(corners, start, 1);
  expect(dragCrop({ corners, handle, start }, { x: 44, y: 49 }, size)).toEqual([{ x: 40, y: 45 }, ...corners.slice(1)]);
  expect(dragCrop({ corners, handle, start }, corners[2], size)).toBeUndefined();
});

it('pans the entire outline without stretching it at the photo boundary', () => {
  const start = { x: 100, y: 80 };
  expect(dragCrop({ corners, handle: cropHandle(corners, start, 1), start }, { x: -100, y: 100 }, size))
    .toEqual(corners.map(({ x, y }) => ({ x: x - 20, y: y + 20 })));
});
