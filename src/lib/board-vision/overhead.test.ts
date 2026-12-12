import { overheadBoard } from './overhead';

it('reads a two-color overhead board surrounded by unrelated screen space', () => {
  const width = 360;
  const height = 620;
  const data = new Uint8Array(width * height * 4);
  const rows = [[2, 0, 0, 0, 0, -5, 0, -3, 0, 0, 0, 5], [-2, 0, 0, 0, 0, 5, 0, 3, 0, 0, 0, -5]];
  for (const [row, stacks] of rows.entries()) {
    for (const [column, count] of stacks.entries()) {
      for (let n = 0; n < Math.abs(count); n++) {
        const x = Math.round(58 + (column + (column >= 6 ? 0.6 : 0)) * 20);
        const y = row ? 300 - n * 20 : 70 + n * 20;
        for (let j = -9; j <= 9; j++) {
          for (let i = -9; i <= 9; i++) {
            if (i * i + j * j <= 81)
              data.set(count > 0 ? [40, 155, 190, 255] : [235, 235, 225, 255], ((y + j) * width + x + i) * 4);
          }
        }
      }
    }
  }
  const read = overheadBoard({ width, height, data });
  expect(read?.observation.checkers).toHaveLength(30);
  expect(read?.observation.points[13]).toEqual({ player: 'black', count: 2 });
  expect(read?.observation.points[1]).toEqual({ player: 'white', count: 5 });
  expect(read?.observation.reviewRequired).toBe(true);
}, 30000);
