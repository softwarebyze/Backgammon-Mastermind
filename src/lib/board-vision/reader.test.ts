import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { demoUri } from './demo-uri.web';
import { locateBoard } from './locate-board';
import { recognizeWithReader } from './reader';

it('reads all points and the bar from the bundled example with offline Stack weights', async () => {
  const photo = readFileSync(path.resolve(__dirname, '../../../assets/board-vision/demo.jpg'));
  expect(await demoUri()).toBe(`data:image/jpeg;base64,${photo.toString('base64')}`);
  const image = decode(photo, { useTArray: true });
  const crop = locateBoard(image)!;
  const result = recognizeWithReader('stack', image, crop);
  expect(result.points.slice(1).map(p => p.player === 'black' ? -p.count : p.count)).toEqual([
    -1,
    3,
    1,
    2,
    0,
    2,
    0,
    0,
    0,
    0,
    0,
    -4,
    5,
    -1,
    -1,
    0,
    0,
    0,
    0,
    -2,
    0,
    -3,
    2,
    -3,
  ]);
  expect(result.bar).toEqual({ white: 0, black: 0 });
  expect(result.reviewRequired).toBe(true);
  expect(result.checkers).toEqual([]);
  expect(result).not.toHaveProperty('borneOff');
});

it('declines blank frames instead of constructing a position', () => {
  const image = { width: 100, height: 100, data: new Uint8Array(40000) };
  expect(() => recognizeWithReader('stack', image, {
    corners: [{ x: 0, y: 0 }, { x: 99, y: 0 }, { x: 99, y: 99 }, { x: 0, y: 99 }],
    barRatio: 0.08,
  })).toThrow('Cannot separate checker colors');
});
