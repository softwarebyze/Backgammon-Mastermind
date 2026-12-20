import type { BoardCorners } from './types';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { readRealStrip } from './real-strip';

it('reads the bundled midgame through the real strip pipeline', () => {
  const root = path.resolve(__dirname, '../../../assets/board-vision');
  const image = decode(readFileSync(path.join(root, 'demo.jpg')), { useTArray: true });
  const calibration = JSON.parse(readFileSync(path.join(root, 'demo.json'), 'utf8')) as { corners: BoardCorners };
  const result = readRealStrip(image, calibration.corners);
  expect(result.points).toEqual([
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
  expect(result.counts.reduce((sum, count) => sum + count, 0)).toBe(30);
  expect(result.bar).toEqual({ positive: 0, negative: 0 });
  expect(result.borneOff).toEqual({ positive: 0, negative: 0 });
  expect(result.barDetection).toBeNull();
});
