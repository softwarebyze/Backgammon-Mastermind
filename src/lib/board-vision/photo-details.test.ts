import type { BoardCalibration } from './types';
import { photoDetails } from './photo-details';

const crop: BoardCalibration = {
  corners: [{ x: 0, y: 0 }, { x: 599, y: 0 }, { x: 599, y: 499 }, { x: 0, y: 499 }],
  barRatio: 0.08,
};

function scene() {
  const image = { width: 700, height: 500, data: new Uint8Array(700 * 500 * 4).fill(144) };
  const square = ([x, y]: [number, number], r: number, brightness: number) => {
    for (let j = y - r; j <= y + r; j++)
      image.data.fill(brightness, (j * image.width + x - r) * 4, (j * image.width + x + r + 1) * 4);
  };
  const die = (x: number, face: number, color: number) => {
    square([x, 250], 12, color);
    if (face % 2)
      square([x, 250], 1, 255 - color);
    if (face > 1) {
      for (const d of [-6, 6]) {
        square([x + d, 250 + d], 1, 255 - color);
        if (face >= 4)
          square([x - d, 250 + d], 1, 255 - color);
        if (face === 6)
          square([x + d, 250], 1, 255 - color);
      }
    }
  };
  return { image, die, square };
}

it.each([1, 2, 3, 4, 5, 6])('reads opposing pip colors for a roll starting with %i', (value) => {
  const { image, die } = scene();
  die(90, value, 0);
  expect(photoDetails(image, crop).dice).toBeUndefined();
  die(132, 7 - value, 255);
  expect(photoDetails(image, crop).dice?.map(d => d.value)).toEqual([value, 7 - value]);
  die(170, 1, 0);
  expect(photoDetails(image, crop).dice).toBeUndefined();
});

it('ignores blank trays and insufficient resolution', () => {
  const { image } = scene();
  expect(photoDetails(image, crop).cube).toBeUndefined();
  expect(photoDetails(image, { ...crop, corners: crop.corners.map(p => ({ x: p.x / 4, y: p.y / 4 })) as BoardCalibration['corners'] })).toEqual({});
});

it('reads a 64 in the tray without assigning ownership or the stakes', () => {
  const { image, square } = scene();
  square([650, 250], 21, 255);
  const rows = ['11110 00010', '10000 00110', '10000 01110', '11111 11010', '10001 10010', '10001 11111', '11111 00010'];
  rows.forEach((line, y) => {
    Array.from(line).forEach((pixel, x) => {
      if (pixel === '1')
        square([635 + 3 * x, 241 + 3 * y], 1, 0);
    });
  });
  expect(photoDetails(image, crop).cube?.value).toBe(64);
});

it('keeps a widely spaced diagonal two together beside a five', () => {
  const { image, square } = scene();
  square([90, 250], 14, 255);
  square([130, 250], 14, 255);
  for (const d of [-1, 1]) {
    square([130 + 8 * d, 250 + 6 * d], 1, 0);
    square([90 + 7 * d, 250 + 6 * d], 1, 0);
    square([90 - 7 * d, 250 + 6 * d], 1, 0);
  }
  square([90, 250], 1, 0);
  expect(photoDetails(image, crop).dice?.map(d => d.value)).toEqual([5, 2]);
});
