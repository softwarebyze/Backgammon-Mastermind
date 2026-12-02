import type { PixelImage } from './types';
import { checkerCrop, checkerCropProbability, checkerProbability } from './checker-model';

function fixture(kind: 'circle' | 'triangle' | 'blank', inverted = false): PixelImage {
  const width = 64;
  const data = new Uint8Array(width * width * 4);
  for (let y = 0; y < width; y++) {
    for (let x = 0; x < width; x++) {
      const foreground = kind === 'circle' ? Math.hypot(x - 32, y - 32) <= 20 : kind === 'triangle' && y > 8 && Math.abs(x - 32) < (y - 8) * 0.45;
      const value = foreground !== inverted ? 220 : 40;
      const offset = (y * width + x) * 4;
      data.set([value, value, value, 255], offset);
    }
  }
  return { width, height: width, data };
}

it('normalizes constant patches without division by zero', () => {
  const crop = checkerCrop(fixture('blank'), 32, 32, 20, 20);
  expect(crop).toHaveLength(576);
  expect([...crop].every(Number.isFinite)).toBe(true);
  expect(Math.max(...crop.map(Math.abs))).toBeLessThan(0.00001);
});

it('recognizes both light and dark discs while rejecting a triangle and empty board', () => {
  expect(checkerProbability(fixture('circle'), 32, 32, 20, 20)).toBeGreaterThan(0.5);
  expect(checkerProbability(fixture('circle', true), 32, 32, 20, 20)).toBeGreaterThan(0.5);
  expect(checkerProbability(fixture('triangle'), 32, 32, 20, 20)).toBeLessThan(0.5);
  expect(checkerProbability(fixture('blank'), 32, 32, 20, 20)).toBeLessThan(0.5);
});

it('uses the same normalized input for direct and image inference', () => {
  const image = fixture('circle');
  expect(checkerCropProbability(checkerCrop(image, 32, 32, 20, 20))).toBe(checkerProbability(image, 32, 32, 20, 20));
});
