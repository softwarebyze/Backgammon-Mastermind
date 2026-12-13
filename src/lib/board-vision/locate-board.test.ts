import type { BoardCorners } from './types';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { inconsistentRails, locateBoard, refineDrawnBox } from './locate-board';
import { recognizeBoard } from './recognize';
import { angledPhoto, hingeGrid, refineRimGrid } from './rim-grid';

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

it('keeps perspective recovery off for flat views and rejects a tilted crop without disks', () => {
  const image = { width: 600, height: 500, data: new Uint8Array(600 * 500 * 4) };
  const corners: BoardCorners = [{ x: 100, y: 15 }, { x: 500, y: 15 }, { x: 590, y: 470 }, { x: 10, y: 470 }];
  const crop = { corners, barRatio: 0.08 };
  expect(angledPhoto(image, crop)).toBe(true);
  expect(angledPhoto(image, { ...crop, broadcast: true })).toBe(false);
  expect(refineRimGrid(image, crop)).toBeUndefined();
  const flat: BoardCorners = [{ x: 10, y: 15 }, { x: 590, y: 15 }, corners[2], corners[3]];
  expect(angledPhoto(image, { ...crop, corners: flat })).toBe(false);
});

it('centers a tilted replay on a visible hinge when a tray hides one rail', () => {
  const image = { width: 600, height: 500, data: new Uint8Array(600 * 500 * 4).fill(220) };
  const corners: BoardCorners = [{ x: 125, y: 60 }, { x: 445, y: 60 }, { x: 505, y: 440 }, { x: 65, y: 440 }];
  const crop = { corners, barRatio: 0.01 };
  expect(hingeGrid(image, crop)).toBeUndefined();
  for (let y = 0; y < 500; y++)
    image.data.fill(20, (y * 600 + 289) * 4, (y * 600 + 311) * 4);
  const aligned = hingeGrid(image, crop);
  expect(aligned?.hingeGrid).toBe(true);
  const [a, b, c, d] = aligned!.corners;
  expect(Math.abs((a.x + b.x) / 2 - 300)).toBeLessThan(5);
  expect(Math.abs((c.x + d.x) / 2 - 300)).toBeLessThan(5);
  expect(hingeGrid(image, { ...crop, barRatio: 0.06 })).toBeUndefined();
});

it('distinguishes rotation from a replay crop that clips one end of the rail', () => {
  const rotated: BoardCorners = [{ x: 120, y: 50 }, { x: 360, y: 98 }, { x: 400, y: 376 }, { x: 70, y: 310 }];
  expect(inconsistentRails(rotated)).toBe(false);
  rotated[3].y += 60;
  expect(inconsistentRails(rotated)).toBe(true);
});

it('does not promote a split video panel without a verified board and both checker colors', () => {
  const width = 240;
  const height = 520;
  const data = new Uint8Array(width * height * 4);
  for (let y = 140; y < 300; y++) {
    for (let x = 22; x < 218; x++) {
      if (Math.abs(x - 120) > 6)
        data.set([155, 120, 110, 255], 4 * (y * width + x));
    }
  }
  expect(locateBoard({ width, height, data })?.hingeGrid).toBeFalsy();
}, 30000);
