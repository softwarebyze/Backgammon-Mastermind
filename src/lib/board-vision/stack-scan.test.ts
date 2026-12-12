import type { Candidate } from './stack-scan';
import { scanPoints } from './point-read';
import { scanStacks } from './stack-scan';

const ratio = 0.04;
const width = 600;
const height = 500;
const stacks = [[2, 0, 0, -1, 0, -4, 0, -3, 0, 0, 0, 5], [-2, 0, 0, 0, 0, 5, 0, 3, 0, 0, 0, -5]];

function fixture() {
  const data = new Uint8Array(width * height * 4).fill(118);
  const seeds: Candidate[] = [];
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      for (let n = 0; n < Math.abs(count); n++) {
        const x = column * 48 + 24 + (column >= 6 ? 24 : 0);
        const y = row === 0 ? 19 + n * 36 : 481 - n * 36;
        const color = count > 0 ? [204, 199, 180] : [12, 47, 77];
        if (n % 2 === 0)
          seeds.push({ column, x, y, color, rx: 22, ry: 18, support: 0.8 });
        for (let i = -22; i <= 22; i++) {
          for (let j = -18; j <= 18; j++) {
            if ((i / 22) ** 2 + (j / 18) ** 2 <= 1)
              data.set([...color, 255], ((y + j) * width + x + i) * 4);
          }
        }
      }
    }
  }
  return { image: { data, width, height }, seeds };
}

it('recovers touching faces from a subset of reliable rims on both sides of a narrow bar', () => {
  const { image, seeds } = fixture();
  const read = scanStacks(image, ratio, seeds);
  expect(read).toHaveLength(30);
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      const stack = read!.filter(c => c.column === column && Number(c.y > height / 2) === row);
      expect(stack.reduce((sum, c) => sum + (c.color[0]! > 100 ? 1 : -1), 0)).toBe(count);
    }
  }
});

it('does not overwrite bar checkers or guess a covered piece from totals', () => {
  const { image, seeds } = fixture();
  expect(scanStacks(image, ratio, [...seeds, { ...seeds[0]!, column: 12 }])).toBeUndefined();
  image.data.fill(118, 128 * width * 4, 180 * width * 4);
  expect(scanStacks(image, ratio, seeds)).toBeUndefined();
});

it('reads touching stacks without relying on individual rim detections in video', () => {
  const { image, seeds } = fixture();
  const read = scanPoints(image, ratio, [{ ...seeds[0]!, column: 12, y: 460 }]);
  expect(read).toHaveLength(30);
  for (const [row, counts] of stacks.entries()) {
    for (const [column, count] of counts.entries()) {
      const stack = read!.filter(c => c.column === column && Number(c.y > height / 2) === row);
      expect(stack.reduce((sum, c) => sum + (c.color[0]! > 100 ? 1 : -1), 0)).toBe(count);
    }
  }
  image.data.fill(118);
  expect(scanPoints(image, ratio, [])).toBeUndefined();
});
