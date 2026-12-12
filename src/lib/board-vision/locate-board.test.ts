import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { locateBoard, refineDrawnBox } from './locate-board';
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

it('recovers a distant board from a rough swipe and maps the fit to the original image', () => {
  const photo = decode(readFileSync(path.resolve(__dirname, '../../../assets/board-vision/demo.jpg')), { useTArray: true });
  const width = 1000;
  const height = 1000;
  const data = new Uint8Array(width * height * 4);
  for (let y = 0; y < photo.height; y += 6) {
    for (let x = 0; x < photo.width; x += 6) {
      const offset = (y * photo.width + x) * 4;
      data.set(photo.data.subarray(offset, offset + 4), ((365 + y / 6) * width + 300 + x / 6) * 4);
    }
  }
  const image = { width, height, data };
  expect(locateBoard(image)).toBeUndefined();
  const fit = refineDrawnBox(image, [{ x: 310, y: 374 }, { x: 440, y: 374 }, { x: 440, y: 465 }, { x: 310, y: 465 }]);
  expect(fit).toBeDefined();
  expect(fit!.corners[0].x).toBeCloseTo(320, -1);
  expect(fit!.corners[0].y).toBeCloseTo(377, -1);
}, 30000);
