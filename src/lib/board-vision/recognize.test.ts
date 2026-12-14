import type { BoardCalibration } from './types';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { decode } from 'jpeg-js';
import { newPosition } from '@/lib/positions/position';
import { duplicatePoint, matchingFullBoards, recognizeBoard } from './recognize';

const calibration: BoardCalibration = { corners: [{ x: 0, y: 0 }, { x: 599, y: 0 }, { x: 599, y: 499 }, { x: 0, y: 499 }], barRatio: 0.08 };

it('returns an empty, review-required observation for a blank image without inventing off counts or dice', () => {
  const result = recognizeBoard({ width: 600, height: 500, data: new Uint8Array(600 * 500 * 4) }, calibration);
  expect(result.checkers).toEqual([]);
  expect(result.points.every(p => p.count === 0 && p.player === null)).toBe(true);
  expect(result.bar).toEqual({ white: 0, black: 0 });
  expect(result.reviewRequired).toBe(true);
  expect(result).not.toHaveProperty('borneOff');
  expect(result).not.toHaveProperty('dice');
});

it('rejects malformed calibration before scanning pixels', () => {
  const image = { width: 600, height: 500, data: new Uint8Array(600 * 500 * 4) };
  for (const barRatio of [1, Number.NaN, -0.1])
    expect(() => recognizeBoard(image, { ...calibration, barRatio })).toThrow();
});

it('reads the bundled varied midgame image through the actual offline pixel pipeline', () => {
  const root = path.resolve(__dirname, '../../../assets/board-vision');
  const image = decode(readFileSync(path.join(root, 'demo.jpg')), { useTArray: true });
  const geometry = JSON.parse(readFileSync(path.join(root, 'demo.json'), 'utf8')) as BoardCalibration;
  const result = recognizeBoard(image, geometry);
  const occupied = result.points.flatMap((p, point) => p.count ? [[point, p.player, p.count]] : []);
  expect(occupied).toEqual([
    [1, 'black', 1],
    [2, 'white', 3],
    [3, 'white', 1],
    [4, 'white', 2],
    [6, 'white', 2],
    [12, 'black', 4],
    [13, 'white', 5],
    [14, 'black', 1],
    [15, 'black', 1],
    [20, 'black', 2],
    [22, 'black', 3],
    [23, 'white', 2],
    [24, 'black', 3],
  ]);
  expect(result.checkers).toHaveLength(30);
  expect(result.conflicts).toEqual([]);
  expect(result.reviewRequired).toBe(true);
});

it('recognizes dark and light checkers touching the calibrated top and bottom edges', () => {
  const data = new Uint8Array(600 * 500 * 4);
  for (let y = 0; y < 500; y++) {
    for (let x = 0; x < 600; x++) {
      const value = Math.hypot(x - 23, y - 21) <= 21
        ? 20
        : Math.hypot(x - 577, y - 478) <= 21 ? 240 : 180;
      const offset = (y * 600 + x) * 4;
      data.set([value, value, value, 255], offset);
    }
  }
  const result = recognizeBoard({ width: 600, height: 500, data }, calibration);
  expect(result.checkers).toHaveLength(2);
  expect(result.points[13]).toEqual({ player: 'black', count: 1 });
  expect(result.points[1]).toEqual({ player: 'white', count: 1 });
  expect(result.bar).toEqual({ white: 0, black: 0 });
});

it('separates checker colors with similar luminance by chroma', () => {
  const data = new Uint8Array(600 * 500 * 4);
  for (let y = 0; y < 500; y++) {
    for (let x = 0; x < 600; x++) {
      const value = Math.hypot(x - 23, y - 21) <= 21
        ? [180, 80, 80]
        : Math.hypot(x - 577, y - 478) <= 21 ? [80, 180, 80] : [180, 180, 180];
      data.set([...value, 255], (y * 600 + x) * 4);
    }
  }
  const result = recognizeBoard({ width: 600, height: 500, data }, calibration);
  expect(result.checkers).toHaveLength(2);
  expect(result.checkers.map(c => c.player).sort()).toEqual(['black', 'white']);
});

it('reads center-adjacent points on a screenshot with no space for a bar', () => {
  const data = new Uint8Array(600 * 500 * 4);
  for (let y = 0; y < 500; y++) {
    for (let x = 0; x < 600; x++) {
      const value = Math.hypot(x - 275, y - 21) <= 21
        ? 20
        : Math.hypot(x - 325, y - 478) <= 21 ? 240 : 180;
      data.set([value, value, value, 255], (y * 600 + x) * 4);
    }
  }
  const result = recognizeBoard({ width: 600, height: 500, data }, { ...calibration, barRatio: 0 });
  expect(result.checkers).toHaveLength(2);
  expect(result.points[18]).toEqual({ player: 'black', count: 1 });
  expect(result.points[6]).toEqual({ player: 'white', count: 1 });
  expect(result.bar).toEqual({ white: 0, black: 0 });
});

function fullBoard() {
  const position = newPosition();
  const checkers = Array.from({ length: 30 }, (_, i) => ({ point: 1, player: i < 15 ? 'white' as const : 'black' as const, center: { x: 0, y: 0 }, radiusX: 3, radiusY: 3, support: 1 }));
  return { points: position.points, bar: position.bar, checkers, reviewRequired: true as const };
}

it('rejects inconsistent narrow-bar retries even if the totals match', () => {
  const a = fullBoard();
  const b = fullBoard();
  expect(matchingFullBoards(a, b)).toBe(true);
  expect(matchingFullBoards(a, { ...b, checkers: b.checkers.slice(1) })).toBe(false);
  expect(matchingFullBoards(a, { ...b, conflicts: [5] })).toBe(false);
  expect(matchingFullBoards(a, { ...b, bar: { white: 1, black: 0 } })).toBe(false);
  const shifted = [...b.points];
  [shifted[1], shifted[2]] = [b.points[2]!, b.points[1]!];
  expect(matchingFullBoards(a, { ...b, points: shifted })).toBe(false);
});

it('requires a complete reread and an unchanged neighboring stack before rejecting a ghost', () => {
  const next = fullBoard();
  const { checkers } = next;
  next.points[24] = { player: 'white', count: 5 };
  const first = { ...next, points: [...next.points] };
  first.points[23] = { player: 'white', count: 2 };
  expect(duplicatePoint(first, next)).toBe(23);
  expect(duplicatePoint(first, { ...next, bar: { white: 1, black: 0 } })).toBeUndefined();
  expect(duplicatePoint(first, { ...next, checkers: checkers.slice(1) })).toBeUndefined();
  first.points[23] = { player: 'black', count: 2 };
  expect(duplicatePoint(first, next)).toBeUndefined();
});
