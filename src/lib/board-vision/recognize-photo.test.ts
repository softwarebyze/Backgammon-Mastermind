import type { BoardCalibration } from './types';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { recognizePhotoBoard } from './recognize-photo';

const root = path.resolve(__dirname, '../../../assets/board-vision');
const calibration = JSON.parse(readFileSync(path.join(root, 'demo.json'), 'utf8')) as BoardCalibration;

it('reads the bundled photo with the model reader and maps signed counts to players', () => {
  const image = decode(readFileSync(path.join(root, 'demo.jpg')), { useTArray: true });
  const result = recognizePhotoBoard(image, calibration);
  expect(result.checkers).toEqual([]);
  expect(result.points[1]).toEqual({ player: 'black', count: 1 });
  expect(result.points[2]).toEqual({ player: 'white', count: 3 });
  expect(result.points[12]).toEqual({ player: 'black', count: 4 });
  expect(result.points[13]).toEqual({ player: 'white', count: 5 });
  expect(result.points[24]).toEqual({ player: 'black', count: 3 });
  expect(result.bar).toEqual({ white: 0, black: 0 });
  expect(result.reviewRequired).toBe(true);
});

it('falls back to the geometric reader when the model finds nothing', () => {
  const blank = { width: 600, height: 500, data: new Uint8Array(600 * 500 * 4) };
  const result = recognizePhotoBoard(blank, { corners: [{ x: 0, y: 0 }, { x: 599, y: 0 }, { x: 599, y: 499 }, { x: 0, y: 499 }], barRatio: 0.08 });
  expect(result.checkers).toEqual([]);
  expect(result.points.every(point => point.count === 0 && point.player === null)).toBe(true);
  expect(result.bar).toEqual({ white: 0, black: 0 });
});
