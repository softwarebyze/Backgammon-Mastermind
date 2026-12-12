import type { BoardCorners } from '@/lib/board-vision/types';
import { fitPhoto, panPhoto } from './photo-zoom';

it('centers a small board inside a tall screenshot and pans without editing it', () => {
  const corners: BoardCorners = [{ x: 100, y: 50 }, { x: 300, y: 50 }, { x: 300, y: 250 }, { x: 100, y: 250 }];
  const original = JSON.stringify(corners);
  const image = { width: 480, height: 1000 };
  const fit = fitPhoto({ width: 336, height: 436 }, image, corners);
  expect(fit.center).toEqual({ x: 200, y: 150 });
  expect(fit.scale).toBe(1.5);
  expect(fit.min).toBe(0.4);
  expect(panPhoto(fit.center, { x: 20, y: -80 }, image)).toEqual({ x: 180, y: 230 });
  expect(JSON.stringify(corners)).toEqual(original);
});
