import type { BoardCorners } from './types';
import { boardBarGuides, boardProjection, photoPointAtBrowserTap, photoPointAtTap, rectifyBoard } from './geometry';

const corners: BoardCorners = [{ x: 10, y: 20 }, { x: 110, y: 10 }, { x: 130, y: 120 }, { x: 0, y: 100 }];

it('maps all four corners of a perspective quadrilateral exactly', () => {
  const project = boardProjection(corners);
  [[0, 0], [1, 0], [1, 1], [0, 1]].forEach(([x, y], i) => {
    expect(project(x!, y!).x).toBeCloseTo(corners[i]!.x);
    expect(project(x!, y!).y).toBeCloseTo(corners[i]!.y);
  });
});

it('rejects crossed, collinear, nonfinite and reversed calibrations', () => {
  expect(() => boardProjection([corners[0], corners[2], corners[1], corners[3]])).toThrow();
  expect(() => boardProjection([...corners].reverse() as BoardCorners)).toThrow();
  expect(() => boardProjection(corners.map(() => ({ x: 10, y: 10 })) as BoardCorners)).toThrow();
  expect(() => boardProjection([{ x: Number.NaN, y: 0 }, ...corners.slice(1)] as BoardCorners)).toThrow();
});

it('bounds image allocation and rejects corners outside the image', () => {
  const image = { width: 100, height: 100, data: new Uint8Array(40000) };
  expect(() => rectifyBoard(image, corners)).toThrow();
  expect(() => rectifyBoard({ ...image, data: new Uint8Array(1) }, corners)).toThrow();
  expect(() => rectifyBoard({ ...image, width: 100000 }, corners)).toThrow();
});

it('maps taps at photo edges to valid pixels and ignores out-of-bounds presses', () => {
  const display = { width: 200, height: 100 };
  const image = { width: 800, height: 400 };
  expect(photoPointAtTap({ x: 200, y: 100 }, display, image)).toEqual({ x: 799, y: 399 });
  expect(photoPointAtTap({ x: 201, y: 100 }, display, image)).toBeUndefined();
  expect(photoPointAtTap({ x: Number.NaN, y: 0 }, display, image)).toBeUndefined();
});

it('projects both adjustable bar edges, or just the center when the screenshot has no bar', () => {
  const quad = [{ x: 10, y: 10 }, { x: 110, y: 10 }, { x: 110, y: 110 }, { x: 10, y: 110 }];
  expect(boardBarGuides(quad, 0.2)).toEqual([
    [{ x: 50, y: 10 }, { x: 50, y: 110 }],
    [{ x: 70, y: 10 }, { x: 70, y: 110 }],
  ]);
  expect(boardBarGuides(quad, 0)).toEqual([[{ x: 60, y: 10 }, { x: 60, y: 110 }]]);
  expect(boardBarGuides([quad[0]!, quad[2]!, quad[1]!, quad[3]!], 0.2)).toEqual([]);
});

it('maps browser click coordinates relative to the rendered photo after scrolling', () => {
  const bounds = { left: 32, top: -20, width: 200, height: 100 };
  const image = { width: 801, height: 401 };
  expect(photoPointAtBrowserTap({ x: 82, y: 30 }, bounds, image)).toEqual({ x: 200, y: 200 });
  expect(photoPointAtBrowserTap({ x: 232, y: 80 }, bounds, image)).toEqual({ x: 800, y: 400 });
  expect(photoPointAtBrowserTap({ x: 233, y: 80 }, bounds, image)).toBeUndefined();
});
