import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { locateBoard } from './locate-board';
import { recognizeBoard } from './recognize';

it('declines empty, malformed and excessively narrow images', () => {
  expect(locateBoard({ width: 100, height: 100, data: new Uint8Array(40000) })).toBeUndefined();
  expect(locateBoard({ width: 100, height: 100, data: new Uint8Array(1) })).toBeUndefined();
  expect(locateBoard({ width: 48, height: 1000, data: new Uint8Array(192000) })).toBeUndefined();
});

it('locates the bundled board from pixels and reconstructs the same stacks as the measured corners', () => {
  const root = path.resolve(__dirname, '../../../assets/board-vision');
  const image = decode(readFileSync(path.join(root, 'demo.jpg')), { useTArray: true });
  const reference = recognizeBoard(image, JSON.parse(readFileSync(path.join(root, 'demo.json'), 'utf8')));
  const detected = locateBoard(image);
  expect(detected).toBeDefined();
  const result = recognizeBoard(image, detected!);
  expect(result.points).toEqual(reference.points);
  expect(result.bar).toEqual(reference.bar);
  expect(result.conflicts).toEqual([]);
  expect(result.reviewRequired).toBe(true);
}, 30000);
